# 04. Screen Inventory

19 screens. Each lists what it shows, its buttons, and which data it reads (R) or writes (W). URL and template names follow `05_data_dictionary.md`. Built screens have screenshots in `screenshots/`; screens and states not built yet have mockups in `mockups/final/` (index of both in `mockups/final/README.md`, CR-15).

**Layout:** every signed-in page uses `base.html` (with `partials/topbar.html`, `partials/sidebar.html`, `partials/messages.html`): an NSU Navy top bar and a role-specific NSU Navy left sidebar (CR-14), with white text. Gold is a small accent only (unread dot, active login tab underline), used on navy or beside another state cue, never the only cue.

**Top bar** (CR-11, colours CR-14), three zones, vertically aligned:

| Zone | Contents |
|---|---|
| Left (`topbar-left`, signed-in pages only) | Search form, at most 420 px wide (320 px from 1199 px down); the first thing to shrink |
| Centre (`brand`) | One centred unit: NSU logo (`static/img/nsu_logo.png`, 36 px high, alt text "North South University") on a small white rounded tile (`topbar-logo`), beside the white UniFix wordmark ("UniFix", subtitle in light blue-grey: "NSU Campus Services" for students and signed-out pages, "Admin Console" for admins), vertically aligned. Exactly centred on the page |
| Right (`topbar-right`, signed-in pages only) | Notification bell with unread count, user menu (own avatar, name, role), Log out. They never overlap the brand or each other; as a safety net the role line ends in "…" rather than push anything |

- Grid of three columns `minmax(0, 1fr) auto minmax(0, 1fr)`: the two side columns are equal, so the brand is exactly centred, and may shrink to 0 instead of pushing it (CR-11 amended, CR-14; FB-21 final layout, the left zone now holds the search). Login (P-01) and Register (P-02) show the centred brand only.
- Steps by width, CSS only, measured with the longest role line (`fac.admin`: "Department admin · Facilities Management", right zone 467 px wide, fits from about 1150 px):
  - **Wide, 1200 px and up:** full search box (up to 420 px); bell with the word "Notifications" and the number; avatar, name and role line; Log out.
  - **Medium, 1000–1199 px:** search box up to 320 px; the bell becomes a bell icon and the number (the word "Notifications" stays for screen readers); name without the role line.
  - **Small, 640–999 px (FB-19):** search shows as its magnifier icon and widens to fill its column while it has focus (CSS `:focus-within`, no JavaScript); the user menu shows the avatar only; Log out stays.
  - **Phone, below 640 px:** row 1 the centred brand; row 2 the search icon on the left, bell, avatar and Log out on the right. While the search is open the avatar and Log out step aside so it has room. No sideways scroll.
- The bell links to the notifications page (S-05/A-06). With unread notifications it shows their number (`bell-count`) and a gold dot (`bell-dot`); with none, no number. The count reaches every page through the context processor `notifications.context_processors.unread_count`.
- Search (C-18, Sprint 5) is a GET form with one field `q` (`topbar-search`) that opens the role's complaint list: S-03 for students, A-02 for admins (see Search below). On those lists, and on A-04 and SA-02, it shows the current `q`.
- The browser tab shows the UniFix favicon (`static/img/favicon.svg`, Sprint 5).

**Avatars** (CR-13, VR-16): three simple SVG drawings in `static/img/avatars/` (`male.svg`, `female.svg`, `neutral.svg`), shown by `partials/avatar.html`. A user sees the avatar for their own gender only in their own top bar and on their own profile; `other` and `prefer_not_to_say` use the neutral avatar. Every other place that shows a person (e.g. the A-03 reporter card) uses the neutral avatar.

**Error pages** (`403.html`, `404.html`, both extend `base.html`): a short message and a "Back to your home" link to `/`, which sends signed-in users to their role home and everyone else to login.

