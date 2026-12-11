"""The chat assistant's script (C-19, docs/03 §8, docs/05 §8).

The script drives; the language model (llm.py) only reads a typed message into
an intent and fields. One request goes like this:

    handle()        a chip, a typed message or "the panel was opened"
    message_turn()  a tracking ID or an answer to the question asked is read
                    here; only otherwise is the text sent to parse_message()
    fill()          every field is checked with the pages' own forms and
                    choices, and the complaint with get_complaint_for_user()
    advance()       ask for the next missing field (slot filling), or
    finish()        run the intent: a read answer from the pages' functions,
                    a link, or (Sprint 6 steps 3-5) a confirm card

Nothing here writes to the database. Answers are worded by
templates/assistant/reply.html; numbers come from the same functions as the
pages (console/reports.py, complaints/search.py, queue_rows(), user_rows()).
"""

import re
from datetime import timedelta
from urllib.parse import urlencode

from django.core.exceptions import ValidationError
from django.http import Http404
from django.template.defaultfilters import date as format_date
from django.template.defaultfilters import floatformat, pluralize
from django.template.loader import render_to_string
from django.urls import reverse
from django.utils import timezone

from accounts.models import User
from accounts.permissions import (
    can_manage_account,
    get_complaint_for_user,
    has_full_view,
    own_and_supported,
    student_scope,
    visible_complaints,
)
from complaints.forms import LocationForm, RateForm, ReopenForm
from complaints.models import Category, Complaint, Department
from complaints.search import find_complaint, search_complaints, search_people
from complaints.views import public_actor
from console.forms import ACTION_FORMS, ReassignForm, ReportPeriodForm
from console.reports import (
    default_period,
    department_counts,
    department_scorecard,
    due_soon,
    hotspots,
    monthly_trend,
    most_supported,
    overdue,
    resolution_by_department,
    summary_cards,
    suspended_users,
)
from console.views import queue_rows, user_rows
from notifications.views import with_links

from . import llm

# --- What each role may ask (docs/05 §8) ---------------------------------------

STUDENT_INTENTS = [
    "new_complaint", "support", "track", "my_complaints", "search",
    "withdraw", "confirm", "reopen", "rate", "notifications", "profile", "help",
]
ADMIN_INTENTS = [
    "attention", "queue", "show_complaint", "start_review", "verify", "reject",
    "start_work", "resolve", "note", "student_record", "notifications", "profile", "help",
]
SUPER_ADMIN_INTENTS = ADMIN_INTENTS + [
    "reassign", "report", "find_user", "suspend", "reactivate", "create_user", "edit_user",
]
ROLE_INTENTS = {
    User.Role.STUDENT: STUDENT_INTENTS,
    User.Role.DEPT_ADMIN: ADMIN_INTENTS,
    User.Role.SUPER_ADMIN: SUPER_ADMIN_INTENTS,
}
ALL_INTENTS = set(SUPER_ADMIN_INTENTS) | set(STUDENT_INTENTS)

# One line per intent: "What can I ask?" and the language model's instructions.
INTENT_HELP = {
    "new_complaint": "report a new campus issue",
    "support": "support (Me too) a similar open complaint",
    "track": "see the status of one complaint",
    "my_complaints": "list my complaints, optionally by status",
    "search": "search my complaints by tracking ID, title or room",
    "withdraw": "withdraw a complaint that is still Submitted",
    "confirm": "confirm that a resolved complaint is fixed",
    "reopen": "reopen a resolved complaint that is not fixed",
    "rate": "rate a closed complaint",
    "attention": "what needs attention: new, overdue, due soon, most supported",
    "queue": "list complaints in the queue with filters",
    "show_complaint": "open one complaint and its next actions",
    "start_review": "start reviewing a complaint",
    "verify": "verify a complaint with a priority and due date",
    "reject": "reject a complaint with a reason",
    "start_work": "start work on a complaint",
    "resolve": "mark a complaint resolved with a note",
    "note": "add a public or internal note to a complaint",
    "student_record": "open a student's record",
    "reassign": "move a complaint to another department",
    "report": "campus-wide report figures for a period",
    "find_user": "find user accounts",
    "suspend": "suspend a user account",
    "reactivate": "reactivate a suspended account",
    "create_user": "add an admin account (on its page)",
    "edit_user": "edit a user account (on its page)",
    "notifications": "my latest notifications",
    "profile": "my profile and password (on its page)",
    "help": "what I can ask",
}

# Fields the chat may collect per intent (the forms' own names, docs/05 §8).
INTENT_FIELDS = {
    "new_complaint": ("category", "building", "room", "title"),
    "support": ("tracking_id",),
    "track": ("tracking_id",),
    "my_complaints": ("status",),
    "search": ("q",),
    "withdraw": ("tracking_id",),
    "confirm": ("tracking_id",),
    "reopen": ("tracking_id", "reason"),
    "rate": ("tracking_id", "stars", "comment"),
    "queue": ("status", "category", "priority", "overdue", "q"),
    "show_complaint": ("tracking_id",),
    "start_review": ("tracking_id",),
    "verify": ("tracking_id", "priority", "due_date"),
    "reject": ("tracking_id", "reason", "details"),
    "start_work": ("tracking_id", "note"),
    "resolve": ("tracking_id", "note"),
    "note": ("tracking_id", "note", "visibility"),
    "student_record": ("person",),
    "reassign": ("tracking_id", "department", "reason"),
    "report": ("report", "from", "to"),
    "find_user": ("q", "role", "state", "department"),
    "suspend": ("person",),
    "reactivate": ("person",),
    "edit_user": ("person",),
}

