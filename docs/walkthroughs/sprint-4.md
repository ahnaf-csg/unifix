# Sprint 4 Walkthrough

Sprint goal: **every workflow action and the user records** (`01_project_plan.md`). Features: C-09 confirm and reopen, C-17 rating, C-13 reassign, C-12 user records, C-14 A-01 cards and tables, FB-17 reject reasons. Rules: VR-02, VR-03, VR-04 (reopen), VR-06, VR-10, VR-11, VR-12, VR-13 (extended). Screens: S-01, S-04, A-01, A-02, A-03, A-04, A-05, SA-02, SA-03. Change request: CR-16; decisions D1–D4 and a–h in `07`.

Each section lists what a file does and the key lines both team members should be able to explain. Read in this order; later files build on earlier ones. Screenshots: `docs/screenshots/` (index in its `README.md`, Sprint 4 shots marked).

---

## 1. Docs first (CR-16, commit `221d24c`)

Before any code: `05` (new field, method rules, new names, classes, seed note), `03` §2 and §4 (reason list, messages, Reactivate row), `02` (C-10/C-17 core, A-01 definitions, VR-13 for every in-app account), `04` (every Sprint 4 screen, the A-02 `resolved` filter), `06` and the ER diagram (`reject_reason`), `07` (D1–D4, a–h), `08` (CR-16, FB-19, Iteration 4), `09` (I-69 to I-87), `11`, the mockup README, `CLAUDE.md` and `CONTRIBUTING.md` (tags, old versions, the merge chain).

---

## 2. Model changes (`complaints/models.py`, migration `0003`)

### New field and model
- `Complaint.RejectReason` (`duplicate`, `invalid`, `out_of_scope`, `other`) and `reject_reason` (blank by default). The optional details go in the history note, not on the complaint (D1).
- `Rating`: `OneToOneField` to the complaint (`related_name="rating"`), so the database itself allows one rating per complaint (VR-10). A `CheckConstraint` keeps `stars` between 1 and 5 even if someone skips the method (TC-85 proves it with an `IntegrityError`).
- Migration `complaints/migrations/0003_complaint_reject_reason_rating.py` is generated (`makemigrations`), never edited by hand.

### Rules in one place
- `ALLOWED_FROM` gains `confirm`, `reopen` (from Resolved) and `reassign` (from Submitted, Under review). `_lock_and_check()` refuses everything else with "<Button> is not possible while the complaint is <status>." (VR-03); `ACTION_LABELS` gives every button's name for that message.
- `reopen_deadline` (property): Dhaka date of `resolved_at` + 7 days. **One rule, used in three places**: `can_reopen`, the Resolved notification ("Please confirm or reopen by …") and the "Reopen window ended …" hint. `day_text()` writes a date as "3 Nov 2026".

### The four new methods and the changed one
Every method has the same shape as in Sprint 3: check the input, open `transaction.atomic()`, lock the row and check the status, change the complaint, `_record()` the history and notifications.
- `reject(actor, reason, details="")`: the reason must be a `RejectReason` value; "Other" needs details. Stores `reject_reason`; the details become the history note.
- `confirm(student)`: reporter only (`_check_reporter()`), Resolved → Closed, `closed_at`. **No 7-day check** (D4): a student can always close a fixed issue.
- `reopen(student, reason)`: reason required (VR-04), then `can_reopen` (VR-06), `reopen_count += 1`. `resolved_at` is kept, so "Resolved this week" and reports still know when it was first fixed.
- `rate(student, stars, comment="")`: reporter only, Closed only, once. It writes a `Rating` and a notification but **no history row**, as the action mapping in `05` says.
- `reassign(actor, department, reason)`: Super Admin only (VR-12), active department, not the same one, Submitted or Under review. Only `department` and `status` change; the category stays (D2). The history row fills `from_department` / `to_department`.

### `_record()` messages (`03` §4)
One `elif` per action. Two to explain:
- **Reassign** notifies twice: the reporter ("UF-xxxx was moved to …") and `department_admins()`, which by then already means the *new* department.
- **Reject** builds "UF-xxxx was rejected: Duplicate" and adds ": <details>" only when there are details, shortened with `fit_message()` to fit 255 characters.

