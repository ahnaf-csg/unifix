# Sprint 6 Walkthrough

Sprint goal: **the chat assistant** (C-19, CH-01, US-29 to US-31), from FB-20 ("whatever you can do in the application, you must be able to do in the chat box"). Change request: CR-18 (doc-first commits `924f20f` and `5764715`); decisions in `07` (Dec 2026). No new models and no migrations.

The sections follow the report's ownership register (`07`): **#15** Chat assistant, student side (Ahnaf), **#16** Chat assistant, admin side (Sami), and one **shared** section that both must be able to explain (panel, JavaScript, `llm.py`, the request pipeline, checks and failure handling). Section 2 lists the functions that moved so the chat could reuse them, tagged with the report item that owns the page they came from. Each section ends with likely questions. Screenshots: `docs/screenshots/chat/` (listed in `docs/screenshots/README.md`).

**The one rule behind everything (`07`, principle 1):** the script drives. The language model only reads a typed message into `{"intent", "fields"}`. It never writes to the database, never calculates a number and never words an answer. Every change is made by the page's own form, posted to the page's own URL, so the existing views stay the final check.

---

## 1. Docs first (CR-18)

- `924f20f`: C-19 and its permissions row in `02`, NFR-03 line (typed messages go to an outside service), `03` §8 chat flow, CH-01 in `04`, `05` §8 (intents, request and reply, session keys, settings, `assistant:chat`, chat classes), the moved functions in `05` §2, UC-24 in `06`, principles and decisions in `07`, I-107 to I-114 in `09`, TC-114 to TC-133 planned in `10`, US-29 to US-31 in `11`, `requests` in `requirements.txt`, the three `LLM_*` settings in `.env.example`.
- `5764715` (after the halfway checkpoint): the 640 px panel rule, `parse_field()` for a waiting choice, the `explain` intent and its eight topics, fixed openers; TC-134 and TC-135.

---

## 2. Functions moved for reuse (commit `21a0482`)

**Every page behaves exactly as before.** Each function was cut out of a view **unchanged** so that the page and the chat call the same code and can never disagree. The views now call them.

| Function | Was in | Now in | Used by the page | Used by the chat | Report item |
|---|---|---|---|---|---|
| `due_soon(complaints, today, days=3)` | `console/views.py` → `dashboard()` | `console/reports.py` | A-01 "Due in next 3 days" | Needs attention | **#7** Admin dashboard (Sami) |
| `most_supported(complaints, limit=5)` | `console/views.py` → `dashboard()` | `console/reports.py` | A-01 "Most supported" | Needs attention | **#7** Admin dashboard (Sami) |
| `queue_rows(user, params)` | `console/views.py` → `queue()` | `console/views.py` (own function) | A-02 filters, search and sort | Queue; the complaint chips | **#9** Admin complaint actions (Sami); its `q` search is **#8** Search (Ahnaf) |
| `user_rows(params)` | `console/views.py` → `user_list()` | `console/views.py` (own function) | SA-02 filters and search | Find a user | **#10** Super Admin user management (Sami); its search is **#8** (Ahnaf) |
| `student_scope(user)` | `console/views.py` (A-04/A-05) | `accounts/permissions.py` | A-04 Students, A-05 Student detail | Student record; whom a Dept Admin may look up | **#8** Search (Ahnaf), as it decides the Students search tab's scope (VR-02, VR-14) |

Likely questions:
- *Why not copy the code into the chat?* Two copies drift. TC-119 and TC-122 assert the chat's rows equal the page's rows for the same parameters, which only holds if both call one function.
- *Did anything change in the moved code?* No; the diff of `21a0482` is a cut and paste plus the calls. The Sprint 1–5 tests (117) still pass.

---

## 3. Shared: how a chat request works (both must explain this)

### Files
| File | What it is |
|---|---|
| `assistant/` (app, in `INSTALLED_APPS`) | No models. `views.py` (one view), `urls.py` (`assistant:chat`), `intents.py` (the script), `llm.py` (the model call), `tests.py` |
| `templates/partials/assistant.html` | The launcher button and the panel, included by `base.html` for signed-in users only |
| `templates/assistant/reply.html` | One message: a user bubble, or a bot reply's lines, sections of rows, links and chips |
| `templates/assistant/card.html` | One confirm card (section 3.6) |
| `static/js/assistant.js` | 79 lines: open, close, send a message or a chip, add the HTML that comes back |
| `static/css/unifix.css` | The `chat-*` classes (`05` §5) at the end of the file |

