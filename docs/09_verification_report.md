# 09. Verification Report

Purpose: confirm that requirements, workflow, screens, data dictionary, diagrams, mockups and logs agree with each other before building. Re-run before every build phase and after any change to `03` or `05`.

## 1. Method

| # | Check | How | Result |
|---|---|---|---|
| V-01 | Every referenced ID (C, OP, VR, NFR, UC, FB, CR, screen) is defined | Automated scan of all files | Pass (after fixes) |
| V-02 | Every URL name used in `04` exists in `05` | Automated | Pass |
| V-03 | Every status in `03` has a badge class in `05` | Automated | Pass |
| V-04 | Every `ComplaintUpdate` action used in `03` is a choice in `05` | Automated | Pass (after adding `support`) |
| V-05 | Every field set in `03` §4 exists in `05` | Automated | Pass |
| V-06 | Button → URL slug → method → history action → status agree | Manual, action mapping table in `05` | Pass (after renaming `mark_resolved` to `resolve`) |
| V-07 | Permissions matrix agrees with validation rules and screens | Manual | Pass (after fixing VR-01) |
| V-08 | Notification recipients agree between C-11 and `03` §4 | Manual | Pass (after rewording C-11) |
| V-09 | Dashboard contents in `02` match `04` and the mockups | Manual | Pass (after adding missing items) |
| V-10 | Mockups only show data and buttons allowed by the rules | Manual | Pass (after removing "View details" from S-02) |
| V-11 | Every core feature traces to screens, rules, use cases and model elements | Traceability matrix (§3) | Pass |
| V-12 | Workflow diagram, transitions table, state diagram and status list agree | Manual | Pass |
| V-13 | Plan sprints cover every core feature | Manual | Pass (C-18 added to Sprint 4, moved to Sprint 5 by CR-15; C-15 added to Sprint 1 and C-10 to Sprint 3 in CR-09) |

## 2. Issues Found and Fixed