| Sidebar | Links |
|---|---|
| Student | Home · New complaint · My complaints · Notifications · Profile |
| Dept Admin | Dashboard · Complaint queue · Students · Notifications · Profile |
| Super Admin | Dashboard · Complaint queue (all) · Students · Reports · Users · Notifications · Profile |

**Chat assistant** (C-19, Sprint 6): every signed-in page also has the CH-01 launcher and panel (`partials/assistant.html`, included by `base.html`), bottom right; the top bar is unchanged.

## Search (top bar, every signed-in page)

Built in Sprint 5 (C-18, CR-17). Search reuses the existing list pages with a `?q=` parameter instead of adding new screens. Matching is simple "contains" matching (Django `icontains`), case-insensitive, by the functions in `complaints/search.py` (`05` §2), over the records `visible_complaints(user)` returns.

| Role | What it searches | Matches on | Results shown in |
|---|---|---|---|
| Student | Own complaints and complaints they supported | Tracking ID, title, room | S-03 My complaints |
| Dept Admin | Complaints in own department; students who filed in it | Tracking ID, title, room, reporter name, student ID, email (students: name, student ID, email) | A-02 queue (Complaints tab) and A-04 Students (Students tab) |
| Super Admin | All complaints, all students and all users | Same as Dept Admin; users by name, student ID, email | A-02 (all departments, Complaints tab), A-04 (all students, Students tab) and SA-02 Users (Users tab, includes admin accounts) |

- **Exact tracking ID** (e.g. `UF-1042`, any letter case, spaces around it ignored) on a complaint list (S-03, A-02) opens that complaint's detail page if the user is allowed to see it (`find_complaint()`); the list's other filters are then ignored. An ID the user may not see finds nothing, like any other search. A-04, SA-02 and the Students and Users tabs never redirect, also not for an exact student ID.
- **Results tabs (admins):** when `q` is set, A-02, A-04 and SA-02 show the title "Search results for “<q>”", the sub "<department> · complaints and students in your department" (Super Admin: "All departments · complaints, students and users") and a tab row (`console/search_tabs.html`): **Complaints (<n>)** → A-02, **Students (<n>)** → A-04 and, for the Super Admin, **Users (<n>)** → SA-02, each with the same `q`. Each number is that page's rows for `q` with its default filters (A-02: open statuses). Each tab is the built page with its own filters and search form (mockups 13 and 14 show the Students tab without them; the built page keeps them).
- **Empty Students and Users tabs** (FB-21): when `q` is set and A-04 or SA-02 has no rows, the page says "No students match “<q>”. Student search looks at name, student ID and email." (SA-02: "No users match “<q>”. User search looks at name, student ID and email."). What is matched does not change.
- **Students cannot search other students' complaints.** Finding existing issues is handled by the automatic duplicate check on S-02 (and optionally the campus issue board, OP-09).
- **Results respect permissions** (VR-14). Searches outside a user's scope return no results rather than an error.
- List pages combine search with their filters (status, category, priority, overdue).

## Public

### P-01 Login
`accounts:login` · `accounts/login.html`

- Shows: login type tabs (CR-10) **Student** (default) and **Staff**, submitted with the form as `login_type`; email and password fields.
  - Student tab: hint "Use your @northsouth.edu student email"; link "Create an account" (P-02).
  - Staff tab: hint "For department coordinators and administrators"; note "Staff accounts are created by the Super Admin." (no register link).
  - The tabs are radio buttons styled as tabs: Tab reaches the group, arrow keys switch tabs, and the active tab is clearly highlighted (text colour and background, plus a gold underline accent, CR-14). No JavaScript.
- Buttons: **Log in** → redirects by role (student → S-01, admin → A-01).
- R: User. Checks, in order: email and password; suspended or deleted accounts see "Account inactive" (VR-11); a tab that does not match the role is refused with "This is a staff account. Please use the Staff tab." or "This is a student account. Please use the Student tab." (VR-15). The form keeps the chosen tab after an error.