### 3.1 The panel and the script (`assistant.html`, `assistant.js`)
- The launcher "Ask UniFix" and the panel are `position: fixed`, so they never take a cell of the page grid. From 640 px the panel is a 380 px box at the bottom right; below 640 px it is a full-width bottom sheet (`@media (max-width: 639px)`, checked at 375, 700, 900 and 1280 px).
- The message box is a real `<form>` with its own `{% csrf_token %}`. The script reads that token and sends it in the `X-CSRFToken` header, so Django's normal CSRF check applies.
- `send(payload)` posts JSON (`{"message"}`, `{"chip", "value"}` or `{"open": true}`) and appends the returned `html`. A redirect or a non-JSON answer means the user is signed out or suspended, so the page reloads (and shows the login page).
- One click listener on the log handles every chip, because chips arrive with each reply.
- **The script never changes data.** Actions are cards, and a card is a normal HTML form submit, not a fetch.

### 3.2 The view (`assistant/views.py`)
`chat()` is `@require_POST` (GET gives 405) and `@signed_in_required` (the existing decorator: signed out → login; a suspended account is signed out, VR-11). It parses the JSON body (anything else becomes `{}`) and returns `{"html": handle(request, payload)}`. That is the whole view.

### 3.3 The script (`assistant/intents.py` → `handle()`)
Order of one request:
1. `check_done(request)`: was the last card posted? (section 3.7)
2. `load_state(session)`: `assistant_state` = `{intent, fields, asking, log}`. Session only, never the database (`07` Q4). The log keeps the last 6 entries for when the panel is opened on the next page.
3. `{"open": true}` → `opening()`: the log so far, the ✓ Done line once, and a greeting with the role's chips (or "What next?").
4. A chip → `chip_turn()`; a typed message → `message_turn()`.
5. The reply is rendered, added to the log, and the state saved.

`message_turn()` tries, in this order: "cancel"; **the question being asked** (`state["asking"]`, filled by `fill_typed()`); a **bare tracking ID** (`UF-0003` needs no model); then `llm.parse_message()`. If that returns `None` → `fallback()`: "I didn't catch that. Pick one:" with the role's chips.

An intent from the model is used only if it is in `ROLE_INTENTS[user.role]` (the role comes from `request.user`, never from the model). An intent of another role gives "That isn't something you can do here."

### 3.4 Slot filling and field checks (`fill()`, `fill_typed()`, `advance()`)
- `REQUIRED[intent]` lists the fields an intent needs. `next_missing()` finds the first one missing and `ask()` asks it with a fixed question (`QUESTIONS`) and its choices as chips.
- `fill(user, state, field, raw)` checks **one** value, never guessing (G4):
  - a tracking ID → `get_complaint_for_user()` (VR-01, VR-02) and `action_check()`;
  - a person → the role's scope and `account_check()`;
  - a choice → `match_choice()`: case-insensitive, by label or value, otherwise "“x” is not one of the choices." and the chips again;
  - then **the page's own form** (`page_form()`) validates the field, e.g. `VerifyForm` refuses a due date that is not later than today (VR-05).
- `fill_typed()` (after the halfway checkpoint): if a typed answer to a waiting **choice** matches nothing, `llm.parse_field()` is called **once** with only that field and its choice labels; the label it returns goes through `fill()` again exactly like a tapped chip. With the model off, or if the pick is not a choice, the original "not one of the choices" stands (TC-134).

### 3.5 What may be done: `action_check()` and `account_check()`
These only call **existing** methods and constants (condition G2): `complaint.allowed_actions(user)` (A-03 buttons with their hints), `complaint.student_actions(user)` (S-04 buttons), `can_add_note()`, `Complaint.ALLOWED_FROM`, `has_full_view()`, `can_manage_account()`. An action that is not available returns **the page's own hint** ("Available after Start work", "Reopen window ended 8 Dec") instead of a card. No rule is written again in the chat, and the view checks again when the card is posted.

### 3.6 Confirm cards (`templates/assistant/card.html`)
A card is the page's form (`ComplaintForm`, `VerifyForm`, `RejectForm`, `StartWorkForm`, `ResolveForm`, `NoteForm` (`ACTION_FORMS`), `ReopenForm`, `RateForm`, `ReassignForm`, or the Suspend/Reactivate form), pre-filled with what the chat collected and still editable, with:
- the same field names and its own CSRF token;
- `action` = the existing URL (`student:complaint_new`, `student:complaint_action`, `console:complaint_action`, `console:user_state`, `notifications:mark_all_read`);
- `auto_id="chat<n>_%s"` (`card_id()`), so element ids never clash with the page under the panel;
- the page's button label (`CARD_BUTTONS`) and red buttons for Withdraw, Reopen and Reject (`DANGER`).

