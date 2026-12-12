# 10. Test Plan

How UniFix is tested, and which automated test covers which rule. Updated every sprint.

## 1. Approach

| Level | What | How |
|---|---|---|
| Unit | Model rules (`User.save()`, `clean()`, state methods) | Django `TestCase`, no browser |
| Integration | Views, forms, permissions, redirects | Django test `Client` posting real forms |
| Command | `seed_demo` | `call_command()` |
| Manual | Every page for every role, desktop and phone width | `runserver` with seed data, checklist in §4 |

Rules:

- Every validation rule (VR-xx) has at least one automated test before its sprint is done.
- Test methods are named `test_tcNN_<what>` so failures map to this file.
- Run everything with `python manage.py test`; all tests must pass before a pull request.
- Tests use Django's fast MD5 password hasher (set in `unifix/settings.py` only when running `manage.py test`, I-33). The Sprint 1 suite runs in under a second.

## 2. Coverage by Rule (Sprints 1 and 2)

| Rule / feature | Test cases |
|---|---|
| C-01 email login, custom User | TC-01, TC-15 |
| C-16 Django admin access (Super Admin only); complaints read-only (Sprint 2) | TC-02, TC-61 |
| `student_id` stored as NULL | TC-03 |
| VR-11 suspended and deleted accounts cannot log in | TC-04 to TC-08 |
| VR-13 registration with an unused `@northsouth.edu` email | TC-09 to TC-14 |
| P-01 role redirect; `/` routes by role | TC-15, TC-16, TC-27 |
| Server-side role checks (VR-02 groundwork) | TC-17, TC-18 |
| Logout | TC-19 |
| C-15 profile and password change | TC-20 to TC-22, TC-26 |
| Friendly 403 and 404 pages (I-34) | TC-28, TC-29 |
| VR-15 login type must match the role (CR-10) | TC-30 to TC-34 |
| P-01 email field type | TC-35 |
| Seed data (`05` §7) | TC-23 to TC-25, TC-49 |
| *Sprint 2:* C-02 submission and C-04 routing | TC-36, TC-37, TC-40, TC-53 |
| VR-07 file type, content, size, count; files kept intact and cleaned up | TC-38, TC-47, TC-48, TC-54 |
| VR-08 required attachment | TC-39, TC-54 |
| Duplicate rule and two-step S-02 (`03` §6) | TC-41, TC-50 to TC-53 |
| C-03 Me too, VR-09 | TC-42, TC-43, TC-55 |
| VR-01 limited view, actor names, 404; VR-02 groundwork | TC-45, TC-46, TC-52, TC-56, TC-57 |
| NFR-03 private files | TC-58 |
| Computed values (`03` §5) | TC-44 |
| S-01, S-03 (and VR-14 groundwork) | TC-59, TC-60 |
| *Sprint 3:* CR-13 optional gender, avatars; VR-16 | TC-62, TC-63 |
| Workflow methods, history and notifications (`03` §4) | TC-64, TC-68 to TC-73 |
| VR-02 own department; Super Admin on any department | TC-66 |
| VR-03 allowed transitions | TC-65 |
| VR-04 (reject reason, resolve note) | TC-68 |
| VR-05 priority and future due date | TC-67 |
| C-07 proof photo, file clean-up | TC-69, TC-70 |
| `allowed_actions(user)` and hints, `can_add_note()` | TC-74 |
| C-11 notifications list, mark all read, bell count; S-01 latest notifications | TC-75, TC-76 |
| C-10 Withdraw on S-04 | TC-77 |
| A-02 queue: VR-02 scope, filters, search, sort, overdue flag | TC-78 |
| A-03: VR-02 access, VR-16 neutral avatar, history; action bar; actions by POST; console files (NFR-03) | TC-79 to TC-82 |
| *Sprint 4:* C-09 confirm and reopen; VR-04 (reopen reason), VR-06, D4 | TC-83, TC-84, TC-86 to TC-88 |
| C-17 rate; VR-10 | TC-85, TC-86, TC-88 |
| FB-17 reject reasons (D1) | TC-68, TC-81, TC-89 |
| C-13 reassign; VR-12 (D2) | TC-90, TC-91 |
| C-14 A-01 cards and tables; A-02 `resolved=week` (card count = rows) | TC-92 |
| C-12 A-04, A-05 scope (VR-02); SA-02, SA-03 (VR-12, VR-13, D3) | TC-93 to TC-96 |
| VR-11 account states, self-protection, sign-out on the next request (also from the console) | TC-07, TC-97 |
| Seed: Sprint 4 additions, `TIMELINE_OFFSET_DAYS`, real confirm/reopen | TC-49, TC-98 |
| `User.suspended_at`; seed UF-0015 (D4) and Arif on a second run (Sprint 5) | TC-99, TC-100 |
| C-14 A-01 charts and SA-01 report functions, period rule (Sprint 5) | TC-101 to TC-105, TC-109, TC-110 |
| C-18 search, VR-14, exact tracking ID, admin tabs (Sprint 5) | TC-106 to TC-108, TC-111 |
| A-03 Rated history entry (Sprint 5) | TC-112 |
| FB-21 top bar columns, empty Students and Users tabs (Sprint 5) | TC-113 |
| C-19 chat assistant: endpoint, panel, chips, read answers, language model and fallback, field checks, cards, ✓ Done (Sprint 6) | TC-114 to TC-142 |

## 3. Test Cases