# Fields that must be known before the intent can run, in the order they are asked.
REQUIRED = {
    "new_complaint": ("category", "building", "room"),
    "support": ("tracking_id",),
    "track": ("tracking_id",),
    "search": ("q",),
    "withdraw": ("tracking_id",),
    "confirm": ("tracking_id",),
    "reopen": ("tracking_id", "reason"),
    "rate": ("tracking_id", "stars"),
    "show_complaint": ("tracking_id",),
    "start_review": ("tracking_id",),
    "verify": ("tracking_id", "priority", "due_date"),
    "reject": ("tracking_id", "reason"),
    "start_work": ("tracking_id",),
    "resolve": ("tracking_id", "note"),
    "note": ("tracking_id", "note", "visibility"),
    "student_record": ("person",),
    "reassign": ("tracking_id", "department", "reason"),
    "report": ("report",),
    "suspend": ("person",),
    "reactivate": ("person",),
    "edit_user": ("person",),
}
# Asked only when the page's form says it is needed (e.g. details for "Other", D1).
ASKED_IF_FORM_NEEDS = {"reject": ("details",)}

# SA-01 report names (docs/05 §8).
REPORTS = [
    ("overview", "Overview"),
    ("scorecard", "Department scorecard"),
    ("hotspots", "Hotspot locations"),
    ("suspended", "Recently suspended users"),
    ("by_department", "By department"),
    ("monthly", "Monthly trend"),
    ("resolution", "Resolution time per department"),
]

# Chips per role (docs/04 CH-01).
STUDENT_CHIPS = [
    ("New complaint", "new_complaint"), ("Track a complaint", "track"), ("My complaints", "my_complaints"),
    ("Search", "search"), ("Notifications", "notifications"), ("Profile", "profile"), ("What can I ask?", "help"),
]
ADMIN_CHIPS = [("Needs attention", "attention"), ("Queue", "queue"), ("Open a complaint", "show_complaint"),
               ("Student record", "student_record")]
SUPER_ADMIN_CHIPS = [("Reports", "report"), ("Find a user", "find_user"), ("Add a user", "create_user")]
SHARED_CHIPS = [("Notifications", "notifications"), ("Profile", "profile"), ("What can I ask?", "help")]

TRACKING_ID = re.compile(r"\bUF-\d{4}\b", re.IGNORECASE)
MAX_MESSAGE = 500
LOG_SIZE = 6
ROWS = 5  # rows per list answer, then "Open the full list" (docs/07, Q5)

# Actions on a complaint that become confirm cards (steps 3-5 of Sprint 6).
COMPLAINT_CARDS = {
    "support", "withdraw", "confirm", "reopen", "rate",
    "start_review", "verify", "reject", "start_work", "resolve", "note", "reassign",
}
ACCOUNT_CARDS = {"suspend", "reactivate"}
# Reached only by a chip: Me too is offered from the duplicate matches only (docs/05 §8).
CHIP_ONLY = {"support"}


class FieldError(Exception):
    """A value that cannot be used: the message is shown and the field asked again.

    `chips` replace the usual choices, e.g. several people matching a name.
    """

    def __init__(self, message, chips=None):
        super().__init__(message)
        self.message = message
        self.chips = chips


# --- Replies ---------------------------------------------------------------------


class Reply:
    """One assistant message, worded by templates/assistant/reply.html.

    `parts` keeps lines, sections (rows with a link to the full list) and links in
    the order they were added; chips and a card come last.
    """

    def __init__(self):
        self.parts = []
        self.chips = []
        self.card = ""

    def say(self, text):
        self.parts.append({"line": text})

    def section(self, title, rows, total=None, more_url=""):
        self.parts.append({"section": {
            "title": title,
            "rows": rows,
            "total": len(rows) if total is None else total,
            "more_url": more_url,
        }})

    def link(self, label, url):
        self.parts.append({"link": {"label": label, "url": url}})

    def chip(self, label, chip, value=""):
        self.chips.append({"label": label, "chip": chip, "value": value})


def role_chips(user):
    """The chips for the user's role (docs/04 CH-01), as dicts for the template."""
    if user.is_student():
        pairs = STUDENT_CHIPS
    elif user.is_super_admin():
        pairs = ADMIN_CHIPS + SUPER_ADMIN_CHIPS + SHARED_CHIPS
    else:
        pairs = ADMIN_CHIPS + SHARED_CHIPS
    return [{"label": label, "chip": chip, "value": ""} for label, chip in pairs]


def render_bot(request, reply):
    return render_to_string("assistant/reply.html", {"who": "bot", "m": reply}, request=request)


def render_user(request, text):
    return render_to_string("assistant/reply.html", {"who": "user", "text": text}, request=request)


def url_with(name, params=None, args=None):
    """A page URL with GET parameters (empty ones left out)."""
    url = reverse(name, args=args)
    params = {key: value for key, value in (params or {}).items() if value not in ("", None)}
    return f"{url}?{urlencode(params)}" if params else url


def day(value):
    """A date or time stamp as the pages show it ("3 Nov 2026")."""
    if value is None:
        return "–"
    if hasattr(value, "tzinfo"):
        value = timezone.localtime(value)
    return format_date(value, "j M Y")


