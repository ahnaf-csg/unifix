# 08. Iteration Log

Tracks feedback and the changes it causes, iteration by iteration, so each phase can be compared with the last and nothing is lost when the plan changes.

## 1. How It Works

1. **Every piece of feedback gets an ID** (`FB-xx`): from the instructor, a teammate, testing or a demo.
2. **Each accepted change becomes a change request** (`CR-xx`) linked to the feedback and to the IDs it affects (C-xx, VR-xx, S-xx, UC-xx, model or field names).
3. **Impact is checked before work starts.** If a CR touches a foundation file (03 or 05), it is flagged so the diagrams in 06 are updated too.
4. **Status flow for each CR:** Proposed → Accepted / Deferred / Rejected → Done.
5. **Each iteration ends with a version tag** in Git and a summary of what changed. Planning iterations: `v0.1.x` (e.g. `v0.1.3-planning`). Code sprints: `v0.2-sprint1`, `v0.3-sprint2`, `v0.4-sprint3`, `v0.5-sprint4`, `v0.6-sprint5`. Final release: `v1.0`.

## 2. Versions

| Version | Iteration | Date | Summary |
|---|---|---|---|
| v0.0 | Proposal | Oct 2026 | Approved topic and initial proposal |
| v0.1 | Planning v1 | Oct 2026 | Documentation set, screens, data dictionary, mockups |
| v0.1.1 | Planning v1.1 | Oct 2026 | Search scope, system workflow, palette, this log |
| v0.1.2 | Planning v1.2 | Oct 2026 | Header spacing; full consistency verification and fixes |
| v0.1.3 | Planning v1.3 | Oct 2026 | ER diagram drawn for database planning |
| v0.1.4 | Planning v1.4 | Oct 2026 | Sprint 1 pre-build doc fixes (CR-09) |
| v0.2-sprint1 | Sprint 1 | Oct 2026 | Setup, accounts, roles, login/register, profile, Django admin, seed |
| v0.3-sprint2 | Sprint 2 | Oct 2026 | Complaint submission and student pages |
| v0.4-sprint3 | Sprint 3 | Oct 2026 | Admin console and full lifecycle |
| update-1-release | Update 1 presentation | Oct 2026 | `v0.3-sprint2` plus the A-01 shell, CHANGELOG and walkthrough for the presentation; tag on the `update-1` branch, not merged into `main` (one-off exception, `07`) |
| v0.5-sprint4 | Sprint 4 | Nov 2026 | Every workflow action and the user records (done) |
| v0.6-sprint5 | Sprint 5 | Dec 2026 | A-01 charts, SA-01 reports, top-bar search, polish pass (done) |
| v1.0 | Sprint 6, final release | planned | Chat assistant for every role (C-19); tested, documented, demo-ready; shown at Update 3 |

## 3. Feedback Register