### P-02 Register (students)
`accounts:register` · `accounts/register.html`

- Shows: full name, student ID, NSU email, phone, gender (optional; "Prefer not to say" preselected), password, confirm password.
- Buttons: **Create account**.
- W: User (`role=student`). VR-13, VR-16.

## Student

### S-01 Home
`student:home` · `student/home.html`

- Shows: greeting; cards (Open, Awaiting your confirmation, Closed, Issues you supported); "Needs your action" list (Resolved → Confirm fix and Reopen, with "Confirm or reopen by <date>"; Closed and unrated → Rate, with "Closed on <date>. How was the service?"); recent complaints table (tracking ID, title, location, status badge, due date, updated); latest notifications.
- Buttons: **New complaint**; row → S-04. The "Needs your action" buttons (`item-actions`, from `Complaint.student_actions(user)`) are links to S-04, where the action happens. After the 7-day window, Reopen is shown disabled with the hint "Reopen window ended <date>"; Confirm fix stays available (D4, CR-16).
- R: Complaint, Support, Notification, Rating.
- Built in stages: Sprint 2 shows the cards, recent complaints and the Confirm/Reopen items as links; Sprint 3 adds the 5 latest notifications (with a link to S-05); Sprint 4 adds the Confirm fix, Reopen and Rate buttons.

### S-02 New complaint
`student:complaint_new` · `student/complaint_form.html`

Two steps on one URL, so files are uploaded only once (`03_workflow.md` §6). Steps 1 and 2 are plain GET pages that save nothing; only **Submit** posts.

- **Step 1** shows: category (active categories, grouped by department), building, room. Button: **Check for similar issues** (runs `find_duplicates()`).
  - If matches are found: "Similar open complaints" list (limited summaries, VR-01: title, category, location, date reported, status, due date, students affected). Each has **Me too** (posts to `student:complaint_action` with `support`, then opens S-04 in the limited view), except the student's own complaints ("You reported this") and ones they already support ("You support this"). Below the list: **Continue with a new complaint** (→ step 2).
  - If none: step 2 opens directly.
- **Step 2** shows: category, building and room read-only with a **Change** link (→ step 1, values kept); title, description, attachments (multiple files, accepted types and limits listed, VR-07; a list of chosen files with sizes and a **Clear files** link). Button: **Submit** (runs `Complaint.submit()`, then opens S-04).
  - The server re-checks the carried-over category and location on Submit; the duplicate check is not repeated.
- Side panel (both steps): "What happens next" (routing department and the steps that follow).
- R: Category, Complaint (open, same category and location), Support. W: Complaint, Attachment, ComplaintUpdate, Support, Notification.

### S-03 My complaints
`student:complaint_list` · `student/complaint_list.html`

- Shows: table of own complaints and supported complaints (tracking ID, title, location, status badge, due date, updated; supported rows labelled "Supported"); filter by status; search by tracking ID, title or room (`?q=`, also the target of the top-bar search, C-18); an exact tracking ID opens S-04 directly (Search above).
- Buttons: row → S-04.
- R: Complaint, Support.

### S-04 Complaint detail
`student:complaint_detail` · `student/complaint_detail.html`