def one_decimal(value):
    """As the pages' floatformat:1, or "–" when there is nothing (docs/02 §4)."""
    return floatformat(value, 1) if value is not None else "–"


# --- Session state (docs/05 §8) ----------------------------------------------------


def load_state(session):
    saved = session.get("assistant_state") or {}
    return {
        "intent": saved.get("intent", ""),
        "fields": dict(saved.get("fields", {})),
        "asking": saved.get("asking", ""),
        "log": list(saved.get("log", [])),
    }


def save_state(session, state):
    state["log"] = state["log"][-LOG_SIZE:]
    session["assistant_state"] = state


def clear_request(state):
    """Forget the unfinished request; the log stays (cancel, or an intent finished)."""
    state.update(intent="", fields={}, asking="")


# --- One request ----------------------------------------------------------------


def handle(request, payload):
    """Answer one chat request and return the HTML to add to the panel (docs/05 §8)."""
    state = load_state(request.session)
    if payload.get("open"):
        html = opening(request, state)
        save_state(request.session, state)
        return html

    reply = Reply()
    if "chip" in payload:
        echo = chip_turn(request, state, str(payload.get("chip", "")), str(payload.get("value", "")), reply)
    else:
        text = str(payload.get("message", "")).strip()[:MAX_MESSAGE]
        echo = text
        if text:
            message_turn(request, state, text, reply)
        else:
            fallback(request.user, reply)
    html = (render_user(request, echo) if echo else "") + render_bot(request, reply)
    if echo:
        state["log"].append({"who": "user", "html": render_user(request, echo)})
    state["log"].append({"who": "bot", "html": render_bot(request, reply)})
    save_state(request.session, state)
    return html


def opening(request, state):
    """The panel was opened: the conversation so far, then a greeting, or the chips
    when the last message has none."""
    html = "".join(entry["html"] for entry in state["log"])
    if not state["log"]:
        reply = Reply()
        reply.say(f"Hi {request.user.full_name}. What can I help you with?")
        reply.chips = role_chips(request.user)
        html += render_bot(request, reply)
    elif not state["intent"] and 'class="chat-chip"' not in state["log"][-1]["html"]:
        reply = Reply()
        reply.say("What next?")
        reply.chips = role_chips(request.user)
        html += render_bot(request, reply)
    return html


def fallback(user, reply):
    """Chips fallback (docs/03 §8): the message could not be read."""
    reply.say("I didn't catch that. Pick one:")
    reply.chips = role_chips(user)


def default_read_intent(user):
    return "track" if user.is_student() else "show_complaint"


def message_turn(request, state, text, reply):
    """A typed message. Order: the question asked, a bare tracking ID, the language model."""
    user = request.user
    if text.casefold() == "cancel":
        chip_turn(request, state, "cancel", "", reply)
        return
    if state["asking"]:
        field = state["asking"]
        try:
            fill(user, state, field, text)
        except FieldError as error:
            reply.say(error.message)
            ask(user, state, field, reply, error.chips)
            return
        state["asking"] = ""
        advance(request, state, reply)
        return

    found = TRACKING_ID.search(text)
    tracking_id = found.group(0).upper() if found else ""
    parsed = None
    if not (found and text.strip().upper() == tracking_id):  # a bare ID needs no model
        parsed = llm.parse_message(user.role, text, {"intent": state["intent"]})
    if parsed is None:
        if tracking_id:
            start(state, default_read_intent(user))
            fill_given(user, state, {"tracking_id": tracking_id}, reply)
            advance(request, state, reply)
        else:
            fallback(user, reply)
        return

    intent = parsed["intent"]
    if intent in CHIP_ONLY:
        fallback(user, reply)
        return
    if intent not in ROLE_INTENTS[user.role]:
        if intent in ALL_INTENTS:
            reply.say("That isn't something you can do here. Pick one:")
            reply.chips = role_chips(user)
        else:
            fallback(user, reply)
        return
    start(state, intent)
    given = dict(parsed["fields"])
    if tracking_id:
        given["tracking_id"] = tracking_id  # the ID as typed wins over the model's copy
    fill_given(user, state, given, reply)
    advance(request, state, reply)


def chip_turn(request, state, chip, value, reply):
    """A tapped chip: an intent (with an optional value), or a control. Returns the echo text."""
    user = request.user
    if chip == "cancel":
        clear_request(state)
        reply.say("Cancelled. What next?")
        reply.chips = role_chips(user)
        return "Cancel"
    if chip == "choose" and state["asking"]:
        field = state["asking"]
        label = choice_label(user, state, field, value)
        try:
            fill(user, state, field, value)
        except FieldError as error:
            reply.say(error.message)
            ask(user, state, field, reply, error.chips)
            return label
        state["asking"] = ""
        advance(request, state, reply)
        return label
    if chip not in ROLE_INTENTS[user.role]:
        fallback(user, reply)
        return ""
    start(state, chip)
    label = chip_label(chip)
    if value and INTENT_FIELDS.get(chip):
        first = INTENT_FIELDS[chip][0]
        fill_given(user, state, {first: value}, reply)
        if first == "tracking_id":
            label = f"{label} {value}"
    advance(request, state, reply)
    return label


def chip_label(intent):
    for label, chip in STUDENT_CHIPS + ADMIN_CHIPS + SUPER_ADMIN_CHIPS + SHARED_CHIPS:
        if chip == intent:
            return label
    return INTENT_HELP[intent][0].upper() + INTENT_HELP[intent][1:]


