# 05. Data Dictionary (Foundation)

Source of truth for names. Code, templates and diagrams must match exactly.

## 1. Naming Conventions

| Item | Convention | Example |
|---|---|---|
| Django apps | lowercase plural noun | `complaints` |
| Models | singular PascalCase | `ComplaintUpdate` |
| Fields, functions, methods | snake_case | `resolved_at`, `resolve()` |
| Choice values (stored) | lowercase snake_case | `under_review` |
| Choice labels (displayed) | Sentence case | Under review |
| URL names | `namespace:noun_verb` | `console:complaint_detail` |
| Templates | `app_or_area/noun_purpose.html` | `console/complaint_detail.html` |
| CSS classes | kebab-case, prefixed by component | `badge-under-review`, `btn-primary` |
| Branches / commits | feature ID first | `feature/c05-admin-actions`, `C-05: ...` |

Two apps are named for an area rather than a plural noun, logged in `07`: `console` (the admin side) and `assistant` (the C-19 chat assistant, Sprint 6).

## 2. Project Structure

```
unifix/                 Django project settings and root urls
accounts/               User model, login, register, profile, user records
accounts/permissions.py Role mixins and decorators, complaint access helpers `get_complaint_for_user()`
                        and `has_full_view()`, and `can_manage_account()` (Sprint 4); the one place for
                        permission checks. Sprint 5 (CR-17): the complaint scopes move here from the views,
                        `own_and_supported(user)` (a student's own and supported complaints, from
                        `complaints/views.py`) and `visible_complaints(user)` (student: exactly
                        `own_and_supported(user)`; Dept Admin: own department; Super Admin: all, VR-01,
                        VR-02, VR-14; from `console/views.py`). Sprint 6 (CR-18): `student_scope(user)`
                        moves here unchanged from `console/views.py`: (students the viewer may see,
                        complaints counted for them); Dept Admin: students who filed in their department
                        and that department's complaints (VR-02); Super Admin: all
complaints/             Models: Department, Category, Complaint, Attachment, ComplaintUpdate, Support, Rating;
                        student-facing views (URL namespace `student`); `complaints/forms.py` (S-02 forms;
                        `ReopenForm` and `RateForm` for S-04, Sprint 4)
complaints/search.py    C-18 search (Sprint 5, CR-17), plain functions reused by every list page:
                        `search_complaints(complaints, query, people=False)` (tracking ID, title, room;
                        with `people=True` also reporter name, student ID, email), `search_people(users,
                        query)` (name, student ID, email; moved from `console/views.py`),
                        `find_complaint(user, query)` (the complaint whose tracking ID equals `query`,
                        any case, among `visible_complaints(user)`, else `None`)
complaints/management/commands/seed_demo.py
                        Demo data command (`python manage.py seed_demo`)
notifications/          Notification model, list and mark-all-read views (`views.py`, `urls.py`),
                        `context_processors.py` (`unread_count`: the bell count on every page)
console/                Admin-side views (dashboard, queue, actions, students, users, reports; Sprint 5:
                        `search_tabs(user, query, current)` builds the admin search results tabs, each
                        with the row count of its page for `query` under that page's default filters;
                        Sprint 6 (CR-18), moved unchanged out of the views so the chat gives the same rows:
                        `queue_rows(user, params)` (A-02 filters, search and sort → (complaints, filters))
                        and `user_rows(params)` (SA-02 filters and search → (users, filters)));
                        `console/forms.py` (action forms: verify, reject, start work, resolve, note, reassign;
                        `UserCreateForm` and `UserEditForm` for SA-03; `ReportPeriodForm` for SA-01, Sprint 5:
                        fields `from` and `to`, the range rules of `02` §4)
console/reports.py      A-01 charts and SA-01 reports (Sprint 5, CR-17): plain functions that take a
                        complaint queryset (and dates) and return dicts or lists of dicts, so other
                        callers can reuse them. A-01: `status_counts(complaints)`,
                        `category_counts(complaints)`, `weekly_trend(complaints, today, weeks=8)`.
                        A-01 tables (Sprint 6, moved unchanged from `dashboard()`): `due_soon(complaints,
                        today, days=3)`, `most_supported(complaints, limit=5)`.
                        SA-01: `default_period(today)`, `summary_cards(complaints, students, start, end)`,
                        `department_scorecard(complaints, departments, start, end)`,
                        `hotspots(complaints, start, end, limit=5)`, `suspended_users(users, limit=5)`,
                        `department_counts(complaints, departments, start, end)`,
                        `monthly_trend(complaints, start, end)`,
                        `resolution_by_department(complaints, departments, start, end)`. Helper
                        `with_percent(rows, top=100)` adds each row's bar length (`STATUS_ORDER`: the
                        By status order). Definitions in `02` §4
assistant/              C-19 chat assistant (Sprint 6, CR-18; `03` §8, `05` §8). No models, no migrations.
                        `apps.py`, `urls.py` (namespace `assistant`), `views.py` (`chat(request)`: POST
                        only, signed-in only, JSON in and out), `intents.py` (role intents and chips,
                        session state, slot filling, field checks, read answers and cards:
                        `ROLE_INTENTS`, `role_chips(user)`, `handle(request, payload)`,
                        `action_check(user, complaint, intent)`, `account_chips(user, person, reply)`, `other_role_intent(user, text)`, `intent_words(intent)`, `words_of(text)`, `STOP_WORDS`, `next_step_chips(user, intent, tracking_id)`,
                        `typed_chip(user, text)`, `render_bot(request, reply, live=True)`,
                        `EXPLAIN_TOPICS`, `OPENERS`), `llm.py`
                        (`parse_message(role, text, state)` → dict or `None`; `parse_field(field,
                        choices, text)` → one choice label or `None`; `menu_lists()`; `llm_enabled()`),
                        `tests.py`, `context_processors.py` (`chat_panel`: `chat_auto_open` on every page,
                        true when a "✓ Done" line is waiting; FB-22)
templates/              base.html, 403.html, 404.html, partials/, accounts/, student/, console/, notifications/,
                        assistant/ (Sprint 6: reply.html, one answer; card.html, one confirm card)
templates/partials/     topbar.html, sidebar.html, messages.html, status_badge.html, avatar.html;
                        assistant.html (Sprint 6: CH-01 launcher and panel, included by base.html for
                        signed-in users)
templates/console/      dashboard.html, queue.html, complaint_detail.html, action_fields.html (fields and
                        errors of one A-03 inline form); A-03 reuses student/attachment_list.html
                        with `url_name="console:attachment"`. Sprint 4: dashboard_table.html (one A-01
                        complaint table), student_list.html, student_detail.html, user_list.html,
                        user_form.html, account_actions.html (Suspend / Reactivate / Delete buttons, shared
                        by A-05 and SA-03). Sprint 5: reports.html (SA-01), chart_bars.html (one bar chart:
                        `rows` of label, value, percent), chart_columns.html (one column chart, one or two
                        series), search_tabs.html (the admin search results tabs)
static/css/unifix.css   Single stylesheet (design tokens at the top)
static/js/unifix.js     Small helpers only (form toggles, file previews); charts use no JavaScript (CR-15)
static/js/assistant.js  CH-01 (Sprint 6): open and close the panel, send a message or chip, insert the reply
                        HTML; no framework, no animation. Loaded by base.html for signed-in users only
static/img/nsu_logo.png NSU logo shown in the top bar
static/img/favicon.svg  Browser tab icon (Sprint 5): white "U" on an NSU Navy rounded square
static/img/avatars/     male.svg, female.svg, neutral.svg (CR-13, VR-16)
media/                  Uploaded files (not committed to Git)
docs/                   These documents
docs/screenshots/       Screenshots of built pages with seed data (public/, student/, admin/; index in README.md)
```

