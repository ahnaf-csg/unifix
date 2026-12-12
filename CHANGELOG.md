# Changelog

Format: [Keep a Changelog](https://keepachangelog.com). Versions match Git tags. Reasons for changes are in `docs/08_iteration_log.md`.

## [Unreleased]
### Added
- Sprint 6: the chat assistant (C-19, CH-01, US-29 to US-31), app `assistant` with one view `assistant:chat` (POST, signed in, JSON). "Ask UniFix" on every signed-in page: a 380 px panel from 640 px up, a bottom sheet below 640 px; the role's chips; the conversation kept in the session only (no models, no migrations).
- Read answers from the pages' own functions: track, my complaints, search, notifications, profile, help (students); needs attention, queue, open a complaint, student record (admins); reports with each SA-01 figure's rule and period, find a user (Super Admin). At most 5 rows, then a link to the page with the same filters.
- Confirm cards: the page's own form, pre-filled, same field names, posting to the existing URL. New complaint after the duplicate check (Me too or the S-02 labels), withdraw, confirm, reopen, rate, Mark all as read; start review, verify, reject, start work, resolve, add note; reassign, suspend, reactivate. A disabled action gives the page's hint. No delete card. After the post, "✓ Done: …" once in the chat.
- `explain`: eight fixed explanations (reopen window, who sees my complaint, Me too, overdue, statuses, how long a fix takes, what admins can do, what the chat can and can't do), with links.
- Optional language model (`assistant/llm.py`, Groq, Gemini or Ollama via `LLM_BASE_URL`, `LLM_API_KEY`, `LLM_MODEL`): it only reads a typed message into an intent and fields, every field is checked again, a 400 is retried once without `response_format`, and any failure falls back to the chips. `parse_field()` reads a loosely typed answer to a waiting choice. Fixed openers and questions.
- Tests TC-114 to TC-136 (25 tests in `assistant/tests.py`, 142 in total); none uses the network.
- I-116 (from the live check): the model may answer intent `none`; a typed request that names another role's action (`other_role_intent()`) gets "That isn't something you can do here."; a typed request's opener only after its intent and fields pass the checks; when the model picks one of the role's own intents, the refusal is given only if the text names another role's action and none of the picked intent's words (`intent_words()`) (TC-136).
- FB-22 (Ahnaf's browser review, I-117): after "✓ Done" the complaint's next enabled actions as chips ("Next: <label>" first), Add note, Reassign for the Super Admin, then Menu; Track <ID> after a new complaint, Rate <ID> after Confirm fix, Open <ID> after a reassign. The panel opens by itself only when a ✓ Done line is waiting (`assistant/context_processors.py`, `chat_panel`). Open chips on Needs attention, Queue, My complaints and Search rows. Only the latest assistant message keeps live chips when the panel reopens. While a question waits, a typed tracking ID or chip label starts that request; a Menu chip beside Cancel. Tests TC-137 to TC-142 (148 in total). CH-01 screenshots retaken, `chat/20` and `21` added.
- Live check with Groq `openai/gpt-oss-20b`, 8 sentences per role, recorded in `08` Iteration 6. Keep in view (`07`): a search for "wifi" does not find "Wi-Fi".
- Docs, Sprint 6 handover: walkthrough `docs/walkthroughs/sprint-6.md`; CH-01 screenshots `docs/screenshots/chat/01` to `19`; screenshots and mockups READMEs; README "Chat assistant" setup for Groq, Gemini and Ollama; `08` Iteration 6; `10` Sprint 6 checklist; `11` US-29 to US-31 built (S6); I-115 (Suspend and Reactivate chips) in `04`, `05`, `09`, `10`.
### Changed
- A-02 and the chat's queue sort by Last updated (most recent first) by default; Due date stays a choice; the A-01 Overdue and Due in next 3 days tables keep their due-date order (FB-22; `07` Oct 2026 decision and Q4 amended; TC-78 updated). A-02 screenshots `admin/08`, `09`, `19`, `23`, `35` retaken.
- Functions moved unchanged so the pages and the chat share them: `queue_rows()` and `user_rows()` (own functions in `console/views.py`), `due_soon()` and `most_supported()` (`console/reports.py`), `student_scope()` (`accounts/permissions.py`).
- Docs, Sprint 6 additions after the halfway checkpoint (CR-18): 640 px panel rule, `parse_field()`, the `explain` intent, openers (`03` §8, `04` CH-01, `05` §2 and §8, `07`, `10` TC-134 and TC-135).
- Docs, Sprint 6 doc-first (CR-18, FB-20): C-19 chat assistant in `02` (permissions row, OP-02 moved, OP-03 covered, NFR-03 line); chat flow `03` §8; CH-01 in `04`; `05` §8 intents, request and reply, session keys, settings, `assistant:chat`, chat classes, and the functions moved for reuse (`queue_rows()`, `user_rows()`, `student_scope()`, `due_soon()`, `most_supported()`); UC-24 and the architecture line in `06`; principles, decisions, ownership #15 and #16 and Update 3 = `v1.0` in `07`; CR-18 accepted, CR-17 done, `v0.6-sprint5` done in `08`; I-107 to I-114 in `09`; TC-114 to TC-133 planned in `10`; US-29 to US-31 and version labels in `11`; `verify_docs.py` (C-19 defined, CH screens); CLAUDE.md line for C-19; `requests` pinned in `requirements.txt`; `LLM_BASE_URL`, `LLM_API_KEY`, `LLM_MODEL` placeholders in `.env.example`.

## [0.6-sprint5] - 2026-12
### Added
- Sprint 5: `User.suspended_at` (migration `accounts/0003`), set by Suspend, cleared by Reactivate, kept by Delete. Report functions in `console/reports.py` (A-01 charts and SA-01), search functions in `complaints/search.py`, complaint scopes `own_and_supported()` and `visible_complaints()` in `accounts/permissions.py` (C-14, C-18, CR-17).
- A-01 charts By status, By category and Weekly trend, plain CSS with the numbers printed (`console/chart_bars.html`, `console/chart_columns.html`).
- SA-01 Reports (`console:reports`): five cards captioned "now" or "in period", department scorecard, hotspot locations, recently suspended users, three charts, From/To filter with "Last 6 months" (`ReportPeriodForm`); Reports enabled in the Super Admin sidebar.
- Top-bar search (C-18): a GET form to S-03 (students) or A-02 (admins); an exact tracking ID the user may see opens the complaint; admin results tabs Complaints, Students and (Super Admin) Users with counts (`console/search_tabs.html`, `search_tabs()`).
- Seed: UF-0015, a Resolved complaint past its reopen window (D4); Arif Mahmud stays suspended on a second run, so his `suspended_at` does not change.
- A-03 history ends with "Rated <n> ★" and the comment for a rated complaint; favicon `static/img/favicon.svg`.
- Tests TC-99 to TC-113 (117 in total).
- FB-21: an empty Students or Users search tab says what search looks at (name, student ID and email).
### Changed
- Top bar (FB-19): from 640 to 1000 px it stays on one row; search shows as its icon and widens while focused (CSS `:focus-within`), the bell as an icon with the number.
- Spacing (FB-13): on phones less space under page titles and stat cards two per row; more room between A-03 action buttons.
- S-03 search with an exact tracking ID opens S-04 (TC-59 updated).
- Top bar (FB-21): search moves into the empty left zone; the brand stays exactly centred (equal side columns `minmax(0, 1fr)`); bell, user menu and Log out have the right zone. Width steps measured with the longest role line: from 1200 px everything in full; 1000–1199 px search up to 320 px, bell icon and number, name without role; 640–999 px search icon that widens on focus, avatar only; below 640 px brand on row 1, search and tools on row 2. The role line ends in "…" rather than push anything. Fixes the search sliding under the bell at about 1000–1900 px. (A brand-left layout was tried and rejected in review.)
- A-01 and SA-01 column charts: labels wrap onto two lines in narrow cards instead of running into each other (seen at 1024 px).
- Docs, Sprint 5 handover: walkthrough `docs/walkthroughs/sprint-5.md`; mockups README (A-01, SA-01 and search rows now Real, UF-0015, Sprint 5 differences); screenshots README; `02` §4 resolution-time rule; `05` `search_tabs()`; `07` build decisions; `08` Iteration 5; `10` §3 TC-59, §4 Sprint 5 checklist; `11` statuses.
- Docs, Sprint 5 doc-first (CR-17, FB-13, FB-19, FB-20): A-01 chart definitions and the SA-01 period rule ("now" vs "in period") in `02` §4; `User.suspended_at` (`03` §4, `05` §3, ER diagram); search rules, admin results tabs and the exact tracking ID jump on complaint lists in `04`; SA-01 written out; report functions (`console/reports.py`), search functions (`complaints/search.py`) and scopes (`accounts/permissions.py`) named in `05`; chart classes `chart-bar` and `chart-col`; seed UF-0015 (D4); FB-19 top bar; "Rated" history entry; favicon; `link-disabled` retired; decisions, ownership register (#1–#14), three-update plan, OP-10/OP-11 not picked and the chat assistant plan (C-19, CR-18, Sprint 6) in `07`; FB-20, CR-17, CR-18 and version rows in `08`; I-88 to I-106 in `09` (R-01–R-36 superseded); TC-99 to TC-112 planned in `10`; `11` status line, US-17 and three updates; Sprint 6 row in `01`; `verify_docs.py` lists planned IDs separately.
### Removed
- "Coming in Sprint 5" and "Search arrives in Sprint 5" labels, the disabled sidebar link rules and `link-disabled`.

## [0.5-sprint4] - 2026-11
### Added
- Sprint 4: `Complaint.reject_reason` (Duplicate, Invalid, Out of scope, Other) and `Rating` (migration `complaints/0003`). New methods `confirm()`, `reopen()` (7-day window, reason), `rate()` (once, 1–5, reporter, Closed) and `reassign()` (Super Admin, Submitted/Under review, category kept); `reject(actor, reason, details)`; `reopen_deadline`, `student_actions()`; notifications for Confirm, Reopen, Reassign and Rate (C-09, C-13, C-17, FB-17).
- S-01 "Needs your action" with Confirm fix, Reopen and Rate; S-04 Confirm fix, Reopen form with the deadline, a disabled Reopen with "Reopen window ended <date>" after 7 days (D4), Rate form and "Your rating".
- A-01 cards (New, In progress, Overdue, Resolved this week, Average rating) and tables (Overdue, Due in next 3 days, Most supported); A-02 `resolved=week` filter, so each card's count equals the rows it opens (C-14).
- A-03 reject reason dropdown with details, Reassign card for the Super Admin, history lines for the reason and the departments, "View student record" link.
- A-04 Students and A-05 Student detail (Dept Admin: own department, read-only); SA-02 Users with filters; SA-03 Add admin with a temporary password and Edit; Suspend / Reactivate / Delete with confirmation; nobody can change their own account's state or role (C-12, VR-11, VR-12, VR-13).
- 19 tests (TC-83 to TC-98); 101 in total. Sprint 4 screenshots; `docs/walkthroughs/sprint-4.md`.

### Changed
- `seed_demo` runs confirm and reopen through the real methods, places the original timeline `TIMELINE_OFFSET_DAYS` (4) days back and adds the four mockup steps (UF-0003 verified, UF-0013 rated, Arif suspended, UF-0012 under review), so a fresh seed matches the final mockups.
- Account state methods check the starting state; deleted accounts are final in the console.
- Sidebar: Students and Users enabled, Reports in Sprint 5; top-bar search says Sprint 5.
- `CONTRIBUTING.md`: the merge chain runs the tests before and after the merge and pushes `main` and the tag by name; only Ahnaf runs it.
- Docs, Sprint 4 handover: `10` TC-83 to TC-98 and manual checklist items 25–31; `08` Iteration 4; `11` story statuses; screenshots index; mockup README links to the Sprint 4 screenshots.
- Docs, Sprint 4 doc-first (CR-16, FB-17, FB-19): `Complaint.reject_reason` and the reason list with optional details (D1); reassign keeps the category (D2); SA-03 temporary password (D3); Confirm fix at any time and Reopen disabled after 7 days (D4); messages for Confirm, Reopen, Reassign and Rate; Reactivate row; `student_actions()`, `reopen_deadline`, `can_manage_account()` and account state rules; A-01 definitions and the A-02 `resolved=week` filter; A-04/A-05 scope; SA-02/SA-03 fields; VR-13 for every account created in the app; account state badges and Sprint 4 classes; seed offset and additions; C-10 and C-17 no longer kept in view; I-69 to I-87; tag and old-version rules in `CLAUDE.md` and `CONTRIBUTING.md`; ER diagram shows `reject_reason`.

## [0.4-sprint3] - 2026-10
### Added
- Sprint 3: optional gender at registration and on the profile with three SVG avatars; gender is only ever seen by its owner, everyone else sees the neutral avatar (CR-13, VR-16; migration `accounts/0002`).
- Workflow methods on `Complaint`: `start_review`, `verify` (priority, future due date), `reject` (reason), `start_work`, `resolve` (note, optional proof photo, file removed if it fails), `withdraw`, `add_note` (public or internal; also on Resolved). Each checks who acts (VR-02) and the transition (VR-03), and writes history and notifications in one transaction. `allowed_actions(user)` with disabled-button hints, `can_add_note()`, `User.can_act_on_complaint()`.
- Admin console: A-02 queue (own department, all for the Super Admin) with status, category, priority, overdue and department filters, search and sort; A-03 detail with the five action buttons, inline `<details>` forms, Add note, reporter card and full history; `console:attachment`.
- Notifications: S-05/A-06 list with Mark all as read, bell with unread count on every page, latest notifications on S-01 (C-11). Reject and Resolved messages carry the reason and the "reopen by" date.
- S-04 Withdraw with a confirmation (C-10).
- 21 tests (TC-62 to TC-82); 82 in total. Screenshots retaken; `docs/walkthroughs/sprint-3.md`.

### Changed
- NSU Navy top bar and sidebar with white text, logo on a white tile, gold as a small accent (CR-14).
- `seed_demo` runs every step through the real methods with the clock set to the step's time; the resolved projector complaint has a proof photo. Confirm and reopen remain direct writes until Sprint 4.
- Complaint files are sent by one shared helper, `send_attachment()`, for both `student:attachment` and `console:attachment`.
- Docs, Sprint 3 build: notification messages in `03` §4; OP-11 (email copies, FB-18); FB-17 (Reject reason dropdown) as a Sprint 4 idea; manual checklist items 15–24.
- Docs, Sprint 3 doc-first (CR-13, CR-14, FB-15, FB-16): optional gender and avatars with VR-16; NSU Navy chrome and new design tokens; Sprint 3 decisions in `07`; withdraw notifies department admins; notes allowed on Resolved; `console:attachment`; `allowed_actions(user)` as a method; login protection kept in view; fixes I-54 to I-64; ER diagram shows `gender`.

## [0.3-sprint2] - 2026-10
### Added
- Sprint 2: `Complaint`, `Attachment`, `ComplaintUpdate`, `Support` (migration `complaints/0002`) and `notifications.Notification` (`notifications/0001`).
- Complaint submission with up to 5 evidence files (C-02): `Complaint.submit()` routes to the category's department (C-04), writes history and notifies that department's admins, checks every file before writing any, and removes written files if it fails. Tracking IDs `UF-0001`.
- File checks (VR-07): type detected from the file's content with `filetype`, matched to the extension; 15 MB per file; 5 files. Categories that require a file (VR-08).
- Two-step New complaint page (S-02): category and location → duplicate check (`find_duplicates()`) → details and files; "Me too" (`support()`, VR-09); own and supported matches labelled.
- Student pages S-01 Home (cards, needs your action, recent complaints), S-03 My complaints (status filter and search), S-04 Complaint detail (full view for the reporter, limited view for supporters, public timeline naming roles and departments, VR-01); `partials/status_badge.html`.
- `User.can_view_complaint()`, `get_complaint_for_user()` (404 for complaints a user may not see) and `has_full_view()`.
- Private files (NFR-03): served only by `student:attachment` after a permission check; no `/media/` route; random file names on disk.
- Read-only complaints and notifications in the Django admin.
- `seed_demo`: 14 complaints in every status with history, supporters, notes, notifications and generated sample files, dated relative to today.
- 26 tests (TC-36 to TC-61); 61 in total. `docs/walkthroughs/sprint-2.md` and screenshots.

### Changed
- Docs (CR-12): Sprint 2 pre-build fixes I-36 to I-52. S-02 becomes a two-step form (category and location → duplicate check → details and files); VR-01 lists the limited-view fields and student pages name actors by role or department; VR-07 allows at most 5 files; VR-09 allows supporting open complaints only; files are served only through `student:attachment` (NFR-03); `Complaint.submit()`, `location` and `status_badge_class` added to `05`; Sprint 2 seed plan; decisions in `07`.
- Docs: retrospectives are recorded in `08` iteration entries; `08` Iteration 1 test count and `v0.2-sprint1` date corrected; README status.

### Fixed
- Opening a complaint in the Django admin no longer crashes: all inline fields are read-only, and complaints cannot be deleted there (I-53, TC-61).

## [0.2-sprint1] - 2026-10
### Added
- Sprint 1: Django 5.2 project with apps `accounts`, `complaints`, `notifications`, `console`; settings from `.env`; pinned `requirements.txt`.
- Custom `accounts.User` with email login, roles, department and account state (C-01); `Department` and `Category` in the Django admin at `/django-admin/` (C-16).
- Login, logout and student registration with role-based redirect; suspended and deleted accounts blocked with "Account inactive" (VR-11); `@northsouth.edu` emails only (VR-13).
- Profile with password change (C-15).
- `base.html` with top bar and role sidebars, responsive `static/css/unifix.css`, placeholder S-01 and A-01 pages.
- `seed_demo` command: departments, categories and demo accounts.
- 25 automated tests (TC-01 to TC-25), `docs/10_test_plan.md`, `docs/walkthroughs/sprint-1.md`.

- Sprint 1 review (FB-10, FB-11): Student and Staff login tabs, and a login on the wrong tab is refused (CR-10, VR-15); three-zone top bar with the NSU logo, centred UniFix wordmark and tools on the right (CR-11).
- Friendly `403.html` and `404.html` pages with a link home (I-34).
- 10 more tests (TC-26 to TC-35); 35 in total.

### Changed
- `docs/verify_docs.py` also checks `10_test_plan.md`.
- Tests use a fast password hasher; the suite runs in under a second instead of about 50 s (I-33).
- `.claude/` is ignored by Git (I-32).
- CR-11 amended: the NSU logo sits beside the UniFix wordmark in the centre (replacing the "U" square); the left zone is empty.
- The login email field renders as `type="email"`.

### Fixed
- After a failed profile save, the top bar no longer shows the unsaved name (I-31).
- Docs v0.1.4 (CR-09): Sprint 1 pre-build fixes from a documentation review: C-15 moved to Sprint 1 and C-10 to Sprint 3; User model details (email-only login, `student_id` NULL when empty, Django admin access for Super Admin, "Account inactive" message); names for the permission module, seed command and template partials; full CSS token and class list; Students link for Super Admin; room-only `room` field; ER diagram footnote; version tag scheme.

## [0.1.3-planning] - 2026-10
### Added
- Planning documentation set: plan, requirements, workflow, screens, data dictionary, diagram blueprint, decision log, iteration log, verification report.
- System workflow diagram, ER diagram, four sample screen mockups and draft stylesheet.
- `CLAUDE.md`, `CONTRIBUTING.md`, pull request template.
