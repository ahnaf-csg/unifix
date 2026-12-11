# UniFix Screens: Screenshots and Final Mockups (CR-03, CR-15)

Every main page of the finished product, one table for the report. Built pages are **real** screenshots of `main` at `v0.4-sprint3` (`docs/screenshots/`, headless Chrome, 1366 px). Pages and states not built yet are **mockups**: the real page chrome (`base.html`, NSU Navy top bar and sidebar, CR-14) rendered from the app for the right role, with static content using the existing classes. They link the real `static/css/unifix.css`; the few new rules are in `mockup.css` here, for Sprints 4–5 to port. Mockup PNGs are 1440 px wide, full page; phone versions are 375 px at 2×.

**Caption rule:** every mockup is labelled "Mockup — built in Sprint 4/5" (the sprint that builds it), both in the report caption and on the page itself. The mockups are the spec Sprints 4 and 5 must match.

Data: the `seed_demo` data as of 31 Oct 2026 plus the Sprint 4 seed additions below. Every figure is counted from that data, and pages agree with each other (e.g. the A-01 Overdue card counts the rows of its Overdue table).

## Screens

| Screen | Title | Image | Source | Sprint | US | C |
|---|---|---|---|---|---|---|
| P-01 | Login (Student and Staff tabs) | `../../screenshots/public/01-login-student-tab.png`, `02-login-staff-tab.png`, `03-login-wrong-tab-refused.png` | Real | 1 | US-01 | C-01 |
| P-02 | Register | `../../screenshots/public/04-register.png` | Real | 1 (gender 3) | US-05 | C-01 |
| S-01 | Student home | `../../screenshots/student/01-home.png`, `12-phone-home.png` | Real | 2–3 | US-09, US-03 | C-14, C-11 |
| S-01 | Home with Needs your action: Confirm/Reopen and Rate | `10-s01-home-needs-action.png` | Mockup — built in Sprint 4 | 4 | US-11, US-12, US-13 | C-09, C-17 |
| S-02 | New complaint (steps, duplicate check, files) | `../../screenshots/student/04` to `08`, `13-phone-duplicate-match.png` | Real | 2 | US-06, US-07, US-08 | C-02, C-03, C-04 |
| S-03 | My complaints | `../../screenshots/student/02-my-complaints.png`, `03-my-complaints-filtered.png` | Real | 2 | US-09, US-04 | C-08, C-18 |
| S-04 | Complaint detail (reporter, supporter, Withdraw) | `../../screenshots/student/09`, `10`, `15`, `16-phone-detail-proof-of-fix.png` | Real | 2–3 | US-09, US-10 | C-08, C-10 |
| S-04 | Resolved: Confirm fix and Reopen (reason form open) | `11-s04-resolved-confirm-reopen.png`, `11-s04-resolved-confirm-reopen-phone.png` | Mockup — built in Sprint 4 | 4 | US-11, US-12 | C-09 |
| S-04 | Closed: Rate form | `12-s04-closed-rate.png` | Mockup — built in Sprint 4 | 4 | US-13 | C-17 |
| S-05 | Notifications | `../../screenshots/student/14-notifications.png`, `17-phone-notifications.png` | Real | 3 | US-03 | C-11 |
| S-06 | Profile | `../../screenshots/student/11-profile.png` | Real | 1 (gender 3) | US-02 | C-15 |
| A-01 | Dept Admin dashboard: cards, 3 tables, 3 charts | `../../screenshots/admin/01-dept-admin-dashboard.png`, `22-phone-dept-admin-dashboard.png` (mockup: `01-a01-dept-admin-dashboard.png`, `-phone.png`) | Real (Sprint 5) | 4–5 | US-22 | C-14 |
| A-01 | Super Admin dashboard (all departments) | `../../screenshots/admin/03-super-admin-dashboard.png` (mockup: `02-a01-super-admin-dashboard.png`) | Real (Sprint 5) | 4–5 | US-22 | C-14 |
| A-02 | Complaint queue | `../../screenshots/admin/08`, `09`, `10`, `19-phone-queue.png` | Real | 3 | US-14, US-24 | C-05, C-13 |
| A-02 / A-04 | Top-bar search results, Complaints tab (Dept Admin) | `../../screenshots/admin/35-search-complaints-tab.png`, `39-top-bar-900.png` (mockup: `13-search-complaints-tab.png`) | Real (Sprint 5) | 5 | US-04 | C-18 |
| A-02 / A-04 | Top-bar search results, Students tab (Dept Admin) | `../../screenshots/admin/36-search-students-tab.png` (mockup: `14-search-students-tab.png`); Super Admin Users tab `37-search-users-tab.png` | Real (Sprint 5) | 5 | US-04 | C-18 |
| A-03 | Complaint detail and actions | `../../screenshots/admin/11` to `17`, `20-phone-detail-actions.png` | Real | 3 | US-15 to US-21, US-24 | C-05 to C-08, C-13 |
| A-03 | Super Admin with Reassign open | `03-a03-super-admin-reassign.png` | Mockup — built in Sprint 4 | 4 | US-25 | C-13 |
| A-03 | Under review with the Reject reason list open (FB-17) | `04-a03-under-review-reject.png` | Mockup — built in Sprint 4 | 4 | US-17 | C-05 |
| A-04 | Students (Dept Admin) | `05-a04-students.png` | Mockup — built in Sprint 4 | 4 | US-23 | C-12 |
| A-05 | Student detail (Super Admin: Edit, Suspend, Delete) | `06-a05-student-detail.png` | Mockup — built in Sprint 4 | 4 | US-23, US-26 | C-12 |
| A-06 | Notifications (admin) | `../../screenshots/admin/18-notifications.png` | Real | 3 | US-03 | C-11 |
| A-07 | Profile (admin) | `../../screenshots/admin/21-profile.png` | Real | 1 (gender 3) | US-02 | C-15 |
| SA-01 | Reports: cards, scorecard, hotspots, suspended users, 3 charts, date filter | `../../screenshots/admin/33-reports.png`, `34-phone-reports.png` (mockup: `07-sa01-reports.png`, `-phone.png`) | Real (Sprint 5) | 5 | US-27 | C-14 |
| SA-02 | Users | `08-sa02-users.png` | Mockup — built in Sprint 4 | 4 | US-26 | C-12 |
| SA-03 | Add admin | `09-sa03-add-admin.png` | Mockup — built in Sprint 4 | 4 | US-26 | C-12 |
| CH-01 | Chat assistant on every signed-in page: chips, read answers, confirm cards, ✓ Done, fallback (all roles; 375 px bottom sheet) | `../../screenshots/chat/01` to `19` | Real (Sprint 6, no mockup) | 6 | US-29, US-30, US-31 | C-19 |
| – | Django admin: departments and categories | `../../screenshots/admin/04` to `07` | Real | 1–2 | US-28 | C-16 |

