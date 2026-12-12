# UniFix Screenshots (Sprints 3 to 6)

Evidence of the current interface, taken from the local development server with fresh `seed_demo` data (headless Chrome, 1366 px wide; phone shots at 375 px, 2x). Branch `feature/sprint-3`, October 2026. **Sprint 4** (branch `feature/sprint-4`, November 2026): the shots marked *(Sprint 4)* were taken after a database reset (`db.sqlite3` and `media/` deleted, `migrate`, `seed_demo`), with the same headless Chrome sizes; the S-01 and A-01 shots were retaken. The A-03 shots `admin/11` to `17` and `20` were retaken in Sprint 4 too, in the same states, so they show the "View student record" link to A-05 and the Sprint 4 seed dates (`TIMELINE_OFFSET_DAYS`, `docs/05` §7). Since Sprint 3 every page has the NSU Navy top bar and sidebar (CR-14), so the Sprint 2 shots were retaken; only the Django admin shots (`admin/04` to `admin/07`) are from Sprint 2, because the Django admin is unchanged.

**Sprint 5** (branch `feature/sprint-5`, December 2026): after a database reset and `seed_demo` (run twice; the second run adds nothing), same headless Chrome sizes. A-01 (charts) and S-01 at phone width (FB-13 spacing) were retaken; SA-01, the search results tabs, the top bar at 900 px (FB-19), the A-03 Rated entry and UF-0015 are new. Marked *(Sprint 5)*.

**Sprint 6** (branch `feature/sprint-6`, December 2026): CH-01 chat assistant shots only, in `chat/`. Taken from a separate copy of the branch after `migrate` and `seed_demo` run twice (the second run adds nothing), headless Chrome 1366 × 768 (phone 375 px, 2×), with `LLM_API_KEY` empty, so every step is a tapped chip or a typed answer to the question asked. The read-only Super Admin shots were taken first so the report shows the seed figures; the cards were then posted for real (UF-0016 submitted, UF-0012 verified, Priya Saha suspended). Other screenshots were not retaken in this sprint (the stale ones listed below are retaken later), except the A-02 shots whose row order changed with the default sort (FB-22): `admin/08`, `09`, `19`, `23` and `35`, retaken before the chat shots from the same fresh copy (`admin/10` already used Last updated). The chat shots were retaken for FB-22 (guided next step, Open chips, Menu, the panel reopening for ✓ Done) and `chat/20` and `21` added.

**FB-21 top bar (December 2026, before the Sprint 5 merge):** the search moved into the left zone, the brand stays centred and the tools have the whole right zone, with width steps (`04` Layout). The Sprint 5 shots above and below, plus `admin/40` and `admin/41`, were retaken with it.