## 3. Models

### accounts.User (extends Django `AbstractUser`)

Login uses email: `USERNAME_FIELD = "email"`, `REQUIRED_FIELDS = ["full_name"]`. The inherited `username`, `first_name` and `last_name` are removed (set to `None` on the model; `full_name` replaces them), so a custom `UserManager` creates users by email.

Authentication uses Django's `AllowAllUsersModelBackend`; the login form's `confirm_login_allowed()` rejects suspended and deleted accounts with "Account inactive" (VR-11). Because that backend still loads an inactive user from the session, `role_required()` in `accounts/permissions.py` (behind every signed-in view) signs such a user out on their **next request** and sends them to the login page with "Account inactive" (VR-11, TC-07, TC-97).

| Field | Type | Rules |
|---|---|---|
| `email` | EmailField | Unique; login identifier. Every account created in the app uses `@northsouth.edu` (VR-13): students at registration (also checked in `clean()`), admins on SA-03 (checked by the SA-03 forms). The Django admin and `createsuperuser` are not checked (`07`) |
| `full_name` | CharField(120) | Required |
| `student_id` | CharField(20), null | Students only; unique when present; stored as NULL (not "") when empty (`null=True, blank=True, unique=True`) |
| `phone` | CharField(20) | Optional |
| `role` | CharField choices | `student`, `dept_admin`, `super_admin` |
| `department` | FK → Department, null | Required for `dept_admin`; empty otherwise |
| `account_state` | CharField choices | `active`, `suspended`, `deleted`; default `active` |
| `suspended_at` | DateTime, null | Sprint 5 (CR-17, SA-01 Recently suspended users): set to now by `suspend()`, cleared by `reactivate()`, kept by `soft_delete()`. NULL for accounts suspended before the field existed (date unknown; sorted last). Migration `accounts/0003` |
| `gender` | CharField choices | Optional (CR-13): `male` (Male), `female` (Female), `other` (Other), `prefer_not_to_say` (Prefer not to say); default `prefer_not_to_say`. Visible only to its owner (VR-16); not shown, filtered or reported anywhere else, including the Django admin list and filters |
| `is_active` | Boolean (built-in) | `False` when `account_state` is not `active` |
| `is_staff`, `is_superuser` | Boolean (built-in) | `True` only for `super_admin` (Django admin access, C-16) |
| `date_joined` | DateTime (built-in) | Auto |

Methods: `is_student()`, `is_dept_admin()`, `is_super_admin()`, `can_view_complaint(complaint)`, `can_act_on_complaint(complaint)`, `suspend()`, `reactivate()`, `soft_delete()`.
Account state methods (C-12, Sprint 4) each check the starting state and raise `ValidationError` otherwise: `suspend()` active → suspended (and `suspended_at` = now, Sprint 5); `reactivate()` suspended → active (and `suspended_at` = NULL); `soft_delete()` active or suspended → deleted (`suspended_at` kept). A deleted account is final in the console (no Reactivate); only the Django admin can change it back (`07`). Who may call them (VR-12) is checked by `can_manage_account(actor, user)` in `accounts/permissions.py`: `True` only when the actor is the Super Admin and `user` is not the actor's own account, so a Super Admin cannot suspend, delete or change the role of their own account.
Property: `avatar_kind`: `male`, `female` or `neutral` (for `other` and `prefer_not_to_say`). Templates show it only for the signed-in user's own avatar; everyone else is shown as `neutral` (VR-16).
`can_act_on_complaint(complaint)` is `True` for a Dept Admin of the complaint's department and for the Super Admin (any department); otherwise `False` (VR-02, C-13).
`can_view_complaint(complaint)` is `True` for the reporter, a supporter (limited view, VR-01), a Dept Admin of the complaint's department (VR-02) and the Super Admin; otherwise `False`. Which view a student gets (full or limited) is decided by whether they are the reporter.

