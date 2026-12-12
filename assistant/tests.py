"""Tests for the chat assistant (C-19, CR-18). IDs match docs/10_test_plan.md.

Sprint 6 steps 1 and 2: the endpoint and panel, chips, read answers, the
language model call and its fallback, and the field checks (TC-114 to TC-127).
The confirm cards and the ✓ Done line (TC-128 to TC-133) come with steps 3-5.

No test reaches the network (docs/07, Q6): settings leave LLM_API_KEY empty
while tests run, and every test here also patches requests.post to fail. Tests
that need a model reply patch parse_message() or requests.post with fixed JSON.
"""

import json
import re
from datetime import timedelta
from io import StringIO
from unittest import mock

import requests
from django.core.management import call_command
from django.test import Client, TestCase, override_settings
from django.urls import reverse
from django.utils import timezone

from accounts.models import User
from accounts.permissions import own_and_supported, visible_complaints
from complaints.management.commands.seed_demo import DEMO_PASSWORD
from complaints.models import Category, Complaint, ComplaintUpdate
from complaints.search import search_complaints
from complaints.tests import TempMediaMixin, upload
from console.reports import default_period, overdue
from console.views import queue_rows, user_rows

from . import llm
from .intents import ROLE_INTENTS

STUDENT = "rafiq.hasan@northsouth.edu"
FAC_ADMIN = "fac.admin@northsouth.edu"
IT_ADMIN = "it.admin@northsouth.edu"
SUPER_ADMIN = "superadmin@northsouth.edu"
LLM_ON = {"LLM_BASE_URL": "https://llm.test/v1", "LLM_API_KEY": "test-key", "LLM_MODEL": "test-model"}


def text_of(html):
    """The visible text of a reply, with each chip written as [label|chip=value]."""
    html = re.sub(r'<button class="chat-chip"[^>]*data-chip="([^"]*)" data-value="([^"]*)">([^<]*)</button>',
                  r"[\3|\1=\2]", html)
    text = re.sub(r"<[^>]+>", " ", html).replace("&#x27;", "'").replace("&amp;", "&")
    return re.sub(r"\s+", " ", text).strip()


def model_reply(content, status=200):
    """A fake /chat/completions response whose message content is `content`."""
    response = mock.Mock(status_code=status)
    response.json.return_value = {"choices": [{"message": {"content": content}}]}
    if status >= 400:
        response.raise_for_status.side_effect = requests.HTTPError(response=response)
    return response


class AssistantTestCase(TempMediaMixin, TestCase):
    """Seed data, a signed-in user and a chat() helper. requests.post always fails here."""

    def setUp(self):
        # In setUp, not setUpTestData: the seed writes sample files (TempMediaMixin).
        call_command("seed_demo", stdout=StringIO())
        patcher = mock.patch("assistant.llm.requests.post", side_effect=requests.ConnectionError)
        self.post = patcher.start()
        self.addCleanup(patcher.stop)

    def login(self, email):
        self.user = User.objects.get(email=email)
        self.client.force_login(self.user)

    def html(self, **payload):
        """The HTML the panel adds for one request."""
        response = self.client.post(reverse("assistant:chat"), json.dumps(payload), content_type="application/json")
        self.assertEqual(response.status_code, 200)
        return response.json()["html"]

    def chat(self, **payload):
        return text_of(self.html(**payload))

    def say(self, message, parsed=None, raw=False):
        """A typed message; `parsed` is what the language model returns (None: model off)."""
        with mock.patch("assistant.llm.parse_message", return_value=parsed) as parse:
            reply = self.html(message=message)
        self.parse = parse
        return reply if raw else text_of(reply)

    def state(self):
        return self.client.session.get("assistant_state", {})


class EndpointTests(AssistantTestCase):
    def test_tc114_signed_out_get_and_csrf(self):
        url = reverse("assistant:chat")
        response = self.client.post(url, json.dumps({"open": True}), content_type="application/json")
        self.assertEqual(response.status_code, 302)  # to the login page, nothing answered
        self.assertIn(reverse("accounts:login"), response["Location"])
        self.login(STUDENT)
        self.assertEqual(self.client.get(url).status_code, 405)
        strict = Client(enforce_csrf_checks=True)
        strict.force_login(self.user)
        response = strict.post(url, json.dumps({"open": True}), content_type="application/json")
        self.assertEqual(response.status_code, 403)

    def test_tc115_panel_on_signed_in_pages_and_role_chips(self):
        page = self.client.get(reverse("accounts:login"))
        self.assertNotContains(page, "data-chat-open")
        self.assertNotContains(page, "js/assistant.js")
        pages = {STUDENT: "student:home", FAC_ADMIN: "console:dashboard", SUPER_ADMIN: "console:dashboard"}
        for email, name in pages.items():
            self.login(email)
            page = self.client.get(reverse(name))
            self.assertContains(page, "data-chat-open", count=1)
            self.assertContains(page, "js/assistant.js", count=1)
            self.assertContains(page, '<section class="chat-panel" id="chat-panel" aria-label="UniFix assistant" hidden>')

        self.login(STUDENT)
        opened = self.chat(open=True)
        for chip in ["New complaint", "Track a complaint", "My complaints", "Search", "Notifications", "Profile",
                     "What can I ask?"]:
            self.assertIn(f"[{chip}|", opened)
        for admin_chip in ["Needs attention", "Queue", "Reports", "Find a user"]:
            self.assertNotIn(f"[{admin_chip}|", opened)
        self.login(FAC_ADMIN)
        opened = self.chat(open=True)
        self.assertIn("[Needs attention|attention=]", opened)
        self.assertNotIn("[Reports|", opened)
        self.assertNotIn("[New complaint|", opened)
        self.login(SUPER_ADMIN)
        opened = self.chat(open=True)
        for chip in ["[Reports|report=]", "[Find a user|find_user=]", "[Add a user|create_user=]"]:
            self.assertIn(chip, opened)

        # The conversation so far comes back on the next page (session, docs/07 Q4).
        self.chat(chip="help")
        opened = self.chat(open=True)
        self.assertIn("You can ask me to:", opened)
        self.assertNotIn("What next?", opened)  # the help answer already ends with the chips
        self.chat(chip="search")
        self.chat(chip="cancel")
        self.assertIn("Cancelled. What next?", self.chat(open=True))

    def test_tc116_help_profile_notifications(self):
        self.login(STUDENT)
        reply = self.chat(chip="help")
        self.assertIn("withdraw a complaint that is still Submitted", reply)
        self.assertNotIn("verify a complaint", reply)
        reply = self.chat(chip="profile")
        self.assertIn("Never type a password in chat.", reply)
        self.assertIn("Open your profile", reply)
        html = self.html(chip="profile")
        self.assertIn(f'href="{reverse("accounts:profile")}"', html)
        unread = self.user.notifications.filter(is_read=False).count()
        total = self.user.notifications.count()
        reply = self.chat(chip="notifications")
        self.assertIn(f"You have {unread} unread notification", reply)
        self.assertIn(f"Showing 5 of {total}", reply)
        self.assertIn(self.user.notifications.first().message, reply)
        self.login(SUPER_ADMIN)
        reply = self.chat(chip="help")
        for line in ["campus-wide report figures", "suspend a user account", "move a complaint to another department"]:
            self.assertIn(line, reply)
        self.assertNotIn("withdraw a complaint", reply)