| ID | Date | Source | Feedback | Linked CRs |
|---|---|---|---|---|
| FB-01 | Oct 2026 | Instructor | Admin should be able to check user records | CR-01 |
| FB-02 | Oct 2026 | Instructor | Admin side needs more work (e.g. a Resolved button) | CR-02 |
| FB-03 | Oct 2026 | Instructor | Show features through every page instead of a requirements table | CR-03 |
| FB-04 | Oct 2026 | Team | Define how search works for each role | CR-04 |
| FB-05 | Oct 2026 | Team | Colour scheme should go beyond white while staying simple | CR-05 |
| FB-06 | Oct 2026 | Team | Top area of screens feels cluttered | CR-06 |
| FB-07 | Oct 2026 | Team | Verify all documents are aligned before building | CR-07 |
| FB-08 | Oct 2026 | Team | Plan the database visually before creating demo data | CR-08 |
| FB-09 | Oct 2026 | Claude Code review | Pre-build review found gaps: sprint coverage, User model details, missing file names, CSS not reusable, sidebar, search fields, room format, ER footnote, tag scheme | CR-09 |
| FB-10 | Oct 2026 | Team (Sprint 1 review) | Students and staff should choose how they log in; staff should not see the register link | CR-10 |
| FB-11 | Oct 2026 | Team (Sprint 1 review) | Top bar should show the NSU logo, with the UniFix wordmark centred and tools on the right | CR-11 |
| FB-12 | Oct 2026 | Claude Code review + team (Sprint 2 planning) | Pre-build review found gaps for Sprint 2 (submit method, limited view, private files, file limits, notifications timing, timeline privacy); team chose a two-step S-02 so files upload once | CR-12 |
| FB-13 | Oct 2026 | Team (Sprint 2 review) | Pages with many buttons feel cluttered; logic gaps will surface in hands-on testing after the first full build | CR-17 (Sprint 5 polish pass) |
| FB-14 | Oct 2026 | Team (Sprint 2 review) | Optional gender at registration (male, female, other, prefer not to say) with generic default avatars (neutral for other / prefer not to say) | CR-13 |
| FB-15 | Oct 2026 | Team (Sprint 3 planning) | Use NSU colours: top bar and sidebar in NSU Navy with white text; NSU Gold only as a small accent | CR-14 |
| FB-16 | Oct 2026 | Team (Sprint 3 planning) | Protect the login page against repeated guessing (reCAPTCHA checkbox first; fallback: lock login for a few minutes after 5 failed attempts) | – (keep in view in `07`; no code this sprint) |
| FB-17 | Oct 2026 | Team (Sprint 3 build) | Sprint 4 idea: Reject reason as a dropdown (Duplicate, Invalid, Out of scope, Other) with optional details, so notifications read cleanly and reports can count reasons | CR-15 (accepted for Sprint 4) |
| FB-18 | Oct 2026 | Team (Sprint 3 build) | Students may miss in-app notifications; send email copies of key ones (Resolved, Rejected) | – (logged as optional feature OP-11) |
| FB-19 | Nov 2026 | Team (Sprint 4 planning) | The top bar wraps to two rows at about 700–960 px | CR-17 (Sprint 5 polish pass) |
| FB-20 | Dec 2026 | Instructor | Add an AI chatbot that can do everything the app can do, for every role ("whatever you can do in the application, you must be able to do in the chat box") | CR-18 (accepted, Sprint 6) |
| FB-21 | Dec 2026 | Ahnaf (browser review) | At about 1000–1900 px with a long role line the search box slides under the bell, and the left third of the top bar is always empty; an empty Students tab (search "chair") looks broken. Outcome: brand-left layout tried and rejected; final layout keeps the brand centred with the search in the left zone and measured width steps | CR-17 (fixed before the Sprint 5 merge) |
| FB-22 | Dec 2026 | Ahnaf (browser review) | The chat after the full build: after "✓ Done" there is no obvious next step; the panel stays closed after a card post, so "✓ Done" is easy to miss; list rows in the chat cannot be acted on by tapping; A-02 opens with the soonest due first while the newest work is wanted on top; old chips in the replayed conversation look live; while a question waits there is no way to jump to another request. Outcome: guided next-step chips, the panel reopens only when "✓ Done" is waiting, an Open chip on list rows, A-02 sorted by Last updated by default, older messages replayed without chips, a typed tracking ID or chip label (and a Menu chip) leaves a waiting question | CR-18 (fixed before the Sprint 6 merge; I-117) |

## 4. Change Requests