- Shows: tracking ID, status badge, category, department, location, description, evidence, public timeline, proof-of-fix photo (its own "Proof of fix" section, once resolved), students affected, due date (once verified).
- Timeline entries name the actor by role or department ("Reporter", "You", "Facilities Management", "A student supported this"), never by a person's name (VR-01).
- Evidence and proof files open through `student:attachment` (permission-checked, NFR-03); the file list is the include `student/attachment_list.html` (images as thumbnails, other files as links).
- For a supported (not reported) complaint: limited view only (VR-01), with no action buttons.
- A complaint the student may not see shows the 404 page.
- Buttons (by status, reporter only): **Withdraw** (submitted) · **Confirm fix** (resolved, at any time) and **Reopen** (resolved; disabled after `resolved_at` + 7 days with the hint "Reopen window ended <date>", D4) · **Rate** (closed, not yet rated). Withdraw arrived in Sprint 3, the others in Sprint 4; they come from `Complaint.student_actions(user)` and sit beside the title (`page-actions`).
- **Confirm fix** posts straight to `student:complaint_action` with `confirm`. **Reopen** is a `<details>` form: "Still not fixed? You can reopen until <date> (7 days after it was resolved)", a required reason ("<department> sees this reason"), **Reopen complaint**. **Rate** is a `<details>` form: "How was the service?" with 1–5 stars as radio buttons (`rating-input`, "1 = poor, 5 = excellent. You can rate once."), an optional comment, **Submit rating**. Once rated, the page shows "Your rating: <n> ★" and the comment instead of the button.
- **Withdraw** (C-10) is a `<details>` block like the A-03 action forms: it opens a short confirmation ("Withdraw this complaint? This cannot be undone.") with a **Withdraw complaint** button that posts to `student:complaint_action` with `withdraw`.
- R: Complaint, Attachment, ComplaintUpdate (public only), Support, Rating. W: via workflow actions.

### S-05 Notifications
`notifications:list` · `notifications/list.html` (shared by all roles)

- Shows: own notifications, newest first; unread highlighted (`notification-unread`); each links to its complaint: S-04 for students, A-03 for admins.
- Buttons: **Mark all as read** (`notifications:mark_all_read`, shown only when something is unread). Opening the list does not mark anything read.
- R/W: Notification (own only).

### S-06 Profile
`accounts:profile` · `accounts/profile.html` (shared by all roles)

- Shows: own avatar (VR-16), name, email (read-only), student ID, phone, gender (optional); change password form.
- Buttons: **Save changes** · **Change password** (`accounts:password_change`).
- W: User.

## Department Admin

### A-01 Dashboard
`console:dashboard` · `console/dashboard.html`

- Dept Admin: own department. Super Admin: all departments (same page).
- Built in stages: cards and tables in Sprint 4, charts in Sprint 5 (CSS bars and columns, CR-15, CR-17).

- Shows: page sub "<department or All departments> · as of <date>"; cards (`card-link`, definitions in `02` §4): **New** (→ `?status=submitted`), **In progress** (→ `?status=in_progress`), **Overdue** (→ `?overdue=1`), **Resolved this week** (→ `?status=all&resolved=week`), **Average rating** ("<n> ratings", → `?status=closed`); tables (`console/dashboard_table.html`): **Overdue** (oldest due date first, "View all" → `?overdue=1`), **Due in next 3 days** (today ≤ due ≤ today + 3, statuses verified, in progress, reopened; soonest first), **Most supported** (open, at least one supporter, by students affected; top 5); charts in one row of three cards, numbers printed beside each bar or above each column (`console/chart_bars.html`, `console/chart_columns.html`; definitions in `02` §4): **By status** (bars, "All complaints, by current status."), **By category** (bars, "All complaints, by category."), **Weekly trend** (columns, "New complaints per week, last 8 weeks (week starting)."). Every card's number equals the rows of the A-02 list it opens. The Super Admin's rows also show the department.
- Buttons: **Open complaint queue**; card → A-02 filtered; row → A-03.
- R: Complaint, Rating, Support.

### A-02 Complaint queue
`console:queue` · `console/queue.html`

- Shows: table (tracking ID, title, category, location, status, priority, due date, students affected, updated); overdue rows flagged (`row-overdue` and the `flag-overdue` text).
- Filters (GET parameters, combined): `status` (default: open statuses; "All" or one status), `category`, `priority`, `overdue` (overdue only), `q` (search: tracking ID, title, room, reporter name, student ID, email; built in Sprint 3 and reused by C-18), `resolved` (`week`: `resolved_at` in the last 7 days; opened by the A-01 "Resolved this week" card with `status=all`, Sprint 4, CR-16), `sort` (`updated`, the default from Sprint 6 (FB-22): most recently updated first; or `due`: soonest due date first, no due date last). The Super Admin also has a `department` filter.
- With `q` set: the search results title, sub and tabs (Search above); an exact tracking ID opens A-03 directly.
- Buttons: row → A-03.
- R: Complaint (own department; all for Super Admin).