class StudentReadTests(AssistantTestCase):
    def setUp(self):
        super().setUp()
        self.login(STUDENT)

    def test_tc117_track_own_supported_other_and_typed_id(self):
        reply = self.chat(chip="track", value="UF-0003")
        self.assertIn("UF-0003 · Broken chair armrest", reply)
        self.assertIn("Location: NAC 208", reply)
        self.assertIn("Open UF-0003", reply)

        supported = Complaint.objects.get(tracking_id="UF-0007")  # Ayesha's; Rafiq supports it
        reply = self.chat(chip="track", value="UF-0007")
        self.assertIn("limited view", reply)
        self.assertNotIn(supported.description, reply)  # VR-01
        self.assertNotIn(supported.reporter.full_name, reply)
        for update in supported.updates.all():
            if update.actor_id != self.user.pk:
                self.assertNotIn(update.actor.full_name, reply)

        reply = self.chat(chip="track", value="UF-0008")  # another student's
        self.assertIn("I can't find that complaint.", reply)
        self.assertEqual(self.state()["asking"], "tracking_id")

        # A typed tracking ID is read without the language model.
        reply = self.say("uf-0003", parsed={"intent": "help", "fields": {}})
        self.parse.assert_not_called()
        self.assertIn("Location: NAC 208", reply)

    def test_tc118_my_complaints_and_search_match_s03(self):
        page = self.client.get(reverse("student:complaint_list"))
        total = page.context["complaints"].count()
        reply = self.chat(chip="my_complaints")
        self.assertIn(f"Your complaints: {total}.", reply)
        self.assertIn(f"Showing 5 of {total}", reply)
        self.assertEqual(reply.count("[Open|track=UF-0"), 5)  # 5 rows, each with its Open chip (FB-22)

        reply = self.say("my verified complaints", {"intent": "my_complaints", "fields": {"status": "Verified"}})
        page = self.client.get(reverse("student:complaint_list"), {"status": "verified"})
        self.assertIn(f"Verified complaints: {page.context['complaints'].count()}.", reply)
        html = self.html(chip="my_complaints")
        self.assertIn(f'href="{reverse("student:complaint_list")}"', html)

        self.chat(chip="search")
        reply = self.say("ac")
        expected = search_complaints(own_and_supported(self.user), "ac").count()
        page = self.client.get(reverse("student:complaint_list"), {"q": "ac"})
        self.assertEqual(page.context["complaints"].count(), expected)
        self.assertIn(f"{expected} complaints match “ac”.", reply)
        self.assertIn("Open the full list", reply)


class AdminReadTests(AssistantTestCase):
    def test_tc119_attention_and_queue_match_a01_a02(self):
        for email, scope in [(FAC_ADMIN, "Facilities Management"), (SUPER_ADMIN, "All departments")]:
            self.login(email)
            complaints = visible_complaints(self.user)
            reply = self.chat(chip="attention")
            self.assertIn(f"{scope} · as of", reply)
            self.assertIn(f"New: {complaints.filter(status='submitted').count()}", reply)
            self.assertIn(f"Overdue: {overdue(complaints).count()}", reply)
            page = self.client.get(reverse("console:queue"))
            self.assertEqual(page.context["complaints"].count(), queue_rows(self.user, {})[0].count())
            reply = self.chat(chip="queue")
            self.assertIn(f"{scope} · Open complaints: {page.context['complaints'].count()}.", reply)
        self.login(FAC_ADMIN)
        reply = self.chat(chip="queue")
        self.assertNotIn("UF-0012", reply)  # IT Services (VR-02)
        reply = self.say("overdue in my queue", {"intent": "queue", "fields": {"overdue": "1"}})
        page = self.client.get(reverse("console:queue"), {"overdue": "1"})
        self.assertIn(f"Open complaints, overdue: {page.context['complaints'].count()}.", reply)

    def test_tc120_show_complaint_actions_and_scope(self):
        self.login(FAC_ADMIN)
        reply = self.chat(chip="show_complaint", value="UF-0003")
        self.assertIn("Reporter: Rafiq Hasan", reply)
        self.assertIn("[Start work|start_work=UF-0003]", reply)
        self.assertIn("[Add note|note=UF-0003]", reply)
        self.assertIn("Start review (Done)", reply)
        self.assertIn("Mark resolved (Available after Start work)", reply)
        self.assertNotIn("reassign=", reply)  # Super Admin only
        reply = self.chat(chip="show_complaint", value="UF-0012")  # IT Services
        self.assertIn("I can't find that complaint.", reply)
        self.login(SUPER_ADMIN)
        reply = self.chat(chip="show_complaint", value="UF-0012")
        self.assertIn("[Verify|verify=UF-0012]", reply)
        self.assertIn("[Reassign|reassign=UF-0012]", reply)


