# Sprint 5 Walkthrough

Sprint goal: **complete the core features** (`01_project_plan.md`). Features: C-14 A-01 charts and SA-01 reports, C-18 top-bar search, and a polish pass (FB-13, FB-19). Rules: VR-02, VR-14 (search scope), VR-12 (SA-01 for the Super Admin only). Screens: A-01, A-02, A-03, A-04, SA-01, SA-02, S-03 and the top bar. Change request: CR-17; decisions in `07` (Dec 2026).

The sections follow the report's ownership register (`07`): **#7** Admin dashboard (charts), **#8** Search, **#13** Reports, a note for **#3** Student dashboard (a function it uses moved), and one shared section for the polish items. Each section names the files and the key lines both team members should be able to explain, and ends with likely questions. Screenshots: `docs/screenshots/` (Sprint 5 shots marked in its `README.md`).

---

## 1. Docs first (CR-17, commit `a2a29c6`)

Before any code: `02` §4 (A-01 chart definitions, the SA-01 period rule: "now" or "in period"), `03` §4 and `05` §3 (`User.suspended_at`), `04` (top-bar search, results tabs, SA-01 written out), `05` §2 (every new function and template), §5 (chart classes), §7 (seed UF-0015), `06` and the ER diagram, `07` (decisions, ownership register), `08` (CR-17, CR-18), `09` (I-88 to I-106), `10` (TC-99 to TC-112 planned). Two additions came during the build: the resolution-time rule in `02` §4 and `search_tabs()` in `05` §2.

---

## 2. Shared base: `suspended_at` and the seed (commit `0c9e304`)

### `accounts/models.py`, migration `accounts/0003_user_suspended_at.py`
- `suspended_at = models.DateTimeField(null=True, blank=True)`. Read its comment: set by `suspend()`, cleared by `reactivate()`, kept by `soft_delete()`.
- `_change_state(allowed_from, new_state, error, **changes)`: the Sprint 4 helper gained `**changes`, so `suspend()` passes `suspended_at=timezone.now()` and `reactivate()` passes `suspended_at=None`. The state rule and the date change are saved together.
- No data migration: accounts suspended before Sprint 5 keep `NULL` and sort last in SA-01 (decision 1).

### `complaints/management/commands/seed_demo.py`
- **UF-0015** is the last entry of `COMPLAINTS`: Sakib Hossain's "Overflowing bin at the library entrance" (Housekeeping), resolved 10 + 4 = 14 days before the seed day, so its 7-day reopen window has ended. It is the seed example for D4 (S-01/S-04 "Reopen window ended <date>").
- `STAYS_SUSPENDED` and `make_user()`: every demo account is reset to active with no `suspended_at`, except Arif while he is suspended. `add_sprint4_steps()` suspends him only if he is active, with `clock_at(now - 25 minutes)`. A second run therefore changes nothing (TC-100).

---

## 3. #3 Student dashboard: note on a moved function (commit `b605c03`)

**Students' S-01 and S-03 behave exactly as before.**

- `own_and_supported(user)` (complaints a student reported or supports) **moved unchanged** from `complaints/views.py` to `accounts/permissions.py`, next to the other scope rules. `complaints/views.py` now imports it: `from accounts.permissions import ..., own_and_supported, ...`. S-01 (`home`) and S-03 (`complaint_list`) call it as before.
- The new `visible_complaints(user)` in the same file returns **exactly `own_and_supported(user)`** for a student, so search can never show a student more than S-03 already does. TC-106 asserts the two are equal.
- The only S-03 change is in #8: an exact tracking ID now opens S-04 (TC-59 updated, TC-107).