### A-03 Complaint detail and actions
`console:complaint_detail` · `console/complaint_detail.html`

- Shows: everything in S-04 plus reporter card (`reporter-card`: neutral avatar, name, student ID, email; complaints filed, complaints rejected; **View student record** link to A-05, enabled in Sprint 4), internal notes, full history with actor names (consecutive "Me too" entries grouped), and students affected. Evidence and proof files open through `console:attachment`.
- Action bar (`action-bar`): **Start review · Verify · Reject · Start work · Mark resolved**, in that order, from `Complaint.allowed_actions(user)`. Only valid buttons are enabled. Each disabled button has a visible hint underneath (`action-hint`): "Done" for a step already passed, "Available after <step>" for a step still ahead, or "Not available: complaint is <status>" on a final status.
- Start review posts straight away (no input). Every other enabled button is a `<details>`/`<summary>` block (`action-form`) that opens its inline form without JavaScript: Verify (priority, due date) · Reject (from Sprint 4: `reason`, a dropdown of Duplicate, Invalid, Out of scope, Other; `details`, optional but required for Other; "The student sees the reason and these details", FB-17, CR-16) · Start work (optional note) · Mark resolved (note, optional proof photo). After a failed submit the page is shown again with that form open and its errors (fields from `console/action_fields.html`); if the action is no longer possible (for example another admin acted first), the error is shown above the action bar instead.
- **Add note** (public or internal; open statuses and Resolved, `03` §2). The Super Admin also sees **Reassign** from Sprint 4, as its own card below Add note, on Submitted and Under review complaints only: a `<details>` form with the new department (active departments except the current one; help "Currently: <department>. The complaint returns to Submitted in the new department.") and a required reason ("The student and the new department's admins are notified."). The category is not changed (D2).
- History: a Reject entry shows the reason label and the details. Once the complaint is rated, the history ends with "Rated <n> ★" by the reporter at the rating's time, with the comment as its note (from the `Rating` row; Rate writes no `ComplaintUpdate`, Sprint 5).
- The Super Admin can use every action on every department's complaints (C-13).
- R: Complaint, Attachment, ComplaintUpdate, User. W: per `03_workflow.md` section 4.

### A-04 Students
`console:student_list` · `console/student_list.html`

- Shows: page sub (department and "students who filed complaints in your department", or "All students", and the number); table (name, student ID, email, complaints count, open count, account state badge `badge-<state>`), ordered by name; search `?q=` (name, student ID, email). Counts cover the complaints in the viewer's scope: own department for a Dept Admin (VR-02), all for the Super Admin.
- Dept Admin sees students who filed complaints in their department, read-only. Super Admin sees all students.
- With `q` set: the search results title, sub and tabs (Search above); never redirects.
- Buttons: name → A-05.
- R: User, Complaint.

### A-05 Student detail
`console:student_detail` · `console/student_detail.html`

- Shows: name, student ID and account state badge; profile (name, student ID, email, phone, account state, joined; no gender, VR-16); complaint history table (tracking ID, title, department, status, reported) with "<n> filed · <n> rejected · supports <n>"; ratings given (complaint, stars, comment, date), or "No ratings given yet."
- Dept Admin: only students who filed in their department (anyone else gives 404, VR-02); history, counts and ratings cover their department only (VR-02); read-only, no buttons.
- Buttons (Super Admin only, `console/account_actions.html`): **Edit** (→ SA-03) · **Suspend** (active) / **Reactivate** (suspended) · **Delete** (active or suspended; a `<details>` confirmation, "Delete this account? It can no longer log in. Complaint history is kept."). A deleted account is final in the console: no buttons except Edit. Each posts to `console:user_state`.
- Only students have an A-05 page; other users give 404.
- R: User, Complaint, Rating, Support.