| # | Issue | Severity | Fix | Files |
|---|---|---|---|---|
| I-01 | Students could open supported complaints and duplicate matches, contradicting "students only see their own complaints" | High | VR-01 now defines a limited view for supported and duplicate complaints; "View details" removed from S-02 mockup | 02, 04, mockup S-02 |
| I-02 | Mockup history showed "Me too" entries, but supporting created no history record | Medium | Added `support` action; Me too writes a `ComplaintUpdate` | 03, 05, 06 |
| I-03 | Method `mark_resolved()` did not match URL slug `resolve` and history action `resolve` | Medium | Method renamed to `resolve()`; full action mapping table added | 05, 06 |
| I-04 | No model methods for Me too and Rate, though both are student actions | Medium | Added `support()` and `rate()`; added `find_duplicates()` | 05 |
| I-05 | Missing URLs: password change, mark all notifications read, create admin user | Medium | Added `accounts:password_change`, `notifications:mark_all_read`, `console:user_create` | 04, 05 |
| I-06 | Student-facing views had no home in the project structure | Medium | Placed in `complaints` app under the `student` namespace | 05 |
| I-07 | Custom user model did not say how email login works | Medium | `USERNAME_FIELD = "email"`; `full_name` replaces first/last name | 05 |
| I-08 | Duplicate rule was vague ("category and location") | Medium | Exact rule defined (category, building, normalized room, open status) | 03 |
| I-09 | C-11 notification recipients were narrower than `03` §4 | Low | C-11 reworded to match | 02 |
| I-10 | Dashboard spec missing items shown in mockups (supported card, notifications panel, reopened column, metric definitions) | Low | Spec updated; metrics defined | 02, 04 |
| I-11 | "Students affected" (mockups) vs "support count" (docs) | Low | Added `affected_count` = supporters + reporter | 02, 03, 05 |
| I-12 | Reopened complaints keep the old due date; behaviour was undocumented | Low | Documented in `03` §7; alternative added to keep-in-view | 03, 07 |
| I-13 | Search had no use case; Rating missing its User relationship in the ER diagram; Building enum missing | Low | UC-23 added; ER and class blueprint updated | 06 |
| I-14 | C-18 (search) not assigned to any sprint or person | Low | Added to Sprint 4 and the work split | 01 |
| I-15 | No seed data defined, though mockups and demo rely on it | Low | Seed departments, categories and demo accounts defined | 05 |
| I-16 | Example ID `CR-06` in the GitHub section clashed with real CR numbering | Low | Changed to `CR-xx` | 08 |
| I-17 | C-10 Withdraw and C-15 Profile had owners but no sprint; V-13 had been marked Pass | Medium | C-15 added to Sprint 1, C-10 to Sprint 3; V-13 note updated | 01, 09 |
| I-18 | `seed_demo` was described as seeding complaints, which do not exist until Sprint 2 | Low | Seed grows by sprint: Sprint 1 departments, categories, accounts | 05 |
| I-19 | Unclear whether inherited `username`, `first_name`, `last_name` are removed or left unused | Medium | Removed; custom `UserManager`; `REQUIRED_FIELDS = ["full_name"]` | 05 |
| I-20 | No names for the permission module, seed command or template partials | Medium | Added `accounts/permissions.py`, `seed_demo.py` path, `partials/topbar.html`, `sidebar.html`, `messages.html`, `status_badge.html` | 04, 05 |
| I-21 | Nobody was given access to the Django admin panel needed for C-16 | Medium | Super Admin accounts get `is_staff` and `is_superuser`; permissions matrix row added | 02, 05 |
| I-22 | `student_id` "unique when present" would clash on blank values for admins | Medium | Stored as NULL when empty (`null=True, blank=True, unique=True`), matching the ER diagram | 05 |
| I-23 | Mockup CSS is fixed-size (not responsive), lacks `badge-withdrawn`, repeats `:root`, and uses tokens and classes not in `05` | Medium | `05` §5–6 list all tokens, priority and component classes; `00` no longer says the mockup CSS is reused as-is | 00, 05 |
| I-24 | Super Admin could see all students on A-04 but had no sidebar link to it | Low | Students added to the Super Admin sidebar | 04 |
| I-25 | S-03 searched by title or tracking ID, but the Search table also matched room | Low | S-03 searches tracking ID, title or room | 04 |
| I-26 | `room` examples repeated the building ("NAC 512"), clashing with the separate `building` field and hotspot grouping | Low | `room` stores the label only (`512`, `L3`); pages show building + room; hotspots group by building + room; building labels defined | 05 |
| I-27 | ER diagram did not mention the undrawn `ComplaintUpdate.from_department` / `to_department` relationship | Low | Added to the figure footnote and the `06` caption | 06, diagrams |
| I-28 | VR-11 asks for an "Account inactive" message, but Django's default backend shows a generic login error | Low | `AllowAllUsersModelBackend` with the check in `confirm_login_allowed()` | 05 |
| I-29 | The notification bell's unread count depends on notifications, which are built in Sprint 3 | Low | Bell shown without a count until Sprint 3 | 04 |
| I-30 | Tag scheme in `08` (`v0.1-iter1`) differed from the real tag (`v0.1.3-planning`); tracking ID generation unspecified | Low | Tag scheme defined (planning `v0.1.x`, sprints `v0.2-sprint1` … , final `v1.0`); tracking ID = `UF-` + zero-padded pk | 05, 07, 08 |
| I-31 | After a failed profile save, the top bar showed the unsaved name | Low | Profile form edits a fresh copy of the user, not `request.user` | `accounts/views.py` |
| I-32 | `.claude/` (local tool config and worktrees) was not ignored by Git | Low | Added to `.gitignore` | `.gitignore` |
| I-33 | Test suite took about 50 s because of password hashing | Low | MD5 hasher when running tests only | `unifix/settings.py` |
| I-34 | 403 and 404 showed Django's plain pages with no way back | Low | `403.html` and `404.html` extend `base.html` with a link home | 04, 05, templates |
| I-35 | `/` routing by role was untested | Low | Verified correct (via the login page); test added | `accounts/tests.py` |
| I-36 | C-03 pointed to `03` §5 for the duplicate rule; the rule is in §6 | Low | Reference fixed | 02 |
| I-37 | VR-01's limited view omitted due date, students affected and date reported, which S-02 and its mockup show; the description was not mentioned | Medium | VR-01 lists the exact fields; no description | 02, 04 |
| I-38 | Submit had no model method, though `03` §4 and CLAUDE.md require one; the action mapping had no Submit row | Medium | `Complaint.submit()` added; Submit row in the action mapping | 05 |
| I-39 | S-02 writes a Notification, but notifications were planned for Sprint 3 | Medium | `Notification` model built in Sprint 2; list and bell stay in Sprint 3 | 07 |
| I-40 | S-01 read only Complaint and Rating, but shows supported complaints and notifications; Rate items need `Rating` (Sprint 4) | Low | Reads Support and Notification too; staged build noted | 04 |
| I-41 | The public timeline would name the reporter and other supporters, conflicting with VR-01 | Medium | Student pages name actors by role or department only | 02, 04 |
| I-42 | `support()` did not say whether closed complaints can be supported; own complaints among duplicate matches were not covered | Medium | Open statuses only (VR-09); own and supported matches labelled, without Me too | 02, 03, 04 |
| I-43 | `tracking_id` is unique and built from the primary key, which does not exist before the first insert | Low | Field is nullable; `save()` fills it right after the insert in the same transaction | 05 |
| I-44 | NFR-03 keeps attachments private, but nothing said how files are served; `05` §4 had no file URL | High | Files sent only by `student:attachment` after a permission check; random names on disk | 02, 05 |
| I-45 | VR-07 had no limit on the number of files | Low | At most 5 files per complaint | 02, 05 |
| I-46 | Badge classes use hyphens (`badge-under-review`) but status values use underscores; no name for the mapping | Low | `Complaint.status_badge_class` property | 05 |
| I-47 | "NAC 512" display had no property name; the S-02 mockup puts "SAC 304" in the Room box and labels the building "SAC – South Academic Building" | Low | `Complaint.location` property; mockup refresh noted in §4 | 05, 09 |
| I-48 | C-06 and `03` §5 defined overdue in different words | Low | C-06 refers to `03` §5 | 02 |
| I-49 | `08` Iteration 1 said 25 tests (35 after the review round); `v0.2-sprint1` still "planned"; README status said Sprint 1 | Low | Corrected | 08, README |
| I-50 | `01` §3 said retrospectives go in `07`; they are recorded in `08` iteration entries | Low | Corrected | 01 |
| I-51 | Nothing said whether inactive categories or departments can receive complaints | Low | S-02 lists active categories only; Submit re-checks | 03, 04 |
| I-52 | S-02 mockup shows a Remove link per file, which a plain file input cannot do | Low | One "Clear files" link | 04, 07 |
| I-53 | Opening a complaint in the Django admin crashed (`FieldError`): the read-only inlines listed auto-set fields such as `uploaded_at`. Found while taking screenshots | Medium | Inline fields are all read-only; complaints cannot be deleted in the admin either; TC-61 | `complaints/admin.py` |
| I-54 | `04` Layout and CR-11 describe a white top bar; CR-14 asks for an NSU Navy top bar, where the NSU logo would not read | Medium | Navy top bar and sidebar; logo on a white rounded tile; CR-14 replaces CR-11's white bar | 04, 05, 07 |
| I-55 | CR-13 put a gender-based avatar on the A-03 reporter card, which would show the reporter's gender to admins | Medium | VR-16: gender-based avatars only for the user themselves; everyone else sees the neutral avatar | 02, 04, 05, 07 |
| I-56 | `05` §4 had no console file URL, although `07` planned a console twin of `student:attachment` | Medium | `console:attachment` added, sharing `send_attachment()` | 04, 05, 07 |
| I-57 | `allowed_actions(user)` was listed under Properties although it takes an argument; `05` §1 still used `mark_resolved()` as an example | Low | Listed as a method with its return shape; example is `resolve()` | 05 |
| I-58 | `10` §5 put VR-06 (reopen window) in Sprint 3, but reopen is Sprint 4; VR-04 is only partly covered in Sprint 3 | Low | VR-06 moved to Sprint 4; VR-04 split (reject and resolve in Sprint 3, reopen in Sprint 4) | 10 |
| I-59 | The seed was to call the real action methods from Sprint 3, but `confirm()` and `reopen()` are Sprint 4 | Low | Confirm and reopen steps keep direct writes until Sprint 4 | 05, 07 |
| I-60 | Withdraw notified nobody, so a complaint silently left the department queue; nothing said whether the Super Admin's actions notify the department | Low | Withdraw notifies the department's admins; Super Admin actions add no notification (keep in view) | 02, 03, 07 |
| I-61 | Add note was limited to open statuses, so admins could not add a note to a Resolved complaint | Low | Allowed on open statuses and Resolved; not on Closed, Rejected or Withdrawn | 03, 04, 05, 07 |
| I-62 | `04` still said the bell has no count until Sprint 3; S-01 latest notifications, A-02 search and the A-03 link to A-05 had no sprint | Low | Bell count and S-01 notifications in Sprint 3; A-02 `?q=` now (top-bar search in Sprint 4); A-05 link disabled until Sprint 4 | 04 |
| I-63 | `01` Sprint 3 row listed only "5 action buttons"; `08` showed `v0.3-sprint2` as planned and CR-12 as Accepted, and lacked FB-15, FB-16 and CR-14 | Low | `01` row lists the full Sprint 3 scope; `08` updated | 01, 08 |
| I-64 | NSU Gold has very low contrast on white (about 1.6:1), so it cannot carry a state on its own | Low | Gold is an accent only: on navy, or beside another state cue | 04, 05, 07 |
| I-65 | `11` user stories and the planned captions use a Sprint 5 that `01` did not have; `04` still put search in Sprint 4 | Medium | `01` splits Sprint 4 and Sprint 5; `04` search, A-01 charts and SA-01 say Sprint 5 (CR-15) | 01, 04 |
| I-66 | A-01 cards "New" and "Resolved this week" had no definition | Medium | New = `submitted`; Resolved this week = `resolved_at` in the last 7 days (`02` §4) | 02 |
| I-67 | A-04 "complaints count" did not say whose complaints a Dept Admin counts | Low | Counts cover the viewer's scope: own department for a Dept Admin (VR-02) | 04 |
| I-68 | `02` §4 trend charts were "(line)", which CSS bars cannot draw without JavaScript | Low | Trend charts are columns (CR-15) | 02 |
| I-69 | `03` §4 had no notification messages for Confirm fix, Reopen, Reassign and Rate; the seed used its own wording | Medium | Messages and events defined (CR-16) | 03, 07 |
| I-70 | `03` §4 had no Reactivate row; the Reject row and message did not carry the reason list (FB-17) | Low | Reactivate row; Reject writes `reject_reason`, history note = details; message "<Reason label>[: details]" | 03 |
| I-71 | C-10 and C-17 were still "(Keep in view)" though both are core; so were `03` §1 `withdrawn` and the Withdraw and Student rating rows of `07` Keep in View | Low | Tags and rows removed; decision recorded | 02, 03, 07 |
| I-72 | `07` said C-18 reuses `?q=` in Sprint 4 (two rows); the top bar and sidebar still say search and reports arrive in Sprint 4 | Low | Sprint 5 in `07`; template texts fixed in the Sprint 4 build | 07, templates |
| I-73 | `04` S-04 and mockup README check #10 limited Confirm fix to the 7-day window, contradicting D4 | Medium | Confirm fix at any time; Reopen disabled after the window with "Reopen window ended <date>" | 04, `mockups/final/README.md` |
| I-74 | `05` did not say that a user suspended or deleted while signed in is signed out on the next request (built in Sprint 1, TC-07) | Low | Documented: `role_required()` in `accounts/permissions.py`; TC-97 tests it from the console | 05, 07 |
| I-75 | SA-03 (`04`, US-26 AC2, mockup 09) had no password fields, though an added admin needs one (D3); editing a student from A-05 had no field list | Medium | Add admin with a temporary password twice; separate field lists for editing an admin and a student | 04, 11 |
| I-76 | Mockup 09 required `@northsouth.edu` for admins citing VR-13, which covered student registration only; `User.clean()` checks students only | Medium | VR-13 extended to every account created in the app; Django admin and `createsuperuser` unchanged | 02, 05, 07 |
| I-77 | Mockup 04 named the reject fields `reason_code` and `reason_details`, unlike `reject(actor, reason, details)` | Low | Form fields `reason` and `details` | 04, 07, `mockups/final/README.md` |
| I-78 | Mockups showed rule IDs (VR-06, VR-10, VR-02, VR-11, VR-13, FB-17) in text users see; built pages never do | Low | No rule IDs in page text | 07, `mockups/final/README.md` |
| I-79 | The mockups show the seed four days after it ran, with the Sprint 4 additions on the viewing day, and Rafiq's older notifications read (bell 1); a fresh seed differed (Super Admin A-01 overdue and due-soon rows, "reopen by" dates, bell 16) | Medium | Seed timeline offset `TIMELINE_OFFSET_DAYS` (4); Rafiq's older notifications marked read before the additions | 05, 07, `mockups/final/README.md` |
| I-80 | A-05 did not say what a Dept Admin sees: which students, and whose complaints, supports and ratings | Medium | Students who filed in the department only (others 404); everything in the department's scope (VR-02) | 04 |
| I-81 | Nothing said what S-04 shows once a complaint is rated; S-01 still had the staged "Rate … in Sprint 4" line | Low | "Your rating: <n> ★" and the comment, no buttons; S-01 stages updated | 04, 07 |
| I-82 | No CSS classes for account states; the mockups reused status badge classes | Low | `badge-active`, `badge-suspended`, `badge-deleted` | 05, 07 |
| I-83 | The A-01 "Resolved this week" card (resolved in the last 7 days, any status) opened `?status=resolved`, a different set; "Due in next 3 days" and "Most supported" were defined only in the mockup README | Medium | A-02 `resolved=week` filter, card opens `?status=all&resolved=week`; definitions in `02` §4 and `04` A-01 | 02, 04, 07 |
| I-84 | TC-49 assumes every seed notification has a history row at the same time; Rate writes a `Rating` row and no history | Low | TC-49 also accepts the rating's time (Sprint 4 build) | 10 |
| I-85 | `05` `ALLOWED_FROM` listed only the Sprint 3 actions; `Rating` is in `05` but not built yet | Low | `confirm`, `reopen`, `reassign` added; `Rating` built with migration `complaints/0003` | 05 |
| I-86 | Reassign notifies the reporter and the new department's admins, so the complaint silently leaves the old department's queue (as Withdraw did before I-60) | Low | Kept in view | 07 |
| I-87 | `08` still listed `v0.4-sprint3` as planned; `CHANGELOG.md` kept Sprint 3 under Unreleased after the tag; no rule for a tag outside `main` or for running old versions | Low | Version table, CHANGELOG section, tag and old-version rules | 07, 08, CHANGELOG.md, CLAUDE.md, CONTRIBUTING.md |
| I-88 | `02` §4 and `04` SA-01 did not say which SA-01 figures follow the date filter; the default range, hotspot order and limit, the scorecard "Reopened" and the order of "Recently suspended users" were only in the mockup README or nowhere | Medium | SA-01 period rule table in `02` §4 (now vs in period, captions say which); `04` SA-01 written out | 02, 04, 07 |
| I-89 | Mockup 07: Active students (9) linked to all students (10 rows with Arif); Average resolution time and Average rating linked to Reports itself | Medium | Active students opens `?role=student&state=active`; the other two are plain cards; logged as differences from mockup 07 | 04, 07, `mockups/final/README.md` |
| I-90 | Mockup 07 "Across 4 departments" under Total open, though Housekeeping had no open complaint | Low | Counts departments with at least one open complaint | 02, 07 |
| I-91 | Chart rules were only in the mockup figures: tallest column at 85 %, status order, category and department order | Low | Written in `02` §4 | 02, 07 |
| I-92 | The trend charts depend on the viewing day: the mockups' week and month buckets come back only when "today" is Saturday 31 Oct | Low | Trends are compared with the mockups by their totals | 07, `mockups/final/README.md` |
| I-93 | `04` sent Super Admin search results to A-02 and SA-02, while mockups 13 and 14 (Dept Admin only) use a Students tab | Medium | Super Admin tabs Complaints, Students, Users; Dept Admin Complaints, Students | 04, 07 |
| I-94 | Mockups 13 and 14 show a rule ID in the subtitle, a Students tab without its search form and a plain "Active"; the "Search results" title was not in `04` | Low | No rule ID (I-78); each tab is the built page; title and sub in `04` | 04, 07, `mockups/final/README.md` |
| I-95 | `05` §2 said `unifix.js` draws charts, against CR-15 (no JavaScript) | Low | Line corrected | 05 |
| I-96 | `link-disabled` was described in `05` but used by no template; `04` still said search stays disabled | Low | Class retired; `04` top bar describes the search form | 04, 05 |
| I-97 | The mockup chart classes `bar` and `col` have no component prefix (`05` §1) | Low | `chart-bar` and `chart-col` in the app; `mockup.css` unchanged; mapping in `05` §5 | 05, 07 |
| I-98 | The chat assistant (FB-20) would be referenced as C-19 and CR-18 before either was defined, which V-01 flags; it overlaps OP-02 | Low | CR-18 defined as Proposed; `verify_docs.py` lists C-19 as a planned ID until `02` defines it in Sprint 6; OP-02 settled then | 07, 08, `verify_docs.py` |
| I-99 | `08` listed CR-15 after CR-16 and kept CR-13, CR-14 and CR-16 "Accepted" though done; the tag lists in `07` and `08` stopped at `v0.5-sprint4` | Low | Order and statuses fixed; `v0.6-sprint5` added | 07, 08 |
| I-100 | `CHANGELOG.md` kept Sprint 4 under Unreleased after `v0.5-sprint4` was tagged (I-87 rule) | Low | Moved under `[0.5-sprint4]` | CHANGELOG.md |
| I-101 | V-13 still said C-18 was added to Sprint 4; §4 still listed keep-in-view rows that CR-17 closes | Low | Corrected | 09 |
| I-102 | `11`: the status line said `v0.5` would be tagged after the merge; US-17 AC3 used "(S4)" instead of the version; the coverage note planned "Updates 2–4" | Low | Corrected: three updates in total | 11 |
| I-103 | `01` had no Sprint 6, though `07` plans the chat assistant there | Low | Sprint 6 row (planned) | 01 |
| I-104 | The mockups README says UF-0015 is "not shown anywhere", but the Sprint 5 seed adds UF-0015 | Low | README line updated at the Sprint 5 handover | `mockups/final/README.md` |
| I-105 | `04` SA-01 did not read `ComplaintUpdate`, which the scorecard "Reopened" counts | Low | Added to its R line | 04 |
| I-106 | R-01–R-36 Sprint 3 checklist: superseded by the test suite and the Sprint 5 browser check | Low | Not carried over; no separate list kept | 09 |
| I-107 | A new complaint card with editable category and location would let a student skip the duplicate check (`03` §6) | Medium | Location read-only on the card with a Change chip that repeats the check (G1) | 03, 04, 05, 07 |
| I-108 | Withdraw, Add note, Reassign, Me too and Suspend/Reactivate are not in `allowed_actions()` or `student_actions()`, which the plan named as the chat's availability check | Low | `action_check()` uses the existing method or constant for each (`ALLOWED_FROM`, `can_add_note()`, `can_manage_account()`, the S-02 labels) | 05 |
| I-109 | The A-02 and SA-02 filters and the A-01 "Due in next 3 days" and "Most supported" tables were written inside the views, so the chat could not give the same rows | Low | Moved unchanged to `queue_rows()`, `user_rows()`, `due_soon()`, `most_supported()`; `student_scope()` to `accounts/permissions.py` | 05 |
| I-110 | Chips-only use needs a way to fill free-text and choice fields without the language model | Low | Slot filling: the field asked for is filled by the next typed message; choices must match (G4) | 03, 05, 07 |
| I-111 | `verify_docs.py` knew no `CH-` screen prefix; `04` said 18 screens; `00` listed no CH-xx IDs | Low | CH added to both screen patterns; 19 screens; CH-xx | 00, 04, `verify_docs.py` |
| I-112 | `07` said the report has 14 items and Update 3 shows Sprint 5; `11` covered C-01 to C-18 only; CLAUDE.md forbade heavy AI features without an OP item | Low | 16 items; Update 3 shows `v1.0`; C-19 covered; CLAUDE.md line for C-19 (CR-18) | 07, 11, CLAUDE.md |
| I-113 | Sprint 5 leftovers after the `v0.6-sprint5` tag: `08` still had the version planned and CR-17 Accepted; the `07` tag row stopped at `v0.5-sprint4`; `11` status line and US-22 labels said S4/S5; CHANGELOG kept Sprint 5 under Unreleased | Low | Corrected; CHANGELOG `[0.6-sprint5]` | 07, 08, 11, CHANGELOG.md |
| I-114 | Typed chat messages go to an outside service, which `02` did not mention | Low | NFR-03 line and a note under the message box | 02, 04, 07 |
| I-115 | Found in the Sprint 6 handover: with no language model, Suspend and Reactivate could only be reached by typing, so chips alone did not cover every Super Admin card | Low | `student_record` and a single `find_user` match offer Suspend or Reactivate as a chip when `account_check()` allows it (TC-131) | 04, 05 |
| I-116 | Found in the Sprint 6 live check (08, S8): the model sees only the student's intents, so "verify UF-0006 with high priority" was read as `confirm` (twice); the field check stopped it, but the reply began "Good, let's confirm the fix." instead of a refusal | Low | The model answers `none` when nothing fits; `other_role_intent()` finds another role's action named in the text and gives "That isn't something you can do here."; a typed request's opener only after its intent and fields pass the checks (TC-136). The live re-run still gave `confirm`, so the refusal also overrides the role's own intent when the text names another role's action and none of the picked intent's words (`intent_words()`) | 03, 05, 08, 10 |
| I-117 | FB-22 (Ahnaf's browser review of the chat): no next step after "✓ Done", the line easy to miss with the panel closed, list rows not tappable, A-02 not newest first, old chips replayed live, no way out of a waiting question but Cancel | Low | Guided next-step chips; auto-reopen only for "✓ Done"; Open chips on rows; A-02 and the chat's queue sorted by Last updated by default (`07` Oct 2026 and Q4 amended); latest message only with live chips; a typed tracking ID or chip label, or **Menu**, leaves a waiting question (TC-137 to TC-142, TC-78 updated) | 03, 04, 05, 07, 08, 10 |

## 3. Traceability Matrix

| Feature | Screens | Rules | Use cases | Model elements |
|---|---|---|---|---|
| C-01 Accounts and roles | P-01, P-02 | VR-11, VR-13, VR-15, VR-16 | UC-01, UC-02 | `User.role`, `account_state`, `login_type`, `gender` |
| C-02 Submission | S-02 | VR-07, VR-08 | UC-03 | `Complaint.submit()`, `Attachment` |
| C-03 Duplicates and Me too | S-02, S-03 | VR-01, VR-09 | UC-04, UC-05 | `find_duplicates()`, `support()`, `Support` |
| C-04 Routing | S-02, A-02 | VR-02 | UC-03 | `Complaint.department`, `Category.department` |
| C-05 Action buttons | A-03 | VR-02, VR-03 | UC-11 to UC-16 | Action mapping (`05`) |
| C-06 Verify, priority, due date | A-03, A-01, A-02 | VR-05 | UC-12 | `verify()`, `priority`, `due_date`, `is_overdue` |
| C-07 Resolve with proof | A-03, S-04 | VR-04 | UC-15 | `resolve()`, `Attachment.kind=proof_of_fix` |
| C-08 History | S-04, A-03 | VR-01 | UC-06, UC-16 | `ComplaintUpdate` |
| C-09 Confirm or reopen | S-01, S-04 | VR-04, VR-06 | UC-07, UC-08 | `confirm()`, `reopen()`, `can_reopen` |
| C-10 Withdraw | S-04 | VR-03 | UC-10 | `withdraw()` |
| C-11 Notifications | S-05, A-06 | VR-01, VR-02 | UC-21 | `Notification` |
| C-12 User records | A-04, A-05, SA-02, SA-03 | VR-11, VR-12 | UC-17, UC-18 | `User.suspend()`, `soft_delete()` |
| C-13 Super Admin control | A-03, A-02 | VR-12 | UC-19 | `reassign()` |
| C-14 Dashboards | S-01, A-01, SA-01 | VR-01, VR-02 | UC-20 | Aggregates over `Complaint`, `Rating`, `ComplaintUpdate`, `User.suspended_at` (`console/reports.py`) |
| C-15 Profile | S-06, A-07 | VR-16 | UC-22 | `User`, `gender`, `avatar_kind` |
| C-16 Setup | Django admin | – | – | `Department`, `Category` |
| C-17 Rating | S-01, S-04 | VR-10 | UC-09 | `rate()`, `Rating` |
| C-18 Search | Top bar → S-03, A-02, A-04, SA-02 | VR-14 | UC-23 | `complaints/search.py`, `visible_complaints()` (`icontains`) |
| C-19 Chat assistant | CH-01 (every signed-in page) | VR-01 to VR-14 through the existing actions | UC-24 | `assistant` app (`05` §8); no models |

## 4. Remaining Open Items (decided later, not inconsistencies)

- Keep-in-view items in `07_decision_log.md` (Super Admin fallback, soft delete, charts, search extension, header spacing and layout density, logic gaps from hands-on testing, supporter notifications, due date after reopen, admin file access, Super Admin acting on another department, reassign and the category, reassign and the old department, login protection). The suspension date and the top bar at 700–960 px (FB-19) were closed by CR-17 in Sprint 5.
- Mockups (CR-03) are done: every screen has a screenshot or a mockup, indexed in `mockups/final/README.md` (CR-15). The four first drafts (`mockups/s01`, `s02`, `a03`, `sa01`) are kept as superseded history. V-10 re-checked for every final mockup: only the buttons the rules allow for the shown status and role, and no gender on admin pages (VR-16).
- Sprint dates depend on semester deadlines.
- The submitted proposal (v2 PDF) predates these decisions and is superseded by this documentation set.
- Course diagrams (use case, class, ER, sequence, activity) still to be drawn from `06`.

## 5. How to Re-run

1. Run the automated checks (V-01 to V-05) with the verification script kept alongside these docs.
2. Walk through the manual checks V-06 to V-13 for any section that changed.
3. Log new issues here as I-54, I-55, … and link fixes to a CR in `08_iteration_log.md`.