**Login form field** (P-01, VR-15): `login_type`, choices `student` (Student, default) and `staff` (Staff). Not stored; checked against `role` at login (`student` → `student`; `staff` → `dept_admin` or `super_admin`).

### complaints.Department

| Field | Type | Rules |
|---|---|---|
| `name` | CharField(80) | Unique (e.g. Facilities Management) |
| `code` | CharField(10) | Unique (e.g. `FAC`, `IT`, `HK`, `SEC`) |
| `is_active` | Boolean | Default `True` |

### complaints.Category

| Field | Type | Rules |
|---|---|---|
| `name` | CharField(80) | e.g. Electrical, Projector & AV, Plumbing |
| `department` | FK → Department | Routing target |
| `requires_attachment` | Boolean | VR-08 |
| `is_active` | Boolean | Default `True` |

### complaints.Complaint

| Field | Type | Rules |
|---|---|---|
| `tracking_id` | CharField(12), null | Unique; `UF-` + primary key zero-padded to 4 digits (`UF-0001`). The primary key exists only after the first insert, so `save()` inserts with NULL and fills the ID straight after, inside the same transaction (NULLs never clash in a unique column) |
| `reporter` | FK → User | Student who submitted |
| `category` | FK → Category | |
| `department` | FK → Department | Copied from category; changed only by reassign |
| `title` | CharField(120) | Required |
| `description` | TextField | Required |
| `building` | CharField choices | `nac` (NAC), `sac` (SAC), `library` (Library), `admin_building` (Admin Building), `plaza` (Plaza), `other` (Other) |
| `room` | CharField(30) | Optional; room label only, without the building (e.g. `512`, `L3`). Pages show building label + room ("NAC 512"); reports group locations by building + room. |
| `status` | CharField choices | See `03_workflow.md` §1 |
| `priority` | CharField choices, null | `low`, `medium`, `high`; set on verify |
| `reject_reason` | CharField choices, blank | `duplicate` (Duplicate), `invalid` (Invalid), `out_of_scope` (Out of scope), `other` (Other); blank by default; set by `reject()` (FB-17, CR-16). Choices class `Complaint.RejectReason` |
| `due_date` | DateField, null | Set on verify; must be after today |
| `is_anonymous` | Boolean | Default `False`; reserved for OP-01 |
| `reopen_count` | PositiveSmallInteger | Default 0 |
| `created_at`, `updated_at` | DateTime | Auto |
| `verified_at`, `resolved_at`, `closed_at` | DateTime, null | Set by actions |

Methods (each validates the transition, writes `ComplaintUpdate`, sends notifications, in one transaction; errors are `ValidationError`s with a message for the user):
`start_review(actor)`, `verify(actor, priority, due_date)`, `reject(actor, reason, details="")`, `start_work(actor, note="")`, `resolve(actor, note, proof_file=None)`, `confirm(student)`, `reopen(student, reason)`, `withdraw(student)`, `reassign(actor, department, reason)`, `add_note(actor, note, is_internal)`, `support(student)`, `rate(student, stars, comment="")`.
Sprint 3 builds `start_review`, `verify`, `reject`, `start_work`, `resolve`, `withdraw` and `add_note`; Sprint 4 builds `confirm`, `reopen`, `reassign` and `rate`, and changes `reject()` to take a reason from the list (CR-16).
Sprint 4 rules: `reject()`: `reason` is a `RejectReason` value (VR-04); `details` is optional but required for `other`; stores `reject_reason=reason` and `ComplaintUpdate.note=details`. `confirm()`: the reporter, from `resolved`, at any time (also after the reopen window). `reopen()`: the reporter, from `resolved` while `can_reopen` (VR-06), with a reason (VR-04); `reopen_count` + 1; `resolved_at` is kept. `rate()`: the reporter, only when `closed`, once (VR-10); `stars` 1–5, `comment` optional; writes a `Rating` row only (no `ComplaintUpdate`). `reassign()`: the Super Admin only (VR-12), from `submitted` or `under_review`, to an active department other than the current one, with a reason; the category is not changed; status becomes `submitted`.
`resolve()`: `proof_file` is one image (JPG, JPEG, PNG or WEBP; 15 MB; real type checked as in VR-07), stored as `Attachment(kind=proof_of_fix)`; the file is deleted again if the transaction fails. `add_note()`: open statuses and `resolved` only (`03` §2).
Class constants: `OPEN_STATUSES` (`03` §1); `ALLOWED_FROM` (action slug → statuses it may start from, `03` §2, VR-03: `start_review` submitted; `verify`, `reject` under_review; `start_work` verified, reopened; `resolve` in_progress; `withdraw` submitted; `confirm`, `reopen` resolved; `reassign` submitted, under_review); `NOTE_STATUSES` (open statuses + `resolved`).
`department_admins()` (method): active Dept Admins of the complaint's department, the recipients of department notifications. Notification messages are listed in `03` §4.
`student_actions(user)` (method, Sprint 4): the S-01 and S-04 buttons for the reporter, each a dict `{"slug", "label", "enabled", "hint"}`: on `resolved`, `confirm` (always enabled) and `reopen` (disabled after the window, hint "Reopen window ended <date>"); on `closed` without a rating, `rate`. Empty list for anyone else, for other statuses, and once rated.
`allowed_actions(user)` (method): the five C-05 buttons in order (`start_review`, `verify`, `reject`, `start_work`, `resolve`), each a dict `{"slug", "label", "enabled", "hint"}`; `hint` is empty when enabled, otherwise "Done", "Available after <step>" or "Not available: complaint is <status>". Empty list for users who cannot act on the complaint (`can_act_on_complaint`). `can_add_note(user)` (method): `can_act_on_complaint` and the status allows notes.
Class methods: `submit(reporter, category, building, room, title, description, files)` creates the complaint, its `Attachment` rows, `ComplaintUpdate(action=submitted)` and the Dept Admin notifications in one transaction (C-02, C-04; checks VR-08); `find_duplicates(category, building, room)` returns open matches (`03` §6).
Properties: `is_overdue`, `can_reopen`, `reopen_deadline` (Sprint 4: Dhaka date of `resolved_at` + 7 days, `None` before resolving; used by `can_reopen`, the Resolved notification and the Reopen hint, which write it with the module function `day_text(day)` in `complaints/models.py` as "3 Nov 2026"), `support_count`, `affected_count`, `is_open` (status in the open list, `03` §1), `location` (building label + room, e.g. "NAC 512"), `status_badge_class` (e.g. `badge-under-review`, used by `partials/status_badge.html`).