## Sprint 4 seed additions (required)

The mockups rely on these; `seed_demo` must create them in Sprint 4 (through the real workflow methods), so that the built pages match the mockups.

| # | Addition | Where it shows |
|---|---|---|
| 1 | **UF-0003** (Broken chair armrest, Facilities Management) is verified by Nusrat Karim: priority Medium, due **today + 2 days** (2 Nov in the mockups). It is the Facilities complaint due within the next 3 days | A-01 (Due in next 3 days), A-02 search, A-05, S-01 (Verified, latest notification "UF-0003 is now Verified", bell 1) |
| 2 | **UF-0013** (Power socket sparks, Facilities Management, Closed) is rated **4 stars** by its reporter Zubair Ahmed, comment "Fixed the same day. Thank you." | A-01 and SA-01 Average rating 4.0 (1 rating), SA-01 scorecard; Facilities admin bell 9 (8 seed + "UF-0013 was rated") |
| 3 | **Arif Mahmud** (student, no complaints) is **suspended** | SA-01 Recently suspended users and Active students 9 (1 suspended), SA-02 Users |
| 4 | **UF-0012** (Projector remote missing, IT Services) gets **Start review** by Farhan Kabir, so it is Under review | A-03 Reject mockup; A-01 Super Admin By status (Under review 1) |

Not shown anywhere: complaints and actions entered by hand in a local database (UF-0016 and the 31 Oct test actions on UF-0012 and UF-0014). UF-0014 is shown in its seed state (In progress, overdue since 30 Oct). **UF-0015** was such a hand-entered complaint when the mockups were made; from Sprint 5 it is a seed complaint (below), so the built pages show it and differ from the mockups where listed in "Built pages versus these mockups (Sprint 5)".

## Definitions used for the figures

As in `02` §4 (CR-15): New = `submitted`; In progress = `in_progress`; Overdue as in `03` §5; Resolved this week = `resolved_at` in the last 7 days; average resolution time = mean of (`resolved_at` − `created_at`) in days for complaints resolved in the period; average rating = mean `stars`. Most supported lists open complaints with at least one supporter, by students affected. The weekly trend counts new complaints per week (Monday start), last 8 weeks; the monthly trend counts submitted and resolved complaints per month in the SA-01 period (default: last 6 months). Hotspots: building + room, ordered by number of complaints, then most recent.

