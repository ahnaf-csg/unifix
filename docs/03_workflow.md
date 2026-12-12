# 03. Complaint Workflow (Foundation)

## 0. System Workflow (All Actors)

![UniFix system workflow](diagrams/system_workflow.png)

*Figure: swimlane workflow across Student, System, Department Admin and Super Admin. Editable source: `diagrams/system_workflow.svg`.*

**Walkthrough**

1. **Access.** A user logs in on the Student or Staff tab; the system checks `account_state` (suspended or deleted accounts are blocked), refuses a tab that does not match the role (VR-15), and opens the home page for the user's role.
2. **Report.** The student first chooses the category and location (form step 1). The system searches for open complaints with the same category and location (§6) before any details or files are entered.
3. **Duplicate branch.** If one exists, the student can support it ("Me too") instead of submitting. Otherwise the student enters the title, description and files (step 2); the system validates them and creates a complaint `UF-xxxx`, routed to the category's department, and that department's admins are notified.
4. **Review.** The complaint appears in the department queue. An admin starts review and decides whether it is valid: invalid complaints are rejected with a reason from a list (Duplicate, Invalid, Out of scope, Other) and optional details; valid ones are verified with a priority and due date.
5. **Work.** The admin starts work and marks the complaint resolved with a note and optional proof photo. The student is notified at each step; overdue complaints are flagged on dashboards.
6. **Confirmation.** The student confirms the fix (Closed) or reopens it within 7 days, which returns it to the admin for more work.
7. **Feedback.** After closing, the student rates the resolution; ratings and timings feed the department dashboard and the Super Admin reports.
8. **Oversight.** At any time the Super Admin can manage user accounts, reassign complaints still at Submitted or Under review, and act on any complaint as a Department Admin would.


## 1. Status Values

| Value | Label | Meaning |
|---|---|---|
| `submitted` | Submitted | Saved and routed to a department; waiting for review |
| `under_review` | Under review | An admin is checking the complaint and evidence |
| `verified` | Verified | Valid; priority and due date set |
| `rejected` | Rejected | Invalid, duplicate or out of scope (final) |
| `in_progress` | In progress | Work has started |
| `resolved` | Resolved | Fixed; waiting for the student to confirm |
| `closed` | Closed | Student confirmed the fix (final) |
| `reopened` | Reopened | Student reported the issue persists; waiting for work to restart |
| `withdrawn` | Withdrawn | Student cancelled before review (final) |

Open statuses: `submitted`, `under_review`, `verified`, `in_progress`, `reopened`.

## 2. Allowed Transitions

| Action (button) | From | To | Who | Required input |
|---|---|---|---|---|
| Submit | – | `submitted` | Student | Form fields, attachments |
| Withdraw | `submitted` | `withdrawn` | Reporter | – |
| Start review | `submitted` | `under_review` | Dept Admin, Super Admin | – |
| Verify | `under_review` | `verified` | Dept Admin, Super Admin | Priority, due date |
| Reject | `under_review` | `rejected` | Dept Admin, Super Admin | Reason from the list `duplicate`, `invalid`, `out_of_scope`, `other`; optional details, required for `other` (FB-17, CR-16) |
| Start work | `verified`, `reopened` | `in_progress` | Dept Admin, Super Admin | Optional note |
| Mark resolved | `in_progress` | `resolved` | Dept Admin, Super Admin | Note; optional proof photo |
| Confirm fix | `resolved` (at any time) | `closed` | Reporter | – |
| Reopen | `resolved` (within 7 days) | `reopened` | Reporter | Reason |
| Reassign | `submitted`, `under_review` | `submitted` (new department) | Super Admin | New department, reason |
| Add note | any open status, or `resolved` | (unchanged) | Dept Admin, Super Admin | Note, public or internal |
| Rate | `closed` | (unchanged) | Reporter, once | 1–5 stars, optional comment |

## 3. State Diagram Source (Mermaid)

```mermaid
stateDiagram-v2
    [*] --> submitted : Submit
    submitted --> withdrawn : Withdraw
    submitted --> under_review : Start review
    submitted --> submitted : Reassign
    under_review --> submitted : Reassign
    under_review --> verified : Verify
    under_review --> rejected : Reject
    verified --> in_progress : Start work
    reopened --> in_progress : Start work
    in_progress --> resolved : Mark resolved
    resolved --> closed : Confirm fix
    resolved --> reopened : Reopen (≤ 7 days)
    closed --> [*]
    rejected --> [*]
    withdrawn --> [*]
```