| ID | File | Checks | Expected |
|---|---|---|---|
| TC-01 | `accounts/tests.py` | Create a user with a mixed-case email | Stored in lower case; `email` is the login field; no `username`, `first_name`, `last_name` |
| TC-02 | `accounts/tests.py` | Create a Dept Admin and a Super Admin | Only the Super Admin has `is_staff` and `is_superuser` |
| TC-03 | `accounts/tests.py` | Two admins with a blank student ID | Both stored as NULL; no unique clash |
| TC-04 | `accounts/tests.py` | `suspend()`, `reactivate()`, `soft_delete()` | `account_state` and `is_active` change together; row is kept |
| TC-05 | `accounts/tests.py` | Log in as a suspended user (VR-11) | Page shows "Account inactive"; not signed in |
| TC-06 | `accounts/tests.py` | Log in as a deleted user (VR-11) | Page shows "Account inactive"; not signed in |
| TC-07 | `accounts/tests.py` | Suspend a user who is already signed in (VR-11) | Next request signs them out and shows "Account inactive" |
| TC-08 | `accounts/tests.py` | Wrong password | Generic error, not "Account inactive" |
| TC-09 | `accounts/tests.py` | Register with valid details (VR-13) | Student created, signed in, sent to S-01 |
| TC-10 | `accounts/tests.py` | Register with a non-NSU email (VR-13) | Error; no account |
| TC-11 | `accounts/tests.py` | Register with `@northsouth.edu.fake.com` (VR-13) | Error; no account |
| TC-12 | `accounts/tests.py` | Register an email already used, in different case (VR-13) | Error; no second account |
| TC-13 | `accounts/tests.py` | Register with a blank or duplicate student ID | Error; no account |
| TC-14 | `accounts/tests.py` | Post `role=super_admin` to the register form | Account is still a student |
| TC-15 | `accounts/tests.py` | Log in as each role (P-01) | Student → S-01; Dept Admin and Super Admin → A-01 |
| TC-16 | `accounts/tests.py` | Signed-in user opens the login page | Redirected to their home |
| TC-17 | `accounts/tests.py` | Anonymous user opens S-01, A-01, S-06 | Redirected to login with `?next=` |
| TC-18 | `accounts/tests.py` | Student opens A-01; admins open S-01 | 403 Forbidden |
| TC-19 | `accounts/tests.py` | Logout by GET, then by POST | GET refused (405); POST signs out |
| TC-20 | `accounts/tests.py` | Save the profile form with an extra `email` field (C-15) | Name and phone change; email does not |
| TC-21 | `accounts/tests.py` | Change password (C-15) | New password works; user stays signed in |
| TC-22 | `accounts/tests.py` | Change password with a wrong old password | Error; password unchanged |
| TC-23 | `complaints/tests.py` | Run `seed_demo` | 4 departments, 11 categories, 1 Super Admin, 1 Dept Admin per department, 10 students |
| TC-24 | `complaints/tests.py` | Run `seed_demo` twice | No duplicates |
| TC-25 | `complaints/tests.py` | Log in with a seeded student | Login succeeds with the demo password |
| TC-26 | `accounts/tests.py` | Save the profile with a valid new name and an invalid phone (I-31) | Error shown; the top bar still shows the saved name; nothing saved |
| TC-27 | `accounts/tests.py` | Open `/` signed out, and as each role (I-35) | Login page; student → S-01; Dept Admin and Super Admin → A-01 |
| TC-28 | `accounts/tests.py` | Student opens A-01 (I-34) | 403 with `403.html` inside `base.html` and a "Back to your home" link |
| TC-29 | `accounts/tests.py` | Open a URL that does not exist (I-34) | 404 with `404.html` and a link to `/` |
| TC-30 | `accounts/tests.py` | Open the login page (CR-10) | Student tab checked by default; both hints, the staff note and the register link are in the page |
| TC-31 | `accounts/tests.py` | Student logs in on the Staff tab (VR-15) | Refused: "This is a student account. Please use the Student tab." |
| TC-32 | `accounts/tests.py` | Dept Admin and Super Admin log in on the Student tab (VR-15) | Refused: "This is a staff account. Please use the Staff tab." |
| TC-33 | `accounts/tests.py` | Suspended student on the Staff tab; deleted admin on the Student tab (VR-11, VR-15) | "Account inactive", not the tab message |
| TC-34 | `accounts/tests.py` | Log in with a missing or unknown `login_type` | Not signed in |
| TC-35 | `accounts/tests.py` | Open the login page | The email field is `type="email"` |

### Sprint 2