Posting it is a normal form submit: the browser leaves the chat and the view does everything it always does (checks, `Complaint` method, history row, notifications, message, redirect). **Nothing new can write.**

### 3.7 ✓ Done (`set_pending()`, `check_done()`, `done_line()`)
When a card is shown, `assistant_pending = {intent, target, since}` is saved (a newer card replaces it). At the start of the next chat request `check_done()` looks for the evidence the post left: a `ComplaintUpdate` by this user with the card's action (`DONE_ACTION`) since then, a `Rating`, `suspended_at`, the account state, or no unread notifications older than `since`. If found, "✓ Done: …" is shown **once** and the request is cleared. After 30 minutes (`PENDING_MINUTES`) an unposted card is forgotten. Old cards in the log are replayed without their form (`plain`), so a stale form cannot be posted twice.

**FB-22 additions (both must explain these).**
- *Where is the waiting line seen?* `assistant_done` now keeps `{line, intent, tracking_id}`. A context processor, `assistant/context_processors.py` → `chat_panel()`, runs `check_done()` on every page; when a line is waiting it sets `chat_auto_open`, so `partials/assistant.html` renders the panel open (`data-chat-auto-open`) and `assistant.js` fills it without focusing the box (a phone keyboard would cover the page). Otherwise the panel stays closed (`07` Q4 as amended).
- *The next step* (`next_step_chips()`): worked out when the line is shown, from the complaint as it is then, with the methods the page uses: `allowed_actions(user)` (enabled ones, in order; the first labelled "Next: …"), `can_add_note(user)`, `action_check()` for Reassign (Super Admin); students get Track after submitting and Rate after confirming (`student_actions()`). Then **Menu**. Nothing new decides what is allowed, and the view checks again on the post.
- *Replay* (`log_bot()`, `opening()`): each assistant message is logged as `html` (live), `plain` (no card), `card` (card, no chips) and `bare` (neither). On reopening only the latest assistant message is live; a still-pending card keeps its form.
- *Leaving a question* (`message_turn()`, `typed_chip()`): while `asking` is set, a bare tracking ID (unless the question asks for one) or a chip label of the role, typed exactly (a matching choice wins), drops the request and starts the new one, as a tapped chip would. The **Menu** chip (`menu` control) does the same with the role's chips.
- *Open chips*: `complaint_rows(…, open_chip=True)` adds the row's tracking ID with `show_complaint` (admins) or `track` (students) in attention, queue, my_complaints and search answers.
- *A-02 sort*: `queue_rows()` now defaults to `updated` (`sort=due` is the choice); the chat's queue uses the same function, so both lists match (TC-140).

### 3.8 The language model (`assistant/llm.py`)
- `llm_enabled()`: all three settings set (`LLM_BASE_URL`, `LLM_API_KEY`, `LLM_MODEL`). Otherwise no call is made and chips do everything.
- `system_prompt(role, state)` tells the model the role's intents with their fields and the **menu lists** (`menu_lists()`: category, building, status, priority, department, report and topic labels, today's date). **What it never sees (NFR-03, TC-124):** a complaint description, a name from the database, a password.
- `ask_model(system, text)`: one `POST {LLM_BASE_URL}/chat/completions`, `temperature 0`, `response_format: json_object`, 10 s timeout. An HTTP 400 is retried **once without** `response_format` (some models refuse it). Any error, timeout or reply that is not a JSON object → `None`. Only the error type and status are logged, never what the user typed.
- `parse_message()` keeps only string values; `parse_field()` asks for `{"value": "<one choice>"}` and says "never guess".
- Every value it returns is checked again by `fill()` (section 3.4). A wrong guess is refused, never used.

### 3.9 Tone
Replies start with a fixed opener (`OPENERS`, e.g. "Got it, let's report that."), and questions are fixed (`QUESTIONS`, e.g. "Which room? You can skip this. …"). Same words every time; the model writes none of them.

Likely questions (shared):
- *Can the model make the app do something the user may not do?* No. It can only name an intent; the role list, the field checks, `action_check()` and finally the existing view all run. The worst a bad reply can do is ask a question or show the fallback.
- *What if the AI service is down?* `ask_model()` returns `None` and the user gets the chips (TC-127). With `LLM_API_KEY` empty the app works the same, chips only.
- *Why session state and not a table?* No chat models were allowed (CR-18); the conversation is only needed until logout (TC-133 checks it is gone after logout).
- *Why does the card leave the chat?* So the existing view, message and redirect are used unchanged; the ✓ Done line confirms it on the next page.
- *Why `parse_field()` and not ask the model again with everything?* It sees one field and its choices only, so it cannot change anything else, and its pick is checked like a tap.