### A-06 Notifications · A-07 Profile
Same as S-05 and S-06.

## Super Admin

### SA-01 Reports
`console:reports` · `console/reports.html`

Super Admin only (`02` §2). Built in Sprint 5 (C-14, CR-17); every figure is defined in `02` §4 (A-01 charts, SA-01 period rule) and calculated by the functions in `console/reports.py`.

- Shows: page sub "All departments · <from> to <to>"; date filter (`filters`): **From** (`from`), **To** (`to`), **Apply**, and a **Last 6 months** link back to the default range (`ReportPeriodForm`; a refused range shows its error and the default range).
- Cards (`card-stat`; each caption says "now" or "in period"):
  - **Total open** → A-02 (open statuses, the default), caption "now · across <n> departments";
  - **Overdue** → A-02 `?overdue=1`, caption "now · past the due date";
  - **Average resolution time** ("<n.n> days", or "–"), caption "<n> resolved in period"; no link;
  - **Average rating** ("<n.n>", or "–"), caption "<n> rating(s) in period"; no link;
  - **Active students** → SA-02 `?role=student&state=active`, caption "now · <n> suspended".
- Tables: **Department scorecard** (department, open, overdue, avg days to resolve, avg rating, reopened; open and overdue now, the rest in the period); **Hotspot locations** (location, complaints, top category, last reported; in period, top 5); **Recently suspended users** (heading note "Currently suspended · not filtered by date"; name → A-05 for a student or SA-03 for an admin, student ID, complaints filed; "–" for an admin; top 5, latest first).
- Charts (in period): **By department** (bars, "Complaints submitted in the period."), **Monthly trend** (two columns per month, Submitted and Resolved, with a legend), **Resolution time per department** (bars "<n.n> d" or "–", "Average days from submitted to resolved; – = nothing resolved in the period.").
- Sidebar link **Reports** (Super Admin) is enabled from Sprint 5.
- R: Complaint, ComplaintUpdate (reopen actions), Rating, User, Department.

### SA-02 Users
`console:user_list` · `console/user_list.html`

- Shows: "All accounts · <n> users"; table (name, email, role, department, account state badge, joined), ordered by role then name; filters (GET parameters, combined): `role`, `department`, `state` (account state), `q` (name, student ID, email).
- With `q` set: the search results title, sub and tabs (Search above, Users tab); never redirects.
- Buttons: **Add admin** (`console:user_create`, opens SA-03 empty) · row → A-05 (students) or SA-03 (admins).
- R: User.

### SA-03 Add / edit user
`console:user_create`, `console:user_edit` · `console/user_form.html`