## 4. Button → Data Effect

Every action runs one model method (see `05_data_dictionary.md`), which writes the records below in a single database transaction.

"Dept Admins" means the active admins of the complaint's department. The person who performed the action is never notified about it. When the Super Admin acts on a department's complaint, that department's admins get no extra notification *(keep in view, `07`)*. Notes cannot be added to Closed, Rejected or Withdrawn complaints.

**Notification messages** (`Notification.message`, at most 255 characters):

| Action | Message | Event |
|---|---|---|
| Submit | "New complaint UF-xxxx: <title>" | `new_complaint` |
| Start review, Verify, Start work | "UF-xxxx is now <status>" | `status_changed` |
| Reject | "UF-xxxx was rejected: <reason label>", or with details "UF-xxxx was rejected: <reason label>: <details>" (the details are shortened with "…" to fit; Sprint 4, CR-16) | `status_changed` |
| Mark resolved | "UF-xxxx was resolved. Please confirm or reopen by <date>" (date = `reopen_deadline`: Dhaka date of `resolved_at` + 7 days, e.g. "3 Nov 2026") | `status_changed` |
| Withdraw | "UF-xxxx was withdrawn by the student" | `status_changed` |
| Add note (public) | "New note on UF-xxxx" | `note_added` |
| Confirm fix | "UF-xxxx was closed by the student" | `status_changed` |
| Reopen | "UF-xxxx was reopened by the student: <reason>" (the reason is shortened with "…" to fit) | `reopened` |
| Reassign | To the reporter: "UF-xxxx was moved to <new department>"; to the new department's admins: "Reassigned complaint UF-xxxx: <title>" | `reassigned` |
| Rate | "UF-xxxx was rated <stars>/5" | `rated` |

| Button | `Complaint` changes | Other records created | Notified |
|---|---|---|---|
| Submit | New row: `status=submitted`, `department` from category, `tracking_id` | `Attachment` rows; `ComplaintUpdate(action=submitted)` | Dept Admins of the department |
| Me too | `updated_at=now` (open statuses only; never the reporter, never twice: VR-09) | `Support` row; `ComplaintUpdate(action=support)` | – |
| Withdraw | `status=withdrawn` | `ComplaintUpdate(action=withdraw)` | Dept Admins |
| Start review | `status=under_review` | `ComplaintUpdate(action=start_review)` | Reporter |
| Verify | `status=verified`, `priority`, `due_date`, `verified_at=now` | `ComplaintUpdate(action=verify)` | Reporter |
| Reject | `status=rejected`, `reject_reason=reason` | `ComplaintUpdate(action=reject, note=details)` | Reporter |
| Start work | `status=in_progress` | `ComplaintUpdate(action=start_work)` | Reporter |
| Mark resolved | `status=resolved`, `resolved_at=now` | `ComplaintUpdate(action=resolve, note)`; optional `Attachment(kind=proof_of_fix)` | Reporter |
| Confirm fix | `status=closed`, `closed_at=now` | `ComplaintUpdate(action=close)` | Dept Admins |
| Reopen | `status=reopened`, `reopen_count+1` | `ComplaintUpdate(action=reopen, note=reason)` | Dept Admins |
| Reassign | `department=new`, `status=submitted` | `ComplaintUpdate(action=reassign, from_department, to_department, note)` | Reporter; new department's admins |
| Add note | `updated_at=now` | `ComplaintUpdate(action=note, is_internal)` | Reporter (public notes only) |
| Rate | – | `Rating` row | Dept Admins |
| Suspend user | `User.account_state=suspended`, `is_active=False`, `suspended_at=now` (Sprint 5, SA-01) | – | – |
| Reactivate user | `User.account_state=active`, `is_active=True`, `suspended_at=None` (from `suspended` only; deleted accounts are final in the console) | – | – |
| Delete user (soft) | `User.account_state=deleted`, `is_active=False` (`suspended_at` is kept) | – | – |

## 5. Computed (Not Stored)

| Property | Rule |
|---|---|
| `is_overdue` | `due_date < today` and status in `verified`, `in_progress`, `reopened` (due date is only set on verify, so earlier statuses are never overdue) |
| `can_reopen` | status is `resolved` and today ≤ `resolved_at` + 7 days |
| `support_count` | number of `Support` rows for the complaint |
| `affected_count` | `support_count` + 1 (the reporter) |

## 6. Duplicate Rule