def start(state, intent):
    state.update(intent=intent, fields={}, asking="")


def fill_given(user, state, given, reply):
    """Fields from the language model or a chip: each one checked; a bad one is dropped
    with a note, and asked for later like any missing field."""
    for field in INTENT_FIELDS.get(state["intent"], ()):
        if field in given:
            try:
                fill(user, state, field, given[field])
            except FieldError as error:
                reply.say(error.message)


def advance(request, state, reply):
    """Ask for the next missing field, or run the intent (slot filling)."""
    field = next_missing(request.user, state)
    if field:
        ask(request.user, state, field, reply)
    else:
        finish(request, state, reply)


def next_missing(user, state):
    intent, fields = state["intent"], state["fields"]
    if intent == "find_user" and not any(fields.get(name) for name in INTENT_FIELDS["find_user"]):
        return "q"
    for field in REQUIRED.get(intent, ()):
        if field not in fields:
            return field
    for field in ASKED_IF_FORM_NEEDS.get(intent, ()):
        if field not in fields and field in page_form(user, intent, fields).errors:
            return field
    return ""


# --- Fields: checked with the pages' own forms and choices (docs/03 §8) ---------------


def page_form(user, intent, fields):
    """The page's form for a card intent, bound to the fields known so far, or None."""
    complaint = current_complaint(user, fields)
    if intent == "new_complaint":
        return LocationForm(fields)
    if intent in ACTION_FORMS:
        return ACTION_FORMS[intent](fields)
    if intent == "reopen":
        return ReopenForm(fields)
    if intent == "rate":
        return RateForm(fields)
    if intent == "reassign" and complaint is not None:
        return ReassignForm(complaint, fields)
    return None


def current_complaint(user, fields):
    tracking_id = fields.get("tracking_id")
    if not tracking_id:
        return None
    try:
        return get_complaint_for_user(user, tracking_id)
    except Http404:
        return None


def flat_choices(choices):
    """(value, label) pairs, with <optgroup> groups opened (LocationForm categories)."""
    pairs = []
    for value, label in choices:
        if isinstance(label, (list, tuple)):
            pairs.extend((str(v), str(l)) for v, l in label)
        elif str(value) != "":
            pairs.append((str(value), str(label)))
    return pairs


def choices_for(user, state, field):
    """The choices of a choice field, from the page's form or model; None for free text."""
    intent = state["intent"]
    form = page_form(user, intent, state["fields"])
    if form is not None and field in form.fields and hasattr(form.fields[field], "choices"):
        return flat_choices(form.fields[field].choices)
    if field == "status":
        if intent == "queue":
            return [("open", "Open")] + flat_choices(Complaint.Status.choices) + [("all", "All")]
        return flat_choices(Complaint.Status.choices)
    if field == "category" and intent == "queue":
        categories = Category.objects.order_by("name")
        if not user.is_super_admin():
            categories = categories.filter(department_id=user.department_id)
        return [(str(c.pk), c.name) for c in categories]
    if field == "priority":
        return flat_choices(Complaint.Priority.choices)
    if field == "overdue":
        return [("1", "Overdue only")]
    if field == "report":
        return REPORTS
    if field == "role":
        return flat_choices(User.Role.choices)
    if field == "state":
        return flat_choices(User.AccountState.choices)
    if field == "department":
        return [(str(d.pk), d.name) for d in Department.objects.order_by("name")]
    return None


def match_choice(text, choices):
    """The value whose value or label equals `text`, ignoring case; never a guess."""
    wanted = text.strip().casefold()
    for value, label in choices:
        if wanted in (str(value).casefold(), str(label).casefold()):
            return str(value)
    return None


def choice_label(user, state, field, value):
    """The text of a tapped choice, for the user's side of the log."""
    if field == "person" and value.startswith("user:") and value[5:].isdigit():
        person = User.objects.filter(pk=value[5:]).first()
        return person.full_name if person else value
    for choice_value, label in (choices_for(user, state, field) or []) + extra_chips(state, field):
        if str(choice_value) == value:
            return label
    return value


def extra_chips(state, field):
    """Chips offered for a free-text field (shortcuts, each with its value)."""
    if field == "room":
        return [("", "No room")]
    if field == "due_date":
        today = timezone.localdate()
        return [((today + timedelta(days=n)).isoformat(), label) for n, label in
                ((1, "Tomorrow"), (3, "In 3 days"), (7, "In 7 days"))]
    return []


def fill(user, state, field, raw):
    """Check one value and store it in the state, or raise FieldError (docs/03 §8)."""
    intent, fields = state["intent"], state["fields"]
    raw = str(raw).strip()
    for value, label in extra_chips(state, field):  # a shortcut typed as its label, e.g. "No room"
        if raw.casefold() == label.casefold():
            raw = value
    if field == "tracking_id":
        fields[field] = check_tracking_id(user, intent, raw)
        return
    if field == "person":
        fields[field] = check_person(user, intent, raw)
        return
    choices = choices_for(user, state, field)
    if choices is not None:
        value = match_choice(raw, choices)
        if value is None:
            raise FieldError(f"“{raw}” is not one of the choices.")
        raw = value
    elif field in ("from", "to"):  # SA-01 range: read as a date here, checked with SA-01's form later
        try:
            raw = ReportPeriodForm().fields[field].clean(raw).isoformat()
        except ValidationError:
            raise FieldError("Please write the date as YYYY-MM-DD.") from None
    elif raw == "" and field != "room":  # only the room may be left empty
        raise FieldError("Please type an answer.")
    # The page's form has the last word on this field (e.g. VR-05 for the due date).
    form = page_form(user, intent, {**fields, field: raw})
    if form is not None and field in form.fields:
        form.is_valid()
        if field in form.errors:
            raise FieldError(" ".join(form.errors[field]))
    fields[field] = raw