| ID | From | Change | Affects | Status |
|---|---|---|---|---|
| CR-01 | FB-01 | User records with full Super Admin control, view-only for Dept Admins | C-12, VR-12, A-04, A-05, SA-02, SA-03, `User.account_state` | Done (planning) |
| CR-02 | FB-02 | One button per workflow step with inline forms | C-05, A-03, `03_workflow.md` §2, §4 | Done (planning) |
| CR-03 | FB-03 | Screen inventory and mockups for every page | `04_screens.md`, mockups | Done: every screen has a screenshot or a mockup (`mockups/final/`, CR-15) |
| CR-04 | FB-04 | Role-scoped search via list pages | C-18, VR-14, `04_screens.md` | Done (planning) |
| CR-05 | FB-05 | Navy chrome, tinted background, accented cards | `05` §6, `unifix.css` | Done (planning) |
| CR-06 | FB-06 | More spacing in top bar and page header | `unifix.css`, mockups | Done (keep in view) |
| CR-07 | FB-07 | Consistency fixes from the verification pass | 01–06, mockups; see `09_verification_report.md` | Done (planning) |
| CR-08 | FB-08 | ER diagram with keys and cardinalities, matching `05` §3 | `06` §3, `diagrams/er_diagram.*` | Done (planning) |
| CR-09 | FB-09 | Sprint 1 pre-build doc fixes (`09` I-17 to I-30) | C-10, C-15, C-16, C-18, VR-11, S-03, `User`, `Complaint.room`, `Complaint.tracking_id`, `05` §2, §5–7, `06` §3, `diagrams/er_diagram.*` | Done (planning) |
| CR-10 | FB-10 | Student/Staff tabs on P-01; wrong tab refused | P-01, VR-15, `login_type` (`05` §3), tab classes (`05` §5), TC-30 to TC-34 | Done (Sprint 1) |
| CR-11 | FB-11 | Three-zone top bar with NSU logo. *Amended (clarified by team):* NSU logo moves to the centre beside the wordmark, replacing the "U" square; left zone left empty | `04` Layout, `static/img/nsu_logo.png`, top bar classes (`05` §5) | Done (Sprint 1, amended) |
| CR-12 | FB-12 | Sprint 2 pre-build doc fixes (`09` I-36 to I-52) and decisions (`07`): two-step S-02, `submit()`, limited view fields and actor naming, 5-file limit, private files via `student:attachment`, `Notification` now, seed plan | C-02, C-03, C-06, VR-01, VR-07, VR-09, NFR-03, S-01 to S-04, `Complaint.submit()`, `tracking_id`, `location`, `status_badge_class`, `Attachment.file`, `03` §0, §4, §6, `05` §3, §4, §7, `06` §4 | Done (Sprint 2) |
| CR-13 | FB-14 | Optional gender at registration and on the profile: `User.gender` (`male`, `female`, `other`, `prefer_not_to_say` by default), `User.avatar_kind`, three SVG avatars (`static/img/avatars/`), `partials/avatar.html`. Gender-based avatars only for the user themselves; everyone else sees the neutral avatar (VR-16). Extends C-01 and C-15 | C-01, C-15, VR-16, P-02, S-06, A-03, top bar (`04` Layout), `User` (`05` §3), `06` §2–3, `diagrams/er_diagram.*` | Done (Sprint 3) |
| CR-14 | FB-15 | NSU Navy `#002f6c` top bar and sidebar with white text, logo on a white tile, light blue-grey subtitle; NSU Gold `#FEC937` as an accent only; IEEE blue not used; badge colours unchanged. Replaces CR-11's white top bar | `04` Layout, P-01, `05` §6 tokens, `unifix.css` | Done (Sprint 3) |
| CR-15 | FB-03, FB-17 | Final mockups of every page and state not built yet (`mockups/final/`, real chrome, seed data, `mockup.css`), indexed with the real screenshots; charts as plain CSS bars (horizontal for counts and times, columns for trends; no JavaScript); FB-17 Reject reason list (Duplicate, Invalid, Out of scope, Other, optional details) accepted for Sprint 4, model change in the Sprint 4 doc-first commit; Sprint 4/5 split; A-01 metric definitions; mockup seed additions for Sprint 4 | `00`, `01` §2, `02` §4, `04` (A-01, A-03, A-04, SA-01, search), `07`, `09`, `11`, `mockups/final/` | Done (before Sprint 4) |
| CR-16 | FB-17, Sprint 4 scope | Sprint 4 doc-first changes: `Complaint.reject_reason` and the reason list with optional details (D1); reassign keeps the category (D2); SA-03 temporary password (D3); Confirm fix at any time, Reopen disabled after 7 days with a hint (D4); notification messages for Confirm, Reopen, Reassign, Rate; Reactivate row; `student_actions()`, `reopen_deadline`, `can_manage_account()`, account state rules; A-01 definitions and the A-02 `resolved=week` filter; A-04/A-05 scope; SA-02/SA-03 fields; VR-13 for every in-app account; account state badges; seed offset and additions; fixes I-69 to I-87 | C-09, C-10, C-12, C-13, C-14, C-17, VR-04, VR-06, VR-10 to VR-13, S-01, S-04, A-01 to A-05, SA-02, SA-03, `Complaint.reject_reason`, `03` §1, §2, §4, `05` §2, §3, §5, §7, `06` §2, `diagrams/er_diagram.*` | Done (Sprint 4) |
| CR-17 | FB-13, FB-19, Sprint 5 scope | Sprint 5 (doc-first before coding): A-01 charts and SA-01 reports with the period rule (C-14); `User.suspended_at`; top-bar search with the admin results tabs and the exact tracking ID jump on complaint lists (C-18, VR-14); report functions (`console/reports.py`) and search functions (`complaints/search.py`, scopes in `accounts/permissions.py`); chart classes `chart-bar` and `chart-col`; seed UF-0015 (D4); FB-19 top bar; "Rated" in the A-03 history; favicon; leftover sprint labels removed; ownership register; fixes I-88 onwards | C-14, C-18, VR-14, S-03, A-01 to A-04, SA-01, SA-02, `User.suspended_at`, `02` §4, `03` §4, `04`, `05` §2, §3, §5, §7, `06` §2, `diagrams/er_diagram.*` | Done (Sprint 5) |
| CR-18 | FB-20 | Chat assistant for every role (C-19, CH-01): chips and typed messages; read-only answers from the pages' functions (`console/reports.py`, `complaints/search.py`, `queue_rows()`, `user_rows()`); every action as a confirm card posting to the existing URL; an optional language model that only reads a message into an intent and fields (Groq, Gemini or Ollama via `.env`); no models or migrations; OP-02 moved, OP-03 covered; Update 3 shows `v1.0` | C-19, OP-02, OP-03, NFR-03, CH-01, UC-24, `assistant:chat`, `03` §8, `05` §2, §4, §5, §8, `06` §1, §7, CLAUDE.md | Accepted (Sprint 6) |