A complaint is a possible duplicate when another complaint has the **same category**, the **same building**, the **same room** (case-insensitive, spaces ignored; if either room is blank, building alone is compared) and an **open status**. Matches are shown as limited summaries (VR-01).

**When the check runs.** The New complaint form (S-02) has two steps so files are uploaded only once:

1. **Step 1:** category, building, room → **Check for similar issues** runs `Complaint.find_duplicates()`. Nothing is saved.
   - Matches: shown with **Me too** (runs `support()`) and **Continue with a new complaint**. The student's own complaints are labelled "You reported this" and ones they already support "You support this"; neither has a Me too button (VR-09).
   - No matches: the student goes straight to step 2.
2. **Step 2:** title, description, attachments → **Submit** runs `Complaint.submit()`. Category and location are carried over from step 1 (not saved in between) and shown read-only with a **Change** link back to step 1.

On final submit the server checks the carried-over values again (valid building; category exists and is active, with an active department). The duplicate check is not repeated.

## 7. Due Dates After Reopening

The due date set at verification is kept when a complaint is reopened, so a reopened complaint past its due date is shown as overdue until resolved again. *(Keep in view: let admins set a new due date on Start work after a reopen.)*

## 8. Chat Assistant Flow (C-19, Sprint 6)

The chat assistant (CH-01) adds **no new status, no new transition and no new write path**. Every change still runs through the buttons' URLs and the model methods above (§2, §4); the assistant only helps the user reach them.

1. **Role.** The role comes from the signed-in user; the assistant never asks for it. Each role has its own list of intents and chips (`05` §8).
2. **Read the request.** A tapped chip names the intent directly. A typed message is read by the script first: a tracking ID (`UF-` + 4 digits) is picked up without the language model, and when the assistant has just asked for one field the message fills that field (a choice must match one of the choices, by label or value, ignoring case; if it doesn't, and the model is set up, the model is asked once with only that field and its choices, and its answer is checked again the same way; otherwise the question is asked again with the choices as chips). Only otherwise is the message sent to the language model, which returns an intent and fields as JSON. If the model is not set up, fails, is slow or returns something unusable, the reply is "I didn't catch that. Pick one:" with the role's chips.
3. **Check every field on the server.** The intent must be one of the role's. The model only sees the role's own intents and answers `none` when the message fits none of them; the script then looks for another role's action named in the text (its button or chip label, e.g. a student typing "verify UF-0006") and replies "That isn't something you can do here." with the chips, otherwise the chips fallback. The same refusal overrides an intent of the role's own only when the text names another role's action and none of the picked intent's words ("verify UF-0006" read as Confirm fix is refused; "confirm the fix, I verified it" is not). The intent's opener is shown only after the intent and the fields given with it pass these checks; a category must be active, a building one of the choices, a due date later than today (VR-05); a complaint must be visible to the user (`get_complaint_for_user()`, VR-01, VR-02), else "I can't find that complaint"; an action must be available now, from the same methods the pages use (`allowed_actions()`, `student_actions()`, `can_add_note()`, `ALLOWED_FROM`, `can_manage_account()`), else the reply gives the page's hint. A missing required field is asked for, one at a time.
4. **Read-only answers** (lists, statuses, counts, reports) come from the same functions as the pages and are worded by templates, so a number in chat equals the number on the page; a list shows at most 5 rows and links to the full page with the same filters. **Explain a rule** answers are fixed texts taken from these documents (`05` §8); the model only picks the topic.
5. **Actions become confirm cards.** When every field is known, the server renders the page's own form, pre-filled and editable, with `{% csrf_token %}` and the same field names, posting to the existing URL (`student:complaint_new`, `student:complaint_action`, `console:complaint_action`, `console:user_state`, `notifications:mark_all_read`). Nothing is saved until the user presses the card's button; the browser then goes to the normal page with its usual message, and the next time the chat is opened it shows one line "✓ Done: <what happened>". The page reached after the post opens the panel by itself for that line, which offers the next step as chips (FB-22, `04` CH-01).
6. **New complaint.** The duplicate check (§6) runs before the card, as on S-02 step 1: matches are shown as limited summaries (VR-01) with a **Me too** card or **Continue with a new complaint**. The card carries category and location read-only (hidden inputs) with a **Change** chip that asks for them again and repeats the check; title, description and files are entered on the card (VR-07, VR-08).
7. **Not in chat.** Delete user stays a page button; adding and editing users, profile and password changes, opening files and the Django admin are links to their pages. Passwords are never typed in chat.