class SuperAdminReadTests(AssistantTestCase):
    def test_tc121_report_figures_rule_and_link(self):
        self.login(SUPER_ADMIN)
        today = timezone.localdate()
        start, end = default_period(today)
        reply = self.chat(chip="report", value="overview")
        self.assertIn("5.8 days (5 resolved in period, including reopened)", reply)  # TC-110's figure
        self.assertIn("(now · across 3 departments)", reply)
        self.assertIn("1 rating in period", reply)
        html = self.html(chip="report", value="overview")
        self.assertIn(f'href="{reverse("console:reports")}?from={start.isoformat()}&amp;to={end.isoformat()}"', html)
        for name, words in [("scorecard", "Facilities Management Open 3"), ("hotspots", "top category"),
                            ("suspended", "Arif Mahmud"), ("by_department", "IT Services:"),
                            ("monthly", "submitted,"), ("resolution", "Housekeeping: 6.0")]:
            self.assertIn(words, self.chat(chip="report", value=name))

        given = today - timedelta(days=30)
        html = self.say("overview for the last 30 days", raw=True,
                        parsed={"intent": "report", "fields": {"report": "Overview", "from": given.isoformat()}})
        self.assertIn(f"?from={given.isoformat()}&amp;to={end.isoformat()}", html)
        self.assertIn(f"{given.day} {given:%b %Y} to", text_of(html))

        future = (today + timedelta(days=2)).isoformat()
        reply = self.say("overview", {"intent": "report", "fields": {"report": "Overview", "to": future}})
        self.assertIn("To cannot be in the future.", reply)
        self.assertIn("the default range, the last 6 months", reply)

        for email in [FAC_ADMIN, STUDENT]:
            self.login(email)
            reply = self.say("campus report", {"intent": "report", "fields": {"report": "Overview"}})
            self.assertIn("That isn't something you can do here.", reply)
            self.assertNotIn("5.8 days", reply)
            self.assertIn("I didn't catch that.", self.chat(chip="report", value="overview"))

    def test_tc122_find_user_and_student_record(self):
        self.login(SUPER_ADMIN)
        self.chat(chip="find_user")
        reply = self.say("admin")
        total = user_rows({"q": "admin"})[0].count()
        page = self.client.get(reverse("console:user_list"), {"q": "admin"})
        self.assertEqual(page.context["users"].count(), total)
        self.assertIn(f"{total} users found.", reply)
        self.assertIn("Department admin · Facilities Management · fac.admin@northsouth.edu", reply)

        self.login(FAC_ADMIN)
        self.chat(chip="student_record")
        html = self.say("rafiq", raw=True)
        rafiq = User.objects.get(email=STUDENT)
        self.assertIn(f'href="{reverse("console:student_detail", args=[rafiq.pk])}"', html)
        self.chat(chip="student_record")
        reply = self.say("farzana")  # filed with IT Services only: outside the Facilities scope
        self.assertIn("I can't find that person.", reply)
        reply = self.say("a")
        self.assertIn("Several people match. Pick one:", reply)
        self.assertIn("|choose=user:", reply)


class LanguageModelTests(AssistantTestCase):
    @override_settings(**LLM_ON)
    def test_tc123_parse_message_replies_and_failures(self):
        self.post.side_effect = None
        self.post.return_value = model_reply('{"intent": "track", "fields": {"tracking_id": "UF-0003"}}')
        self.assertEqual(llm.parse_message("student", "where is UF-0003", {}),
                         {"intent": "track", "fields": {"tracking_id": "UF-0003"}})
        self.assertEqual(self.post.call_args.kwargs["timeout"], llm.LLM_TIMEOUT)

        self.post.reset_mock()
        self.post.side_effect = [model_reply("", status=400), model_reply('```json\n{"intent": "help"}\n```')]
        self.assertEqual(llm.parse_message("student", "help me", {}), {"intent": "help", "fields": {}})
        self.assertEqual(self.post.call_count, 2)
        self.assertIn("response_format", self.post.call_args_list[0].kwargs["json"])
        self.assertNotIn("response_format", self.post.call_args_list[1].kwargs["json"])

        self.post.side_effect = [model_reply("", status=400), model_reply("", status=400)]
        with self.assertLogs("assistant.llm", "WARNING"):
            self.assertIsNone(llm.parse_message("student", "help me", {}))
        self.post.side_effect = requests.Timeout
        with self.assertLogs("assistant.llm", "WARNING") as logs:
            self.assertIsNone(llm.parse_message("student", "my secret words", {}))
        self.assertNotIn("my secret words", "\n".join(logs.output))  # nothing the user typed
        self.post.side_effect = None
        self.post.return_value = model_reply("Sure! The intent is track.")
        with self.assertLogs("assistant.llm", "WARNING"):
            self.assertIsNone(llm.parse_message("student", "track", {}))
        self.post.return_value = model_reply('{"intent": 3, "fields": {}}')
        self.assertIsNone(llm.parse_message("student", "track", {}))
        self.post.return_value = model_reply('{"intent": "queue", "fields": {"overdue": true, "q": ""}}')
        self.assertEqual(llm.parse_message("dept_admin", "overdue", {}),
                         {"intent": "queue", "fields": {"overdue": "1"}})

        self.post.reset_mock()
        with override_settings(LLM_API_KEY=""):
            self.assertIsNone(llm.parse_message("student", "track UF-0003", {}))
        self.post.assert_not_called()

    @override_settings(**LLM_ON)
    def test_tc124_what_reaches_the_language_model(self):
        self.post.side_effect = None
        self.post.return_value = model_reply('{"intent": "unknown", "fields": {}}')
        self.login(STUDENT)
        reply = self.chat(message="the fan in my room is broken")
        self.assertIn("I didn't catch that. Pick one:", reply)
        body = self.post.call_args.kwargs["json"]
        self.assertEqual([m["role"] for m in body["messages"]], ["system", "user"])
        self.assertEqual(body["messages"][1]["content"], "the fan in my room is broken")
        sent = json.dumps(body)
        self.assertIn("Furniture", sent)  # menu lists
        self.assertIn("- track:", body["messages"][0]["content"])
        self.assertNotIn("- verify:", body["messages"][0]["content"])  # the student's intents only
        self.assertNotIn("- support:", body["messages"][0]["content"])  # Me too: chip only
        for complaint in Complaint.objects.all():
            self.assertNotIn(complaint.description, sent)
        for person in User.objects.all():
            self.assertNotIn(person.full_name, sent)
            self.assertNotIn(person.email, sent)
        self.assertNotIn(DEMO_PASSWORD, sent)