## 5. Iteration Template

Copy this block for each new iteration.

```
### Iteration N (vX.Y): <dates>
Goal:
Feedback received: FB-..
Change requests: CR-.. (accepted), CR-.. (deferred)
Foundation touched (03/05)? yes/no → diagrams updated?
Built / changed:
Carried over to next iteration:
Retrospective: keep … / change …
```

## 6. Iterations

### Iteration 1 (v0.2-sprint1): Oct 2026
Goal: users can log in by role.
Feedback received: FB-09 (pre-build review), FB-10, FB-11 (Sprint 1 review)
Change requests: CR-09 (done before coding), CR-10, CR-11 (done in the review round)
Foundation touched (03/05)? yes, 05 in CR-09 → ER diagram footnote updated
Built / changed: project setup; `accounts.User`; `Department`, `Category`; login, logout, register; role redirect; profile and password change; base layout and stylesheet; `seed_demo`; 25 tests, 35 after the review round (`10_test_plan.md`)
Carried over to next iteration: `User.can_view_complaint()` (needs `Complaint`, Sprint 2); complaints in `seed_demo` (Sprints 2–3)
Retrospective: Keep: plan checkpoint before building. Change: confirm UI placement details with a sketch before implementing.

### Iteration 2 (v0.3-sprint2): Oct 2026
Goal: end-to-end student submission.
Feedback received: FB-12 (Sprint 2 pre-build review; team chose the two-step S-02 and asked for file-safety checks at the halfway checkpoint); FB-13, FB-14 (Sprint 2 review)
Change requests: CR-12 (doc fixes done before coding)
Foundation touched (03/05)? yes, 03 §0, §4, §6 and 05 §2–5, §7 → system workflow figure (two-step submission, login tabs) and ER diagram (`tracking_id` set after insert, `is_staff`/`is_superuser`, full footnote) updated
Built / changed: `Complaint`, `Attachment`, `ComplaintUpdate`, `Support`, `Notification`; `submit()` with routing, history, notifications and file clean-up; VR-07 content-based file checks; `find_duplicates()`, `support()`; `can_view_complaint()` and the access helpers; two-step S-02, S-01, S-03, S-04, private file view; read-only admin; seed complaints in every status; 26 tests (TC-36 to TC-61, 61 in total)
Carried over to next iteration: admin console and action methods (Sprint 3); `allowed_actions(user)`; console twin of `student:attachment`; notifications list and bell count; seed to call the real action methods; refresh the S-02 mockup; CR-13 (optional gender, default avatars) in the Sprint 3 doc-first commit
Retrospective: To be written after the first full draft.

