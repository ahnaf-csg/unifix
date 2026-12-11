# 07. Decision Log

## Decisions

| Date | Decision | Reason |
|---|---|---|
| Oct 2026 | Topic: UniFix complaint management (instructor's pick) | Clear workflow, suitable size for two |
| Oct 2026 | Responsive web app (Django templates + vanilla CSS/JS), not native mobile | One codebase; phone browsers still capture photos and video |
| Oct 2026 | Database: SQLite in development, MySQL if required | Minimal setup; Django ORM makes switching easy |
| Oct 2026 | Hybrid process: Waterfall for requirements/design, Agile sprints for build | Course grades documents first; sprints absorb feedback |
| Oct 2026 | Roles: Student, Dept Admin, Super Admin (single `role` field) | Instructor feedback asked for richer admin side and user records |
| Oct 2026 | One button per workflow step | Instructor asked to see where buttons are and what each does |
| Oct 2026 | Admin picks due date on Verify; overdue computed | Simple and visible on dashboards |
| Oct 2026 | Resolve needs note; proof photo optional | Accountability without forcing uploads |
| Oct 2026 | Notifications and rating promoted to core | Make admin actions visible to students; feed department scorecards |
| Oct 2026 | Soft delete via `account_state` + `is_active` | Keeps complaint history intact |
| Oct 2026 | Departments and categories managed in Django admin | Less to build |
| Oct 2026 | Complaint stores its own `department` | Allows Super Admin reassignment |
| Oct 2026 | Supported complaints shown in a limited view (VR-01) | Privacy of the reporter; confirmed by team |
| Oct 2026 | Reopened complaints keep the original due date | Simple; overdue stays visible; confirmed by team |
| Oct 2026 | Super Admin accounts get Django admin access (`is_staff`, `is_superuser`) | One place to manage departments and categories (C-16) |
| Oct 2026 | `room` stores the room label only; building comes from `building` | Avoids repeating the building; clean hotspot grouping |
| Oct 2026 | Version tags: planning `v0.1.x`, sprints `v0.2-sprint1` … `v0.5-sprint4`, final `v1.0` | Tags line up with sprints |
| Oct 2026 | Login page has Student and Staff tabs; a wrong tab is refused (VR-15) | Clearer login for each group; staff are told their accounts come from the Super Admin (CR-10) |
| Oct 2026 | Login tabs are radio buttons styled with CSS, no JavaScript | Keyboard-accessible by default; the chosen tab is submitted with the form |
| Oct 2026 | Top bar: NSU logo left, UniFix wordmark centre, tools right | University identity visible on every page (CR-11) |
| Oct 2026 | CR-11 amended: NSU logo centred beside the wordmark (clarified by team). *Kept in Dec 2026 (FB-21 final layout): the left zone now holds the search* | One centred identity unit; the left zone stays free for a future mobile menu button |
| Oct 2026 | Friendly 403 and 404 pages using `base.html` | Users always have a way back home (I-34) |
| Oct 2026 | Tests use the MD5 password hasher (tests only) | Faster test runs; real passwords still use Django's default hasher (I-33) |
| Oct 2026 | Sprint 2: `Notification` model built now; `submit()` writes rows for Dept Admins (list page and bell count in Sprint 3) | `submit()` is finished once; Sprint 3 starts with real data (CR-12) |
| Oct 2026 | Sprint 2 seed: complaints in every status with history, supporters, notifications and sample files, dated relative to today | Every badge, overdue and reopened case can be shown from Sprint 2 (CR-12) |
| Oct 2026 | S-03 status filter and `?q=` search built in Sprint 2 | Small GET form; the C-18 top-bar search reuses `?q=` in Sprint 5 (CR-12; moved from Sprint 4 by CR-15) |
| Oct 2026 | Real file type detected with the `filetype` library (pure Python); 15 MB checked per file in the form; at most 5 files per complaint | No system library needed on Windows; limits enforced on the server (VR-07, CR-12) |
| Oct 2026 | Uploads never served from `/media/`; files sent by a permission-checked view; random file names on disk | Attachments stay private, also in development (NFR-03, CR-12) |
| Oct 2026 | S-02 is a two-step form: category and location → duplicate check → details and files | Files are uploaded only once, and only when no duplicate was chosen (CR-12) |
| Oct 2026 | Complaints a user may not see return 404, not 403 | Does not reveal that a tracking ID exists; matches VR-14 (CR-12) |
| Oct 2026 | Student pages name timeline actors by role or department, never by person; admin pages show names | Reporter and staff privacy (VR-01, CR-12) |
| Oct 2026 | Own and already-supported complaints are shown among duplicate matches, labelled, without Me too | The student learns they already reported or support the issue (VR-09, CR-12) |
| Oct 2026 | Submission logic in `Complaint.submit()` | Same pattern as every other action: one model method, one transaction (CR-12) |
| Oct 2026 | One "Clear files" link instead of a Remove link per file | A file input cannot drop single files without extra JavaScript (CR-12) |
| Oct 2026 | Me too is allowed on any open complaint a student can reach by URL; only the limited view (VR-01) is shown | The limited view holds the same fields as a duplicate summary on S-02, so nothing private is exposed; restricting Me too to S-02 matches would add complexity for no privacy gain (CR-12) |
| Oct 2026 | Optional gender (`male`, `female`, `other`, `prefer_not_to_say` by default) at registration and on the profile; three generic SVG avatars | Friendlier pages without collecting anything required (CR-13, extends C-01 and C-15, not an OP item) |
| Oct 2026 | Gender-based avatars are shown only to the user themselves (own top bar and profile); every other page, including all admin pages and the A-03 reporter card, shows the neutral avatar; gender is never shown, filtered or reported | Gender stays private to its owner (VR-16, CR-13) |
| Oct 2026 | CR-14 replaces CR-11's white top bar: top bar and sidebar in NSU Navy `#002f6c` with white text; the NSU logo sits on a small white rounded tile; subtitle in light blue-grey | University colours on every page; the logo stays readable on navy (CR-14) |
| Oct 2026 | NSU Gold `#FEC937` is an accent only (active login tab underline, unread dot), used on navy or beside another state cue, never the only cue; IEEE blue not used; status badge colours unchanged | Gold has too little contrast on white to carry meaning alone; `--primary` already has better contrast than IEEE blue (CR-14) |
| Oct 2026 | A-01 dashboard content stays in Sprint 4; Sprint 3 leaves a placeholder with a link to the queue | Matches the plan; Sprint 3 focuses on the lifecycle |
| Oct 2026 | A-03 inline action forms are `<details>`/`<summary>` blocks; Start review posts directly | No JavaScript, keyboard-accessible; a failed submit reopens the same form with errors |
| Oct 2026 | Disabled action buttons show a visible hint ("Done", "Available after <step>", "Not available: complaint is <status>") | Tooltips do not work on phones; the instructor asked to see where each button is and what it does |
| Oct 2026 | Bell count from a context processor (`notifications.context_processors.unread_count`) | One small query per page, rendered on the server; no JavaScript |
| Oct 2026 | The Super Admin can use every action button on every department's complaint from Sprint 3; Reassign stays in Sprint 4 | Matches the permissions matrix (`02` §2); `can_act_on_complaint()` is the single check |
| Oct 2026 | Withdraw notifies the department's admins | A withdrawn complaint does not silently leave the queue (`03` §4) |
| Oct 2026 | Add note is allowed on open statuses and on Resolved, not on Closed, Rejected or Withdrawn | Admins can still explain something while the student decides whether to confirm (`03` §2) |
| Oct 2026 | Charts are plain CSS bars, no JavaScript and no Chart.js: horizontal bars for by-status, by-category, by-department and resolution time; columns for the A-01 weekly trend and the SA-01 monthly submitted-vs-resolved trend (CR-15) | Static and accessible (numbers printed beside each bar); no library to load or explain; the rules are drawn once in `mockups/final/mockup.css` and ported in Sprint 5 |
| Oct 2026 | FB-17 accepted for Sprint 4: the Reject reason is chosen from a list (Duplicate, Invalid, Out of scope, Other) with optional details. The model change is made in the Sprint 4 doc-first commit (`05` first); until then only the mockup shows it (CR-15) | Notifications read cleanly and reports can count reasons; names are fixed in `05` before any code |
| Oct 2026 | Sprint 4/5 split: Sprint 4 builds confirm/reopen/rate, reassign, user records and the A-01 cards and tables; Sprint 5 builds the A-01 charts, SA-01 reports, top-bar search and a polish pass (CR-15) | Workflow and records first; reports and search depend on complete data |
| Oct 2026 | Final mockups use the seed data plus four planned seed additions (listed in `mockups/final/README.md`); hand-made test entries in a local database are never shown | Mockups and screenshots agree page to page and can be reproduced with `seed_demo` |
| Oct 2026 | Proof of fix is one image (JPG, PNG, WEBP; 15 MB; content checked) | C-07 asks for a photo; same file checks as VR-07 |
| Oct 2026 | A-02 shows open complaints by default, sorted by due date; search (`?q=`) built now, top-bar search stays disabled until C-18 | The queue is a work list; `?q=` is reused by C-18 in Sprint 5 |
| Oct 2026 | Sprint 3 seed uses the real action methods; confirm and reopen steps keep direct writes until Sprint 4 | Those methods are Sprint 4 work (C-09) |
| Oct 2026 | The seed runs each step with the clock set to that step's time (`clock_at()`) | The methods stamp times with `timezone.now()`; setting the clock keeps every time stamp, notification and "reopen by" date consistent without rewriting rows afterwards |
| Oct 2026 | Reject and Resolved notifications carry the reason and the reopen deadline; the reason is shortened with "…" to fit 255 characters | The student learns why, or until when they can reopen, without opening the complaint (`03` §4) |
| Oct 2026 | An action that is no longer possible when posted (e.g. another admin acted first) shows its error above the A-03 action bar; the methods lock the complaint row while checking the status | Its button is disabled by then, so the form is not shown; two admins cannot both act on an old status |
| Nov 2026 | D1: the Reject reason is a field, `Complaint.reject_reason` (`duplicate`, `invalid`, `out_of_scope`, `other`; blank by default); optional details go in `ComplaintUpdate.note`; "Other" requires details; `reject(actor, reason, details="")`; the message is "UF-xxxx was rejected: <Reason label>[: details]", shortened with "…" to fit 255 (CR-16) | Reports can count reasons; the notification reads cleanly (FB-17) |
| Nov 2026 | D2: Reassign changes the department only; the category stays as it is | Simple; the category still describes the problem |
| Nov 2026 | D3: when adding an admin on SA-03, the Super Admin enters a temporary password twice (Django's validators); the admin changes it on Profile; no forced change and no new User field; editing a user never changes the password | Uses Django's password handling as it is |
| Nov 2026 | D4: Confirm fix stays available on any Resolved complaint; after `resolved_at` + 7 days Reopen is shown disabled with "Reopen window ended <date>", on S-04 and S-01 | The student can always close a fixed issue; the limit stays visible (VR-06) |
| Nov 2026 | Reject reasons are a dropdown (`select`) on A-03; the form fields are `reason` and `details`, as in `reject()` | Compact in the action bar; names match the method (mockup 04 used draft names) |
| Nov 2026 | A user suspended or deleted while signed in is signed out on their next request by `role_required()` in `accounts/permissions.py` (built in Sprint 1, TC-07); no middleware added | Every signed-in view already passes through it; TC-97 proves it from the console |
| Nov 2026 | Deleted accounts are final in the console (no Reactivate); only the Django admin can change them back | "Delete" should mean delete; suspend is the reversible option |
| Nov 2026 | A Super Admin cannot suspend, delete or change the role of their own account (`can_manage_account()`); with one Super Admin this also protects the last one | Nobody can lock the console out by accident |
| Nov 2026 | SA-03 creates Dept admins and Super admins (a Super Admin may add another); an admin's role can switch between the two (not one's own); a student's role cannot be changed, and no student becomes an admin or the other way round | Student records (student ID, complaints) and staff records stay separate |
| Nov 2026 | Confirming or reopening changes nothing else: the S-01 "Needs your action" list is computed from the status, so the item disappears; the "Please confirm…" notification stays as history | No extra rules for two lists that already agree |
| Nov 2026 | A-01 "Due in next 3 days": today ≤ due date ≤ today + 3, statuses verified, in progress, reopened; overdue complaints are in the Overdue table instead | Matches the mockups (a complaint due today is listed) |
| Nov 2026 | The seed's original timeline sits `TIMELINE_OFFSET_DAYS` (4) days further back, and the Sprint 4 additions happen on the day it runs; Rafiq Hasan's older notifications are marked read first | A fresh seed reproduces every figure in the final mockups, which show the data four days after the seed events (I-79) |
| Nov 2026 | Every account created in the app uses an `@northsouth.edu` email (VR-13 extended): registration and SA-03. The Django admin and `createsuperuser` are left as they are (the model's `clean()` still checks students only) | Staff are NSU staff; the setup tools stay usable for recovery |
| Nov 2026 | A-02 gets a `resolved=week` filter; the A-01 "Resolved this week" card opens `?status=all&resolved=week` | The card counts complaints resolved in the last 7 days, including ones since closed; `?status=resolved` would show a different set. Card count = row count |
| Nov 2026 | Account state badges `badge-active`, `badge-suspended`, `badge-deleted` (same colours as closed, rejected, withdrawn) | The mockups reused status classes, which would mix two meanings |
| Nov 2026 | Pages never show rule IDs (VR-xx, FB-xx) to users; they stay in template comments, tests and docs | Built pages never did; the mockups showed them as annotations |
| Nov 2026 | Once rated, S-04 shows "Your rating: <n> ★" and the comment; no buttons | The student sees the rating was saved; rating stays once only (VR-10) |
| Nov 2026 | Notification wording for Confirm, Reopen, Reassign and Rate (`03` §4): "UF-xxxx was closed by the student", "UF-xxxx was reopened by the student: <reason>", "UF-xxxx was moved to <department>" / "Reassigned complaint UF-xxxx: <title>", "UF-xxxx was rated <n>/5" | Same pattern as the Sprint 3 messages; reasons shortened with "…" as for Reject |
| Nov 2026 | C-10 Withdraw and C-17 Rating are core; no longer kept in view | Both are built (Sprint 3) or being built (Sprint 4) |
| Nov 2026 | One-off exception: the `update-1-release` tag (31 Oct 2026) sits on the `update-1` branch for the Update 1 presentation and is not on `main`. From now on tags are made only by the chained merge command in `CONTRIBUTING.md`, on the merge commit in `main` | The presentation needed a fixed version before Sprint 3 was merged; tags on `main` stay one per sprint |
| Nov 2026 | Older versions are run only from separate copies (`unifix-demo`, `unifix-s1` … `unifix-s3`), never by switching branches in the main folder; handovers never suggest swapping databases for a demo | Switching branches over one database and media folder mixes data and migrations |
| Dec 2026 | Three instructor updates in total: Update 1 (31 Oct 2026, `update-1-release`), Update 2, and Update 3, the final one (Dec 2026), which shows Sprint 5 (`v0.6-sprint5`) | The course schedule; replaces the open "Updates 2–4" in `11` |
| Dec 2026 | Version tags continue with `v0.6-sprint5` (Sprint 5), made by the merge chain in `CONTRIBUTING.md`; final release `v1.0` | Tags line up with sprints |
| Dec 2026 | Sprint 5 scope (CR-17): A-01 charts and SA-01 reports (C-14), top-bar search (C-18), polish pass (FB-13, FB-19, leftover sprint labels, a seed example for D4, "Rated" in the A-03 history, favicon) | Completes the core features before Update 3 |
| Dec 2026 | OP-10 (auto-close) and OP-11 (email copies) are not picked for Update 3 | Not enough time before the final update; both stay optional |
| Dec 2026 | The chat assistant asked for in FB-20 is planned as C-19 in Sprint 6 (CR-18). Sprint 5 changes nothing in `02`–`05` for it; C-19 is defined in `02` in Sprint 6, and until then `verify_docs.py` lists it as a planned ID instead of an issue. It reuses the SA-01 report functions (`console/reports.py`) and the C-18 search functions (`complaints/search.py`); its relation to OP-02 (self-help chatbot) is settled in Sprint 6 | The instructor asked for it (FB-20); building it on the same functions keeps one set of rules |
| Dec 2026 | `User.suspended_at` (DateTime, null): set by `suspend()`, cleared by `reactivate()`, kept by `soft_delete()`; no data migration, so accounts suspended earlier have no date and sort last; the seed suspends Arif once and leaves him as he is on a second run | SA-01 "Recently suspended users" needs an order (closes the keep-in-view row) |
| Dec 2026 | SA-01 period rule (`02` §4): the date filter applies to figures about events in a time span (resolution time, ratings, reopen actions, hotspots, by department, monthly trend); Total open, Overdue, Active students and the scorecard's Open and Overdue are "now". Each card's caption says "now" or "in period"; "Across <n> departments" counts departments with at least one open complaint | A card's number keeps equalling the rows of the list it opens; the presenter can explain why some figures ignore the filter |
| Dec 2026 | SA-01 date filter: From, To and a "Last 6 months" link (default: first day of the month five months back to today); From after To, To after today or more than 24 months is refused and the default shown | As in mockup 07; the monthly trend stays readable |
| Dec 2026 | SA-01 cards: Average resolution time and Average rating are plain cards (no link); Active students opens SA-02 `?role=student&state=active` | Mockup 07 linked the first two to Reports itself and Active students to all students (10 rows for 9) |
| Dec 2026 | Scorecard "Reopened" = Reopen actions in the period; the scorecard lists departments by name and both department charts use the By department order (most complaints first, then by name) | Counts events in the period like the other period figures; the order of mockup 07 |
| Dec 2026 | Recently suspended users: currently suspended accounts, students and admins, latest first, top 5, not filtered by date (labelled so); admins link to SA-03 and show "–" for student ID and complaints | Names who is locked out now; an admin can be suspended too |
| Dec 2026 | Hotspots: complaints submitted in the period, any status, grouped by building + room (rooms compared as in the duplicate rule; a blank room is its own group); top 5; ties of the top category go to the most recently reported | Same room rule as duplicates; the order of mockup 07 |
| Dec 2026 | A-01 charts: By status shows all nine statuses in workflow order, zeros included; By category only categories with complaints, most first; bars scale to 100 % of the largest value, the tallest column to 85 % (room for its number) | As in mockups 01 and 02 |
| Dec 2026 | Chart classes are `chart-bar` and `chart-col` (component prefix, `05` §1); `mockups/final/mockup.css` stays as it is (`bar`, `col`), the mapping is in `05` §5 | Names follow the convention; the mockups stay a record of the spec |
| Dec 2026 | Top-bar search is a GET form to the role's complaint list (S-03 or A-02). An exact tracking ID opens the complaint only on the complaint lists (S-03, A-02); A-04, SA-02 and the Students and Users tabs never redirect, not even for an exact student ID | Only tracking IDs are unique and meaningful to jump to (`04` Search) |
| Dec 2026 | Admin search results tabs: Complaints and Students for a Dept Admin; Complaints, Students and Users for the Super Admin. Each tab is the built page (A-02, A-04, SA-02) with its own filters and search form; the subtitle shows no rule ID (I-78) | Matches both mockups 13/14 and `04` (SA-02 for the Super Admin); no second copy of the pages |
| Dec 2026 | Search and scope as plain functions: `complaints/search.py` (`search_complaints()`, `search_people()`, `find_complaint()`); `visible_complaints(user)` and `own_and_supported(user)` move to `accounts/permissions.py` (for a student `visible_complaints()` is exactly `own_and_supported()`) | One place for scope rules (VR-14); reused by the chat assistant in Sprint 6 |
| Dec 2026 | Report calculations as plain functions in `console/reports.py` that take a queryset and dates and return dicts | Testable without pages; reused in Sprint 6 |
| Dec 2026 | D4 seed example: a 15th complaint, UF-0015 (Housekeeping, Waste & bins, Sakib Hossain), resolved 14 days before the seed day | D4 can be shown without a shell; Facilities, Rafiq and the S-01, S-04 and search mockups stay unchanged |
| Dec 2026 | FB-19: from 640 to 1000 px the top bar stays on one row; search shows as its icon and widens on focus (`:focus-within`), the bell shows an icon and the number; CSS only | Fixes the two-row top bar without JavaScript |
| Dec 2026 | A-03 history shows "Rated <n> ★" with the comment, built from the `Rating` row (Rate still writes no history row) | Admins see the rating in the complaint's story |
| Dec 2026 | Favicon: `static/img/favicon.svg`, a white "U" on NSU Navy | Tabs are recognisable; an SVG needs no image tools |
| Dec 2026 | Build decisions (Sprint 5): the seed suspends Arif with the clock 25 minutes back, so SA-01 shows a recent time rather than the exact seeding moment | A realistic "Recently suspended" row; still unchanged on a second run |
| Dec 2026 | Build decisions (Sprint 5): one scale per chart; in the monthly trend Submitted and Resolved share it (the tallest column of either reaches 85 %). Month labels "Sep", or "Sep 2026" when the range crosses a year | Two series stay comparable; labels stay short |
| Dec 2026 | Build decisions (Sprint 5): a hotspot group shows the room as written on its newest complaint ("Library l3" for "L 3" and "l3") | Rooms are grouped ignoring case and spaces (`03` §6), so one spelling has to be picked |
| Dec 2026 | Build decisions (Sprint 5): `search_tabs(user, query, current)` in `console/views.py` builds the tabs for A-02, A-04 and SA-02; while `q` is set the results head replaces the page title (SA-02's Add admin button shows only without a search) | One place for the tab counts; the head follows mockups 13 and 14 |
| Dec 2026 | Build decisions (Sprint 5): `ReportPeriodForm` adds its fields `from` and `to` in `__init__` ("from" is a Python keyword); a refused range shows its errors above the filter and the default range in the inputs | Keeps the URL names of `05`; the page never shows figures for a range it refused |
| Dec 2026 | Build decisions (Sprint 5), FB-13: on phones (≤ 800 px) 16 px under the page subtitle instead of 26 px and stat cards two per row; A-03 action buttons 16 px apart vertically, 24 px horizontally (were 12 and 16). CSS only | The phone pages were long and the action bar crowded; no layout or behaviour change |
| Dec 2026 | Build decisions (Sprint 5), FB-19: below 1000 px the bell hides the word "Notifications" with `font-size: 0` (its `aria-label` still names it) and shows a bell icon; from 640 to 1000 px the avatar and Log out hide while the search has focus | Room for the widened search on one row without JavaScript |
| Dec 2026 | Build decisions (Sprint 5): tests that run `seed_demo` per test call it in `setUp`, not `setUpTestData` | `setUpTestData` runs before the temporary `MEDIA_ROOT` is switched on, so the seed's sample files would land in the real `media/` |
| Dec 2026 | FB-21 (CR-17), final layout: the centred brand is restored. Grid `minmax(0, 1fr) auto minmax(0, 1fr)`: search in the left zone (`topbar-left`, up to 420 px, shrinks first), brand exactly centred, tools in the right zone (`topbar-right`). Steps measured with `fac.admin`'s role line (right zone 467 px, fits from about 1150 px): wide from 1200 px; medium 1000–1199 px (search up to 320 px, bell icon and number, name without role); small 640–999 px (search icon that widens on focus, avatar only, Log out); phone below 640 px (brand on row 1, search and tools on row 2; avatar and Log out step aside while searching). The role line ends in "…" as a safety net. CSS only. A brand-left version (grid `auto / minmax(0, 1fr) / auto`, `topbar-middle`, `topbar-tools`) was built first and rejected in review | Keeps the NSU identity centred as in CR-11 amended and CR-14; the empty left third now holds the search, so the tools get a full side column and no longer push the search under the bell (browser review) |
| Dec 2026 | FB-21 (CR-17): an empty Students or Users tab says what search matches ("No students match “<q>”. Student search looks at name, student ID and email."). The Users text also names student ID, because SA-02 uses the same `search_people()` | An empty tab looked broken; the matching itself is unchanged |

## Keep in View

| Item | Current plan | Alternative |
|---|---|---|
| Super Admin | Keep (users, reassign, reports) | Drop it; Dept Admins get full user control and a "Forward to department" action |
| User deletion | Soft delete | Hard delete if soft delete causes issues |
| Charts | Static charts | Counts and tables only |
| Search scope | Role-scoped "contains" search on list pages | Extend: campus-wide issue search for students, filters by date, smarter matching |
| Header, top-area spacing and layout density | Calmer header spacing (v1.2 mockups). Team note (FB-13): pages with many buttons feel cluttered; padding and spacing are reviewed after the first full build | Revisit after usability testing; adjust padding, spacing and button grouping in the polish iteration |
| Logic gaps from hands-on testing | Team note (FB-13): gaps found in hands-on testing after the first full build are logged as FB/CR items and fixed in a polish iteration | Fix within the sprint that built the feature, if small |
| Supporter notifications | Only the reporter is notified | Also notify students who pressed "Me too" |
| Due date after reopen | Original due date kept (may show overdue) | Admin sets a new due date on Start work |
| Admin file access | Console twin `console:attachment` sharing the helper `send_attachment()` (Sprint 3) | One shared file URL for all roles |
| Super Admin acting on another department | No extra notification to that department's admins | Notify the department's admins when the Super Admin acts on their complaint |
| Reassign and the category | Category kept on reassign (D2) | The Super Admin re-picks a category of the new department |
| Reassign and the old department | Only the reporter and the new department's admins are notified | Also notify the old department's admins, so the complaint does not silently leave their queue (I-86) |
| Login protection (FB-16) | No protection beyond Django's password checks; no code this sprint | First choice: a reCAPTCHA checkbox on the login page. Fallback: lock login for a few minutes after 5 failed attempts |

Instructor feedback and iteration changes are tracked in `08_iteration_log.md`.

## Ownership Register (report items)

The final report presents 14 items. Owners are kept in the planning project by design; this register records the numbers and features only, and commits and walkthroughs refer to the numbers (e.g. "#13").

| # | Feature |
|---|---|
| #1 | Login |
| #2 | Registration |
| #3 | Student dashboard |
| #4 | New complaint step 1 (duplicate check, Me too) |
| #5 | New complaint step 2 (details, evidence) |
| #6 | Complaint details (timeline, files, Withdraw) |
| #7 | Admin dashboard (cards, tables, charts) |
| #8 | Search (name, tracking ID, title, top bar) |
| #9 | Admin complaint actions |
| #10 | Super Admin user management |
| #11 | Confirm fix or reopen |
| #12 | Rating |
| #13 | Reports (SA-01) |
| #14 | Notifications and bell |

## Change History

| Date | Change | Files |
|---|---|---|
| Oct 2026 | Documentation set created (v1) | All |
| Oct 2026 | v1.1: search scope (C-18, VR-14), system workflow diagram, colour palette, iteration log | 02, 03, 04, 05, 08 |
| Oct 2026 | v1.2: header spacing; verification fixes (see `09_verification_report.md`) | 01–08 |
| Oct 2026 | v1.3: ER diagram; supported-complaint limited view and reopen due-date behaviour confirmed by team | 06, 07 |
| Oct 2026 | v1.4 (CR-09): Sprint 1 pre-build fixes from the Claude Code review (I-17 to I-30): sprint coverage, User model details, file and partial names, CSS tokens and classes, Super Admin sidebar, search fields, room format, ER footnote, version tags | 00, 01, 02, 04, 05, 06, 07, 08, 09, `diagrams/er_diagram.*` |
| Oct 2026 | Sprint 1 review: login type tabs and VR-15 (CR-10), three-zone top bar (CR-11), review fixes I-31 to I-35 (error pages, fast test hasher) | 02, 04, 05, 07, 08, 09, 10 |
| Oct 2026 | Sprint 2 pre-build doc fixes (CR-12, I-36 to I-52): two-step S-02, limited view fields, 5-file limit, private files, `submit()`, new properties and URL, seed plan | 01, 02, 03, 04, 05, 06, 07, 08, 09, 10 |
| Oct 2026 | Sprint 2 review notes: layout density and logic-gap keep-in-view rows (FB-13); optional gender and default avatars planned for Sprint 3 (FB-14, CR-13); screenshots folder | 00, 05, 07, 08 |
| Oct 2026 | Sprint 3 build: notification messages for Reject and Resolved (`03` §4); OP-11 email copies (FB-18); FB-17 Reject reason dropdown as a Sprint 4 idea; `ALLOWED_FROM`, `NOTE_STATUSES`, `department_admins()`, console templates and Sprint 3 classes in `05`; TC-62 to TC-82 and the Sprint 3 manual checklist in `10`; Iteration 3 in `08`; screenshots retaken | 02, 03, 04, 05, 07, 08, 10, screenshots |
| Oct 2026 | Sprint 3 doc-first changes: optional gender and avatars, VR-16 (CR-13); NSU Navy chrome and tokens (CR-14); login protection kept in view (FB-16); Sprint 3 decisions; fixes I-54 to I-64 | 01, 02, 03, 04, 05, 06, 07, 08, 09, 10, `diagrams/er_diagram.*` |
| Oct 2026 | Final mockups (CR-03 done, CR-15): `mockups/final/` with README, user stories `11`, Sprint 4/5 split in `01`, A-01 metric definitions and column trend charts in `02` §4, sprint notes and A-04 count scope in `04`, decisions, I-65 to I-68 | 00, 01, 02, 04, 07, 08, 09, 11, `mockups/final/` |
| Nov 2026 | Sprint 4 doc-first changes (CR-16): `reject_reason` and the reason list (D1), D2–D4, notification messages for Confirm, Reopen, Reassign and Rate, Reactivate row, `student_actions()`, `reopen_deadline`, `can_manage_account()`, account state rules, A-01 definitions and the A-02 `resolved=week` filter, A-04/A-05 scope, SA-02/SA-03 fields, VR-13 for all in-app accounts, account state badges, Sprint 4 classes, seed offset and additions, C-10/C-17 no longer kept in view, fixes I-69 to I-87; tag and old-version rules | 02, 03, 04, 05, 06, 07, 08, 09, 11, `mockups/final/README.md`, `diagrams/er_diagram.*`, CLAUDE.md, CONTRIBUTING.md |
| Dec 2026 | Sprint 5 doc-first changes (CR-17): A-01 chart and SA-01 definitions with the period rule, `User.suspended_at`, search rules and tabs, report and search functions, chart classes, seed UF-0015, FB-19, Rated history entry, favicon; ownership register; three-update plan; OP-10/OP-11 not picked; chat assistant planned (FB-20, CR-18); fixes I-88 onwards | 01, 02, 03, 04, 05, 06, 07, 08, 09, 10, 11, `diagrams/er_diagram.*`, `verify_docs.py`, CHANGELOG.md |
| Dec 2026 | Sprint 5 build and handover: resolution-time rule in `02` §4, `search_tabs()` in `05`, build decisions above, Iteration 5 in `08`, TC-59 and the Sprint 5 checklist in `10`, statuses in `11`, mockups and screenshots READMEs, walkthrough `walkthroughs/sprint-5.md` | 02, 05, 07, 08, 10, 11, mockups, screenshots, walkthroughs |
| Dec 2026 | FB-21 browser review: top bar grid (brand-left version rejected, centred brand with search left kept) and empty search tabs (`04` Layout and Search, `05` §5, `07`, `08`, `10` item 5 and TC-113, mockups README) | 04, 05, 07, 08, 10, mockups, screenshots |