### `student_actions(user)`
The student twin of `allowed_actions()`: a list of `{slug, label, enabled, hint}`. Resolved → Confirm fix (always enabled) and Reopen (disabled after the window with "Reopen window ended <date>"); Closed and unrated → Rate; everyone but the reporter gets `[]`. S-01 and S-04 both draw their buttons from it, so they can never disagree.

---

## 3. Accounts (`accounts/models.py`, `accounts/permissions.py`)

- `suspend()`, `reactivate()`, `soft_delete()` now call `_change_state(allowed_from, new_state, error)`: active → suspended; suspended → active; active or suspended → deleted. **Deleted is final in the console** (decision c). `save()` still sets `is_active` from `account_state`, so the two never disagree.
- `can_manage_account(actor, user)`: `actor.is_super_admin() and actor.pk != user.pk`. The one check for VR-12 and self-protection (decision d), used by the views and the templates.
- **Signed out on the next request (VR-11, decision b)**: nothing new was needed. `role_required()` → `wrapper()` checks `user.is_active` on every request and calls `logout()`. Every signed-in view uses it (`signed_in_required`, `student_required`, `admin_required`, `super_admin_required`), including notifications, profile, password change and both file views. TC-97 proves it from the console for S-01, `/profile/` and `/notifications/`.

---

## 4. Seed data (`complaints/management/commands/seed_demo.py`)

- `TIMELINE_OFFSET_DAYS = 4` (read its comment): the mockups show the demo four days after the seed events, so every "days ago" gets 4 more days and every due date 4 fewer. A fresh seed now gives exactly the mockup figures (A-01 2 / 2 / 4 / 1 / 4.0, UF-0001 reopenable for 2 more days).
- `run_step()` calls `confirm()` and `reopen()` (the Sprint 3 direct writes are gone) and `reject(actor, extra["reason"], note)` (UF-0008 is `invalid`).
- `add_sprint4_steps()`: the four mockup additions, each **checking the state first** so a second run adds nothing: UF-0012 Start review (IT admin), UF-0013 rated 4 (Zubair), Arif suspended, UF-0003 verified Medium due today + 2 (Facilities admin) after Rafiq's older notifications are marked read (bell 1, as in the mockups). It returns how many steps ran: "3 new Sprint 4 steps", then "0".

---

## 5. Student pages (`complaints/forms.py`, `complaints/views.py`, templates)

### `complaints/forms.py`
`ReopenForm` (reason) and `RateForm` (`stars` as radio buttons "1 ★" … "5 ★", optional comment). They only collect input; the methods check the rules again.

### `complaints/views.py`
- `home()`: "Needs your action" = own Resolved (oldest first) + own Closed without a rating (`rating__isnull=True`), each with `student_actions()`.
- `render_student_detail()`: S-04 for GET and for a failed POST (form open, status 400). `buttons` is a dict by slug so the template can ask `buttons.reopen.enabled`.
- `update_detail()`: the extra history line, "Reason: Duplicate" or "From IT Services to Facilities Management". Shared with A-03.
- `reporter_action()`: confirm, reopen, rate. Anyone who does not have the full view gets **404** (VR-01). A form error, or a refusal while the button is still there, re-renders S-04 with the form open; if the button has gone (e.g. the window ended), the refusal becomes a message and a redirect.

### Templates
- `student/home.html`: each item has `item-actions`; enabled buttons are links to S-04 (the action happens there), a disabled Reopen is a disabled `<button>` with its `action-hint`.
- `student/complaint_detail.html`: `page-actions` beside the title: Confirm fix (a plain POST form), Reopen (`<details>` with the deadline and reason) or disabled Reopen with the hint, Rate (`<details>` with `rating-input` radios). "Your rating" in the details list once rated. The timeline prints `entry.detail`.

---

## 6. Admin console (`console/`)