| ID | File | Checks | Expected |
|---|---|---|---|
| TC-36 | `complaints/tests.py` | Submit two complaints | Tracking IDs are `UF-` + zero-padded primary key |
| TC-37 | `complaints/tests.py` | Submit with a JPG and a PDF (C-02, C-04) | Status `submitted`; department from the category; one `submitted` history row; two attachments with detected types and random names under `complaints/<tracking_id>/`; only that department's admin notified |
| TC-38 | `complaints/tests.py` | Files: `.gif`, a PDF renamed `.jpg`, 15 MB + 1 byte, 6 files, one bad file in a batch (VR-07) | Each refused with a message; nothing saved |
| TC-39 | `complaints/tests.py` | Category with `requires_attachment` and no file; with a file; category without the flag (VR-08) | Refused; accepted; accepted |
| TC-40 | `complaints/tests.py` | Submit as a Dept Admin; submit to an inactive category | Both refused |
| TC-41 | `complaints/tests.py` | `find_duplicates()` with rooms "L 3"/"l3", another room, building, category, a closed match and a blank room (`03` §6) | Only open matches with the same category, building and normalised room; a blank room matches on building |
| TC-42 | `complaints/tests.py` | Another student presses Me too (C-03) | `Support` row, `support` history row, `updated_at` bumped; students affected = 2 |
| TC-43 | `complaints/tests.py` | Me too on own complaint, twice, as an admin, on a rejected complaint (VR-09) | All refused; one supporter |
| TC-44 | `complaints/tests.py` | `location`, `status_badge_class`, `is_overdue` per status, `can_reopen` at 7 and 8 days (`03` §5) | "NAC 512"; `badge-under-review`; overdue only for verified, in progress, reopened; reopen allowed up to 7 days |
| TC-45 | `complaints/tests.py` | `can_view_complaint()` for reporter, supporter, stranger, own-department admin, other admin, Super Admin (VR-01, VR-02) | True, True, False, True, False, True |
| TC-46 | `complaints/tests.py` | `get_complaint_for_user()` and `has_full_view()` | 404 for a stranger, another department and an unknown ID; full view for the reporter and own-department admin, not for a supporter |
| TC-47 | `complaints/tests.py` | Run the VR-07 check twice on a file, then submit it | Stored bytes equal the uploaded bytes (the check rewinds the file) |
| TC-48 | `complaints/tests.py` | Submit with two files and force an error after they are written | No complaint in the database and no new files on disk |
| TC-49 | `complaints/tests.py` | Run `seed_demo`, then again (`05` §7) | Complaints in all 9 statuses, an overdue and a reopened one, supporters; each history starts with `submitted` at `created_at`, is in time order and ends at the current status; VR-08 holds; the second run adds no complaints, files or notifications. *Sprint 3:* each notification has the time of its history row; the resolved projector complaint has a proof photo and the "reopen by" message |
| TC-50 | `complaints/tests.py` | Open S-02 step 1 with one category deactivated | Categories grouped by department (`<optgroup>`); the inactive one is missing; "Check for similar issues" |
| TC-51 | `complaints/tests.py` | Check a location with no open matches | Step 2 opens with the location as hidden fields and a Change link; nothing saved |
| TC-52 | `complaints/tests.py` | Check a location with matches: another student's, own (room "5 12" vs "512"), one already supported | Me too only on the other student's; "You reported this", "You support this"; no description or reporter name (VR-01); Continue link |
| TC-53 | `complaints/tests.py` | Submit step 2 while an open match exists | Complaint created and S-04 opens; the duplicate check is not repeated |
| TC-54 | `complaints/tests.py` | Submit with a renamed PDF, 6 files, no file for a required category, a category deactivated between the steps | Form errors (VR-07, VR-08); back to step 1 for the deactivated category; nothing saved |
| TC-55 | `complaints/tests.py` | Me too by GET, by POST, twice, on own complaint; post an unbuilt action | 405; supported and S-04 opens; "already support"; "your own complaint"; 404 |
| TC-56 | `complaints/tests.py` | Reporter opens S-04 with a public and an internal note | Description, file link and public note shown; internal note hidden; admin shown as "IT Services"; no person's name |
| TC-57 | `complaints/tests.py` | Supporter, stranger and Dept Admin open S-04 | Limited view (no description, files or reporter name; "Reporter" label); 404; 403 |
| TC-58 | `complaints/tests.py` | Open a file as reporter, supporter, stranger, signed out; open its `/media/` path | 200 with the right type and bytes; 404; 404; login redirect; 404 (NFR-03) |
| TC-59 | `complaints/tests.py` | S-03 with own, supported and someone else's complaints; status filter; search by room and tracking ID | Own and supported (labelled) only; filter and `?q=` work; another student's ID finds nothing (VR-14). Sprint 5: part of a tracking ID still lists it; the exact ID (any case) now opens S-04 (was: listed it; TC-107) |
| TC-60 | `complaints/tests.py` | S-01 with one open, one resolved and one supported complaint | Cards 1, 1, 0, 1; recent complaints; New complaint and My complaints links enabled |
| TC-61 | `complaints/tests.py` | Super Admin opens a complaint and the complaint list in `/django-admin/` (C-16, I-53) | 200; attachment shown as text; no Save or Delete button; a delete POST is refused (403) |

### Sprint 3

| ID | File | Checks | Expected |
|---|---|---|---|
| TC-62 | `accounts/tests.py` | Register without and with gender; change it on the profile (CR-13) | Default `prefer_not_to_say`; `female` stored and own avatar shown in top bar and profile; `other` → neutral avatar |
| TC-63 | `accounts/tests.py` | Super Admin opens the user list and a user in `/django-admin/` (VR-16) | 200; no gender anywhere |
| TC-64 | `complaints/tests.py` | Start review → Verify → Start work → Resolve (C-05 to C-08) | Status, priority, due date, `verified_at`, `resolved_at` set; one history row each with from/to status and note; reporter gets "UF-… is now <status>", and on resolve "UF-… was resolved. Please confirm or reopen by <date>" (`03` §4); the acting admin gets nothing |
| TC-65 | `complaints/tests.py` | Every action from every status (VR-03) | Only the `03` §2 transitions succeed; others raise an error and write nothing |
| TC-66 | `complaints/tests.py` | Other department's admin, reporter and stranger act; Super Admin acts (VR-02, C-13) | Refused (actions and notes); Super Admin allowed on any department |
| TC-67 | `complaints/tests.py` | Verify with a bad priority, no due date, today, yesterday; then tomorrow (VR-05) | Refused; accepted |
| TC-68 | `complaints/tests.py` | Reject with a blank reason, then with one; resolve with a blank note (VR-04) | Refused; rejected with the trimmed reason; reporter gets "UF-… was rejected: <reason>", a long reason shortened with "…" to 255 characters while history keeps it in full; refused |
| TC-69 | `complaints/tests.py` | Resolve with a PDF, a PDF renamed `.jpg`, an MP4, then a JPG, on a complaint with 5 evidence files (C-07) | Refused; the JPG is stored as `proof_of_fix` by the admin under `complaints/<tracking_id>/` |
| TC-70 | `complaints/tests.py` | Resolve with a photo while notifications fail | Status, `resolved_at` and history unchanged; no attachment row; no new file on disk |
| TC-71 | `complaints/tests.py` | Start work on a reopened complaint past its due date (`03` §7) | In progress; due date kept; still overdue |
| TC-72 | `complaints/tests.py` | Withdraw by another student, admin, Super Admin, then the reporter; withdraw while Under review (C-10) | Refused; withdrawn, history row, only the active department admin notified; refused |
| TC-73 | `complaints/tests.py` | Public and internal note on a Resolved complaint; blank note; note on Closed, Rejected, Withdrawn | Both stored with `is_internal`; only the public note notifies the reporter; refused |
| TC-74 | `complaints/tests.py` | `allowed_actions()` on each status, for own admin, Super Admin, other admin, student; `can_add_note()` | Enabled buttons match `03` §2; hints "Available after …", "Done", "Not available: complaint is …"; empty for others |
| TC-75 | `complaints/tests.py` | Reporter and IT admin open S-05/A-06; mark all read by GET, then POST | Own notifications only, newest first, links to S-04 (student) or A-03 (admin), unread highlighted; bell "2 unread"; opening reads nothing; GET 405; POST marks only own as read |
| TC-76 | `complaints/tests.py` | S-01 with six notifications | The 5 newest, with a link to S-05 |
| TC-77 | `complaints/tests.py` | Withdraw on S-04 as supporter, stranger, reporter (GET and POST); a complaint under review | No button and refused; 404; 405 then withdrawn with a message and no button; no button |
| TC-78 | `complaints/tests.py` | A-02 as IT admin, FAC admin, Super Admin with each filter, search and sort; as a student | Open complaints of the own department by default, most recently updated first (Sprint 6, FB-22; was: soonest due first, no due date last); `sort=due`: soonest due first, no due date last; filters, `?q=` (name, email) and `department` (Super Admin only) work; overdue row flagged; another department's ID finds nothing; student 403 |
| TC-79 | `complaints/tests.py` | A-03 for own admin, other admin, student, Super Admin; reporter with gender female | 200, 404, 403, 200; reporter card with counts, neutral avatar, no gender, disabled A-05 link; history with names, Me too grouped, internal note marked |
| TC-80 | `complaints/tests.py` | Action bar on Submitted, Under review, Closed | Start review as a plain button; forms only for enabled actions; hints; all five "Not available" and no Add note on Closed |
| TC-81 | `complaints/tests.py` | POST each action as own admin; other admin; `reassign`; GET; verify while Submitted; bad due date; blank reason; PDF proof; valid resolve with photo; internal note | Redirect to A-03 with a message; 404; 404; 405; 400 with the error shown; 400 with the form open; 400; 400; resolved with a `console:attachment` link; internal note stored |
| TC-82 | `complaints/tests.py` | Open an evidence file through `console:attachment` as own admin, Super Admin, other admin, student | 200 with the bytes and `Cache-Control: private`; 200; 404; 403 |