def check_tracking_id(user, intent, raw):
    found = TRACKING_ID.search(raw)
    if not found:
        raise FieldError("That doesn't look like a tracking ID (for example UF-0003).")
    tracking_id = found.group(0).upper()
    if intent == "support":
        return tracking_id  # a duplicate match the student may not open (checked with the matches)
    try:
        complaint = get_complaint_for_user(user, tracking_id)  # VR-01, VR-02
    except Http404:
        raise FieldError("I can't find that complaint.") from None
    hint = action_check(user, complaint, intent)
    if hint:
        raise FieldError(f"{tracking_id}: {hint}")
    return tracking_id


def person_scope(user, intent):
    """Whom the user may look up: students in scope for a record, anyone for the Super Admin."""
    if intent == "student_record":
        return student_scope(user)[0]
    return User.objects.all()


def check_person(user, intent, raw):
    scope = person_scope(user, intent)
    if raw.startswith("user:"):  # a chip from an earlier list of matches
        pk = raw.split(":", 1)[1]
        if not pk.isdigit() or not scope.filter(pk=pk).exists():
            raise FieldError("I can't find that person.")
        matches = list(scope.filter(pk=pk))
    else:
        matches = list(search_people(scope, raw).order_by("full_name")[:ROWS + 1])
    if not matches:
        raise FieldError("I can't find that person.")
    if len(matches) > 1:
        raise FieldError(
            "Several people match. Pick one:",
            chips=[{"label": f"{m.full_name} · {m.email}", "chip": "choose", "value": f"user:{m.pk}"}
                   for m in matches[:ROWS]],
        )
    target = matches[0]
    hint = account_check(user, target, intent)
    if hint:
        raise FieldError(hint)
    return str(target.pk)


def action_check(user, complaint, intent):
    """"" when `intent` is available on `complaint` now, otherwise the page's hint.

    Only the existing methods and constants decide (docs/05 §8); the views
    check again when the card is posted.
    """
    status = f"Not available: complaint is {complaint.get_status_display()}"
    if intent in ("start_review", "verify", "reject", "start_work", "resolve"):
        for button in complaint.allowed_actions(user):
            if button["slug"] == intent:
                return "" if button["enabled"] else button["hint"]
        return status
    if intent == "note":
        return "" if complaint.can_add_note(user) else status
    if intent == "reassign":
        ok = user.is_super_admin() and complaint.status in Complaint.ALLOWED_FROM["reassign"]
        return "" if ok else status
    if intent in ("confirm", "reopen", "rate"):
        for button in complaint.student_actions(user):
            if button["slug"] == intent:
                return "" if button["enabled"] else button["hint"]
        return status
    if intent == "withdraw":
        ok = has_full_view(user, complaint) and complaint.status in Complaint.ALLOWED_FROM["withdraw"]
        return "" if ok else status
    return ""


def account_check(user, target, intent):
    """"" when Suspend or Reactivate fits the account now (the A-05/SA-03 buttons)."""
    if intent not in ACCOUNT_CARDS:
        return ""
    if not can_manage_account(user, target):
        return "You can't change your own account here."  # VR-12, docs/07
    wanted = User.AccountState.ACTIVE if intent == "suspend" else User.AccountState.SUSPENDED
    if target.account_state != wanted:
        return f"{target.full_name}'s account is {target.get_account_state_display()}."
    return ""


# --- Questions (slot filling) ---------------------------------------------------

QUESTIONS = {
    "tracking_id": "Which complaint? Type its tracking ID (for example UF-0003) or pick one.",
    "category": "Which category?",
    "building": "Which building?",
    "room": "Which room? Type the room label (for example 512), or tap No room.",
    "q": "What should I search for?",
    "person": "Which person? Type a name, student ID or email.",
    "report": "Which report?",
    "priority": "Which priority?",
    "due_date": "Due by when? Pick one or type a date (YYYY-MM-DD).",
    "reason": "What is the reason?",
    "details": "Add details. They are required for Other, and the student sees them.",
    "note": "What should the note say?",
    "visibility": "Who should see the note?",
    "department": "Which department should it move to?",
    "stars": "How many stars? 1 = poor, 5 = excellent.",
}
QUESTION_FOR = {
    ("reopen", "reason"): "What is still wrong? The department sees this reason.",
    ("reject", "reason"): "Why is it rejected?",
    ("reassign", "reason"): "Why is it moved? The student and the new department's admins are notified.",
    ("resolve", "note"): "What was done? The student sees this note.",
    ("find_user", "q"): "Who are you looking for? Type a name, student ID or email.",
    ("student_record", "person"): "Which student? Type a name, student ID or email.",
}