- **Add admin** (`UserCreateForm`): full name, email (`@northsouth.edu`, VR-13), phone, role (Dept admin or Super admin), department (required for a Dept admin only), account state (Active or Suspended), temporary password and confirmation (Django's password validators). The new admin changes the password on Profile; no forced change (D3).
- **Edit** (`UserEditForm`): an admin's full name, email, phone, role (Dept admin or Super admin) and department; a student's full name, email, student ID and phone (the role stays Student). The password and the account state are not edited here. A Super Admin cannot change their own role.
- Buttons: **Save** · **Cancel**; when editing, also **Suspend / Reactivate** and **Delete** (`console/account_actions.html`, as on A-05; soft delete with a `<details>` confirmation). None of these appear on the Super Admin's own account (`can_manage_account()`).
- W: User. VR-11, VR-12, VR-13.

## Chat Assistant (every signed-in page)

### CH-01 Chat assistant panel
`assistant:chat` · `partials/assistant.html` (panel), `assistant/reply.html` (one answer), `assistant/card.html` (one confirm card)

Built in Sprint 6 (C-19, FB-20, CR-18). One shared panel, included in `base.html` for signed-in users; the flow and its rules are in `03_workflow.md` §8, the intents and names in `05` §8.

- **Launcher** (`chat-launcher`): a fixed button at the bottom right, "Ask UniFix", on every signed-in page; the top bar stays as built (FB-21). The page keeps room at the bottom so the launcher never covers a button.
- **Panel** (`chat-panel`), closed on every page load, except that it opens by itself when a "✓ Done: …" line is waiting (the page reached after a card's post; FB-22), at every width. Opening it shows the conversation so far (the last few messages of this session, `chat-log`; only the latest assistant message keeps live chips, older ones are shown without chips), the "✓ Done: …" line after a submitted card, the question still waiting if a request is unfinished, and the role's chips (`chat-chip`). Header "UniFix assistant" with **Close**. Below 640 px (phones) the panel takes the full width at the bottom of the screen; from 640 px up it is the 380 px box at the bottom right.
- **Message box**: one text field and **Send**; under it the fixed note "Messages you type are sent to an AI service to understand them. Don't type passwords or personal details." (`form-help`).
- **Chips** by role (tapping one runs the script, no language model):
  - Student: New complaint · Track a complaint · My complaints · Search · Notifications · Profile · What can I ask?
  - Dept Admin: Needs attention · Queue · Open a complaint · Student record · Notifications · Profile · What can I ask?
  - Super Admin: the Dept Admin chips (all departments) and Reports · Find a user · Add a user.
- **Answers** (`chat-msg`; the user's own messages `chat-msg-user`): short lines and at most 5 rows, each linking to its page (S-04, A-03, A-05, SA-03), then "Showing 5 of <n> · Open the full list" linking to the page with the same filters. Rows in Needs attention, Queue, My complaints and Search answers have an **Open** chip that opens the complaint in the chat (admins: its facts and actions; students: Track). A student sees supported complaints in the limited view and timeline actors by role or department (VR-01). A complaint's allowed actions are offered as chips; a disabled one shows the page's hint. For the Super Admin, a student record (or a single Find a user match) offers Suspend or Reactivate as a chip, as A-05 does.
- **Confirm card** (`chat-card`): a heading naming the action and the complaint or account, the page's own form pre-filled and editable (same fields, errors and help as the page), the action button and **Cancel**. Pressing the button is a normal form post to the existing URL; the browser then shows the normal page and message.
- **After "✓ Done"** (FB-22): for a complaint action, that complaint's next enabled actions as chips (the A-03 buttons, Add note, Reassign for the Super Admin), the first workflow action labelled "Next: <label>" and first, then **Menu**. A student gets **Track <ID>** after submitting and **Rate <ID>** after Confirm fix; the Super Admin gets **Open <ID>** after a reassign. Other actions: "What next?" and the role's chips.
- **Questions**: each question has **Menu** (the role's chips, the request dropped) beside **Cancel**. While a question waits, typing a bare tracking ID (when the question is not asking for one) or a chip label of the role (e.g. "Queue", "Find a user") ends the waiting request and starts that one.
- **Fallback**: "I didn't catch that. Pick one:" with the chips, whenever a typed message cannot be read (no language model set up, an error, a timeout or an unusable reply).
- **Explain a rule** (every role, from the **What can I ask?** answer or typed): a fixed explanation of one topic (`05` §8 `EXPLAIN_TOPICS`), worded from the documents, with a link to the page.
- **Tone**: short fixed openers ("Got it, let's report that.", "Which room? You can skip this."), the same words every time.
- Buttons: **Ask UniFix** (open) · **Close** · **Send** · chips (including **Open**, **Next: …** and **Menu**) · card buttons and **Cancel**.
- R: Complaint, ComplaintUpdate (public only for students), Support, Rating, Notification, User, Category, Department (all through the pages' functions and the user's scope, VR-01, VR-02, VR-14). W: none directly; cards post to the existing URLs (`03` §8).