class FieldCheckTests(AssistantTestCase):
    def test_tc125_model_fields_checked_again(self):
        self.login(STUDENT)
        reply = self.say("verify UF-0006", {"intent": "verify", "fields": {"tracking_id": "UF-0006"}})
        self.assertIn("That isn't something you can do here.", reply)
        self.assertEqual(self.state()["intent"], "")

        Category.objects.filter(name="Furniture").update(is_active=False)
        reply = self.say("broken chair", {"intent": "new_complaint",
                                          "fields": {"category": "Furniture", "building": "Moon base"}})
        self.assertIn("“Furniture” is not one of the choices.", reply)
        self.assertIn("“Moon base” is not one of the choices.", reply)
        self.assertIn("Which category?", reply)
        self.assertNotIn("[Furniture|", reply)
        self.assertEqual(self.state()["fields"], {})

        self.login(IT_ADMIN)
        yesterday = (timezone.localdate() - timedelta(days=1)).isoformat()
        updates = ComplaintUpdate.objects.count()
        reply = self.say("verify UF-0012", {"intent": "verify", "fields": {
            "tracking_id": "UF-0012", "priority": "High", "due_date": yesterday}})
        self.assertIn("Due by when?", reply)  # VR-05, from VerifyForm
        self.assertEqual(self.state()["fields"], {"tracking_id": "UF-0012", "priority": "high"})
        self.assertEqual(ComplaintUpdate.objects.count(), updates)  # nothing written
        self.assertEqual(Complaint.objects.get(tracking_id="UF-0012").status, Complaint.Status.UNDER_REVIEW)

    def test_tc126_slot_filling_without_the_model_and_cancel(self):
        self.login(STUDENT)
        reply = self.chat(chip="new_complaint")
        self.assertIn("Which category?", reply)
        self.assertIn("[Cancel|cancel=]", reply)
        reply = self.say("furniture")  # a typed label, any letter case
        self.parse.assert_not_called()
        self.assertIn("Which building?", reply)
        reply = self.say("the big one")
        self.assertIn("“the big one” is not one of the choices.", reply)
        self.assertIn("Which building?", reply)
        self.assertIn("[NAC|choose=nac]", reply)
        reply = self.chat(chip="choose", value="nac")
        self.assertIn("Which room?", reply)
        self.assertEqual(self.state()["fields"]["building"], "nac")
        reply = self.chat(chip="cancel")
        self.assertIn("Cancelled. What next?", reply)
        self.assertEqual((self.state()["intent"], self.state()["fields"], self.state()["asking"]), ("", {}, ""))

    def test_tc127_fallback_when_model_off_or_failing(self):
        self.login(STUDENT)
        reply = self.chat(message="the fan is making noise")
        self.assertIn("I didn't catch that. Pick one:", reply)
        self.assertIn("[New complaint|new_complaint=]", reply)
        with override_settings(**LLM_ON), self.assertLogs("assistant.llm", "WARNING"):
            reply = self.chat(message="the fan is making noise")  # requests.post fails (setUp)
        self.assertTrue(self.post.called)
        self.assertIn("I didn't catch that. Pick one:", reply)
        self.assertIn("[Track a complaint|track=]", reply)


# --- Sprint 6 steps 3-5: confirm cards and ✓ Done (TC-128 to TC-133) ----------------------


def card_of(html):
    """The confirm card in a reply: its form's action, enctype and fields {name: value}."""
    card = html[html.index('<div class="chat-card">'):]
    form = re.search(r'<form method="post" action="([^"]*)"([^>]*)>', card)
    fields = {}
    for tag in re.findall(r"<(?:input|textarea|select)[^>]*>", card):
        name = re.search(r'name="([^"]*)"', tag)
        if name and not ('type="radio"' in tag and "checked" not in tag):
            value = re.search(r'value="([^"]*)"', tag)
            fields[name.group(1)] = value.group(1) if value else ""
    for name, text in re.findall(r'<textarea name="([^"]*)"[^>]*>\s*(.*?)</textarea>', card, re.S):
        fields[name] = text.strip()
    for name, options in re.findall(r'<select name="([^"]*)"[^>]*>(.*?)</select>', card, re.S):
        chosen = re.search(r'<option value="([^"]*)" selected>', options)
        fields[name] = chosen.group(1) if chosen else ""
    for name in re.findall(r'<input type="radio" name="([^"]*)"', card):
        fields.setdefault(name, "")
    return {"action": form.group(1), "multipart": "multipart/form-data" in form.group(2), "fields": fields,
            "hidden": set(re.findall(r'type="hidden" name="([^"]*)"', card)), "html": card}


class StudentCardTests(AssistantTestCase):
    def new_complaint(self, category, building, room):
        self.chat(chip="new_complaint")
        self.chat(chip="choose", value=str(Category.objects.get(name=category).pk))
        self.chat(chip="choose", value=building)
        return self.say(room, raw=True)

    def test_tc128_new_complaint_with_and_without_matches(self):
        self.login(STUDENT)
        html = self.new_complaint("Air conditioning", "sac", "304")  # UF-0002, Rafiq's own
        match = Complaint.objects.get(tracking_id="UF-0002")
        self.assertIn("You reported this", html)
        self.assertNotIn("Me too – this is my issue", html)
        self.assertIn("[Continue with a new complaint|continue=]", text_of(html))
        self.assertIn("[Change category or location|change=]", text_of(html))
        html = self.new_complaint("Electrical", "nac", "301")  # UF-0007, which Rafiq supports
        self.assertIn("You support this", html)

        self.login("zubair.ahmed@northsouth.edu")
        html = self.new_complaint("Air conditioning", "sac", "304")
        self.assertIn(f'action="{reverse("student:complaint_action", args=["UF-0002", "support"])}"', html)
        self.assertIn("Me too – this is my issue", html)
        self.assertNotIn(match.description, html)  # VR-01 summary
        self.assertNotIn(match.reporter.full_name, html)
        card = card_of(self.html(chip="continue"))
        self.assertEqual(card["action"], reverse("student:complaint_new"))
        self.assertTrue(card["multipart"])
        self.assertEqual(set(card["fields"]),
                         {"csrfmiddlewaretoken", "category", "building", "room", "title", "description", "attachments"})
        self.assertEqual(card["hidden"], {"csrfmiddlewaretoken", "category", "building", "room"})
        self.assertIn("Air conditioning (Facilities Management) · SAC 304", card["html"])

        html = self.new_complaint("Furniture", "library", "L9")  # no matches: straight to the card
        card = card_of(html)
        self.assertEqual(card["fields"]["room"], "L9")
        self.assertNotIn("Similar open complaints", html)
        reply = self.chat(chip="change")
        self.assertIn("Which category?", reply)
        self.assertNotIn("category", self.state()["fields"])

    def test_tc129_student_cards_and_a_disabled_action(self):
        self.login(STUDENT)
        for intent, tracking_id in [("withdraw", "UF-0006"), ("confirm", "UF-0001")]:
            card = card_of(self.html(chip=intent, value=tracking_id))
            self.assertEqual(card["action"], reverse("student:complaint_action", args=[tracking_id, intent]))
            self.assertEqual(set(card["fields"]), {"csrfmiddlewaretoken"})
        self.chat(chip="reopen", value="UF-0001")
        card = card_of(self.say("still no signal", raw=True))
        self.assertEqual(card["action"], reverse("student:complaint_action", args=["UF-0001", "reopen"]))
        self.assertEqual(card["fields"]["reason"], "still no signal")
        self.assertEqual(set(card["fields"]), {"csrfmiddlewaretoken", "reason"})
        self.assertIn("You can reopen until", card["html"])
        self.chat(chip="rate", value="UF-0005")
        card = card_of(self.html(chip="choose", value="4"))
        self.assertEqual(card["action"], reverse("student:complaint_action", args=["UF-0005", "rate"]))
        self.assertEqual(set(card["fields"]), {"csrfmiddlewaretoken", "stars", "comment"})
        self.assertEqual(card["fields"]["stars"], "4")

        html = self.html(chip="withdraw", value="UF-0003")  # Verified: the page's hint, no card
        self.assertIn("UF-0003: Not available: complaint is Verified", text_of(html))
        self.assertNotIn("chat-card", html)
        self.login("sakib.hossain@northsouth.edu")  # UF-0015: resolved 14 days ago (D4)
        self.assertIn("UF-0015: Reopen window ended", self.chat(chip="reopen", value="UF-0015"))

    def test_tc116_mark_all_read_card_only_when_unread(self):
        self.login(STUDENT)
        card = card_of(self.html(chip="notifications"))
        self.assertEqual(card["action"], reverse("notifications:mark_all_read"))
        self.user.notifications.update(is_read=True)
        self.assertNotIn("chat-card", self.html(chip="notifications"))