def ask(user, state, field, reply, chips=None):
    """Ask for one field; the next typed message or chip answers it."""
    state["asking"] = field
    reply.say(QUESTION_FOR.get((state["intent"], field), QUESTIONS.get(field, f"What is the {field}?")))
    if chips is not None:
        reply.chips = chips
    elif field == "tracking_id":
        reply.chips = complaint_chips(user, state["intent"])
    else:
        options = (choices_for(user, state, field) or []) + extra_chips(state, field)
        reply.chips = [{"label": label, "chip": "choose", "value": value} for value, label in options]
    reply.chip("Cancel", "cancel")


def complaint_chips(user, intent):
    """Up to 5 complaints the intent fits, newest first, as chips."""
    if user.is_student():
        candidates = own_and_supported(user).order_by("-updated_at")[:20]
    else:
        candidates = queue_rows(user, {"sort": "updated"})[0][:20]
    chips = []
    for complaint in candidates:
        if intent == "support" or action_check(user, complaint, intent):
            continue
        chips.append({"label": f"{complaint.tracking_id} · {complaint.title}", "chip": "choose",
                      "value": complaint.tracking_id})
        if len(chips) == ROWS:
            break
    return chips


# --- Running an intent --------------------------------------------------------------


def finish(request, state, reply):
    """Every field is known: answer, link or card, then forget the request."""
    intent = state["intent"]
    ANSWERS[intent](request, dict(state["fields"]), reply)
    clear_request(state)
    if not reply.chips:
        reply.chips = role_chips(request.user)


def complaint_url(user, complaint):
    name = "student:complaint_detail" if user.is_student() else "console:complaint_detail"
    return reverse(name, args=[complaint.tracking_id])


def complaint_rows(user, complaints, note=None):
    rows = []
    for complaint in complaints[:ROWS]:
        rows.append({
            "text": f"{complaint.tracking_id} · {complaint.title}",
            "url": complaint_url(user, complaint),
            "complaint": complaint,
            "note": note(complaint) if note else complaint.location,
        })
    return rows


def user_url(person):
    if person.is_student():
        return reverse("console:student_detail", args=[person.pk])
    return reverse("console:user_edit", args=[person.pk])


def answer_help(request, fields, reply):
    reply.say("You can ask me to:")
    for intent in ROLE_INTENTS[request.user.role]:
        if intent not in ("help", "support"):
            reply.say(f"• {INTENT_HELP[intent]}")
    reply.say("Type it in your own words, or tap a chip.")


def answer_profile(request, fields, reply):
    reply.say("Your name, phone and password are changed on your profile page. Never type a password in chat.")
    reply.link("Open your profile", reverse("accounts:profile"))


def answer_notifications(request, fields, reply):
    user = request.user
    unread = user.notifications.filter(is_read=False).count()
    reply.say(f"You have {unread} unread notification{pluralize(unread)}.")
    latest = with_links(user, user.notifications.select_related("complaint")[:ROWS])
    rows = [{"text": n.message, "url": n.link, "note": ("Unread · " if not n.is_read else "") + day(n.created_at)}
            for n in latest]
    reply.section("Latest", rows, user.notifications.count(), reverse("notifications:list"))


def answer_track(request, fields, reply):
    user = request.user
    complaint = get_complaint_for_user(user, fields["tracking_id"])
    full = has_full_view(user, complaint)
    reply.section("", complaint_rows(user, [complaint], note=lambda c: f"{c.category.name} · {c.department.name}"))
    if not full:
        reply.say("You support this complaint, so you see the limited view.")
    reply.say(f"Location: {complaint.location}")
    if complaint.due_date:
        reply.say(f"Due: {day(complaint.due_date)}")
    reply.say(f"Students affected: {complaint.affected_count} · Reported {day(complaint.created_at)}")
    latest = complaint.updates.filter(is_internal=False).select_related("actor__department").last()
    if latest:
        reply.say(f"Latest: {latest.get_action_display()} by {public_actor(latest, complaint, user)}, "
                  f"{day(latest.created_at)}")
    reply.link(f"Open {complaint.tracking_id}", complaint_url(user, complaint))


def answer_my_complaints(request, fields, reply):
    user = request.user
    complaints = own_and_supported(user).order_by("-updated_at")
    status = fields.get("status", "")
    if status:
        complaints = complaints.filter(status=status)
    total = complaints.count()
    label = f"{Complaint.Status(status).label} complaints" if status else "Your complaints"
    reply.say(f"{label}: {total}.")
    rows = complaint_rows(user, complaints, note=lambda c: "Supported" if c.reporter_id != user.pk else c.location)
    reply.section("", rows, total, url_with("student:complaint_list", {"status": status}))


def answer_search(request, fields, reply):
    user = request.user
    query = fields["q"]
    found = find_complaint(user, query)
    if found:
        answer_track(request, {"tracking_id": found.tracking_id}, reply)
        return
    complaints = search_complaints(own_and_supported(user).order_by("-updated_at"), query)
    total = complaints.count()
    reply.say(f"{total} complaint{pluralize(total)} match “{query}”." if total else f"No complaints match “{query}”.")
    reply.section("", complaint_rows(user, complaints), total, url_with("student:complaint_list", {"q": query}))


def scope_name(user):
    return user.department.name if user.department and not user.is_super_admin() else "All departments"