---

## 4. #15 Chat assistant, student side (Ahnaf)

Chips: New complaint, Track a complaint, My complaints, Search, Notifications, Profile, What can I ask? (`STUDENT_CHIPS`, `SHARED_CHIPS`).

### Read answers
- `answer_track()`: `get_complaint_for_user()` decides; the reporter gets full facts, a supporter the **limited view** (no description, no names, VR-01), anyone else "I can't find that complaint" (TC-117).
- `answer_my_complaints()` and `answer_search()`: the same scope and search as S-03 (`own_and_supported()`, `complaints/search.py`), at most 5 rows (`ROWS`) and "Showing 5 of n · Open the full list" with the S-03 link and the same parameters (TC-118).
- `answer_notifications()`: the latest notifications and the unread count; a **Mark all as read** card only when something is unread (TC-116).
- `answer_explain()` and `explain_texts(user, topic)`: eight topics (`EXPLAIN_TOPICS`). The model may only **pick** a topic name; the text is fixed, worded from `02` and `03`, with a link (TC-135). "How long a fix takes" links to SA-01 for the Super Admin only.

### New complaint (`answer_new_complaint()`, `complaint_card()`)
1. Category, building and room are asked in turn (chips from the active categories and buildings; "No room" or "skip" for none). `LocationForm` checks them as S-02 step 1 does.
2. `Complaint.find_duplicates()`: if there are open matches, a card lists them with the VR-01 summary only, and each row has **Me too** (a POST to `student:complaint_action` with the `support` slug, as on S-02) or the S-02 label "You reported this" / "You support this" (VR-09). Chips: Continue with a new complaint, Change category or location, Cancel.
3. `complaint_card()`: `ComplaintForm` with category, building and room **hidden** and shown read-only, so the duplicate check cannot be skipped (I-107); title, description and attachments to fill in; `multipart`; posts to `student:complaint_new`. File checks (VR-07) and "this category needs a photo" (VR-08) are the view's, unchanged.

### Student cards (`answer_complaint_card()`)
Withdraw, Confirm fix, Reopen (reason required; the card says "You can reopen until <date>"), Rate (1–5 and a comment). Each posts to `student:complaint_action` with the S-04 form fields. A disabled action gives the S-04 hint instead, e.g. "Reopen window ended <date>" (D4, VR-06) (TC-129).

Screenshots: `chat/01` chips, `02` track answer, `03` explain, `04` duplicate match with Me too, `05` new complaint card, `06` ✓ Done on S-04, `07` fallback, `08` My complaints at 375 px.

Likely questions:
- *Can a student see another student's complaint through the chat?* No: every lookup goes through `get_complaint_for_user()`, and the duplicate matches show only the VR-01 summary, the same fields as S-02.
- *How are files uploaded from the chat?* The card is a real `multipart/form-data` form posting to `student:complaint_new`; the browser sends the files and the S-02 view checks them (VR-07).
- *What stops a student from changing the location on the card to skip the duplicate check?* The location fields are hidden and shown read-only; "Change category or location" asks again and runs the check again.
- *Where does the "7 days" in the reopen explanation come from?* Fixed text from `03` (D4); the card's date comes from `complaint.reopen_deadline`, the same property S-04 uses.

---

## 5. #16 Chat assistant, admin side (Sami)

Dept Admin chips: Needs attention, Queue, Open a complaint, Student record (`ADMIN_CHIPS`). The Super Admin also gets Reports, Find a user, Add a user (`SUPER_ADMIN_CHIPS`).

### Read answers
- `answer_attention()`: New, Overdue, Due in next 3 days and Most supported over `visible_complaints(user)`, using `overdue()`, `due_soon()` and `most_supported()`: the A-01 numbers for the same scope (VR-02, TC-119). "No open complaint has a "Me too" yet." is the A-01 empty text.
- `answer_queue()`: `queue_rows(user, params)`, the A-02 function, with the same filters (status, priority, overdue, category, department for the Super Admin, `q`).
- `answer_show_complaint()`: the facts and **the A-03 buttons as chips**: enabled ones to tap, disabled ones with their hint (`allowed_actions(user)`, TC-120).
- `answer_student_record()`: `student_scope(user)`; the A-05 link only inside the scope.
- `answer_report()` (Super Admin): each SA-01 figure from `console/reports.py` with its rule and period, e.g. "Average resolution time: 5.8 days (5 resolved in period, including reopened)", and "Open Reports with this period" with the same `from` and `to` (TC-121). The period is checked with `ReportPeriodForm`, as on SA-01.
- `answer_find_user()`: `user_rows(params)`, the SA-02 function (TC-122). Add a user and Edit user are links to SA-03 (the password is never typed in chat). Delete user is not in the chat.