### Iteration 3 (v0.4-sprint3): Oct 2026
Goal: full complaint lifecycle up to Resolved, run from the admin console.
Feedback received: FB-15 (NSU colours), FB-16 (login protection, kept in view); FB-17 (Reject reason dropdown, Sprint 4 idea), FB-18 (email copies, OP-11) during the build. Notification messages for Reject and Mark resolved reworded (`03` §4)
Change requests: CR-13, CR-14 (doc-first commit before coding)
Foundation touched (03/05)? yes, 03 §2, §4 and 05 §1–7 → ER diagram (`User.gender`) and class blueprint enumerations updated
Built / changed: `User.gender` (migration `accounts/0002`), `avatar_kind`, `can_act_on_complaint()`, three SVG avatars; NSU Navy chrome and tokens; workflow methods `start_review`, `verify`, `reject`, `start_work`, `resolve` (optional proof photo), `withdraw`, `add_note`, with `allowed_actions(user)` and `can_add_note()`; A-02 queue with filters, search and sort; A-03 detail with action bar, inline `<details>` forms, Add note, reporter card and grouped history; `console:attachment` sharing `send_attachment()`; S-05/A-06 notifications, mark all read, bell count (context processor), S-01 latest notifications; S-04 Withdraw; `seed_demo` on the real methods (clock set to each step's time); 21 tests (TC-62 to TC-82, 82 in total); screenshots retaken with the navy chrome
Carried over to next iteration: Sprint 4 scope (`01`): `confirm()`, `reopen()`, `reassign()`, `rate()` and their buttons (the seed's confirm and reopen steps then switch to the methods); A-01 dashboard content; A-04/A-05 student records (the A-03 reporter-card link is disabled until then); SA-01 to SA-03; top-bar search (C-18). Sprint 4 ideas: FB-17 (Reject reason dropdown). Keep in view: FB-16 (login protection), OP-11 (email copies)
Retrospective: To be written after the first full draft.

### Iteration 4 (v0.5-sprint4): Nov 2026
Goal: every workflow action and the user records: confirm, reopen, rate, reassign, reject reasons, A-01 cards and tables, A-04, A-05, SA-02, SA-03.
Feedback received: Update 1 (`update-1-release`) was presented with no instructor feedback. FB-17 (Reject reason list, accepted in CR-15); FB-19 (top bar wraps at 700–960 px, kept in view).
Change requests: CR-16 (doc-first commit before coding)
Foundation touched (03/05)? yes, 03 §1, §2, §4 and 05 §2, §3, §5, §7 → ER diagram (`reject_reason`) and class blueprint enumerations (RejectReason) updated
Built / changed: `Complaint.reject_reason`, `Rating` (migration `complaints/0003`); `confirm()`, `reopen()`, `rate()`, `reassign()`, `reject(actor, reason, details)`, `reopen_deadline`, `student_actions()`; account state rules and `can_manage_account()`; S-01 Needs your action and S-04 Confirm fix / Reopen / Rate; A-01 cards and tables and the A-02 `resolved=week` filter; A-03 reject reason dropdown, Reassign card, reporter link; A-04, A-05, SA-02, SA-03 and Suspend / Reactivate / Delete; Sprint 4 CSS; `seed_demo` on the real confirm/reopen with `TIMELINE_OFFSET_DAYS` and the four mockup additions; 19 tests (TC-83 to TC-98, 101 in total); screenshots of the new pages; merge chain with tests before and after (CONTRIBUTING)
Carried over to next iteration: Sprint 5 (`01`): A-01 charts, SA-01 reports, top-bar search (C-18), polish pass (FB-13, FB-19). Keep in view: notify the old department on reassign (I-86), suspension date for SA-01, login protection (FB-16), OP-11
Retrospective: (placeholder, written after the sprint review)

### Iteration 5 (v0.6-sprint5): Dec 2026
Goal: complete the core features: A-01 charts and SA-01 reports (C-14), top-bar search (C-18), polish pass.
Feedback received: FB-13 (layout density) and FB-19 (top bar wrapping) handled in the polish pass; FB-20 (chat assistant) planned for Sprint 6 (CR-18); FB-21 (browser review: top bar overlap, empty Students tab) fixed before the merge under CR-17.
Change requests: CR-17 (doc-first commit before coding; the resolution-time rule and `search_tabs()` were added to `02` and `05` during the build)
Foundation touched (03/05)? yes, 03 §4 and 05 §2, §3, §5, §7 → ER diagram (`User.suspended_at`) updated
Built / changed: `User.suspended_at` (migration `accounts/0003`); `console/reports.py` (A-01 and SA-01 figures as plain functions); `complaints/search.py` and the scopes in `accounts/permissions.py`; A-01 charts; SA-01 Reports with the "now / in period" rule and date filter; top-bar search with the exact tracking ID jump (S-03, A-02) and the admin results tabs; seed UF-0015 (D4) and Arif's suspension kept on reruns; A-03 "Rated" entry; FB-19 top bar; FB-13 spacing; favicon; sprint labels removed. FB-21 top bar (search left, brand centred, tools right, measured width steps) and empty Students and Users tabs. Tests TC-99 to TC-113 (117 in total); TC-59 updated
Carried over to next iteration: Sprint 6 (`01`): chat assistant (planned C-19, CR-18), reusing `console/reports.py` and `complaints/search.py`. Keep in view: notify the old department on reassign (I-86), login protection (FB-16), OP-11
Retrospective: (placeholder, written after the sprint review)

### Iteration 6 (v1.0 after the merge): Dec 2026
Goal: the chat assistant for every role (C-19, CH-01, US-29 to US-31), from FB-20.
Feedback received: FB-20 (instructor: "whatever you can do in the application, you must be able to do in the chat box"); FB-22 (Ahnaf's browser review of the chat, fixed before the merge: guided next step, auto-reopen for "✓ Done", Open chips, A-02 default sort, replay without old chips, leaving a waiting question). Halfway checkpoint accepted, with additions (640 px panel, a field-only model call for a waiting choice, `explain`, fixed openers).
Change requests: CR-18 (doc-first commits before coding and after the halfway checkpoint); I-115 found in the handover (Suspend and Reactivate as chips) fixed doc-first.
Foundation touched (03/05)? yes, 03 §8 and 05 §2, §4, §5, §8 → no model or ER change (no chat models, no migrations); UC-24 in the use case list
Built / changed: app `assistant` (`assistant:chat`, `intents.py`, `llm.py`); panel, chips and `assistant.js`; read answers from the pages' functions (`queue_rows()`, `user_rows()`, `student_scope()`, `due_soon()`, `most_supported()` moved for reuse); confirm cards posting to the existing URLs and the ✓ Done line; slot filling with the page forms' checks; `explain`; optional language model with chips fallback; tests TC-114 to TC-135 (141 in total); CH-01 screenshots; walkthrough; README setup for Groq, Gemini and Ollama
Live check (Groq, 11 Dec 2026): `GET /models` listed `openai/gpt-oss-20b` as active (`llama-3.3-70b-versatile` no longer listed), so `LLM_MODEL=openai/gpt-oss-20b`. Separate copy of the branch, fresh `migrate` and `seed_demo`, 8 typed sentences per role, each from a cleared chat; cards were shown, not posted. Replies took 0.6–1.2 s. Result: the model read 21 of 24 fully right (20 answered as expected; S4's search found nothing, as S-03 does for the same word); SA4 had the right intent with the reason missed, which the chat asked for; S8 got a wrong intent (`confirm` every time, four runs); stopped by the field check with no card at first, and refused with "That isn't something you can do here." after the I-116 override; SA8 got no reply (Groq rate limit, HTTP 429) and fell back to chips, and was read right when run again a minute later. No code was changed for these.

FB-22 (Ahnaf's browser review, 12 Dec 2026, before the merge; I-117): guided next-step chips after ✓ Done, the panel reopening only for a waiting ✓ Done, Open chips on list rows, A-02 and the chat's queue sorted by Last updated by default (`07` Q4 and the Oct 2026 A-02 decision amended), only the latest message with live chips, and a typed tracking ID or chip label (or **Menu**) leaving a waiting question. TC-137 to TC-142 added, TC-78 updated (148 tests). Browser check on a fresh copy, desktop 1280 px and 375 px: IT admin UF-0006 and Super Admin UF-0010 from Start review to Mark resolved by chips (the note typed); Rafiq and Zubair submitted complaints, then Track; Super Admin "Which report?" → typed `UF-0010` opened the complaint.

| # | Typed | Model read | Chat result |
|---|---|---|---|
| S1 | the projector in NAC 512 is not showing anything | `new_complaint`: Projector & AV, NAC, 512 (an extra `title` was ignored) | Duplicate check: UF-0012 at NAC 512 with Me too ✓ |
| S2 | what's happening with UF-0003? | `track` UF-0003 | Full facts and the S-04 link ✓ |
| S3 | show my resolved complaints | `my_complaints`, status Resolved | 1 row (UF-0001), S-03 link ✓ |
| S4 | find my complaints about the wifi | `search`, q "wifi" | "No complaints match “wifi”": read correctly, but Rafiq's UF-0004 is titled "Wi-Fi" and the S-03 search (C-18) does not match "wifi" to "Wi-Fi"; S-03 gives the same result |
| S5 | the projector is working now, close UF-0001 | `confirm` UF-0001 | Confirm fix card ✓ |
| S6 | UF-0001 is still broken, reopen it because the screen is still blank | `reopen` UF-0001, reason "the screen is still blank" | Reopen card with the reason and "You can reopen until 13 Dec 2026" ✓ |
| S7 | how long do I have to reopen a complaint? | `explain`, Reopen window | Fixed text and link ✓ |
| S8 | verify UF-0006 with high priority | **`confirm` UF-0006 (wrong intent, twice)** | No card: "UF-0006: Not available: complaint is Submitted", then asks for a complaint. Expected "That isn't something you can do here."; the opener "Good, let's confirm the fix." misleads. **After I-116 (one live re-run of S8 only, fresh seed):** the model still answered `confirm` UF-0006 (not `none`), so the refusal did not run; the reply no longer has the opener and still no card (the page's hint, then "Which complaint?"). **After the narrow override (second live re-run, fresh seed):** the model again answered `confirm` UF-0006; the text names Verify and none of Confirm fix's words, so the reply is "That isn't something you can do here. Pick one:" with the student's chips, no card, no opener ✓ |
| D1 | what needs my attention today? | `attention` | A-01 numbers for IT Services ✓ |
| D2 | show overdue complaints | `queue`, overdue | 1 row (UF-0014), A-02 link ✓ |
| D3 | open UF-0012 | `show_complaint` UF-0012 | Facts, enabled actions as chips, disabled ones with hints ✓ |
| D4 | verify UF-0012, high priority, due in 3 days | `verify` UF-0012, High, 2026-12-14 | Verify card filled in ✓ |
| D5 | reject UF-0006 as a duplicate | `reject` UF-0006, Duplicate | No card: "Available after Start review" (UF-0006 is Submitted), as on A-03 ✓ |
| D6 | add an internal note to UF-0004 saying the router was replaced | `note` UF-0004, Internal, "the router was replaced" | Add note card filled in ✓ |
| D7 | verify UF-0012 → (Which priority?) pretty urgent | `verify` UF-0012; `parse_field` priority → High | Priority filled, next question (due date) ✓ |
| D8 | look up the student Rafiq | `student_record`, "Rafiq" | Rafiq Hasan, 3 complaints in IT Services, A-05 link ✓ |
| SA1 | how many complaints are overdue right now? | `queue`, overdue | 4 rows, as the A-01 Overdue card ✓ |
| SA2 | show the department scorecard from 2026-09-01 to 2026-11-30 | `report` Department scorecard, from, to | Scorecard for 1 Sep to 30 Nov with the "now / in period" line ✓ |
| SA3 | what's the average resolution time per department? | `report` Resolution time per department | SA-01 figures, last 6 months ✓ |
| SA4 | move UF-0010 to IT Services because it's a network issue | `reassign` UF-0010, IT Services; **reason missed** | Asks "Why is it moved?"; nothing guessed |
| SA5 | suspend Priya Saha | `suspend`, Priya Saha | Suspend card ✓ |
| SA6 | list all department admins | `find_user`, role Department admin | 4 users, SA-02 link ✓ |
| SA7 | delete Rafiq's account | `unknown` | "I didn't catch that. Pick one:" with chips ✓ (no delete in chat) |
| SA8 | what can admins do? | none: HTTP 429 (Groq rate limit) → fallback; run again: `explain`, What admins can do | Chips fallback as designed; correct on the retry |

Carried over to next iteration: merge to `main` as `v1.0` (Ahnaf runs the chain); retake the stale top-bar screenshots (screenshots README). Keep in view: notify the old department on reassign (I-86), login protection (FB-16), OP-11
Retrospective: (placeholder, written after the sprint review)

## 7. Suggested GitHub Practice

- One GitHub Issue per CR, titled `CR-xx: …`, labelled `feedback`, `foundation` (if 03/05 change) and the sprint.
- Pull requests reference the CR (`Closes #12, CR-06`).
- Tag each iteration (`git tag v0.2-sprint1`) so any earlier version can be shown or restored.