def answer_attention(request, fields, reply):
    user = request.user
    complaints = visible_complaints(user)
    today = timezone.localdate()
    reply.say(f"{scope_name(user)} · as of {day(today)}")
    new = complaints.filter(status=Complaint.Status.SUBMITTED)
    reply.section(f"New: {new.count()}", [], new.count(), url_with("console:queue", {"status": "submitted"}))
    late = overdue(complaints).order_by("due_date", "tracking_id")
    reply.section(f"Overdue: {late.count()}", complaint_rows(user, late, note=lambda c: f"Due {day(c.due_date)}"),
                  late.count(), url_with("console:queue", {"overdue": "1"}))
    soon = due_soon(complaints, today)
    reply.section(f"Due in next 3 days: {soon.count()}",
                  complaint_rows(user, soon, note=lambda c: f"Due {day(c.due_date)}"), soon.count())
    popular = list(most_supported(complaints))
    reply.section("Most supported", complaint_rows(
        user, popular, note=lambda c: f"{c.supporters + 1} students affected"), len(popular))
    reply.link("Open the dashboard", reverse("console:dashboard"))


def answer_queue(request, fields, reply):
    user = request.user
    params = {name: fields[name] for name in INTENT_FIELDS["queue"] if fields.get(name)}
    complaints, filters = queue_rows(user, params)
    total = complaints.count()
    status = filters["status"]
    status_label = {"open": "Open", "all": "All"}.get(status) or Complaint.Status(status).label
    extra = []
    if filters["overdue"]:
        extra.append("overdue")
    if filters["priority"]:
        extra.append(f"{Complaint.Priority(filters['priority']).label} priority")
    if filters["category"]:
        extra.append(Category.objects.filter(pk=filters["category"]).values_list("name", flat=True).first() or "")
    if filters["query"]:
        extra.append(f"matching “{filters['query']}”")
    described = ", ".join(e for e in [status_label.lower() + " complaints"] + extra if e)
    reply.say(f"{scope_name(user)} · {described[0].upper() + described[1:]}: {total}.")
    reply.section("", complaint_rows(user, complaints, note=lambda c: (
        f"Due {day(c.due_date)}" if c.due_date else c.location)), total, url_with("console:queue", params))


def answer_show_complaint(request, fields, reply):
    user = request.user
    complaint = get_complaint_for_user(user, fields["tracking_id"])
    reply.section("", complaint_rows(user, [complaint], note=lambda c: f"{c.category.name} · {c.department.name}"))
    reply.say(f"Location: {complaint.location} · Reporter: {complaint.reporter.full_name}")
    facts = []
    if complaint.priority:
        facts.append(f"Priority: {complaint.get_priority_display()}")
    if complaint.due_date:
        facts.append(f"Due: {day(complaint.due_date)}")
    facts.append(f"Students affected: {complaint.affected_count}")
    reply.say(" · ".join(facts))
    latest = complaint.updates.select_related("actor").last()
    if latest:
        reply.say(f"Latest: {latest.get_action_display()} by {latest.actor.full_name}, {day(latest.created_at)}")
    buttons = complaint.allowed_actions(user)  # the A-03 buttons, with the page's hints
    chips = [(b["label"], b["slug"]) for b in buttons if b["enabled"]]
    if complaint.can_add_note(user):
        chips.append(("Add note", "note"))
    if user.is_super_admin() and not action_check(user, complaint, "reassign"):
        chips.append(("Reassign", "reassign"))
    disabled = [f"{b['label']} ({b['hint']})" for b in buttons if not b["enabled"]]
    if disabled:
        reply.say("Not available now: " + " · ".join(disabled))
    if chips:
        reply.say("Next actions:")
        for label, slug in chips:
            reply.chip(label, slug, complaint.tracking_id)
    else:
        reply.say("No actions are available on it now.")
    reply.link(f"Open {complaint.tracking_id}", complaint_url(user, complaint))


def answer_student_record(request, fields, reply):
    user = request.user
    students, complaints = student_scope(user)
    student = students.get(pk=fields["person"])
    filed = complaints.filter(reporter=student).count()
    reply.say(f"{student.full_name} · {student.student_id or '–'} · {student.get_account_state_display()}")
    reply.say(f"{filed} complaint{pluralize(filed)} filed{'' if user.is_super_admin() else ' in your department'}.")
    reply.link(f"Open {student.full_name}'s record", reverse("console:student_detail", args=[student.pk]))


def report_period(fields, reply):
    """(start, end) as on SA-01: the default "Last 6 months", or the given range if valid."""
    today = timezone.localdate()
    start, end = default_period(today)
    if fields.get("from") or fields.get("to"):
        form = ReportPeriodForm({"from": fields.get("from") or start.isoformat(),
                                 "to": fields.get("to") or end.isoformat()})
        if form.is_valid():
            start, end = form.cleaned_data["from"], form.cleaned_data["to"]
        else:
            for errors in form.errors.values():
                for message in errors:
                    reply.say(message)
            reply.say("So here is the default range, the last 6 months.")
    return start, end