## Checked against `04_screens.md` and the rules (V-10)

| Mockup | Check |
|---|---|
| 01, 02 A-01 | Cards, 3 tables and 3 charts as in `02` §4; cards and rows link to A-02 filtered or A-03; Dept Admin sees own department only (VR-02); no gender (VR-16) |
| 03 A-03 Reassign | Super Admin only (VR-12), on a Submitted complaint; only Start review is enabled in the action bar; Add note allowed on Submitted (`03` §2) |
| 04 A-03 Reject | Under review: Start review "Done", Verify and Reject enabled, Start work and Mark resolved with hints (VR-03); reason list plus optional details (FB-17) |
| 05 A-04 | Dept Admin: students who filed in Facilities only, read-only, no edit buttons; counts in the viewer's scope (VR-02, VR-14) |
| 06 A-05 | Super Admin view with Edit, Suspend, Delete (VR-12); profile fields without gender (VR-16); no ratings given |
| 07 SA-01 | Cards, scorecard, hotspots, suspended users, 3 charts, date range as in `02` §4; no gender |
| 08, 09 SA-02, SA-03 | Super Admin only; Add admin sets name, email, phone, role, department, state; Suspend and Delete only when editing |
| 10 S-01 | Confirm fix and Reopen only on the Resolved complaint (VR-03): Confirm fix at any time, Reopen within 7 days and afterwards shown disabled with "Reopen window ended <date>" (VR-06, D4); Rate only on the Closed, unrated one (VR-10) |
| 11 S-04 Resolved | Reporter's own complaint; Confirm fix and Reopen; Reopen needs a reason (VR-04) and shows the 7-day limit (VR-06); no Withdraw or Rate |
| 12 S-04 Closed | Rate once, 1–5 stars, optional comment (VR-10); no other buttons |
| 13, 14 Search | Dept Admin: own department's complaints and students only (VR-14); Complaints tab reuses A-02 filters |

## Built pages versus these mockups (CR-16)

The Sprint 4 pages follow the mockups, with these decided differences (`07`, I-77 to I-83):

- **Data:** the mockups show the seed four days after it ran, with the Sprint 4 additions on the viewing day and Rafiq Hasan's older notifications read (bell 1). From Sprint 4 `seed_demo` reproduces exactly that on a fresh database (`TIMELINE_OFFSET_DAYS`, `05` §7); dates are relative to the day it runs, so "31 Oct" in a mockup is "today".
- **A-01:** the Resolved this week card opens `?status=all&resolved=week` (mockups: `?status=resolved`), so its number equals the rows.
- **A-03 Reject:** a dropdown (shown open in mockup 04); form fields `reason` and `details` (mockup: `reason_code`, `reason_details`).
- **SA-03 Add admin:** also a temporary password and its confirmation (D3), not in mockup 09.
- **Account states:** `badge-active`, `badge-suspended`, `badge-deleted` instead of the status badge classes.
- **Page text:** no rule IDs (VR-xx, FB-xx); they stay in the docs.
- **S-04 after rating:** "Your rating: <n> ★" and the comment (no mockup).

Sprint 4 screenshots of these pages (fresh seed, `docs/screenshots/`): S-01 `student/01-home.png`, `12-phone-home.png`; S-04 `student/18`, `19` (Resolved, Reopen open), `20` (Rate open), `21` (rated); A-01 `admin/01`, `03`, `22` (phone); A-02 `admin/23` (Resolved this week); A-03 `admin/24` (Reject reasons), `25` (Reassign); A-04 `admin/26`; A-05 `admin/27` (Dept Admin), `28` (Super Admin); SA-02 `admin/29`, `30` (phone); SA-03 `admin/31` (Add admin), `32` (Edit).

## Sprint 5 seed addition (CR-17)

| # | Addition | Where it shows |
|---|---|---|
| 5 | **UF-0015** "Overflowing bin at the library entrance" (Housekeeping, Waste & bins, Library, room "Entrance", Sakib Hossain): submitted 20 days before the seed day, verified Low, resolved 14 days before it, so its 7-day reopen window has ended (D4) | Sakib's S-01 and S-04: Confirm fix and a disabled Reopen with "Reopen window ended <date>"; the figures below |

## Built pages versus these mockups (Sprint 5, CR-17)

The Sprint 5 pages follow mockups 01, 02, 07, 13 and 14, with these decided differences (`07`, Dec 2026):