**Action mapping** (one row per button; names must match across layers):

| Button | URL action slug | Model method | `ComplaintUpdate.action` | Resulting status |
|---|---|---|---|---|
| Submit | (form post to `student:complaint_new`) | `submit()` | `submitted` | `submitted` |
| Me too | `support` | `support()` | `support` | unchanged |
| Withdraw | `withdraw` | `withdraw()` | `withdraw` | `withdrawn` |
| Start review | `start_review` | `start_review()` | `start_review` | `under_review` |
| Verify | `verify` | `verify()` | `verify` | `verified` |
| Reject | `reject` | `reject()` | `reject` | `rejected` |
| Start work | `start_work` | `start_work()` | `start_work` | `in_progress` |
| Mark resolved | `resolve` | `resolve()` | `resolve` | `resolved` |
| Confirm fix | `confirm` | `confirm()` | `close` | `closed` |
| Reopen | `reopen` | `reopen()` | `reopen` | `reopened` |
| Reassign | `reassign` | `reassign()` | `reassign` | `submitted` |
| Add note | `note` | `add_note()` | `note` | unchanged |
| Rate | `rate` | `rate()` | (none; `Rating` row) | unchanged |

### complaints.Attachment

| Field | Type | Rules |
|---|---|---|
| `complaint` | FK → Complaint | |
| `file` | FileField | `media/complaints/<tracking_id>/<uuid>.<ext>`: a random name on disk; never served directly, only through `student:attachment` (NFR-03) |
| `kind` | CharField choices | `evidence`, `proof_of_fix` |
| `original_name` | CharField(255) | Name shown to users |
| `mime_type` | CharField(100) | Detected from the file's content with the `filetype` library and checked against the extension (VR-07) |
| `size_bytes` | PositiveInteger | ≤ 15 MB; at most 5 evidence files per complaint (VR-07) |
| `uploaded_by` | FK → User | |
| `uploaded_at` | DateTime | Auto |

Property: `is_image` (shown as a thumbnail; other files as a link). Proof-of-fix files (`kind=proof_of_fix`) are images only, checked by `check_proof_file(file)` (`PROOF_FILE_TYPES`). The VR-07 check is the module function `check_attachment_file(file)` in `complaints/models.py`, used by the form and by `submit()`; limits `MAX_FILE_SIZE` (15 MB) and `MAX_FILES` (5). The 5-file limit counts evidence files at submission only; the proof-of-fix photo added by `resolve()` (Sprint 3) is separate and does not count. `submit()` checks every file before writing any, and deletes files already written if the transaction fails (a rollback does not remove files from disk).

### complaints.ComplaintUpdate (history)

| Field | Type | Rules |
|---|---|---|
| `complaint` | FK → Complaint | |
| `actor` | FK → User | |
| `action` | CharField choices | `submitted`, `support`, `start_review`, `verify`, `reject`, `start_work`, `resolve`, `close`, `reopen`, `withdraw`, `reassign`, `note` |
| `from_status`, `to_status` | CharField, blank | Status values |
| `from_department`, `to_department` | FK → Department, null | Reassign only |
| `note` | TextField, blank | Reason or note |
| `is_internal` | Boolean | Default `False`; hidden from students |
| `created_at` | DateTime | Auto |

### complaints.Support ("Me too")

| Field | Type | Rules |
|---|---|---|
| `complaint` | FK → Complaint | |
| `student` | FK → User | Not the reporter (VR-09) |
| `created_at` | DateTime | Unique together: (`complaint`, `student`) |

### complaints.Rating

| Field | Type | Rules |
|---|---|---|
| `complaint` | OneToOne → Complaint | Only when `closed` (VR-10); reverse name `rating` |
| `student` | FK → User | Must be the reporter; reverse name `ratings` |
| `stars` | PositiveSmallInteger | 1–5 |
| `comment` | TextField, blank | |
| `created_at` | DateTime | Auto |

### notifications.Notification

| Field | Type | Rules |
|---|---|---|
| `recipient` | FK → User | |
| `complaint` | FK → Complaint, null | |
| `event` | CharField choices | `new_complaint`, `status_changed`, `note_added`, `reopened`, `reassigned`, `rated` |
| `message` | CharField(255) | e.g. "UF-1042 was marked Resolved" |
| `is_read` | Boolean | Default `False` |
| `created_at` | DateTime | Auto |