### Sprint 4

Existing tests whose expected values changed (CR-16): TC-49 (accepts the rating's time; also counts ratings and history on the second run), TC-65 and TC-68 (reject takes a reason code, D1), TC-79 (A-05 link enabled), TC-81 (reject reason dropdown errors); TC-55 and TC-81 keep their 404 for a new reason (rate for a supporter, reassign for a Dept Admin).

| ID | File | Checks | Expected |
|---|---|---|---|
| TC-83 | `complaints/tests.py` | Confirm by another student, an admin, the Super Admin; by the reporter 10 days after resolving; on In progress | Refused; Closed with `closed_at`, history `close`, only the department's admin gets "UF-… was closed by the student"; "Confirm fix is not possible while the complaint is In progress." |
| TC-84 | `complaints/tests.py` | Reopen with a blank reason, by another student, 8 days after resolving, on the 7th day, with a long reason, on Closed (VR-04, VR-06) | Refused; "Reopen window ended <date>."; Reopened, `reopen_count` 1, `resolved_at` kept, admin gets "UF-… was reopened by the student: <reason>" (shortened to 255 with "…"); refused |
| TC-85 | `complaints/tests.py` | Rate a Resolved complaint; by another student; 0, 6, "x" stars; 4 stars; again; a 6-star row in the database (VR-10) | Refused; Rating 4 with the comment, no history row, admin gets "UF-… was rated 4/5"; "already rated"; IntegrityError |
| TC-86 | `complaints/tests.py` | `student_actions()` on every status, after the window, once rated, for supporters and admins | Confirm and Reopen on Resolved; Reopen disabled with "Reopen window ended <date>" (D4); Rate on Closed until rated; empty otherwise |
| TC-87 | `complaints/tests.py` | S-01 with Resolved (in and after the window), Closed unrated, Closed rated, supported Resolved | Needs your action lists only the reporter's three; links to S-04; disabled Reopen with its hint; "How was the service?" |
| TC-88 | `complaints/tests.py` | S-04 buttons; GET; stranger and supporter POST; reopen blank, too late, valid; confirm after the window; rate 9, 4, again | Confirm form, reopen deadline; disabled Reopen; 405; 404; 400 with the form open; message and still Resolved; Reopened; Closed; 400; "Your rating 4 ★"; "already rated" |
| TC-89 | `complaints/tests.py` | A-03 Reject dropdown and POST; history on A-03 and S-04 | Four reasons; Rejected with `reject_reason`; "Reason: Duplicate" and the details on both pages |
| TC-90 | `complaints/tests.py` | Reassign by a Dept Admin, without reason, to the same or an inactive department, from every other status; then by the Super Admin (VR-12, D2) | Refused; Submitted in Facilities, category kept, history with both departments; reporter and new department's admin notified, old department not |
| TC-91 | `complaints/tests.py` | A-03 Reassign card for Dept Admin and Super Admin; on Verified; POST without department; valid POST | No card, 404; card without the current department; no card; 400 with the form open; moved, "From IT Services to Facilities Management" on A-03 and S-04 |
| TC-92 | `complaints/tests.py` | A-01 as IT admin, Super Admin, student | Cards 1/1/1/1/4.0; overdue, due today and today + 3 (not + 4), most supported by affected; each card's count equals the rows of the A-02 list it links to (`resolved=week` shows the closed one); Super Admin New 2; 403 |
| TC-93 | `complaints/tests.py` | A-04 as Facilities admin, Super Admin, student; search by student ID and email | Only the Facilities reporter with Facilities counts; all students with all counts; one match; 403 |
| TC-94 | `complaints/tests.py` | A-05 as Facilities admin (own and other students, an admin) and as Super Admin with a rating | Facilities history only, no buttons, no gender; 404; 404; full history, Edit/Suspend/Delete, the rating |
| TC-95 | `complaints/tests.py` | SA-02 as Dept Admin and student; as Super Admin with each filter | 403; role, department, state and search filters; rows link to A-05 or SA-03; suspended badge |
| TC-96 | `complaints/tests.py` | SA-03 create with a non-NSU, taken email, no department, mismatched and common passwords; valid; Super admin with a department; edit an admin, own account, a student | Errors (VR-13, D3); admin with the temporary password; no department; saved, password unchanged; role stays super_admin; student ID saved, role stays student |
| TC-97 | `accounts/tests.py` | State rules, deleted final, `can_manage_account()`; console Suspend while the student is signed in, then their next request to S-01, `/profile/`, `/notifications/`; Dept Admin POST, GET, unknown action, own account, delete then reactivate | Refusals; redirect to login with "Account inactive" each time, Reactivate restores; 403, 405, 404, 403; "Only suspended accounts can be reactivated." |
| TC-98 | `complaints/tests.py` | Fresh seed and a second run | UF-0003 verified Medium due today + 2 by the Facilities admin; UF-0013 rated 4; Arif suspended and refused at login; UF-0012 Under review by the IT admin; confirm/reopen/reject through the methods; Rafiq's only unread is "UF-0003 is now Verified"; overdue UF-0007, 0002, 0011, 0014; UF-0004 due today; UF-0001 reopen by today + 2; second run adds nothing |
| TC-99 | `accounts/tests.py` | `suspend()`, `reactivate()`, `soft_delete()` and `suspended_at` (Sprint 5, CR-17) | Suspend sets it to now; Reactivate clears it; Delete keeps it |
| TC-100 | `complaints/tests.py` | Fresh seed and a second run (Sprint 5) | UF-0015 Resolved, Housekeeping, resolved 14 days ago, Reopen disabled with "Reopen window ended <date>" and Confirm fix enabled (D4); Arif suspended with a `suspended_at`; a second run adds nothing and keeps Arif's `suspended_at`; every other demo account active with no `suspended_at` |
| TC-101 | `console/tests.py` | A-01 chart functions: `status_counts()`, `category_counts()`, `weekly_trend()`, `with_percent()` | Nine statuses in workflow order with zeros; categories with complaints only, most first then by name; 8 Monday-start weeks, current one last, older complaints left out; bars 100 % for the largest, columns 85 %, all 0 when empty |
| TC-102 | `console/tests.py` | SA-01 `default_period()` and `summary_cards()` with complaints inside and outside the period | First day of the month five months back to today; Total open, Overdue and Active students ignore the period; average resolution time, its count and the average rating use it (a reopened complaint keeps its `resolved_at`); "across n departments" counts departments with an open complaint |
| TC-103 | `console/tests.py` | `department_scorecard()`, `department_counts()`, `resolution_by_department()`, `monthly_trend()` | Scorecard by name with now and in-period columns, "Reopened" = reopen actions in the period, None where there is nothing; charts in By department order; one month per calendar month of the period with submitted and resolved |
| TC-104 | `console/tests.py` | `hotspots()` and `suspended_users()` | Groups by building and room ignoring case and spaces, a blank room on its own; most complaints then most recent; top 5; top category ties to the most recent; currently suspended students and admins, latest first, unknown dates last, top 5 |
| TC-105 | `console/tests.py` | Fresh seed through the report functions | The figures of mockups 01, 02 and 07, with the UF-0015 differences listed in the mockups README |
| TC-106 | `complaints/tests.py` | `visible_complaints()`, `search_complaints()`, `search_people()`, `find_complaint()` for each role (VR-14) | A student's scope is exactly `own_and_supported()`; Dept Admin own department; Super Admin all; matches on the documented fields only; exact tracking ID in any case, `None` outside the scope |
| TC-107 | `complaints/tests.py` | S-03 `?q=` with an own, a supported, another student's tracking ID (also lower case) | Redirect to S-04 (full or limited view); another student's ID: no redirect, "No complaints match" |
| TC-108 | `complaints/tests.py` | A-02 `?q=` exact tracking ID as Dept Admin (own and other department) and Super Admin; A-04 and SA-02 with an exact student ID | Redirect to A-03 for own department and for the Super Admin; other department: no redirect, no rows; A-04 and SA-02 never redirect |
| TC-109 | `complaints/tests.py` | A-01 charts as Facilities admin and Super Admin | Three chart cards with the seed numbers; Dept Admin counts own department only (VR-02); no "Sprint 5" text |
| TC-110 | `complaints/tests.py` | SA-01 as Super Admin, Dept Admin, student; with a valid, a reversed, a future and a 25-month range | 200, 403, 403; captions "now" / "in period"; card links (Total open, Overdue, Active students `?role=student&state=active`), no link on the two averages; refused ranges show an error and the default range |
| TC-111 | `complaints/tests.py` | Top bar and search tabs per role | Search form posts `q` to S-03 or A-02 and shows the current `q`; Dept Admin tabs Complaints (n) and Students (n), Super Admin also Users (n), counts as on each page; no tabs without `q`; Reports sidebar link enabled; no "Sprint 5" or `link-disabled` left; favicon linked |
| TC-112 | `complaints/tests.py` | A-03 history of a rated complaint | Last entry "Rated 4 ★" by the reporter, with the comment |
| TC-113 | `complaints/tests.py` | Top bar as the Facilities admin; search "chair" on A-04 and (Super Admin) SA-02; login page (FB-21) | Search form `topbar-left` before the `brand` and `topbar-right`; no `topbar-middle`, `topbar-tools` or `topbar-center`; Students (0) tab says "No students match “chair”. Student search looks at name, student ID and email." and SA-02 the Users text; no explanation without a search; login shows the brand only |

### Sprint 6 (CR-18)

Every chat test runs without the network: a base class sets `LLM_API_KEY` empty and makes `requests.post` fail the test if it is called; tests of the language model patch `parse_message()` or `requests.post` with fixed JSON.

| ID | File | Case | Expected |
|---|---|---|---|
| TC-114 | `assistant/tests.py` | `assistant:chat` signed out, GET, without a CSRF token | Login redirect (nothing answered); 405; 403 |
| TC-115 | `assistant/tests.py` | Pages for each role and signed out; `{"open": true}` for each role | Panel and `assistant.js` on signed-in pages only; the role's chips; no admin chips for a student |
| TC-116 | `assistant/tests.py` | help, profile, notifications per role | The role's intents; profile link; latest notifications with links, unread count; Mark all read offered only when unread |
| TC-117 | `assistant/tests.py` | Student track: own, supported, another student's, typed tracking ID | Full facts; limited view without description or names (VR-01); "I can't find that complaint"; the ID is picked up without the language model |
| TC-118 | `assistant/tests.py` | Student my_complaints (with a status) and search | Rows and counts equal S-03 for the same parameters; at most 5 rows with "Showing 5 of n" and the S-03 link |
| TC-119 | `assistant/tests.py` | attention and queue as the Facilities admin and the Super Admin | Numbers equal A-01 and A-02 (`queue_rows()`), own department only (VR-02) |
| TC-120 | `assistant/tests.py` | show_complaint: own department, other department (Dept Admin), Super Admin | Facts and enabled actions as chips, disabled ones with the page's hint; "I can't find that complaint"; any department |
| TC-121 | `assistant/tests.py` | report (each name, default and given period) as the Super Admin; as a Dept Admin and a student | Figures equal SA-01 with the rule stated ("5.8 days (5 resolved in period, including reopened)") and the SA-01 link with the same period; refused for the others |
| TC-122 | `assistant/tests.py` | find_user and student_record | Rows equal SA-02 (`user_rows()`); A-05 link inside the scope only; "I can't find that person" outside it |
| TC-123 | `assistant/tests.py` | `parse_message()` with `requests.post` patched: good JSON, HTTP 400 on `response_format`, timeout, bad JSON, missing settings | The dict; one retry without `response_format`; `None`; `None`; `None` without a call |
| TC-124 | `assistant/tests.py` | What reaches the language model | Only the typed text, the role's intents and the menu lists; no complaint description, no names from the database, no password |
| TC-125 | `assistant/tests.py` | Field checks on the model's reply: a student asking to verify, an inactive category, an unknown building, a past due date | Refused with a plain reply; nothing stored |
| TC-126 | `assistant/tests.py` | Slot filling without the language model; a typed choice that matches no choice; Cancel | Each missing field asked in turn; asked again with the chips; state cleared |
| TC-127 | `assistant/tests.py` | Language model off or failing | "I didn't catch that. Pick one:" with the chips |
| TC-128 | `assistant/tests.py` | new_complaint with and without duplicate matches | Matches with VR-01 fields and a Me too card or labels; the card posts to `student:complaint_new` with the `ComplaintForm` field names, location hidden, multipart |
| TC-129 | `assistant/tests.py` | Student cards withdraw, confirm, reopen, rate; a disabled action | URL and field names of the S-04 forms; the page's hint instead of a card |
| TC-130 | `assistant/tests.py` | Admin cards start_review, verify, reject, start_work, resolve, note; Dept Admin on another department | URL and field names of the A-03 forms; refused |
| TC-131 | `assistant/tests.py` | Super Admin cards reassign, suspend, reactivate; own account; a Dept Admin asking to reassign; a student record and Find a user without the model (I-115) | `ReassignForm` and `console:user_state`; refused; refused; no delete card anywhere; Suspend or Reactivate as a chip for one account that fits, none for several matches or a Dept Admin |
| TC-132 | `assistant/tests.py` | Posting each card's form to its URL | The same history rows, rating or account change as the page buttons |
| TC-133 | `assistant/tests.py` | ✓ Done after a card post; after a failed post; logout | Shown once, then gone; not shown; session keys gone |
| TC-134 | `assistant/tests.py` | A waiting choice typed loosely, model on (patched) and off | One `parse_field()` call with only the field and its choices; a valid answer fills the field, an invalid or empty one asks again with chips; with the model off no call |
| TC-135 | `assistant/tests.py` | explain: a topic picked (chip or model), an unknown topic, fix_time per role | The fixed text and link; the topics as chips; the SA-01 link for the Super Admin only |
| TC-136 | `assistant/tests.py` | A student types "verify UF-0006" with the model faked to answer `none`; "verify UF-0006 with high priority" faked as `confirm`; "please confirm the fix, I verified it works" faked as `confirm`; an unrelated message answered `none`; the system prompt (I-116) | "That isn't something you can do here." with the chips, no card, no "confirm" opener (both verify messages); the normal Confirm fix card; the chips fallback; the prompt tells the model to answer `none` |
| TC-137 | `assistant/tests.py` | "✓ Done" after Start review, Verify, Start work and Mark resolved (IT admin); after a new complaint and Confirm fix (student); after Reassign (Super Admin); after Suspend (FB-22) | The complaint's next enabled actions as chips, the first "Next: <label>", Add note, then Menu; Track <ID>; Rate <ID>; Open <ID>; "What next?" and the role's chips |
| TC-138 | `assistant/tests.py` | A page after a card's post, an ordinary page, a page after a failed post (FB-22) | The panel rendered open with `data-chat-auto-open` only when a "✓ Done" line is waiting; otherwise `hidden` |
| TC-139 | `assistant/tests.py` | Needs attention, Queue (admin); My complaints, Search (student); tapping a row's Open chip (FB-22) | Each row has an Open chip with its tracking ID (`show_complaint` or `track`); tapping it gives the complaint's answer |
| TC-140 | `assistant/tests.py` | The chat's queue with no sort and with `due` (FB-22) | Rows equal A-02's: most recently updated first by default; soonest due first for `due` |
| TC-141 | `assistant/tests.py` | Reopening the panel after several answers (FB-22) | Only the latest assistant message has chips; older ones none; a pending card still shown with its form |
| TC-142 | `assistant/tests.py` | While a question waits: a bare tracking ID, a chip label ("Queue", "Find a user"), the Menu chip; a tracking ID as the answer to a tracking ID question (FB-22) | The waiting request is dropped and the new one answered; Menu shows the role's chips; the ID fills the field |

## 4. Manual Checklist (each sprint)

Run `python manage.py seed_demo` and `python manage.py runserver`, then for each demo role (student, Dept Admin, Super Admin):

1. Log in on the matching tab; the correct home page opens. Log in on the wrong tab; the message names the right tab (VR-15).
   Keyboard only: Tab reaches the login type tabs, arrow keys switch them, the focused tab has an outline.
2. Every sidebar link opens without an error (from Sprint 5 no link is disabled).
3. Opening another role's page gives 403.
4. Profile: save name and phone; change password; log out.
5. Top bar (FB-21): search on the left, NSU logo and UniFix wordmark exactly centred as one unit, bell, user menu and Log out on the right; signed-out pages show the centred brand only. Check at 1920, 1440, 1280, 1024, 1000, 999, 900, 640, 639, 414, 375 and 320 px as `fac.admin` (longest role line), the Super Admin and `sakib.hossain`, at rest and with the search focused: the brand stays centred, nothing overlaps or is clipped, no sideways scroll. Steps: from 1200 px the full bell and role line; 1000–1199 px bell icon, name only; 640–999 px search icon (widens on focus), avatar only; below 640 px brand on row 1, search and tools on row 2.
6. Repeat at phone width (375 px): no horizontal page scroll, search shows as an icon, sidebar scrolls sideways.
7. Error pages: open another role's page (403) and a missing URL (404). The 404 page only shows with `DEBUG=False`; run `python manage.py runserver --insecure` so the CSS still loads, then set `DEBUG=True` again.
8. Super Admin only: `/django-admin/` opens and lists users, departments and categories (and, from Sprint 2, read-only complaints and notifications).

From Sprint 2, as a student (`rafiq.hasan@northsouth.edu`):

9. S-01 cards and recent complaints match the seed; New complaint and My complaints are enabled in the sidebar.
10. S-02: Projector & AV, NAC, 512 → a match with Me too; Air conditioning, SAC, 304 → "You reported this". Continue → step 2 shows the location read-only with Change. A PDF renamed `.jpg` is refused with the text kept; a valid file submits and opens S-04.
11. Me too on a match → the limited view (no description, files or names; "Reporter" and department labels).
12. S-03: status filter and search by tracking ID, title or room.
13. Open another student's complaint by URL (e.g. `UF-0008`) → 404. Open a file's `/media/...` path → 404.
14. Repeat 9–12 at 375 px: no sideways page scroll; tables scroll inside their cards.

From Sprint 3 (fresh database, `seed_demo`):

15. Every page: navy top bar and sidebar, NSU logo on a white tile, white wordmark, light blue-grey subtitle; gold only on the active login tab underline and the unread dot (CR-14).
16. Profile: set gender to Female, save; the own avatar changes in the top bar and on the profile. As an admin, the same student's reporter card on A-03 shows the neutral avatar and no gender (VR-16).
17. As `it.admin@northsouth.edu`: A-02 shows only IT complaints, open by default, soonest due first; try each filter, `?q=` with a student name, sort by Last updated. As `fac.admin@northsouth.edu`, Overdue only shows UF-0002 and UF-0007 with flagged rows.
18. A-03 on UF-0006 (Submitted): only Start review is enabled; the others show "Available after …". Press it; the page shows Under review and Verify/Reject open their forms. Verify with today's date: the form stays open with "The due date must be later than today." Verify with tomorrow, Start work, Mark resolved with a JPG: proof photo shown; the student sees "UF-0006 was resolved. Please confirm or reopen by <date>".
19. Reject on an Under review complaint with a long reason: the student's notification ends with "…"; the history keeps the full reason.
20. Add note, public and internal: the student sees only the public one (timeline and a notification); the internal one is marked "Internal" on A-03.
21. As the reporter of a Submitted complaint: Withdraw → confirmation → Withdraw complaint; the department admin gets "UF-… was withdrawn by the student". The button is gone once withdrawn and never shown on other statuses.
22. Bell: the number matches the unread notifications; Mark all as read clears it and hides the dot. Notifications link to S-04 for students and A-03 for admins.
23. The Super Admin can act on any department's complaint; another department's admin gets 404 on A-03 and on its files (`console:attachment`).
24. Repeat 17, 18 and 22 at 375 px: no sideways page scroll; the open action form fits the screen.

From Sprint 4 (fresh database, `seed_demo`):

25. As Rafiq: S-01 shows UF-0001 with Confirm fix and Reopen ("Confirm or reopen by <today + 2>") and UF-0005 with Rate; the bell shows 1. On UF-0001, Reopen without a reason keeps the form open with an error; with a reason it becomes Reopened and the IT admin gets "UF-0001 was reopened by the student: …".
26. **Reopen window ended (D4):** from Sprint 5 the seed has one: log in as Sakib Hossain (`sakib.hossain@northsouth.edu`). S-01 and S-04 for UF-0015 show Confirm fix and a disabled Reopen with "Reopen window ended <date>". Confirm fix still closes it; reset with `seed_demo` on a fresh database afterwards.
27. On UF-0005: Rate 4 stars with a comment; the Rate button is replaced by "Your rating"; the Facilities admin's bell goes up by one.
28. As `fac.admin@northsouth.edu`: A-01 shows 0 / 1 / 2 / 0 / 4.0; every card opens an A-02 list with exactly that many rows (Resolved this week: `?status=all&resolved=week`). Students shows Ayesha, Rafiq and Zubair only; Rafiq's record shows Facilities complaints only, no buttons; Arif's record gives 404.
29. As `it.admin@northsouth.edu` on UF-0012: Reject → the reason dropdown; Other without details is refused; Duplicate with details rejects it, and the student sees "UF-0012 was rejected: Duplicate: …".
30. As the Super Admin: A-01 shows 2 / 2 / 4 / 1 / 4.0. On UF-0010 Reassign to IT Services with a reason: it is Submitted in IT, the student and the IT admin are notified. Users: filter by role, department and state; Arif is Suspended. Add admin with a temporary password, then log in as that admin on the Staff tab. Suspend a student who is signed in in another browser: their next click goes to the login page with "Account inactive". Your own account has no Suspend or Delete button and its role cannot be changed.
31. Repeat 25, 28 and 30 at 375 px: no sideways page scroll; tables scroll inside their cards.

From Sprint 5 (fresh database, `seed_demo` run twice: the second run reports 0 new complaints and 0 new Sprint 4 steps):

32. As `fac.admin@northsouth.edu`: A-01 shows three charts under the tables: By status (Verified 1, In progress 1, Closed 2, Reopened 1, the rest 0), By category (Electrical 2, then Air conditioning, Furniture, Plumbing 1), Weekly trend (8 weeks, the numbers above the columns). No "Sprint 5" text anywhere.
33. Top-bar search "Rafiq": "Search results for “Rafiq”", tabs Complaints (2) and Students (1); each tab shows that many rows. Search `uf-0003`: A-03 opens. Search `UF-0001` (IT): no rows (VR-02).
34. As the Super Admin: Reports in the sidebar opens SA-01: Total open 9 ("now · across 3 departments"), Overdue 4, Average resolution time 5.8 days ("5 resolved in period"), Average rating 4.0, Active students 9 ("now · 1 suspended"); Arif Mahmud under Recently suspended users. From after To, To in the future and a range over 24 months each show an error and the last 6 months. Search "admin": three tabs, Users (5).
35. As the Super Admin on A-03 UF-0013: the history ends with "Rated 4 ★" by Zubair Ahmed and the comment.
36. As Sakib Hossain: S-01 Awaiting 1 with UF-0015 (item 26); search `uf-0002` (supported) opens its limited S-04; search `UF-0001` finds nothing.
37. Top bar at 1000, 900, 700 and 640 px: one row, search and bell as icons, no overlap with the wordmark; focusing the search widens it. Below 640 px the tools move to a second row.
38. Repeat 32, 34 and 36 at 375 px: no sideways page scroll; charts fit their cards; stat cards two per row.

From Sprint 6 (fresh database, `seed_demo` run twice), first with `LLM_API_KEY` empty, then with a language model set up (README, "Chat assistant"):

39. Every signed-in page has **Ask UniFix** at the bottom right; signed-out pages have none. Open it: "Hi <name>. What can I help you with?" and the role's chips. At 640 px and up the panel is the 380 px box (check 700, 900, 1280 px); at 375 px it is a full-width bottom sheet. Close and Esc close it.
40. As Rafiq: Track a complaint → UF-0003 (full facts and the S-04 link); My complaints (5 rows, "Showing 5 of n", the link opens S-03); What can I ask? → Explain a rule → Reopen window (the fixed text). A typed message with no model gives "I didn't catch that. Pick one:".
41. As Zubair: New complaint → Air conditioning, SAC, 304 → UF-0002 with Me too. As Rafiq: New complaint → Lab computers, NAC, 701 → the card; fill in title and description, Submit: S-04 opens with the page's message; reopen the chat: "✓ Done: UF-… submitted and sent to IT Services." once, gone on the next page.
42. As Rafiq on UF-0001 (Resolved): Reopen → a reason → the card says "You can reopen until <date>"; Cancel removes it. As Sakib Hossain, Reopen UF-0015 gives "Reopen window ended <date>" and no card (D4).
43. As `it.admin@northsouth.edu`: Needs attention equals A-01; Open a complaint → UF-0012 → Verify → High → In 3 days → Verify: A-03 shows Verified; ✓ Done once. Typing a due date of today is refused with the VerifyForm message (VR-05). UF-0003 (Facilities) gives "I can't find that complaint" (VR-02).
44. As the Super Admin: Reports → Overview shows the SA-01 figures with "5.8 days (5 resolved in period, including reopened)" and "Open Reports with this period" opens SA-01 with the same dates. Student record → "priya" → Suspend → the card → Suspend: A-05 shows Suspended; ✓ Done. Your own account gives "You can't change your own account here."; there is no Delete in the chat.
45. With a model set up: "the projector in NAC 512 is not working" starts a new complaint with Projector & AV, NAC, 512; "verify UF-0006 high priority due in 3 days" (IT admin) shows the Verify card; answering "Which priority?" with "pretty urgent" is read once and checked, or asked again. Stop the service (or set a wrong key): the fallback and chips appear, and the server log has only the error type.
46. Repeat 40, 43 and 44 at 375 px: the bottom sheet scrolls, cards fit, no sideways page scroll.
47. FB-22, by tapping only: as `it.admin@northsouth.edu`, Open a complaint → UF-0006 → Start review → the card's button: A-03 opens with the panel open on "✓ Done" and "Next: Verify" first; tap it, pick High and In 3 days, Verify; then Next: Start work, then Next: Mark resolved (type a note). As Rafiq, submit a new complaint: S-04 opens with the panel open and **Track UF-…**. As the Super Admin, Reports → (Which report?) type `UF-0010`: the report question is dropped and UF-0010 opens. Reload any page: the panel stays closed. A-02 lists the most recently updated complaint first. Repeat at 375 px.

## 5. Planned for Later Sprints

| Sprint | Rules to cover |
|---|---|
| 2 | VR-01 (limited view, role/department actor names, 404 for others, private files), VR-07 (type, content match, 15 MB, 5 files), VR-08, VR-09 (own, twice, not open), duplicate rule and two-step S-02 (`03` §6), C-04 routing, `submit()` history and notifications, `can_view_complaint()`, S-01 and S-03 lists and filters, Sprint 2 seed data. Test cases TC-36 onwards are added here with the code. |
| 3 | VR-02, VR-03, VR-04 (reject reason, resolve note), VR-05, VR-16; workflow methods and their history and notifications (`03` §4), `allowed_actions(user)`, A-02 filters and search, A-03 action bar, console files, notifications list and bell, S-04 Withdraw, seed on the real methods. Test cases TC-62 onwards are added here with the code. |
| 4 | VR-04 (reopen reason), VR-06, VR-10, VR-12, VR-13 (SA-03), VR-14 (A-04/A-05 scope). Done: TC-83 to TC-98 |
| 5 | VR-14 (top-bar search), SA-01 reports, A-01 charts, `suspended_at`, seed UF-0015 (D4), A-03 Rated entry: TC-99 to TC-113 (CR-17; TC-113 from FB-21), written in Sprint 5 |
| 6 | C-19 chat assistant through the existing rules (VR-01 to VR-14), NFR-03 (what the language model sees): TC-114 to TC-142 (CR-18; TC-136 from I-116, TC-137 to TC-142 from FB-22), written in Sprint 6 |