Likely question: *Why move it?* Search (#8) and the planned chat assistant need the same "what may this user see" rule; one copy in `permissions.py` means one place to check (VR-01, VR-14).

---

## 4. #7 Admin dashboard: charts (commits `87551ae` and the Sprint 5 pages commit)

### `console/reports.py` (new file), the A-01 part
- `STATUS_ORDER`: the nine statuses in workflow order (mockups 01 and 02).
- `status_counts(complaints)`: one `values_list("status").annotate(Count)` query, then a row for **every** status, `0` when missing.
- `category_counts(complaints)`: only categories that have complaints, most first, then by name (decision 10).
- `weekly_trend(complaints, today, weeks=8)`: `first` is the Monday 7 weeks before this week's Monday; each complaint's local date goes into bucket `(date - first).days // 7`. Labels are the Mondays (dates).
- `with_percent(rows, top=100)`: bar length = value ÷ largest × `top`, rounded; `None` counts as 0; all 0 when there is nothing. `columns_with_percent()` does the same for column charts with `COLUMN_TOP = 85`, so the tallest column leaves room for its number.
- Every function takes a queryset that is **already scoped** by `visible_complaints(user)`: the Facilities admin's charts can only count Facilities complaints (VR-02).

### `console/views.py` → `dashboard()`
Three new context entries: `status_rows`, `category_rows`, `weekly_rows`. Nothing else changed.

### Templates
- `console/chart_bars.html` (new): one grid row per bar: label, track with `<span class="chart-bar" style="width: N%">`, and the number (`display` if given, e.g. "6.0 d"). The track is `aria-hidden`; the label and number are the text a screen reader reads.
- `console/chart_columns.html` (new): one `chart-col` per period, one or two `col-bar`s (`col-bar-alt` = second series), the number in `col-value` above the column. `{% if row.label.day %}` tells a date label (weekly, "7 Sep") from a text label (monthly).
- `console/dashboard.html`: the "Charts arrive in Sprint 5" line is replaced by a row of three cards that include the partials.

### `static/css/unifix.css`, section 11f
The chart rules ported from `docs/mockups/final/mockup.css` (left unchanged), with `.bar` → `.chart-bar` and `.col` → `.chart-col` (`05` §5). No JavaScript, no chart library.

Likely questions:
- *Why plain CSS and not Chart.js?* CLAUDE.md allows no JS frameworks; the numbers are printed, so the chart also works as a table.
- *Where does the width come from?* `with_percent()` in Python; the template only writes `style="width: {{ row.percent }}%"`.
- *Why is the tallest column 85 %?* So its number fits above it inside the 150 px plot.

---

## 5. #8 Search (commit `b605c03` and the Sprint 5 pages commit)

### New and moved file locations
| Function | Now in | Was in |
|---|---|---|
| `own_and_supported(user)` | `accounts/permissions.py` | `complaints/views.py` |
| `visible_complaints(user)` | `accounts/permissions.py` (student scope added) | `console/views.py` |
| `search_people(users, query)` | `complaints/search.py` | `console/views.py` |
| `search_complaints(complaints, query, people=False)` | `complaints/search.py` (new) | inline `Q` filters in `complaint_list()` and `queue()` |
| `find_complaint(user, query)` | `complaints/search.py` (new) | – |
| `search_tabs(user, query, current)` | `console/views.py` (new) | – |
| `overdue()`, `DUE_STATUSES` | `console/reports.py` | `console/views.py` |

### `complaints/search.py` (new file)
- `contains_any(fields, query)`: builds one `Q` with `field__icontains=query` OR-ed over the fields. `COMPLAINT_FIELDS`, `REPORTER_FIELDS` and `PEOPLE_FIELDS` list the fields of the `04` Search table.
- `search_complaints(...)`: tracking ID, title, room; `people=True` (admin lists) adds the reporter's name, student ID and email. An empty query returns the queryset unchanged.
- `find_complaint(user, query)`: `visible_complaints(user).filter(tracking_id__iexact=query).first()`. Because it starts from the user's scope, an ID they may not see returns `None`, the same as no match (VR-14).

### Views
- `complaints/views.py` → `complaint_list()` (S-03) and `console/views.py` → `queue()` (A-02): first `find_complaint()`; if found, `redirect()` to S-04 or A-03 and ignore the other filters. Otherwise the list as before, filtered by `search_complaints()`.
- `student_list()` (A-04) and `user_list()` (SA-02) use `search_people()` and **never redirect** (decision 11).
- `search_tabs(user, query, current)`: for a query, one dict per tab (label, URL, count, current). Each count is that page's rows **with its default filters**: open complaints for A-02, the students in scope for A-04, all users for SA-02 (Super Admin only).

### Templates
- `partials/topbar.html`: the disabled input became `<form role="search" method="get" action="S-03 or A-02">` with one field `q`. It shows the current `q` only on S-03, A-02, A-04 and SA-02.
- `console/search_tabs.html` (new): "Search results for “q”", the subtitle (no "(VR-14)"), and the `tab-list` of links with `aria-current="page"` on the current one.
- `console/queue.html`, `student_list.html`, `user_list.html`: `{% if tabs %}` include the results head, `{% else %}` the normal page head. The Students tab is the built A-04 page with its own search form and badges (decision F).

Likely questions:
- *How does a Dept Admin not find other departments' complaints?* Every search starts from `visible_complaints(user)`; `search_complaints()` can only narrow it. TC-106 and TC-108.
- *Why does only S-03/A-02 jump to a complaint?* Those are complaint lists; A-04 and SA-02 list people, and an exact student ID should still show the row (decision 11).
- *Why do the tab counts sometimes differ from the rows?* They use each page's default filters; the page you are on may have more filters set.

---

## 6. #13 Reports, SA-01 (commits `87551ae` and the Sprint 5 pages commit)

### `console/reports.py`, the SA-01 part
- `in_period(field, start, end)`: filter arguments from 00:00 on `start` to before 00:00 the day after `end`, Dhaka time, so both days count in full.
- `default_period(today)`: "Last 6 months" = the 1st of the month five months back, to today.
- `summary_cards(complaints, students, start, end)`: Total open, `open_departments`, Overdue and the student counts are **now**; resolution time (`mean_days()`), its count and the rating are **in period**.
- `department_scorecard()`: one row per department **by name**; open and overdue now; average days, average rating and Reopened (Reopen actions, `ComplaintUpdate.Action.REOPEN`) in the period; `None` → "–".
- `department_counts()`: submitted in the period, most first, then by name. `resolution_by_department()` reuses the scorecard's averages **in that same order** (decision 9).
- `monthly_trend()`: one column pair per calendar month of the range; submitted by `created_at`, resolved by `resolved_at`.
- `hotspots()`: groups by building + `normalise_room(room)`, the duplicate rule's room comparison; top 5 by count, then most recent; the top category's ties go to the most recent.
- `suspended_users()`: suspended now (students and admins), `F("suspended_at").desc(nulls_last=True)`, top 5; `complaints` is `None` for an admin.

### `console/forms.py` → `ReportPeriodForm`
`from` is a Python keyword, so both fields are added in `__init__` under their URL names. `clean()` refuses From after To, To after today and more than 24 months (whole months, counting a month once its day is reached).

### `console/views.py` → `reports()`, `console/urls.py`, templates
- `@super_admin_required` (VR-12); URL `console:reports` at `/console/reports/`.
- No `from`/`to` → default range. Invalid → `period_errors` and the default range, so the page never shows figures for a refused range.
- `console/reports.html`: five cards (three are links: Total open → A-02, Overdue → `?overdue=1`, Active students → `?role=student&state=active`; the two averages are plain cards), the scorecard, hotspots, "Recently suspended users" with the note "Currently suspended · not filtered by date", and three charts reusing the #7 partials.
- `partials/sidebar.html`: Reports is a normal link.

Likely questions:
- *Which figures use the dates?* Captions say it: "now" ignores From/To; "in period" uses them (`02` §4 table). Open and Overdue must stay "now", or the card would not equal the rows of the A-02 list it opens.
- ***Why "5 resolved" when only 2 complaints are Resolved now?*** The average resolution time uses **every complaint with a `resolved_at` in the period, including ones reopened since (e.g. UF-0007)**. A reopened complaint keeps its `resolved_at`; so do Closed ones. In the seed: UF-0001 (8.0 days), UF-0005 (5.0), UF-0007 (8.0, now Reopened), UF-0013 (2.0), UF-0015 (6.0) → 29 ÷ 5 = 5.8 days.
- *Why does "Across 3 departments" differ from the mockup's 4?* It counts departments with at least one open complaint; Housekeeping has none.
- *Why is Arif's suspension 25 minutes ago?* The seed sets it that way once; a second run leaves it.

---

## 7. Polish (shared)

| Item | Files | What changed |
|---|---|---|
| D1 FB-19 top bar | `unifix.css` §13a | From 640 to 1000 px one row: search collapses to its icon and widens while focused (`[role="search"]:focus-within`), the bell shows a bell icon (`font-size: 0` hides the word; the `aria-label` still says "Notifications"), the avatar and Log out hide while searching. Below 640 px the tools move to a second row. No JavaScript (decision E). |
| D2 labels | `topbar.html`, `sidebar.html`, `dashboard.html`, `unifix.css` | "Search arrives in Sprint 5", "Coming in Sprint 5" and the charts hint removed; the `aria-disabled` sidebar rules and `.link-disabled` deleted (`05` §5). |
| D3 seed example | `seed_demo.py` | UF-0015 (section 2). Checklist item 26 in `10` now uses it instead of a shell command. |
| D4 Rated entry | `console/views.py` → `history_entries()` | After the history rows, a rated complaint gets "Rated <n> ★" by the reporter at the rating's time with the comment as the note. It is built from the `Rating` row; Rate still writes no `ComplaintUpdate`. |
| D5 favicon | `static/img/favicon.svg`, `base.html` | White "U" on an NSU Navy rounded square; `<link rel="icon">`. |
| D6 FB-13 spacing | `unifix.css` | Phones: 16 px under the page subtitle (was 26), stat cards two per row (`min-width: 140px`). A-03 action bar gaps 16/24 px (were 12/16). |
| D7 | – | Dropped; logged in `09` (I-106): the R-01–R-36 Sprint 3 checklist is superseded by the test suite and the Sprint 5 browser check. |

### FB-21 browser review (Ahnaf, Dec 2026), fixed under CR-17

**1. Top bar layout.** The old grid was `1fr / auto / 1fr` with an empty left third, the brand centred, and search, bell and user menu squeezed into the right third. With a long role line ("Department admin · Facilities Management") the search box slid under the bell at about 1000–1900 px. A first fix put the brand on the left (brand | search | tools); Ahnaf rejected it in review, because the NSU identity should stay centred (CR-11 amended, CR-14). The final layout keeps the three equal-sided columns but uses the empty left zone for the search.

- `templates/partials/topbar.html`: in left-to-right order, `<form class="topbar-left" role="search">`, `<a class="brand">`, `<div class="topbar-right">` (bell and user menu). The `topbar-center` wrapper is gone; the brand is the centre grid item itself. Signed-out pages have the brand only.
- `static/css/unifix.css` §4: `.topbar { grid-template-columns: minmax(0, 1fr) auto minmax(0, 1fr); }`. The two side columns are always equal, so the "auto" brand column is exactly in the middle. `.brand { grid-column: 2; }` keeps it there on the login page too, where it is the only item. `.topbar-left` is `width: 100%; max-width: 420px`, so the search is the first thing to give way. In `.topbar-right` the bell, avatar and Log out have `flex-shrink: 0`; only the name and role text may shrink, and the role line ends in "…" (`text-overflow: ellipsis`) as a safety net.
- §13a, steps measured, not guessed. The measuring script sets each width and reads where the elements are. With `fac.admin` the full right zone is 467 px and stops being cut off at about 1150 px. Wide therefore starts at 1200 px (a 45 px gap to the brand there).
  - `max-width: 1199px` (medium): search up to 320 px, bell icon and number, role line hidden. The right zone is then 273 px, with at least 139 px to spare at 1000 px.
  - `max-width: 999px` (small): the search is a 36 px icon and `.topbar-left:focus-within` widens it to fill its column; avatar only; Log out stays.
  - `max-width: 639px` (phone): the grid becomes `minmax(0, 1fr) auto` with the brand on row 1 across both columns, and the search and tools on row 2. `.topbar-left:focus-within ~ .topbar-right .user-menu` hides the avatar and Log out while typing (`~` works because the form comes before the tools in the HTML).
- Measured result: at every width from 320 to 1920 px, for `fac.admin`, the Super Admin, `sakib.hossain` and signed out, the brand's centre is 0 px from the page centre, with no overlap, clipping or sideways scroll.

**2. Empty Students and Users tabs.** `console/student_list.html` and `user_list.html` say "No students match “<q>”. Student search looks at name, student ID and email." (Users: "User search looks at name, student ID and email.") when `q` is set and there are no rows. The text names student ID for Users too, because SA-02 uses the same `search_people()`. What it matches did not change. TC-113.

**Found in the same check:** at 1024 px the Weekly trend's date labels ran into each other. `.col-label` may now wrap ("19" over "Oct") and always reserves two lines, so all columns keep one baseline.

Likely questions:
- *Why `minmax(0, 1fr)` and not `1fr`?* A plain `1fr` cannot shrink below its content's minimum width. A long name in the right column would then make that column wider than the left one, and the brand would no longer be centred. `minmax(0, …)` keeps both columns equal.
- *Where do 1200 and 1000 come from?* The measured width of the right zone with the longest role line (467 px wide, 273 px in medium), not a guess. See the comment at the top of §13a.
- *Why is the search an icon below 1000 px?* At those widths the side columns are about 240–400 px, which the tools need. The icon widens on focus (FB-19).

---

## 8. Tests (117 in total, 16 new)

| TC | File | What it proves |
|---|---|---|
| TC-99 | `accounts/tests.py` | Suspend sets `suspended_at`, Reactivate clears it, Delete keeps it |
| TC-100 | `complaints/tests.py` | UF-0015 past its window with a disabled Reopen; Arif's date survives a second run; nobody else has a date |
| TC-101 | `console/tests.py` | A-01 chart functions: nine statuses, category order, Monday weeks, 85 % columns |
| TC-102 | `console/tests.py` | `default_period()`; cards "now" versus "in period"; a reopened complaint keeps its `resolved_at` |
| TC-103 | `console/tests.py` | scorecard, department charts in one order, monthly trend and its labels |
| TC-104 | `console/tests.py` | hotspots grouping and ties; suspended users order, unknown dates last |
| TC-105 | `console/tests.py` | the fresh seed gives the mockup figures with the UF-0015 differences |
| TC-106 | `complaints/tests.py` | scopes (student = `own_and_supported()`), search fields, `find_complaint()` |
| TC-107, TC-108 | `complaints/tests.py` | the exact tracking ID jump on S-03 and A-02 only; A-04 and SA-02 never redirect |
| TC-109 | `complaints/tests.py` | A-01 charts with the seed numbers, own department only |
| TC-110 | `complaints/tests.py` | SA-01: 403 for others, captions, card links, refused ranges |
| TC-111 | `complaints/tests.py` | top-bar form per role, tabs and counts, Reports link, no sprint labels, favicon |
| TC-112 | `complaints/tests.py` | A-03 history ends with "Rated 4 ★" |
| TC-113 | `complaints/tests.py` | FB-21: search form, brand and tools in that order (`topbar-left`, `brand`, `topbar-right`); empty Students and Users tabs explain what search looks at; login shows the brand only |

Changed expectation: **TC-59**, where an exact tracking ID on S-03 used to list the complaint and now opens S-04 (`10` §3). No other existing test changed. (TC-111, new this sprint, now expects the form's `class="topbar-left"`.)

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

Manual checks: `10_test_plan.md` §4 items 5, 26 and 32–38. For a clean demo, reset with `seed_demo` on a fresh database (delete `db.sqlite3` and `media/`, `migrate`, `seed_demo`).