class AdminCardTests(AssistantTestCase):
    def test_tc130_admin_cards_and_another_department(self):
        self.login(IT_ADMIN)
        card = card_of(self.html(chip="start_review", value="UF-0006"))
        self.assertEqual(card["action"], reverse("console:complaint_action", args=["UF-0006", "start_review"]))
        self.assertEqual(set(card["fields"]), {"csrfmiddlewaretoken"})
        self.chat(chip="verify", value="UF-0012")
        self.chat(chip="choose", value="high")
        due = (timezone.localdate() + timedelta(days=3)).isoformat()
        card = card_of(self.html(chip="choose", value=due))
        self.assertEqual(card["action"], reverse("console:complaint_action", args=["UF-0012", "verify"]))
        self.assertEqual(card["fields"], {"csrfmiddlewaretoken": card["fields"]["csrfmiddlewaretoken"],
                                          "priority": "high", "due_date": due})
        self.chat(chip="reject", value="UF-0012")
        self.chat(message="Other")
        card = card_of(self.say("not an IT issue", raw=True))
        self.assertEqual((card["fields"]["reason"], card["fields"]["details"]), ("other", "not an IT issue"))
        self.assertIn("btn-danger", card["html"])

        self.login(FAC_ADMIN)
        card = card_of(self.html(chip="start_work", value="UF-0003"))
        self.assertEqual(set(card["fields"]), {"csrfmiddlewaretoken", "note"})
        self.chat(chip="resolve", value="UF-0002")
        card = card_of(self.say("Pipe replaced", raw=True))
        self.assertTrue(card["multipart"])
        self.assertEqual(set(card["fields"]), {"csrfmiddlewaretoken", "note", "proof_file"})
        self.chat(chip="note", value="UF-0003")
        self.chat(message="Parts ordered")
        card = card_of(self.html(chip="choose", value="internal"))
        self.assertEqual(card["action"], reverse("console:complaint_action", args=["UF-0003", "note"]))
        self.assertEqual((card["fields"]["note"], card["fields"]["visibility"]), ("Parts ordered", "internal"))
        for intent in ["verify", "reject", "start_review"]:  # IT Services: another department (VR-02)
            html = self.html(chip=intent, value="UF-0012")
            self.assertIn("I can't find that complaint.", text_of(html))
            self.assertNotIn("chat-card", html)

    def test_tc131_super_admin_cards_own_account_and_no_delete(self):
        self.login(SUPER_ADMIN)
        self.chat(chip="reassign", value="UF-0012")
        self.chat(message="Facilities Management")
        card = card_of(self.say("Projector belongs to Facilities", raw=True))
        self.assertEqual(card["action"], reverse("console:complaint_action", args=["UF-0012", "reassign"]))
        self.assertEqual(set(card["fields"]), {"csrfmiddlewaretoken", "department", "reason"})
        priya = User.objects.get(email="priya.saha@northsouth.edu")
        arif = User.objects.get(email="arif.mahmud@northsouth.edu")
        self.chat(chip="suspend")
        card = card_of(self.say("priya", raw=True))
        self.assertEqual(card["action"], reverse("console:user_state", args=[priya.pk, "suspend"]))
        self.chat(chip="reactivate")
        card = card_of(self.say("arif", raw=True))
        self.assertEqual(card["action"], reverse("console:user_state", args=[arif.pk, "reactivate"]))
        self.chat(chip="suspend")
        html = self.say("Tanvir", raw=True)  # their own account (VR-12)
        self.assertIn("You can't change your own account here.", text_of(html))
        self.assertNotIn("chat-card", html)
        self.chat(chip="reactivate")
        self.assertIn("Priya Saha's account is Active.", self.say("priya"))
        for intents in ROLE_INTENTS.values():
            self.assertFalse([intent for intent in intents if "delete" in intent])
        self.assertIn("I didn't catch that.", self.chat(chip="delete", value=str(priya.pk)))

        self.login(FAC_ADMIN)
        reply = self.say("move UF-0003 to Security", {"intent": "reassign", "fields": {"tracking_id": "UF-0003"}})
        self.assertIn("That isn't something you can do here.", reply)
        self.assertIn("I didn't catch that.", self.chat(chip="reassign", value="UF-0003"))

    def test_tc131_account_chips_without_the_model(self):
        """I-115: Suspend and Reactivate are reached by chips alone, as the A-05 buttons."""
        priya = User.objects.get(email="priya.saha@northsouth.edu")
        arif = User.objects.get(email="arif.mahmud@northsouth.edu")
        self.login(SUPER_ADMIN)
        self.chat(chip="student_record")
        reply = self.say("priya")
        self.assertIn(f"[Suspend|suspend=user:{priya.pk}]", reply)
        self.assertNotIn("|reactivate=", reply)
        card = card_of(self.html(chip="suspend", value=f"user:{priya.pk}"))
        self.assertEqual(card["action"], reverse("console:user_state", args=[priya.pk, "suspend"]))
        self.chat(chip="find_user")
        reply = self.say("arif")
        self.assertIn(f"[Reactivate|reactivate=user:{arif.pk}]", reply)
        self.assertNotIn("|suspend=", reply)
        self.chat(chip="find_user")
        self.assertNotIn("|suspend=", self.say("admin"))  # several matches: no account chip
        self.login(FAC_ADMIN)
        self.chat(chip="student_record")
        self.assertNotIn("|suspend=", self.say("rafiq"))  # a Dept Admin has no account actions