### `console/forms.py`
- `RejectForm`: `reason` dropdown (with "Choose a reason") + `details`; `clean()` adds "Add details when the reason is Other."
- `ReassignForm(complaint, …)`: the department list is built per complaint: active departments **except the current one**; the help text names the current one.
- `UserCreateForm` (built on Django's `BaseUserCreationForm`, like `RegisterForm`): name, email, phone, role (Dept admin / Super admin), department, state, temporary password twice with Django's validators (D3).
- `UserEditForm(…, role_locked=…)`: removes `role` and `department` for a student (and requires the student ID), removes `student_id` for an admin, and disables `role` on one's own account.
- `NsuEmailMixin`: `@northsouth.edu` and unique email for both forms (VR-13, CR-16); drops the department for any role but Dept admin so `User.clean()` never complains.

### `console/views.py`
- `overdue()` and `resolved_this_week()`: the two filters shared by A-01 and A-02, so a card and the list it opens use **the same query** (card count = rows, h7).
- `dashboard()`: five counts, average rating (`Avg("stars")`), Overdue (oldest first, top 5), Due in next 3 days (`today ≤ due ≤ today + 3`, decision g), Most supported (`Count("supports")`, at least one, top 5). Scope from `visible_complaints()` (VR-02).
- `queue()`: new `resolved=week` filter and checkbox.
- `render_detail()` / `complaint_action()`: the Reassign card only for the Super Admin on Submitted / Under review; a Dept Admin posting `reassign` gets 404.
- `student_scope()`: (students, complaints) the viewer may see: a Dept Admin gets students who filed in their department and only that department's complaints; used by A-04 and A-05, so the counts and the 404 follow VR-02.
- `student_list()` / `student_detail()`: counts with `Count(..., filter=..., distinct=True)`; A-05 adds supports and ratings in the same scope and `can_manage`.
- `user_list()`, `user_create()`, `user_edit()`, `user_state()`: `@super_admin_required` (VR-12). `user_state()` maps `suspend` / `reactivate` / `delete` to the model methods, refuses one's own account with 403 (`can_manage_account()`), and shows the method's refusal as a message.

### `console/urls.py`
`students/`, `students/<pk>/`, `users/`, `users/new/`, `users/<pk>/edit/`, `users/<pk>/<state_action>/` (names from `05` §4).

### Templates
- `console/dashboard.html` + `console/dashboard_table.html`: `card-link` cards; one table partial for Overdue and Due in next 3 days.
- `console/complaint_detail.html`: "View student record" is a link now; the Reassign card under Add note; history prints `entry.detail`.
- `console/student_list.html`, `student_detail.html`, `user_list.html`, `user_form.html`: account state shown as `badge-{{ account_state }}`; no gender anywhere (VR-16).
- `console/account_actions.html`: Suspend (active) / Reactivate (suspended) / Delete (`<details>` confirmation, not when deleted), only `{% if can_manage %}`. The server checks again in `user_state()`.
- `partials/sidebar.html`: Students and Users enabled; Reports "Coming in Sprint 5". `partials/topbar.html`: "Search arrives in Sprint 5" (I-72).

---

## 7. Stylesheet (`static/css/unifix.css`)

- Section 8: `badge-active`, `badge-suspended`, `badge-deleted` join the shared badge rule (same colours as closed, rejected, withdrawn).
- Section 11e: the rules ported from `docs/mockups/final/mockup.css`: `card-link`, `page-actions`, `item-actions`, `form-card`, `field-label`, `rating-input` (the checked star shows by text and background colour, not colour alone). Charts, search tabs and the mockup label stay in `mockup.css` for Sprint 5.

---

## 8. Tests (101 in total, 19 new)

| TC | What it proves |
|---|---|
| TC-83 to TC-86 | confirm, reopen (7th day yes, 8th day no), rate (once, 1–5, DB constraint), `student_actions()` |
| TC-87, TC-88 | S-01 and S-04 buttons, including the **disabled Reopen with its date** (D4, no seed example), and the POSTs |
| TC-89, TC-91 | A-03 reject dropdown and history; Reassign card and POST |
| TC-90 | reassign() rules and who is notified |
| TC-92 | A-01 numbers, the 3-day boundary, and **each card's count = rows of the list it opens** |
| TC-93 to TC-96 | A-04, A-05 scope; SA-02 filters; SA-03 create/edit, password, VR-13, own-role lock |
| TC-97 | state rules, deleted final, self-protection; **console Suspend signs the student out on the next request** (S-01, `/profile/`, `/notifications/`) |
| TC-98 | the seed additions and offset match the mockups; a second run adds nothing |

Changed expectations (named in `10` §3 Sprint 4): TC-49, TC-65, TC-68, TC-79, TC-81 (and the reason for the 404 in TC-55 and TC-81).

---

## 9. Run it

```
source .venv/Scripts/activate
python manage.py migrate
python manage.py seed_demo
python manage.py runserver
python manage.py test
python docs/verify_docs.py
```

Manual checks: `10_test_plan.md` §4 items 25–31 (item 26 shows the "Reopen window ended" state).