def answer_report(request, fields, reply):
    """SA-01 figures with their rule (now / in period), from console/reports.py (C-14)."""
    user = request.user
    start, end = report_period(fields, reply)
    complaints = visible_complaints(user)  # every complaint (Super Admin)
    departments = Department.objects.all()
    name = fields["report"]
    reply.say(f"{dict(REPORTS)[name]} · All departments · {day(start)} to {day(end)}")
    if name == "overview":
        c = summary_cards(complaints, User.objects.filter(role=User.Role.STUDENT), start, end)
        reply.say(f"Total open: {c['open']} (now · across {c['open_departments']} "
                  f"department{pluralize(c['open_departments'])})")
        reply.say(f"Overdue: {c['overdue']} (now · past the due date)")
        days = f"{one_decimal(c['resolution_days'])} days" if c["resolution_days"] is not None else "–"
        reply.say(f"Average resolution time: {days} ({c['resolved']} resolved in period, including reopened)")
        reply.say(f"Average rating: {one_decimal(c['rating'])} ({c['ratings']} rating{pluralize(c['ratings'])} in period)")
        reply.say(f"Active students: {c['active_students']} (now · {c['suspended_students']} suspended)")
    elif name == "scorecard":
        reply.say("Open and overdue are now; days to resolve, rating and reopened are in the period.")
        rows = [{"text": row["department"].name,
                 "note": f"Open {row['open']} · overdue {row['overdue']} · avg days to resolve "
                         f"{one_decimal(row['resolution_days'])} · avg rating {one_decimal(row['rating'])} · "
                         f"reopened {row['reopened']}"}
                for row in department_scorecard(complaints, departments, start, end)]
        reply.section("", rows)
    elif name == "hotspots":
        reply.say("Complaints submitted in the period, by building and room (top 5).")
        rows = [{"text": row["location"],
                 "note": f"{row['complaints']} complaint{pluralize(row['complaints'])} · top category "
                         f"{row['top_category']} · last reported {format_date(timezone.localtime(row['last_reported']), 'j M')}"}
                for row in hotspots(complaints, start, end)]
        reply.section("", rows)
    elif name == "suspended":
        reply.say("Currently suspended · not filtered by date.")
        rows = [{"text": row["user"].full_name, "url": user_url(row["user"]),
                 "note": f"{row['user'].student_id} · {row['complaints']} complaints filed" if row["user"].is_student()
                 else row["user"].get_role_display()}
                for row in suspended_users(User.objects.select_related("department"))]
        reply.section("", rows)
    elif name == "by_department":
        reply.say("Complaints submitted in the period.")
        reply.section("", [{"text": f"{row['label']}: {row['value']}"}
                           for row in department_counts(complaints, departments, start, end)])
    elif name == "monthly":
        reply.say("Submitted and resolved per month of the period (resolved includes reopened ones).")
        reply.section("", [{"text": f"{row['label']}: {row['bars'][0]['value']} submitted, "
                                    f"{row['bars'][1]['value']} resolved"}
                           for row in monthly_trend(complaints, start, end)])
    else:  # resolution
        reply.say("Average days from submitted to resolved; – = nothing resolved in the period.")
        reply.section("", [{"text": f"{row['label']}: {row['display']}"}
                           for row in resolution_by_department(complaints, departments, start, end)])
    reply.link("Open Reports with this period", url_with(
        "console:reports", {"from": start.isoformat(), "to": end.isoformat()}))


def answer_find_user(request, fields, reply):
    params = {name: fields[name] for name in INTENT_FIELDS["find_user"] if fields.get(name)}
    users, _ = user_rows(params)
    total = users.count()
    reply.say(f"{total} user{pluralize(total)} found.")
    rows = [{"text": person.full_name, "url": user_url(person), "state": person.account_state,
             "state_label": person.get_account_state_display(),
             "note": " · ".join(filter(None, [person.get_role_display(), person.department.name
                                              if person.department else "", person.email]))}
            for person in users[:ROWS]]
    reply.section("", rows, total, url_with("console:user_list", params))


def answer_create_user(request, fields, reply):
    reply.say("Admins are added on the Add admin page; the temporary password is typed there, never in chat.")
    reply.link("Open Add admin", reverse("console:user_create"))


def answer_edit_user(request, fields, reply):
    person = User.objects.get(pk=fields["person"])
    reply.say(f"{person.full_name}'s account is edited on its page.")
    reply.link(f"Edit {person.full_name}", reverse("console:user_edit", args=[person.pk]))


def answer_new_complaint(request, fields, reply):
    """Placeholder until Sprint 6 step 3 (confirm card with the duplicate check)."""
    location = {"step": "check", "category": fields["category"], "building": fields["building"],
                "room": fields["room"]}
    reply.say("Next, check for similar issues and add the details on the New complaint page.")
    reply.link("Continue on New complaint", url_with("student:complaint_new", location))


def answer_card(request, fields, reply):
    """Placeholder until Sprint 6 steps 3-5 (confirm cards): a link to the page."""
    user = request.user
    complaint = current_complaint(user, fields)
    if complaint is not None:
        reply.say(f"You can do this on {complaint.tracking_id}'s page.")
        reply.link(f"Open {complaint.tracking_id}", complaint_url(user, complaint))
        return
    if "person" in fields:
        person = User.objects.get(pk=fields["person"])
        reply.link(f"Open {person.full_name}", user_url(person))
        return
    reply.say("You can do this on the page.")


ANSWERS = {
    "help": answer_help,
    "profile": answer_profile,
    "notifications": answer_notifications,
    "track": answer_track,
    "my_complaints": answer_my_complaints,
    "search": answer_search,
    "attention": answer_attention,
    "queue": answer_queue,
    "show_complaint": answer_show_complaint,
    "student_record": answer_student_record,
    "report": answer_report,
    "find_user": answer_find_user,
    "create_user": answer_create_user,
    "edit_user": answer_edit_user,
    "new_complaint": answer_new_complaint,
}
for _intent in COMPLAINT_CARDS | ACCOUNT_CARDS:
    ANSWERS[_intent] = answer_card