**Stale top bar:** these older shots still show the earlier bar (brand centred, empty left zone, search and tools squeezed into the right third). The page content below the bar is still correct; retake them when the pages next change. `public/01` to `04` (only the brand: unchanged apart from the bar's padding); `student/01` to `11`, `13` to `21`; `admin/02`, `08` to `21`, `23` to `32`. Not affected: `admin/04` to `07` (the Django admin has its own header). They were not retaken in one run because several show states made by hand at the time (open forms, refused uploads, the Sprint 3 and Sprint 4 seed days), which the current seed does not reproduce.

Demo accounts: see the README ("Demo accounts").

## Public (P-01, P-02)

| File | Shows |
|---|---|
| `public/01-login-student-tab.png` | P-01 Login, Student tab (default) with the register link; gold underline accent on the active tab (CR-14) |
| `public/02-login-staff-tab.png` | P-01 Login, Staff tab: "Staff accounts are created by the Super Admin" |
| `public/03-login-wrong-tab-refused.png` | A student account on the Staff tab is refused (VR-15) |
| `public/04-register.png` | P-02 Student registration with the optional gender field (CR-13) |

## Student (S-01 to S-06), as Rafiq Hasan

| File | Shows |
|---|---|
| `student/01-home.png` | S-01 Home: cards, recent complaints, needs your action, latest notifications (Sprint 3) |
| `student/02-my-complaints.png` | S-03 My complaints: own and supported, status badges, overdue flags |
| `student/03-my-complaints-filtered.png` | S-03 filtered by status (In progress) |
| `student/04-new-complaint-step1.png` | S-02 step 1: category (grouped by department), building, room |
| `student/05-new-complaint-duplicate-match.png` | S-02 duplicate check: another student's open complaint with Me too (C-03) |
| `student/06-new-complaint-own-match.png` | S-02 duplicate check: own complaint labelled "You reported this" (VR-09) |
| `student/07-new-complaint-step2.png` | S-02 step 2: location read-only with Change; title, description, files |
| `student/08-new-complaint-file-refused.png` | A PDF renamed `.jpg` is refused; the text is kept (VR-07) |
| `student/09-detail-reporter-full-view.png` | S-04 full view for the reporter: evidence, proof of fix (C-07), timeline by department |
| `student/10-detail-supporter-limited-view.png` | S-04 limited view for a supporter: no description, files or names (VR-01) |
| `student/11-profile.png` | S-06 Profile with own avatar and the optional gender field (CR-13, VR-16) |
| `student/12-phone-home.png` | S-01 at phone width (NFR-05): stat cards two per row (FB-13) *(Sprint 5: retaken)* |
| `student/13-phone-duplicate-match.png` | S-02 duplicate check at phone width |
| `student/14-notifications.png` | S-05 Notifications: unread highlighted, Mark all as read, bell count (C-11) |
| `student/15-detail-withdraw-confirm.png` | S-04 Withdraw confirmation on a Submitted complaint (C-10) |
| `student/16-phone-detail-proof-of-fix.png` | S-04 with proof of fix at phone width |
| `student/17-phone-notifications.png` | S-05 at phone width |
| `student/18-detail-resolved-confirm-reopen.png` | S-04 Resolved (UF-0001): Confirm fix, Reopen form open with the deadline and a reason (C-09, VR-04, VR-06) *(Sprint 4)* |
| `student/19-phone-detail-resolved-confirm-reopen.png` | The same at phone width *(Sprint 4)* |
| `student/20-detail-closed-rate.png` | S-04 Closed (UF-0005): Rate form, 1–5 stars and a comment (C-17, VR-10) *(Sprint 4)* |
| `student/21-detail-rated.png` | S-04 Closed and rated (UF-0013, Zubair Ahmed): "Your rating 4 ★", no buttons *(Sprint 4)* |
| `student/22-search-my-complaints.png` | S-03 searched for "bin" (Sakib Hossain), the top bar shows the same `q` (C-18) *(Sprint 5)* |
| `student/23-home-reopen-window-ended.png` | S-01 for Sakib Hossain: UF-0015 with Confirm fix and a disabled Reopen, "Reopen window ended <date>" (D4); bell 4 *(Sprint 5)* |

## Admin (A-01 to A-03, A-06, Django admin)

| File | Shows |
|---|---|
| `admin/01-dept-admin-dashboard.png` | A-01 Dept Admin (Facilities Management): cards 0 / 1 / 2 / 0 / 4.0, Overdue, Due in next 3 days, Most supported, charts By status, By category, Weekly trend (C-14) *(Sprint 5: retaken)* |
| `admin/02-dept-admin-student-page-403.png` | A Dept Admin opening a student page gets the friendly 403 |
| `admin/03-super-admin-dashboard.png` | A-01 Super Admin, all departments: 2 / 2 / 4 / 1 / 4.0, rows with their department, the three charts (Resolved 2 with UF-0015) *(Sprint 5: retaken)* |
| `admin/04-django-admin-home.png` | `/django-admin/` home (C-16) *(Sprint 2)* |
| `admin/05-django-admin-complaints.png` | Seeded complaints, read-only list *(Sprint 2)* |
| `admin/06-django-admin-complaint-readonly.png` | One complaint with its files, history and supporters, view only *(Sprint 2)* |
| `admin/07-django-admin-categories.png` | Categories and their routing departments *(Sprint 2)* |
| `admin/08-queue-dept-admin.png` | A-02 queue (IT Services): open complaints, most recently updated first (Sprint 6 default, FB-22; was soonest due first), filters *(retaken Sprint 6)* |
| `admin/09-queue-overdue-filter.png` | A-02 "Overdue only" (Facilities Management): overdue rows flagged, most recently updated first *(retaken Sprint 6)* |
| `admin/10-queue-super-admin-all.png` | A-02 for the Super Admin: all departments and statuses, department filter |
| `admin/11-detail-submitted-action-bar.png` | A-03 on a Submitted complaint (UF-0006, IT admin): Start review enabled, other buttons with "Available after …" hints; reporter card with the neutral avatar (VR-16) and the A-05 link *(Sprint 4: retaken)* |
| `admin/12-detail-verify-form-open.png` | A-03 Verify inline form (priority, due date) opened without JavaScript (UF-0012, Under review) *(Sprint 4: retaken)* |
| `admin/13-detail-verify-error.png` | Verify on UF-0012 with today's date refused; the form stays open with the error (VR-05); nothing saved *(Sprint 4: retaken)* |
| `admin/14-detail-resolve-form-open.png` | A-03 Mark resolved form (note, optional proof photo) on an overdue complaint (UF-0002); grouped Me too history *(Sprint 4: retaken)* |
| `admin/15-detail-resolved-proof-history.png` | A-03 after Resolve (UF-0001): proof of fix through `console:attachment`, history with names *(Sprint 4: retaken)* |
| `admin/16-detail-internal-note-add-note.png` | A-03 with an internal note (marked "Internal") and the Add note form (public or internal) (UF-0004) *(Sprint 4: retaken)* |
| `admin/17-detail-super-admin-other-department.png` | The Super Admin on a Security complaint (UF-0011): full action bar (C-13), own note in the history *(Sprint 4: retaken)* |
| `admin/18-notifications.png` | A-06 Notifications for the Facilities admin |
| `admin/19-phone-queue.png` | A-02 at phone width (Facilities Management, Last updated): the table scrolls inside its card *(retaken Sprint 6)* |
| `admin/20-phone-detail-actions.png` | A-03 at phone width with the Mark resolved form open (UF-0002) *(Sprint 4: retaken)* |
| `admin/22-phone-dept-admin-dashboard.png` | A-01 (Facilities) at phone width: tables scroll inside their cards, charts fit the screen *(Sprint 5: retaken)* |
| `admin/23-queue-resolved-this-week.png` | A-02 opened from the "Resolved this week" card: `?status=all&resolved=week`, one row as the card says (CR-16), sort Last updated *(Sprint 4; retaken Sprint 6)* |
| `admin/24-detail-reject-reason-open.png` | A-03 Under review (UF-0012, IT admin): Reject with the reason dropdown and optional details (FB-17) *(Sprint 4)* |
| `admin/25-detail-super-admin-reassign.png` | A-03 Submitted (UF-0010, Security) as the Super Admin: Reassign card open with IT Services and a reason (C-13, VR-12); reporter card links to A-05 *(Sprint 4)* |
| `admin/26-students-dept-admin.png` | A-04 Students (Facilities admin): Ayesha, Rafiq, Zubair with Facilities counts, read-only (VR-02) *(Sprint 4)* |
| `admin/27-student-detail-dept-admin.png` | A-05 Rafiq Hasan as the Facilities admin: Facilities complaints only, no buttons *(Sprint 4)* |
| `admin/28-student-detail-super-admin.png` | A-05 Rafiq Hasan as the Super Admin: Edit, Suspend, Delete; all complaints; "No ratings given yet" (VR-12, VR-16) *(Sprint 4)* |
| `admin/29-users.png` | SA-02 Users: 15 accounts, role/department/state filters, Arif Mahmud Suspended (C-12) *(Sprint 4)* |
| `admin/30-phone-users.png` | SA-02 at phone width *(Sprint 4)* |
| `admin/31-add-admin.png` | SA-03 Add admin with the temporary password fields (D3, VR-13) *(Sprint 4)* |
| `admin/32-edit-admin.png` | SA-03 Edit Nusrat Karim (Dept admin) with Suspend and Delete *(Sprint 4)* |
| `admin/33-reports.png` | SA-01 Reports, last 6 months: cards with "now" / "in period" captions, scorecard, hotspots, recently suspended users, three charts (C-14) *(Sprint 5)* |
| `admin/34-phone-reports.png` | SA-01 at phone width *(Sprint 5)* |
| `admin/35-search-complaints-tab.png` | Top-bar search "Rafiq" as the Facilities admin: Complaints (2) tab on A-02 (C-18, VR-14), most recently updated first *(Sprint 5; retaken Sprint 6)* |
| `admin/36-search-students-tab.png` | The same search, Students (1) tab on A-04 *(Sprint 5)* |
| `admin/37-search-users-tab.png` | Super Admin search "admin": Complaints, Students and Users tabs, Users (5) on SA-02 *(Sprint 5)* |
| `admin/38-detail-rated-history.png` | A-03 UF-0013: the history ends with "Rated 4 ★" by Zubair Ahmed and his comment *(Sprint 5)* |
| `admin/39-top-bar-900.png` | The top bar at 900 px: search icon left, brand centred, bell icon with the number, avatar and Log out right (FB-19, FB-21) *(Sprint 5)* |
| `admin/40-search-students-empty.png` | Search "chair" as the Facilities admin: Students (0) tab with "No students match “chair”. Student search looks at name, student ID and email." (FB-21) *(Sprint 5)* |
| `admin/41-top-bar-1024.png` | A-01 at 1024 px as the Facilities admin (longest role line): search left, brand centred, bell icon, name only, Log out; nothing overlaps (FB-21) *(Sprint 5)* |

## Chat assistant (CH-01, Sprint 6)

| File | Shows |
|---|---|
| `chat/01-student-chips.png` | S-01 as Rafiq Hasan with the panel open (380 px box, bottom right): greeting and the student chips; the note under the message box (NFR-03) |
| `chat/02-student-track-answer.png` | Track a complaint → UF-0003: status, location, due date, students affected, latest step and the S-04 link (VR-01 full view for the reporter) |
| `chat/03-student-explain.png` | What can I ask? → Explain a rule → Reopen window: the fixed text (7 days, D4) and the link; Another topic |
| `chat/04-student-duplicate-me-too.png` | As Zubair Ahmed: New complaint → Air conditioning, SAC, 304 → UF-0002 with the VR-01 summary and Me too; Continue, Change, Cancel (C-03) |
| `chat/05-student-new-complaint-card.png` | The new complaint card: category and location read-only, title, description, attachments, Submit (the S-02 form, posting to `student:complaint_new`) |
| `chat/06-student-done.png` | After Submit: S-04 for UF-0016 with the page's message; the panel opens by itself (FB-22) and shows "✓ Done: UF-0016 submitted and sent to IT Services." once, with **Track UF-0016** and **Menu** |
| `chat/07-student-fallback.png` | A message the chips-only assistant can't read: "I didn't catch that. Pick one:" with the chips |
| `chat/08-phone-student-my-complaints.png` | 375 px: the bottom sheet with My complaints, 5 rows each with an **Open** chip (FB-22), "Showing 5 of 9 · Open the full list" |
| `chat/09-dept-admin-chips.png` | A-01 as Farhan Kabir (IT Services) with the Dept Admin chips |
| `chat/10-dept-admin-attention.png` | Needs attention: New 2, Overdue 1, Due in next 3 days 1, Most supported (none, with the A-01 empty text): the A-01 numbers; each row has an **Open** chip (FB-22) |
| `chat/11-dept-admin-verify-card.png` | Open a complaint → UF-0012 → Verify → High → In 3 days: the Verify card with priority and due date (the A-03 form) |
| `chat/12-dept-admin-done.png` | After Verify: A-03 UF-0012 Verified, High priority; the panel opens by itself with "✓ Done: UF-0012 is now Verified." and the next step: **Next: Start work**, Add note, Menu (FB-22) |
| `chat/13-dept-admin-fallback.png` | The fallback for a Dept Admin, with the admin chips |
| `chat/14-super-admin-chips.png` | A-01 as Tanvir Ahmed (Super Admin) with the Super Admin chips |
| `chat/15-super-admin-report-overview.png` | Reports → Overview: the SA-01 cards with their rules ("5.8 days (5 resolved in period, including reopened)") and "Open Reports with this period" |
| `chat/16-super-admin-suspend-card.png` | Student record → "priya" → the Suspend chip (the A-05 button, I-115): the Suspend card for Priya Saha (posts to `console:user_state`) |
| `chat/17-super-admin-done.png` | After Suspend: A-05 Priya Saha, Suspended; "✓ Done: Priya Saha's account was suspended." with "What next?" and the role's chips (no complaint, so no next step) |
| `chat/18-super-admin-fallback.png` | The fallback for the Super Admin, with the Super Admin chips |
| `chat/19-phone-super-admin-scorecard.png` | 375 px: Reports → Department scorecard, "now" and "in period" stated |
| `chat/20-super-admin-report-to-tracking-id.png` | Reports → ("Which report?" waiting, with Cancel and **Menu**) → typed "UF-0010": the report question is dropped and UF-0010 opens with its actions (FB-22) |
| `chat/21-phone-dept-admin-next-step.png` | 375 px: Open a complaint → UF-0006 → Start review → the card's button: A-03 opens with the sheet open on its own, "✓ Done: UF-0006 is now Under review." and **Next: Verify**, Reject, Add note, Menu (FB-22) |

## Final mockups (CR-15)

| File | Shows |
|---|---|
| `admin/21-profile.png` | A-07 admin Profile (Facilities admin): own avatar and optional gender (VR-16). Added with the final mockups; the index of every screen, real or mockup, is `docs/mockups/final/README.md` |