## 4. URL Names

| Namespace | Name | Path | Screen |
|---|---|---|---|
| accounts | `login` | `/login/` | P-01 |
| accounts | `logout` | `/logout/` | – |
| accounts | `register` | `/register/` | P-02 |
| accounts | `profile` | `/profile/` | S-06, A-07 |
| accounts | `password_change` | `/profile/password/` | S-06, A-07 (form post) |
| student | `home` | `/student/` | S-01 |
| student | `complaint_new` | `/student/complaints/new/` | S-02 |
| student | `complaint_list` | `/student/complaints/` | S-03 |
| student | `complaint_detail` | `/student/complaints/<tracking_id>/` | S-04 |
| student | `complaint_action` | `/student/complaints/<tracking_id>/<action>/` | support, withdraw, confirm, reopen, rate |
| student | `attachment` | `/student/complaints/<tracking_id>/files/<id>/` | S-04 (sends an evidence or proof file after a permission check) |
| notifications | `list` | `/notifications/` | S-05, A-06 |
| notifications | `mark_all_read` | `/notifications/read-all/` | S-05, A-06 (form post) |
| console | `dashboard` | `/console/` | A-01 |
| console | `queue` | `/console/complaints/` | A-02 |
| console | `complaint_detail` | `/console/complaints/<tracking_id>/` | A-03 |
| console | `complaint_action` | `/console/complaints/<tracking_id>/<action>/` | start_review, verify, reject, start_work, resolve, note, reassign |
| console | `attachment` | `/console/complaints/<tracking_id>/files/<id>/` | A-03 (console twin of `student:attachment`; same file-sending helper `send_attachment()` in `complaints/views.py`) |
| console | `student_list` | `/console/students/` | A-04 |
| console | `student_detail` | `/console/students/<id>/` | A-05 |
| console | `reports` | `/console/reports/` | SA-01 |
| console | `user_list` | `/console/users/` | SA-02 |
| console | `user_create` | `/console/users/new/` | SA-03 |
| console | `user_edit` | `/console/users/<id>/edit/` | SA-03 |
| console | `user_state` | `/console/users/<id>/<state_action>/` | suspend, reactivate, delete |
| assistant | `chat` | `/assistant/chat/` | CH-01 (POST only, JSON in and out; Sprint 6) |

The Django admin panel stays at `/django-admin/` to avoid confusion with the console.

## 5. Status Badge Colours (CSS)

| Status | Class | Colour |
|---|---|---|
| submitted | `badge-submitted` | Grey |
| under_review | `badge-under-review` | Purple |
| verified | `badge-verified` | Blue |
| in_progress | `badge-in-progress` | Amber |
| resolved | `badge-resolved` | Teal |
| closed | `badge-closed` | Green |
| reopened | `badge-reopened` | Orange |
| rejected | `badge-rejected` | Red |
| withdrawn | `badge-withdrawn` | Grey outline |
| overdue (flag) | `flag-overdue` | Red text |

Account state badges (Sprint 4: A-04, A-05, SA-02), used as `badge-{{ account_state }}`: `badge-active` (green, as closed), `badge-suspended` (red, as rejected), `badge-deleted` (grey outline, as withdrawn).

Priority text: `pri-high` (red), `pri-medium` (amber), `pri-low` (muted grey).

**Component classes** (in `unifix.css`; mockup HTML uses shorter draft names):