class CardPostTests(AssistantTestCase):
    """The cards' forms posted as the browser would: the same effects as the page buttons."""

    def post_card(self, html, **values):
        card = card_of(html)
        data = {name: value for name, value in {**card["fields"], **values}.items()
                if value != "" or name not in ("attachments", "proof_file")}  # no file chosen: none sent
        return self.client.post(card["action"], data)

    def test_tc132_posting_cards_does_what_the_page_does(self):
        self.login(STUDENT)
        response = self.post_card(self.html(chip="withdraw", value="UF-0006"))
        self.assertRedirects(response, reverse("student:complaint_detail", args=["UF-0006"]))
        self.assertEqual(Complaint.objects.get(tracking_id="UF-0006").status, Complaint.Status.WITHDRAWN)
        self.assertTrue(ComplaintUpdate.objects.filter(complaint__tracking_id="UF-0006", actor=self.user,
                                                       action="withdraw").exists())
        self.chat(chip="rate", value="UF-0005")
        self.post_card(self.html(chip="choose", value="4"), comment="Quick fix")
        rating = Complaint.objects.get(tracking_id="UF-0005").rating
        self.assertEqual((rating.stars, rating.comment), (4, "Quick fix"))
        self.chat(chip="new_complaint")
        self.chat(chip="choose", value=str(Category.objects.get(name="Furniture").pk))
        self.chat(chip="choose", value="library")
        response = self.post_card(self.say("L9", raw=True), title="Wobbly table", description="Leg is loose.",
                                  attachments=upload("table.png"))  # Furniture needs a file (VR-08)
        complaint = Complaint.objects.get(title="Wobbly table")
        self.assertRedirects(response, reverse("student:complaint_detail", args=[complaint.tracking_id]))
        self.assertEqual((complaint.building, complaint.room, complaint.reporter), ("library", "L9", self.user))
        self.assertTrue(complaint.updates.filter(action="submitted", actor=self.user).exists())

        self.login("zubair.ahmed@northsouth.edu")  # Me too from the matches
        self.chat(chip="new_complaint")
        self.chat(chip="choose", value=str(Category.objects.get(name="Air conditioning").pk))
        self.chat(chip="choose", value="sac")
        html = self.say("304", raw=True)
        support_url = re.search(r'action="([^"]*/support/)"', html).group(1)
        self.client.post(support_url)
        self.assertTrue(Complaint.objects.get(tracking_id="UF-0002").supports.filter(student=self.user).exists())
        self.assertIn("✓ Done: You now support UF-0002.", self.chat(open=True))

        self.login(IT_ADMIN)
        self.chat(chip="verify", value="UF-0012")
        self.chat(chip="choose", value="high")
        due = timezone.localdate() + timedelta(days=3)
        self.post_card(self.html(chip="choose", value=due.isoformat()))
        complaint = Complaint.objects.get(tracking_id="UF-0012")
        self.assertEqual((complaint.status, complaint.priority, complaint.due_date), ("verified", "high", due))
        self.assertTrue(complaint.updates.filter(action="verify", actor=self.user).exists())

        self.login(SUPER_ADMIN)
        self.chat(chip="suspend")
        self.post_card(self.say("priya", raw=True))
        self.assertEqual(User.objects.get(email="priya.saha@northsouth.edu").account_state, "suspended")
        self.assertIn("✓ Done: Priya Saha's account was suspended.", self.chat(open=True))


class DoneLineTests(AssistantTestCase):
    def test_tc133_done_once_not_after_a_failed_post_and_gone_at_logout(self):
        self.login(IT_ADMIN)
        self.chat(chip="verify", value="UF-0012")
        self.chat(chip="choose", value="high")
        card = card_of(self.html(chip="choose", value=(timezone.localdate() + timedelta(days=3)).isoformat()))
        self.assertEqual(self.client.session["assistant_pending"]["intent"], "verify")

        # A failed post (a past due date, VR-05): no ✓ Done, and the card is shown again.
        data = {**card["fields"], "due_date": (timezone.localdate() - timedelta(days=1)).isoformat()}
        self.assertEqual(self.client.post(card["action"], data).status_code, 400)
        opened = self.html(open=True)
        self.assertNotIn("✓ Done", opened)
        self.assertIn('<div class="chat-card">', opened)

        self.client.post(card["action"], card["fields"])
        self.assertIn("✓ Done: UF-0012 is now Verified.", self.chat(open=True))
        self.assertNotIn("assistant_pending", self.client.session)
        again = self.html(open=True)
        self.assertNotIn("✓ Done", again)
        self.assertNotIn('<div class="chat-card">', again)  # the old card is replayed without its form

        self.chat(chip="note", value="UF-0012")
        self.chat(message="Checking the remote")
        self.html(chip="choose", value="public")
        self.assertIn("assistant_pending", self.client.session)
        self.client.post(reverse("accounts:logout"))
        self.client.force_login(self.user)
        session = self.client.session
        for key in ["assistant_state", "assistant_pending", "assistant_done"]:
            self.assertNotIn(key, session)
        self.assertIn("What can I help you with?", self.chat(open=True))


# --- Additions after the halfway checkpoint (TC-134, TC-135) ----------------------------


class WaitingChoiceTests(AssistantTestCase):
    def test_tc134_one_field_only_model_call_for_a_waiting_choice(self):
        self.login(IT_ADMIN)
        self.chat(chip="verify", value="UF-0012")
        with mock.patch("assistant.llm.parse_field") as parse_field:
            reply = self.chat(message="pretty urgent")  # model off: no call
        parse_field.assert_not_called()
        self.assertIn("“pretty urgent” is not one of the choices.", reply)
        with override_settings(**LLM_ON):
            with mock.patch("assistant.llm.parse_field", return_value="Critical") as parse_field:
                reply = self.chat(message="pretty urgent")
            parse_field.assert_called_once_with("priority", ["Low", "Medium", "High"], "pretty urgent")
            self.assertIn("Which priority?", reply)
            self.assertIn("[High|choose=high]", reply)
            with mock.patch("assistant.llm.parse_field", return_value=None):
                self.assertIn("Which priority?", self.chat(message="pretty urgent"))
            with mock.patch("assistant.llm.parse_field", return_value="High"):
                reply = self.chat(message="pretty urgent")
        self.assertEqual(self.state()["fields"]["priority"], "high")
        self.assertIn("Due by when?", reply)

        # What the model sees for one field: the field, its choices and the text only.
        self.post.side_effect = None
        self.post.return_value = model_reply('{"value": "High"}')
        with override_settings(**LLM_ON):
            self.assertEqual(llm.parse_field("priority", ["Low", "Medium", "High"], "asap"), "High")
            body = self.post.call_args.kwargs["json"]
            self.assertEqual(body["messages"][1]["content"], "asap")
            self.assertIn("Choices: Low | Medium | High", body["messages"][0]["content"])
            self.assertNotIn("Intents", body["messages"][0]["content"])
            self.post.return_value = model_reply('{"value": ""}')
            self.assertIsNone(llm.parse_field("priority", ["Low", "Medium", "High"], "dunno"))