### Admin cards (`answer_complaint_card()`, `answer_account_card()`)
- Start review, Verify (priority; due date "Tomorrow / In 3 days / In 7 days" or typed, VR-05), Reject (reason; details when Other, FB-17), Start work, Mark resolved (note, optional proof photo, `multipart`), Add note (public or internal). All post to `console:complaint_action` with the A-03 form fields (TC-130).
- Super Admin: Reassign (`ReassignForm(complaint)`: department and reason, VR-12), Suspend and Reactivate (post to `console:user_state`). Never on one's own account: `can_manage_account()` gives "You can't change your own account here." (TC-131).
- `account_chips(user, person, reply)` (added in the handover, I-115): a student record, or a Find a user search with one match, offers Suspend or Reactivate as a chip when `account_check()` allows it, like the A-05 buttons. Without it, these two cards could only be reached by typing, so chips alone would not have covered every Super Admin action.
- TC-132 posts each card's form to its URL and checks the same history rows, rating or account change as the page buttons.

Screenshots: `chat/09` and `14` chips, `10` Needs attention, `11` Verify card, `12` ✓ Done on A-03, `13` and `18` fallback, `15` report overview, `16` Suspend card, `17` ✓ Done on A-05, `19` scorecard at 375 px.

Likely questions:
- *Can a Dept Admin act on another department's complaint from the chat?* No: `get_complaint_for_user()` gives "I can't find that complaint", and `console:complaint_action` would refuse the post anyway (VR-02).
- *Are the report numbers calculated by the AI?* No: `answer_report()` calls the SA-01 functions; the model only picks which report and, at most, the dates (checked by `ReportPeriodForm`).
- *Why is Delete user not in the chat?* Agreed scope (`07`): a soft delete stays on A-05 with its own confirmation page.
- *What if two admins verify the same complaint?* The second post is refused by `verify()`'s transition check, as on the page; the chat shows no ✓ Done because no new history row by that admin exists.

---

## 6. Tests (148 in total, 31 new in `assistant/tests.py`)

No test calls the network: the test settings leave `LLM_API_KEY` empty and the base class patches `requests.post` to raise `ConnectionError`. Tests that need the model use `LLM_ON` settings and a patched reply (`model_reply()`).

| TC | Checks |
|---|---|
| TC-114 | Endpoint: signed out → login, GET → 405, no CSRF token → 403 |
| TC-115 | Panel on signed-in pages only; each role's chips |
| TC-116 | Help, profile, notifications; Mark all as read card only when unread |
| TC-117, TC-118 | Track (full, limited, not found, bare ID); My complaints and search equal S-03 |
| TC-119 to TC-122 | Needs attention, queue, show complaint, reports, find user and student record equal the pages, in scope |
| TC-123, TC-124 | `parse_message()`: good JSON, 400 retry, timeout, bad JSON, no settings; what the model sees |
| TC-125 to TC-127 | Field checks, slot filling without the model, fallback |
| TC-128 to TC-132 | Every card's URL and field names; posting each card does what the page does |
| TC-133 | ✓ Done once; not after a failed post; gone after logout |
| TC-134 | Waiting choice: one `parse_field()` call with only the field and choices; never a guess |
| TC-135 | Explain: fixed text and link; unknown topic → chips; SA-01 link for the Super Admin only |
| TC-136 | Another role's action named in a typed request → "That isn't something you can do here." (I-116) |
| TC-137 | Next step after ✓ Done: a full lifecycle by chips (Next: Verify → Start work → Mark resolved), Track, Rate, Open, and the role's chips after Suspend (FB-22) |
| TC-138 | The panel rendered open only when a ✓ Done line is waiting; closed after a failed post and on the next page |
| TC-139 | Open chips on attention, queue, my complaints and search rows; tapping one answers for that complaint |
| TC-140 | A-02 and the chat's queue: Last updated by default, Due date as a choice |
| TC-141 | Replay: only the latest assistant message has chips; a pending card keeps its form |
| TC-142 | Leaving a waiting question: a tracking ID, a chip label, the Menu chip; an ID still answers an ID question |

---

## 7. Run it

```
python manage.py migrate
python manage.py seed_demo
python manage.py runserver
```

Log in as any demo account and press **Ask UniFix** (bottom right). With `LLM_API_KEY` empty everything works by chips; to try typing, set the three `LLM_*` values in `.env` (README, "Chat assistant"). Reset the demo data with `seed_demo` on a fresh database.