- **UF-0015 figures** (old mockup → built, fresh seed):
  - Mockup 02 A-01 (Super Admin): By status Resolved 1 → 2; By category Waste & bins 1 → 2 (it moves up among the 2s, by name); weekly trend +1 in the week UF-0015 was submitted. Cards unchanged (2 / 2 / 4 / 1 / 4.0).
  - Mockup 07 SA-01: Average resolution time caption "4 resolved in this period" → "5 resolved in period" (value 5.8 days both: 5.75 → 5.8); scorecard Housekeeping Avg days "–" → 6.0; By department Housekeeping 2 → 3; Resolution time Housekeeping "–" → 6.0 d; monthly trend +1 submitted and +1 resolved in the month of UF-0015. Hotspots unchanged.
  - Mockups 01, 10 to 14 (Facilities, Rafiq): unchanged. Not in a mockup: Sakib Hossain's S-01 (Awaiting 0 → 1, Needs your action, bell 0 → 4) and the Housekeeping admin's bell (+1).
  - The "5 resolved" count includes UF-0007, which was reopened after it was resolved: the average uses every complaint with a `resolved_at` in the period (`02` §4).
- **Dates:** the mockups show the seed as of 31 Oct (monthly trend May to Oct); the built pages count from the day `seed_demo` runs, so dates and the months shown move with it.
- **SA-01 cards:** each caption says "now" or "in period" ("now · across 3 departments", "now · past the due date", "5 resolved in period", "1 rating in period", "now · 1 suspended"). "Across N departments" counts departments with at least one open complaint: 3 (Housekeeping has none), mockup "Across 4 departments".
- **SA-01 card links:** Total open → A-02 and Overdue → `?overdue=1` as in the mockup; Average resolution time and Average rating are plain cards (mockup: links back to Reports); Active students → `?role=student&state=active` (mockup: `?role=student`), so the number equals the rows.
- **SA-01 Reopened:** the number of Reopen actions in the period (same figures as the mockup).
- **SA-01 department order:** the scorecard lists departments by name; both department charts use the By department order (most complaints first, then by name), as in the mockup.
- **SA-01 tables:** Recently suspended users has the note "Currently suspended · not filtered by date"; the scorecard and hotspots have a one-line caption saying what is "now" and what is "in period" (not in the mockup).
- **SA-01 date filter:** a refused range (From after To, To in the future, more than 24 months) shows its error above the filter and the last 6 months (not in the mockup).
- **Search:** page subtitle without "(VR-14)"; the Students tab is the built A-04 page with its search form and account badges (mockup 14 shows the table only); the Complaints tab also has the Sprint 4 "Resolved in the last 7 days" filter; the Super Admin has a third tab, Users (no mockup); while `q` is set the results head replaces the page title, so SA-02's Add admin button shows only without a search.
- **Top bar (FB-19, FB-21):** as in the mockups the brand is centred and the tools are on the right, but the search sits in the left zone (mockups: empty left zone, search among the tools). Below 1200 px the bell shows an icon and the number and the role line hides; from 640 to 999 px search is an icon and the user menu the avatar only; below 640 px the brand has its own row.
- **Empty Students or Users tab (FB-21):** "No students match “<q>”. Student search looks at name, student ID and email." (no mockup).
- **Charts:** class names `chart-bar` and `chart-col` (mockups: `bar`, `col`); every zero bar is printed with its 0, as in the mockups.

Sprint 5 screenshots (fresh seed): A-01 `admin/01`, `03`, `22` (phone); SA-01 `admin/33`, `34` (phone); search `admin/35`, `36`, `37`, `40` (empty Students tab); top bar `admin/39` (900 px), `41` (1024 px); A-03 Rated entry `admin/38`; S-01 with UF-0015 `student/23`; S-03 search `student/22`.

## Sprint 6: CH-01 without a mockup (CR-18)

CH-01 was specified in words (`04` CH-01, `05` §8) and built directly, so its row in the table is a real screenshot set with no mockup. The panel uses the existing tokens and classes (`chat-*` in `unifix.css`, `05` §5); a card is the page's own form, so it looks like the form on S-02, S-04 or A-03. Screenshots: `../../screenshots/chat/` (fresh seed, model off; listed in `docs/screenshots/README.md`).

## Files

- `NN-<screen>.html` and `.png`: the mockups; open the HTML from this folder in a browser (paths are relative to the repository).
- `mockup.css`: the mockups' own rules, kept unchanged. Linked stat cards, action rows and the rating input moved to `unifix.css` in Sprint 4; the charts and search tabs in Sprint 5, with the bar and column classes renamed `chart-bar` and `chart-col` (`05` §5). Only the mockup label stays here.
- `img/`: seed-generated sample images used by the S-04 mockups (the app serves them only through the permission-checked file view).
- Superseded drafts (CR-03 history): `../s01`, `../s02`, `../a03`, `../sa01` and `../unifix.css`.