class ExplainTests(AssistantTestCase):
    def test_tc135_explain_topics_scripted(self):
        self.login(STUDENT)
        self.assertIn("[Explain a rule|explain=]", self.chat(chip="help"))
        reply = self.chat(chip="explain", value="reopen_window")
        self.assertIn("has 7 days to reopen it", reply)
        self.assertIn("Confirm fix stays available", reply)
        reply = self.say("when can I reopen?", {"intent": "explain", "fields": {"topic": "Reopen window"}})
        self.assertIn("has 7 days to reopen it", reply)
        reply = self.say("explain parking", {"intent": "explain", "fields": {"topic": "Parking rules"}})
        self.assertIn("“Parking rules” is not one of the choices.", reply)
        self.assertIn("Which topic?", reply)
        self.assertIn("[What Me too does|choose=me_too]", reply)
        self.assertIn("Submitted → Under review → Verified → In progress → Resolved → Closed.",
                      self.chat(chip="explain", value="statuses"))
        reports = reverse("console:reports")
        for email, has_link in [(STUDENT, False), (FAC_ADMIN, False), (SUPER_ADMIN, True)]:
            self.login(email)
            html = self.html(chip="explain", value="fix_time")
            self.assertEqual(f'href="{reports}"' in html, has_link)
            self.assertIn("There is no fixed time for every complaint.", text_of(html))


class OtherRoleTests(AssistantTestCase):
    """I-116: a request that fits none of the role's intents is refused, not read as the closest one."""

    def test_tc136_other_role_action_is_refused_without_an_opener(self):
        self.login(STUDENT)
        self.assertIn('{"intent": "none", "fields": {}}', llm.system_prompt(self.user.role, {}))
        html = self.say("verify UF-0006", {"intent": "none", "fields": {}}, raw=True)
        reply = text_of(html)
        self.assertIn("That isn't something you can do here. Pick one:", reply)
        self.assertIn("[New complaint|new_complaint=]", reply)  # the student's chips
        self.assertNotIn("chat-card", html)
        self.assertNotIn("confirm the fix", reply)
        self.assertNotIn("Good, let", reply)
        # The model picks the student's closest intent: refused when the text names another
        # role's action and none of the picked intent's words; kept otherwise.
        html = self.say("verify UF-0006 with high priority",
                        {"intent": "confirm", "fields": {"tracking_id": "UF-0006"}}, raw=True)
        reply = text_of(html)
        self.assertIn("That isn't something you can do here. Pick one:", reply)
        self.assertNotIn("chat-card", html)
        self.assertNotIn("confirm the fix", reply)
        self.assertNotIn("Not available", reply)
        self.chat(chip="cancel")
        html = self.say("please confirm the fix, I verified it works",
                        {"intent": "confirm", "fields": {"tracking_id": "UF-0001"}}, raw=True)
        self.assertIn("Good, let's confirm the fix.", text_of(html))
        self.assertNotIn("isn't something you can do", text_of(html))
        card = card_of(html)
        self.assertEqual(card["action"], reverse("student:complaint_action", args=["UF-0001", "confirm"]))
        self.chat(chip="cancel")
        # Nothing names another role's action: the normal chips fallback.
        reply = self.say("my cat is hungry", {"intent": "none", "fields": {}})
        self.assertIn("I didn't catch that. Pick one:", reply)
        self.assertNotIn("isn't something you can do", reply)
        # A refused field gets no opener either: confirm on a Submitted complaint.
        reply = self.say("close UF-0006", {"intent": "confirm", "fields": {"tracking_id": "UF-0006"}})
        self.assertIn("UF-0006: Not available: complaint is Submitted", reply)
        self.assertNotIn("Good, let's confirm the fix.", reply)
        # An admin asking for a student action is refused the same way.
        self.login(IT_ADMIN)
        reply = self.say("rate UF-0004 five stars", {"intent": "none", "fields": {}})
        self.assertIn("That isn't something you can do here.", reply)


# --- FB-22: Ahnaf's browser review of the chat (TC-137 to TC-142) ------------------------