| Component | Classes |
|---|---|
| Layout | `topbar` (grid: left 1fr, brand, right 1fr; FB-21), `topbar-left` (the search form, left column), `topbar-right` (bell and user menu, right column), `sidebar`, `sidebar-label`, `sidebar-link`, `sidebar-link-active`, `main`, `breadcrumb`, `page-title`, `page-sub`, `row` |
| Top bar | `brand` (centre column: NSU logo + UniFix wordmark), `topbar-logo` (NSU logo inside `brand`), `topbar-search`, `bell`, `bell-count`, `user-menu`, `avatar` |
| Cards | `card`, `card-stat`, `stat-label`, `stat-value`, `stat-note` |
| Buttons | `btn`, `btn-primary`, `btn-danger`, `btn-sm` (disabled buttons use the `disabled` attribute) |
| Forms | `form-field`, `form-help`, `form-error` |
| Tabs | `tab-list` (group), `tab` (one tab; the active tab is the checked radio button), `tab-panel` (content shown for a tab) |
| Messages | `alert-info`, `alert-success`, `alert-warning`, `alert-error` (Django message levels) |
| Text | `text-muted`, `text-mono` |
| Page structure (Sprint 2) | `page-head` (title + main button), `section` (top spacing), `card-wide`, `card-head`, `table-scroll` (tables scroll inside the card), `list-item` |
| Complaint pages (Sprint 2) | `steps` (S-02 progress), `match` (duplicate summary), `readonly-value`, `file-list` (chosen files), `next-steps`, `filters` (S-03), `details` (S-04 facts), `description`, `file-grid` (S-04 files), `timeline`, `timeline-note` |
| Sprint 4 | `card-link` (A-01 stat card that links to A-02), `page-actions` (buttons beside a page title: S-04, A-05), `item-actions` (buttons under an S-01 list item), `form-card` (SA-03 form width), `field-label` (label of a field group, e.g. the stars), `rating-input` (S-04 1–5 stars as radio buttons styled as buttons), `badge-active`, `badge-suspended`, `badge-deleted` |
| Sprint 5 (CR-17) | Charts (`console/chart_bars.html`, `console/chart_columns.html`): `chart-bars` (bar chart grid), `bar-label`, `bar-track`, `chart-bar` (the bar; width from its percent), `bar-value` (the number), `chart-columns` (column chart), `chart-col` (one period), `col-plot`, `col-bar` (one column; height from its percent), `col-bar-alt` (second series, teal), `col-value`, `col-label`, `chart-legend`, `legend-key`, `legend-key-alt`. Search tabs (`console/search_tabs.html`): `tab-list` and `tab` reused as links, the current tab with `aria-current="page"`. Top bar (FB-19): no new class. The mockups (`mockups/final/mockup.css`, unchanged) call `chart-bar` and `chart-col` just `bar` and `col`; the app uses the prefixed names (§1) |
| Sprint 6 (CR-18), CH-01 | `chat-launcher` (fixed button, bottom right), `chat-panel` (the panel; header, log, message box), `chat-log` (the messages), `chat-msg` (one answer), `chat-msg-user` (one of the user's messages), `chat-chip` (one chip button), `chat-card` (one confirm card). No animation. Fields, buttons and notes inside reuse `form-field`, `btn`, `btn-primary`, `btn-danger`, `form-help`, `form-error` |
| Console and notifications (Sprint 3) | `action-bar` (A-03 buttons), `action` (one button with its hint), `action-form` (one `<details>` inline form; also S-04 Withdraw), `action-hint` (why a button is disabled), `reporter-card`, `reporter-card-person` (avatar + name), `link-disabled` (retired in Sprint 5: every page exists, so the class and its rule are removed), `row-overdue` (A-02 row), `filter-check` (checkbox in `filters`), `timeline-internal` (internal note), `notification-unread`, `bell-dot` (gold unread dot), `avatar` (now an `<img>` of the SVG avatar) |

## 6. Design Tokens (top of `unifix.css`)

| Token | Value | Use |
|---|---|---|
| `--navy` | `#002f6c` | NSU Navy: top bar, sidebar, headings (CR-14) |
| `--navy-2` | `#164a8c` | Active and hovered sidebar item (white text) |
| `--on-navy` | `#ffffff` | Text and wordmark on navy; logo tile |
| `--on-navy-muted` | `#b9c8dc` | Light blue-grey: top bar subtitle, sidebar labels, disabled sidebar links |
| `--gold` | `#fec937` | NSU Gold accent only: active login tab underline, unread notification dot. Never the only cue for a state; on white only beside another cue |
| `--bg` | `#eef2f7` | Page background |
| `--surface` | `#ffffff` | Cards, tables, forms |
| `--border` | `#e1e4ea` | Card, table and input borders |
| `--text` | `#1c2433` | Body text |
| `--muted` | `#667085` | Secondary text, help text |
| `--primary` | `#1d5bbf` | Primary buttons, links |
| `--primary-soft` | `#e3ecfb` | Selected and info backgrounds |
| `--danger` | `#c0352b` | Reject, reopen, overdue |
| `--ok` | `#1a7f4b` | Success messages, closed |
| `--warn` | `#b26a00` | Warnings, medium priority |
| Card accents | blue `#1d5bbf`, teal `#0d8a7a`, amber `#b26a00`, purple `#6b4fd8`, green `#1a7f4b` | Top border of dashboard stat cards |

No animations, gradients or shadows beyond a 1 px card shadow. IEEE blue `#137AAC` is not used: `--primary` has better contrast on white (CR-14). Status badge colours are unchanged.

## 7. Seed Data (demo and development)

| Department (`code`) | Categories (`requires_attachment`) |
|---|---|
| Facilities Management (`FAC`) | Air conditioning (yes), Electrical (yes), Furniture (yes), Plumbing (yes) |
| IT Services (`IT`) | Projector & AV (no), Network (no), Lab computers (no) |
| Housekeeping (`HK`) | Cleanliness (yes), Waste & bins (no) |
| Security (`SEC`) | Lost access card (no), Safety hazard (yes) |

Demo accounts: one Super Admin, one Dept Admin per department, about 10 students, and complaints in every status (including overdue and reopened examples).

`seed_demo` grows by sprint: Sprint 1 seeds departments, categories and accounts; Sprint 2 adds complaints in every status, with supporters, history rows, notifications and small generated sample files, all dated relative to the day the command runs (so overdue examples stay overdue). Until the Sprint 3 action methods exist, the seed writes these rows directly to match `03` §4; from Sprint 3 it calls the real methods (`start_review`, `verify`, `reject`, `start_work`, `resolve`, `withdraw`, `add_note`), and from Sprint 4 also `confirm()` and `reopen()`, so no direct writes remain. Each step runs with the clock set to the step's time (`clock_at()` in the command), so every time stamp, notification and "reopen by" date matches; the resolved projector complaint (NAC 512) has a proof-of-fix photo. Running the command again adds nothing.

Sprint 4 (CR-16): the original timeline is placed `TIMELINE_OFFSET_DAYS` (4) days further back (every "days ago" + 4, every due date − 4), so a fresh seed shows the data four days after those events, as the final mockups do. Then, on the day the command runs: Rafiq Hasan's existing notifications are marked read (as if he had pressed Mark all as read); **UF-0012** gets Start review by the IT Services admin; **UF-0013** is rated 4 stars by its reporter ("Fixed the same day. Thank you."); **Arif Mahmud** is suspended with `suspend()`; **UF-0003** is verified by the Facilities admin (Medium, due today + 2). The litter complaint is rejected as `invalid`, with its sentence as the details.

Sprint 5 (CR-17): **UF-0015** "Overflowing bin at the library entrance" (Housekeeping, Waste & bins, Library, room "Entrance", reporter Sakib Hossain, no files) is submitted 20 days before the seed day, reviewed, verified (Low), started and resolved 14 days before it, through the real methods with the offset as above. It is the Resolved complaint already past its 7-day window, so D4 (Confirm fix enabled, Reopen disabled with "Reopen window ended <date>") can be shown without a shell. `make_user()` resets every demo account to active with `suspended_at` cleared, except Arif Mahmud while he is suspended: he is suspended once with `suspend()`, with the clock 25 minutes back, and a second run leaves him and his `suspended_at` unchanged.

## 8. Chat Assistant (C-19, Sprint 6, CR-18)

The flow and its rules are in `03` §8; the panel is CH-01 (`04`). No models and no migrations: the conversation lives in the session only.

**Request and reply** (`assistant:chat`, POST, JSON, CSRF token in the `X-CSRFToken` header, read from the panel form's `{% csrf_token %}`):

| Request | Meaning |
|---|---|
| `{"message": "<text>"}` | A typed message |
| `{"chip": "<intent or control>", "value": "<text>"}` | A tapped chip; `value` is optional (a tracking ID, a choice, a user's id) |
| `{"open": true}` | The panel was opened: the conversation so far, the ✓ Done line, a waiting question, the chips |

The reply is `{"html": "<rendered reply>"}` (`assistant/reply.html`, with `assistant/card.html` for a card). A signed-out request is sent to the login page like every signed-in view; GET is refused (405).

**Chip controls** (not intents): `cancel` (drop the unfinished request), `choose` (answer the question asked, `value` = the choice), `continue` (new complaint after the duplicate matches), `change` (ask for category and location again), `menu` (drop the unfinished request and show the role's chips; beside **Cancel** on every question and after "✓ Done", FB-22).

**Session keys:** `assistant_state` (`intent`, `fields`, `asking`: the field asked for, `log`: the last 6 messages); `assistant_pending` (the last card shown: `intent`, `target` = tracking ID or user id, `since` = time shown; replaced by the next card, dropped after 30 minutes); `assistant_done` (waiting to be shown once: `line` = the "✓ Done: …" text, `intent`, `tracking_id` of the complaint it changed or ""; the next-step chips are worked out when it is shown, from the complaint as it is then). A log entry of the assistant keeps `html` (live chips and card), `plain` (without the card) and `bare` (without the card and chips): on reopening only the latest assistant entry is shown live (FB-22). `assistant_state` and `assistant_pending` are cleared by `cancel`, by a finished card and at logout (the session is flushed).

**Settings** (from `.env`, `07`): `LLM_BASE_URL` (an OpenAI-compatible service; `/chat/completions` is added), `LLM_API_KEY`, `LLM_MODEL`. With any of them empty the assistant runs on chips only (`llm_enabled()` is `False`). Timeout 10 s, temperature 0, JSON reply (`response_format`; retried once without it if the service refuses it with HTTP 400).

**What the language model sees** (`parse_message(role, text, state)`): the role's intents and their fields, the menu lists from `menu_lists()` (active category names, building choices, priorities, reject reasons, departments, report names, today's Dhaka date), the typed text, and `state` as `{"intent": …}` only. Never complaint descriptions, people's names from the database, other records or passwords (NFR-03). It returns `{"intent": …, "fields": {…}}`, with intent `none` when the message fits none of the role's intents (the model must not pick the closest one); anything else is `None` (chips fallback). For `none`, an unknown intent or another role's intent, `other_role_intent(user, text)` looks for another role's intent named in the typed text by its chip or button label (`chip_label()`, whole words, ignoring case): if found, "That isn't something you can do here." with the role's chips (I-116), otherwise the chips fallback. When the model picks one of the role's own intents, the same refusal is given only if `other_role_intent()` finds another role's label **and** the text contains none of the picked intent's words (`intent_words(intent)`: the words of its chip or button label and of its name, without `STOP_WORDS` a, an, the, my, of, to); otherwise the model's intent is kept. Example: a student's "verify UF-0006 with high priority" read as `confirm` is refused; "please confirm the fix, I verified it works" stays `confirm`.

**One waiting choice** (`parse_field(field, choices, text)`): when the assistant has asked for a choice field and the typed answer matches no choice exactly (label or value, ignoring case), the model is called once with only that field's name, its allowed choice labels and the typed text, and returns `{"value": "<one of the labels>"}` (or `""`). The value is matched against the choices again and checked with the page's form; anything else asks again with the choices as chips. Never a guess, and with the model off nothing changes.

**Guided next step** (`next_step_chips()`, FB-22): after "✓ Done" for a complaint action, the complaint's enabled `allowed_actions(user)` in their order (the first one labelled "Next: <label>"), Add note if `can_add_note(user)`, Reassign for the Super Admin if `action_check()` allows it, then **Menu**; after `new_complaint` **Track <ID>**, after `confirm` **Rate <ID>** (if `student_actions()` enables it), after `reassign` (Super Admin) **Open <ID>**, each then **Menu**. Other cards: "What next?" and the role's chips. List rows of `attention`, `queue`, `my_complaints` and `search` carry an **Open** chip (`show_complaint` for admins, `track` for students) with the row's tracking ID.

**Leaving a waiting question** (`typed_chip()`, FB-22): while `asking` is set, a typed message that is exactly a tracking ID (and the question is not for `tracking_id`) or exactly one of the role's chip labels (ignoring case) drops the waiting request and starts the new one, as a tapped chip would.

**Openers** (`OPENERS`): a reply or question may start with one short fixed line for its intent, e.g. "Got it, let's report that." or "Which room? You can skip this."; the same words every time, never written by the model. A typed request's opener is shown only once its intent and the fields given with it have passed the checks, so a refused request gets no opener (I-116).

**Intents** (`ROLE_INTENTS`). Field names are the forms' names (`05` §2). "Card" = confirm card posting to the existing URL; "Read" = answer from the pages' functions; "Link" = a link to the page.

| Intent | Roles | Kind | Fields (optional in brackets) | Reuses → target |
|---|---|---|---|---|
| `new_complaint` | Student | Card | `category`, `building`, (`room`), (`title`) | `find_duplicates()` first; `ComplaintForm` (title, description, attachments on the card; location hidden) → `student:complaint_new` |
| `support` | Student | Card (from the duplicate matches) | `tracking_id` | the S-02 labels ("You reported this", "You support this") → `student:complaint_action` `support` |
| `track` | Student | Read | `tracking_id` | `get_complaint_for_user()`, `has_full_view()`, `public_actor()` → S-04 |
| `my_complaints` | Student | Read | (`status`) | `own_and_supported()` → S-03 `?status=` |
| `search` | Student | Read | `q` | `search_complaints()` over `visible_complaints()` → S-03 `?q=` |
| `withdraw`, `confirm` | Student | Card | `tracking_id` | `ALLOWED_FROM`, `student_actions()` → `student:complaint_action` |
| `reopen` | Student | Card | `tracking_id`, `reason` | `student_actions()`, `ReopenForm` → `student:complaint_action` |
| `rate` | Student | Card | `tracking_id`, `stars`, (`comment`) | `student_actions()`, `RateForm` → `student:complaint_action` |
| `attention` | Admins | Read | – | New (`submitted`), `overdue()`, `due_soon()`, `most_supported()` → A-01, A-02 |
| `queue` | Admins | Read | (`status`, `category`, `priority`, `overdue`, `q`) | `queue_rows()` → A-02 with the same parameters |
| `show_complaint` | Admins | Read | `tracking_id` | `get_complaint_for_user()`, `allowed_actions()`, `can_add_note()` → A-03; actions as chips |
| `start_review` | Admins | Card | `tracking_id` | `allowed_actions()` → `console:complaint_action` |
| `verify` | Admins | Card | `tracking_id`, `priority`, `due_date` | `VerifyForm` → `console:complaint_action` |
| `reject` | Admins | Card | `tracking_id`, `reason`, (`details`, required for `other`) | `RejectForm` → `console:complaint_action` |
| `start_work` | Admins | Card | `tracking_id`, (`note`) | `StartWorkForm` → `console:complaint_action` |
| `resolve` | Admins | Card | `tracking_id`, `note` (proof photo on the card) | `ResolveForm` → `console:complaint_action` |
| `note` | Admins | Card | `tracking_id`, `note`, `visibility` | `can_add_note()`, `NoteForm` → `console:complaint_action` |
| `student_record` | Admins | Link | `person` | `student_scope()`, `search_people()` → A-05; for the Super Admin, Suspend or Reactivate as a chip when `account_check()` allows it (the A-05 buttons) |
| `reassign` | Super Admin | Card | `tracking_id`, `department`, `reason` | `ALLOWED_FROM`, `ReassignForm` → `console:complaint_action` |
| `report` | Super Admin | Read | `report`, (`from`, `to`) | `console/reports.py`, `default_period()`, `ReportPeriodForm` → SA-01 with the same period |
| `find_user` | Super Admin | Read | `q`, (`role`, `state`, `department`) | `user_rows()` → SA-02 with the same parameters; one match: Suspend or Reactivate as a chip, as for `student_record` |
| `suspend`, `reactivate` | Super Admin | Card | `person` | `can_manage_account()`, `account_state` → `console:user_state` |
| `create_user` | Super Admin | Link | – | `console:user_create` |
| `edit_user` | Super Admin | Link | `person` | `console:user_edit` |
| `notifications` | All | Read (+ card) | – | `with_links()` → S-05/A-06; **Mark all as read** card → `notifications:mark_all_read` when something is unread |
| `profile` | All | Link | – | `accounts:profile` |
| `help` | All | Read | – | the role's intents ("What can I ask?"), with an **Explain a rule** chip |
| `explain` | All | Read | `topic` | `EXPLAIN_TOPICS`: fixed text worded from `02` and `03`, never by the model, with a link to the page |

"Admins" = Dept Admin (own department, VR-02) and Super Admin (all departments). `person` is what the user typed (name, student ID or email), matched with `search_people()` inside the user's scope; several matches are offered as chips (at most 5), none gives "I can't find that person". Report names (`report`): `overview` (the five SA-01 cards), `scorecard`, `hotspots`, `suspended`, `by_department`, `monthly`, `resolution`.

Explain topics (`topic`, `EXPLAIN_TOPICS`; the model may only pick one of these names): `reopen_window` (7 days after Resolved, VR-06, D4), `who_sees` (who can see my complaint, VR-01, VR-02), `me_too` (what Me too does, VR-09), `overdue` (`03` §5), `statuses` (the statuses in order, `03` §1), `fix_time` (how long a fix takes: the due date set on Verify, VR-05; the SA-01 link for the Super Admin only), `admin_roles` (what each admin role can do, `02` §2), `chat_limits` (what the chat can and can't do, `03` §8 item 7). Unknown topic: the topics as chips.

`action_check(user, complaint, intent)` returns "" when the action is available now, otherwise the page's hint. It only calls the existing methods and constants (`allowed_actions()`, `student_actions()`, `can_add_note()`, `ALLOWED_FROM`, `can_manage_account()`, the S-02 labels) and restates no rule; the existing views stay the final check.