class GuidedChatTests(AssistantTestCase):
    """Next step after ✓ Done, auto-reopen, Open chips, sort, replay and leaving a question."""

    post_card = CardPostTests.post_card

    def done(self):
        return self.chat(open=True)

    def test_tc137_next_step_chips_after_done(self):
        self.login(IT_ADMIN)  # a full lifecycle by chips: Start review → Verify → Start work → Mark resolved
        self.post_card(self.html(chip="start_review", value="UF-0006"))
        reply = self.done()
        self.assertIn("✓ Done: UF-0006 is now Under review.", reply)
        chips = ["[Next: Verify|verify=UF-0006]", "[Reject|reject=UF-0006]", "[Add note|note=UF-0006]", "[Menu|menu=]"]
        positions = [reply.index(chip) for chip in chips]
        self.assertEqual(positions, sorted(positions))
        self.chat(chip="verify", value="UF-0006")
        self.chat(chip="choose", value="high")
        self.post_card(self.html(chip="choose", value=(timezone.localdate() + timedelta(days=3)).isoformat()))
        self.assertIn("[Next: Start work|start_work=UF-0006]", self.done())
        self.post_card(self.html(chip="start_work", value="UF-0006"))
        self.assertIn("[Next: Mark resolved|resolve=UF-0006]", self.done())
        self.chat(chip="resolve", value="UF-0006")
        self.post_card(self.html(message="New power supply fitted."))
        reply = self.done()
        self.assertIn("✓ Done: UF-0006 is now Resolved.", reply)
        self.assertNotIn("Next:", reply)  # the student confirms or reopens now
        self.assertIn("[Add note|note=UF-0006]", reply)
        self.assertIn("[Menu|menu=]", reply)

        self.login(STUDENT)
        self.chat(chip="new_complaint")
        self.chat(chip="choose", value=str(Category.objects.get(name="Lab computers").pk))
        self.chat(chip="choose", value="nac")
        self.post_card(self.say("701", raw=True), title="Keyboard missing keys", description="E and R keys.")
        new = Complaint.objects.get(title="Keyboard missing keys").tracking_id
        self.assertIn(f"[Track {new}|track={new}]", self.done())
        self.post_card(self.html(chip="confirm", value="UF-0001"))
        self.assertIn("[Rate UF-0001|rate=UF-0001]", self.done())

        self.login(SUPER_ADMIN)
        self.chat(chip="reassign", value="UF-0010")
        self.chat(message="IT Services")
        self.post_card(self.html(message="A network fault, not a security one."))
        self.assertIn("[Open UF-0010|show_complaint=UF-0010]", self.done())
        priya = User.objects.get(email="priya.saha@northsouth.edu")
        self.post_card(self.html(chip="suspend", value=f"user:{priya.pk}"))
        reply = self.done()
        self.assertIn("✓ Done: Priya Saha's account was suspended.", reply)
        self.assertIn("What next?", reply)
        self.assertIn("[Needs attention|attention=]", reply)  # the role's chips, no next step
        self.assertNotIn("[Menu|menu=]", reply)

    def test_tc138_panel_opens_by_itself_only_for_a_waiting_done_line(self):
        self.login(IT_ADMIN)
        closed = 'id="chat-panel" aria-label="UniFix assistant" hidden'
        page = self.client.get(reverse("console:dashboard"))
        self.assertContains(page, closed)
        self.assertNotContains(page, "data-chat-auto-open")
        self.chat(chip="verify", value="UF-0012")
        self.chat(chip="choose", value="high")
        card = card_of(self.html(chip="choose", value=(timezone.localdate() + timedelta(days=3)).isoformat()))
        failed = self.client.post(card["action"], {**card["fields"], "due_date": timezone.localdate().isoformat()})
        self.assertContains(failed, closed, status_code=400)  # a failed post: no ✓ Done, panel closed
        response = self.client.post(card["action"], card["fields"], follow=True)
        self.assertContains(response, "data-chat-auto-open")
        self.assertNotContains(response, closed)
        self.assertIn("✓ Done: UF-0012 is now Verified.", self.chat(open=True))
        self.assertContains(self.client.get(reverse("console:dashboard")), closed)  # shown: closed again

    def test_tc139_list_rows_have_open_chips(self):
        self.login(IT_ADMIN)
        reply = self.chat(chip="attention")
        self.assertIn("[Open|show_complaint=UF-0014]", reply)
        self.assertIn("Wi-Fi login page not loading in NAC", self.chat(chip="show_complaint", value="UF-0014"))
        reply = self.chat(chip="queue")
        rows = queue_rows(self.user, {})[0]
        self.assertEqual(reply.count("[Open|show_complaint=UF-"), min(rows.count(), 5))
        self.login(STUDENT)
        self.assertIn("[Open|track=UF-0003]", self.chat(chip="my_complaints"))
        self.chat(chip="search")
        self.assertIn("[Open|track=UF-0003]", self.say("chair"))
        self.assertIn("Broken chair armrest", self.chat(chip="track", value="UF-0003"))

    def test_tc140_queue_sorted_by_last_updated_by_default(self):
        self.login(SUPER_ADMIN)
        page = self.client.get(reverse("console:queue"))
        self.assertEqual(page.context["sort"], "updated")
        shown = [c.tracking_id for c in page.context["complaints"]]
        newest = visible_complaints(self.user).filter(status__in=Complaint.OPEN_STATUSES).order_by("-updated_at")
        self.assertEqual(shown, [c.tracking_id for c in newest])
        reply = self.chat(chip="queue")
        found = re.findall(r"\[Open\|show_complaint=(UF-\d{4})\]", reply)
        self.assertEqual(found, shown[:5])  # the chat's queue: the same rows, the same order
        due = [c.tracking_id for c in self.client.get(reverse("console:queue"), {"sort": "due"}).context["complaints"]]
        self.assertNotEqual(due, shown)
        dates = [Complaint.objects.get(tracking_id=t).due_date for t in due]
        known = [d for d in dates if d]
        self.assertEqual(known, sorted(known))
        self.assertEqual(dates[len(known):], [None] * (len(dates) - len(known)))  # no due date last

    def test_tc141_only_the_latest_message_has_live_chips(self):
        self.login(STUDENT)
        self.chat(chip="my_complaints")
        self.chat(chip="notifications")
        self.chat(chip="profile")
        opened = self.html(open=True)
        self.assertEqual(opened.count('data-chip="new_complaint"'), 1)  # the latest message only
        self.assertEqual(opened.count('aria-label="Open '), 0)  # the older rows' Open chips are gone
        last = opened.rsplit('<div class="chat-msg">', 1)[1]
        self.assertIn('data-chip="new_complaint"', last)
        self.html(chip="confirm", value="UF-0001")  # a pending card, then another answer
        self.chat(chip="help")
        opened = self.html(open=True)
        self.assertIn('<div class="chat-card">', opened)  # the pending card keeps its form
        self.assertEqual(opened.count('data-chip="new_complaint"'), 1)

    def test_tc142_leaving_a_waiting_question(self):
        self.login(IT_ADMIN)
        reply = self.chat(chip="verify", value="UF-0012")
        self.assertIn("Which priority?", reply)
        self.assertIn("[Cancel|cancel=][Menu|menu=]", reply)
        reply = self.say("UF-0004")  # a bare tracking ID: that complaint instead
        self.assertIn("Library 3rd floor Wi-Fi drops", reply)
        self.assertNotIn("not one of the choices", reply)
        self.assertEqual(self.client.session["assistant_state"]["intent"], "")
        self.chat(chip="verify", value="UF-0012")
        reply = self.chat(chip="menu")
        self.assertIn("What next?", reply)
        self.assertIn("[Needs attention|attention=]", reply)
        self.assertEqual(self.client.session["assistant_state"]["asking"], "")
        self.chat(chip="show_complaint")
        self.assertIn("Projector remote missing", self.say("UF-0012"))  # the ID answers an ID question

        self.login(SUPER_ADMIN)
        self.assertIn("Which report?", self.chat(chip="report"))
        reply = self.say("UF-0010")
        self.assertIn("UF-0010", reply)
        self.assertIn("Let's open that complaint.", reply)
        self.chat(chip="find_user")
        reply = self.say("queue")  # a chip label of the role, any case
        self.assertIn("Here's the queue.", reply)
        self.chat(chip="find_user")
        self.assertIn("What next?", self.say("Menu"))
