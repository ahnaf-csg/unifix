"""Admin console views, URL namespace `console` (docs/05 §2, §4).

Every view is for admins only (@admin_required); user management is for the
Super Admin only (@super_admin_required, VR-12). Complaints are loaded through
get_complaint_for_user(), so a Dept Admin gets 404 for other departments
(VR-02). Actions only call model methods, which check the rules again.
"""

from datetime import timedelta

from django.contrib import messages
from django.core.exceptions import PermissionDenied, ValidationError
from django.db.models import Avg, Count, F, Q
from django.http import Http404
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse
from django.utils import timezone
from django.views.decorators.http import require_POST

from accounts.models import User
from accounts.permissions import (
    admin_required,
    can_manage_account,
    get_complaint_for_user,
    student_scope,
    super_admin_required,
    visible_complaints,
)
from complaints.models import Attachment, Category, Complaint, ComplaintUpdate, Department, Rating, Support
from complaints.search import find_complaint, search_complaints, search_people
from complaints.views import send_attachment, update_detail

from .forms import ACTION_FORMS, ReassignForm, ReportPeriodForm, UserCreateForm, UserEditForm
from .reports import (
    category_counts,
    default_period,
    department_counts,
    department_scorecard,
    due_soon,
    hotspots,
    monthly_trend,
    most_supported,
    overdue,
    resolution_by_department,
    status_counts,
    summary_cards,
    suspended_users,
    weekly_trend,
)


def resolved_this_week(complaints):
    """resolved_at in the last 7 days, whatever the status is now (docs/02 §4, CR-16)."""
    return complaints.filter(resolved_at__gte=timezone.now() - timedelta(days=7))


@admin_required
def dashboard(request):
    """A-01 Dashboard: cards and tables (Sprint 4) and charts (Sprint 5), C-14.

    Dept Admins see their own department; the Super Admin sees all departments (VR-02).
    Each card links to the A-02 list whose rows it counts (docs/04 A-01).
    """
    complaints = visible_complaints(request.user)
    today = timezone.localdate()
    ratings = Rating.objects.filter(complaint__in=complaints).aggregate(average=Avg("stars"), count=Count("pk"))
    context = {
        "new_count": complaints.filter(status=Complaint.Status.SUBMITTED).count(),
        "in_progress_count": complaints.filter(status=Complaint.Status.IN_PROGRESS).count(),
        "overdue_count": overdue(complaints).count(),
        "resolved_week_count": resolved_this_week(complaints).count(),
        "rating_average": ratings["average"],
        "rating_count": ratings["count"],
        # Tables: oldest due date first; due today to today + 3; most students affected.
        "overdue_rows": overdue(complaints).order_by("due_date", "tracking_id")[:5],
        "due_soon_rows": due_soon(complaints, today),
        "most_supported_rows": most_supported(complaints),
        # Charts (Sprint 5, CR-17): plain lists from console/reports.py.
        "status_rows": status_counts(complaints),
        "category_rows": category_counts(complaints),
        "weekly_rows": weekly_trend(complaints, today),
        "today": today,
    }
    return render(request, "console/dashboard.html", context)


def queue_rows(user, params):
    """A-02 rows for `params` (GET parameters): filters, search and sort (docs/04 A-02).

    Returns (complaints, filters); `filters` holds the values the page shows in its
    filter form: status, category, department, priority, overdue, resolved_week,
    query, sort. Moved unchanged from queue() in Sprint 6 (CR-18), so the chat
    assistant gives the same rows as the page. Each row has `supporters`.
    """
    query = params.get("q", "").strip()
    complaints = visible_complaints(user).annotate(supporters=Count("supports"))

    status = params.get("status", "open")
    if status == "open":
        complaints = complaints.filter(status__in=Complaint.OPEN_STATUSES)
    elif status in Complaint.Status.values:
        complaints = complaints.filter(status=status)
    else:
        status = "all"

    department = params.get("department", "")
    if user.is_super_admin() and department.isdigit():
        complaints = complaints.filter(department_id=department)
    category = params.get("category", "")
    if category.isdigit():
        complaints = complaints.filter(category_id=category)
    priority = params.get("priority", "")
    if priority in Complaint.Priority.values:
        complaints = complaints.filter(priority=priority)
    overdue_only = params.get("overdue") == "1"
    if overdue_only:
        complaints = overdue(complaints)
    # Sprint 4: the A-01 "Resolved this week" card opens ?status=all&resolved=week (CR-16).
    resolved_week = params.get("resolved") == "week"
    if resolved_week:
        complaints = resolved_this_week(complaints)
    complaints = search_complaints(complaints, query, people=True)

    # Most recently updated first by default; "due" stays a choice (FB-22, docs/07 Dec 2026).
    sort = "due" if params.get("sort") == "due" else "updated"
    if sort == "due":
        # Soonest due date first; complaints without a due date (not verified yet) last.
        complaints = complaints.order_by(F("due_date").asc(nulls_last=True), "-updated_at")
    else:
        complaints = complaints.order_by("-updated_at")

    filters = {
        "status": status,
        "category": category,
        "department": department,
        "priority": priority,
        "overdue": overdue_only,
        "resolved_week": resolved_week,
        "query": query,
        "sort": sort,
    }
    return complaints, filters


@admin_required
def queue(request):
    """A-02 Complaint queue with filters, search and sort (docs/04 A-02).

    All filters are GET parameters, so a filtered queue can be bookmarked. Also the
    target of the top-bar search (C-18): an exact tracking ID the admin may see opens
    A-03 directly, whatever the other filters say (docs/04 Search).
    """
    query = request.GET.get("q", "").strip()
    found = find_complaint(request.user, query)
    if found:
        return redirect("console:complaint_detail", tracking_id=found.tracking_id)
    complaints, filters = queue_rows(request.user, request.GET)
    categories = Category.objects.select_related("department")
    if not request.user.is_super_admin():
        categories = categories.filter(department_id=request.user.department_id)
    return render(
        request,
        "console/queue.html",
        {
            "complaints": complaints,
            **filters,
            "status_choices": Complaint.Status.choices,
            "categories": categories,
            "departments": Department.objects.all(),
            "priority_choices": Complaint.Priority.choices,
            "tabs": search_tabs(request.user, query, "complaints"),
        },
    )


def history_entries(complaint):
    """Full history for A-03 with actor names; consecutive "Me too" entries grouped (docs/04 A-03).

    Sprint 5: a rated complaint ends with "Rated <n> ★" by the reporter, with the
    comment as its note. Rate writes no ComplaintUpdate, so it comes from the Rating row.
    """
    entries = []
    for update in complaint.updates.select_related("actor", "from_department", "to_department"):
        last = entries[-1] if entries else None
        if update.action == ComplaintUpdate.Action.SUPPORT and last and last["is_support"]:
            last["actors"].append(update.actor.full_name)
            continue
        entries.append({
            "action": update.get_action_display(),
            "is_support": update.action == ComplaintUpdate.Action.SUPPORT,
            "actors": [update.actor.full_name],
            "detail": update_detail(update, complaint),  # reject reason, reassign departments
            "note": update.note,
            "is_internal": update.is_internal,
            "created_at": update.created_at,
        })
    rating = Rating.objects.filter(complaint=complaint).select_related("student").first()
    if rating:
        entries.append({
            "action": f"Rated {rating.stars} ★",
            "is_support": False,
            "actors": [rating.student.full_name],
            "detail": "",
            "note": rating.comment,
            "is_internal": False,
            "created_at": rating.created_at,
        })
    return entries


def render_detail(request, complaint, bound_form=None, open_action="", status=200):
    """A-03 page. After a failed action, `bound_form` is shown open with its errors."""
    buttons = complaint.allowed_actions(request.user)
    form_shown = open_action == "note" and complaint.can_add_note(request.user)
    for button in buttons:
        form_class = ACTION_FORMS.get(button["slug"])
        if button["slug"] == open_action and button["enabled"]:
            button["form"] = bound_form
            form_shown = True
        else:
            button["form"] = form_class() if form_class else None
    # The action is no longer possible (e.g. another admin acted first): its form is
    # not shown, so its errors go above the action bar instead.
    # Reassign (Sprint 4): Super Admin only, while Submitted or Under review (VR-12, VR-03).
    can_reassign = request.user.is_super_admin() and complaint.status in Complaint.ALLOWED_FROM["reassign"]
    if can_reassign and open_action == "reassign":
        reassign_form, form_shown = bound_form, True
    else:
        reassign_form = ReassignForm(complaint) if can_reassign else None
    bar_errors = bound_form.non_field_errors() if bound_form is not None and not form_shown else []
    attachments = list(complaint.attachments.all())
    reporter = complaint.reporter
    context = {
        "complaint": complaint,
        "buttons": buttons,
        "open_action": open_action,
        "bar_errors": bar_errors,
        "can_add_note": complaint.can_add_note(request.user),
        "note_form": bound_form if open_action == "note" else ACTION_FORMS["note"](),
        "reassign_form": reassign_form,
        "history": history_entries(complaint),
        "evidence": [a for a in attachments if a.kind == Attachment.Kind.EVIDENCE],
        "proof": [a for a in attachments if a.kind == Attachment.Kind.PROOF_OF_FIX],
        "reporter": reporter,
        "reporter_filed": reporter.complaints.count(),
        "reporter_rejected": reporter.complaints.filter(status=Complaint.Status.REJECTED).count(),
    }
    return render(request, "console/complaint_detail.html", context, status=status)


@admin_required
def complaint_detail(request, tracking_id):
    """A-03 Complaint detail with the action bar and Add note."""
    complaint = get_complaint_for_user(request.user, tracking_id)
    return render_detail(request, complaint)


@admin_required
@require_POST
def complaint_action(request, tracking_id, action):
    """Run one A-03 action (docs/05 action mapping) and come back to A-03.

    Success: a message and a redirect (Post/Redirect/Get). Failure: the page is
    shown again with that form open and its errors.
    """
    if action == "reassign" and not request.user.is_super_admin():
        raise Http404  # VR-12: not an action a Dept Admin has
    if action not in ("start_review", "reassign") and action not in ACTION_FORMS:
        raise Http404
    complaint = get_complaint_for_user(request.user, tracking_id)
    form = None
    if action in ACTION_FORMS or action == "reassign":
        if action == "reassign":
            form = ReassignForm(complaint, request.POST)
        else:
            form = ACTION_FORMS[action](request.POST, request.FILES)
        if not form.is_valid():
            return render_detail(request, complaint, form, action, status=400)
        data = form.cleaned_data
    try:
        if action == "start_review":
            complaint.start_review(request.user)
        elif action == "verify":
            complaint.verify(request.user, data["priority"], data["due_date"])
        elif action == "reject":
            complaint.reject(request.user, data["reason"], data["details"])
        elif action == "start_work":
            complaint.start_work(request.user, data["note"])
        elif action == "resolve":
            complaint.resolve(request.user, data["note"], data["proof_file"])
        elif action == "note":
            complaint.add_note(request.user, data["note"], is_internal=data["visibility"] == "internal")
        elif action == "reassign":
            complaint.reassign(request.user, data["department"], data["reason"])
    except ValidationError as error:
        if form is None:
            messages.error(request, error.messages[0])
            return redirect("console:complaint_detail", tracking_id=complaint.tracking_id)
        form.add_error(None, error)
        complaint.refresh_from_db()
        return render_detail(request, complaint, form, action, status=400)
    if action == "note":
        messages.success(request, "Note added.")
    elif action == "reassign":
        messages.success(request, f"{complaint.tracking_id} was moved to {complaint.department.name}.")
    else:
        messages.success(request, f"{complaint.tracking_id} is now {complaint.get_status_display()}.")
    return redirect("console:complaint_detail", tracking_id=complaint.tracking_id)


@admin_required
def attachment(request, tracking_id, pk):
    """Console twin of student:attachment (NFR-03): admins who can see the complaint."""
    complaint = get_complaint_for_user(request.user, tracking_id)
    return send_attachment(complaint, pk)


# --- Student records (A-04, A-05; C-12, Sprint 4) ----------------------------


def search_tabs(user, query, current):
    """The admin search results tabs (C-18; docs/04 Search) for A-02, A-04 and SA-02.

    One dict per tab: label, url, count and whether it is the `current` page. Each
    count is that page's rows for `query` with its default filters, in the user's
    scope (VR-14): open complaints, students in scope, and (Super Admin) all users.
    No tabs without a query.
    """
    if not query:
        return []
    complaints = visible_complaints(user).filter(status__in=Complaint.OPEN_STATUSES)
    students, _ = student_scope(user)
    tabs = [
        ("complaints", "Complaints", "console:queue", search_complaints(complaints, query, people=True)),
        ("students", "Students", "console:student_list", search_people(students, query)),
    ]
    if user.is_super_admin():
        tabs.append(("users", "Users", "console:user_list", search_people(User.objects.all(), query)))
    return [
        {"label": label, "url": reverse(url_name), "count": rows.count(), "current": key == current}
        for key, label, url_name, rows in tabs
    ]


@admin_required
def student_list(request):
    """A-04 Students: read-only for Dept Admins (docs/04 A-04)."""
    students, complaints = student_scope(request.user)
    in_scope = Q(complaints__in=complaints)
    query = request.GET.get("q", "").strip()
    students = search_people(students, query).annotate(
        filed=Count("complaints", filter=in_scope, distinct=True),
        open=Count("complaints", filter=in_scope & Q(complaints__status__in=Complaint.OPEN_STATUSES), distinct=True),
    ).order_by("full_name")
    context = {"students": students, "query": query, "tabs": search_tabs(request.user, query, "students")}
    return render(request, "console/student_list.html", context)


@admin_required
def student_detail(request, pk):
    """A-05 Student detail. A student outside a Dept Admin's scope gives 404 (VR-02)."""
    students, complaints = student_scope(request.user)
    student = get_object_or_404(students, pk=pk)
    history = complaints.filter(reporter=student).select_related("department").order_by("-created_at")
    context = {
        "student": student,
        "history": history,
        "rejected_count": history.filter(status=Complaint.Status.REJECTED).count(),
        "supports_count": Support.objects.filter(student=student, complaint__in=complaints).count(),
        "ratings": Rating.objects.filter(student=student, complaint__in=complaints).select_related("complaint"),
        "can_manage": can_manage_account(request.user, student),
    }
    return render(request, "console/student_detail.html", context)


# --- Reports (SA-01; C-14, Sprint 5, CR-17) -----------------------------------


@super_admin_required
def reports(request):
    """SA-01 Reports: Super Admin only. Every figure comes from console/reports.py.

    The date range (`from`, `to`) applies only to the "in period" figures; "now"
    figures ignore it (docs/02 §4 period rule). A refused range shows its errors
    and the default range ("Last 6 months").
    """
    today = timezone.localdate()
    start, end = default_period(today)
    period_errors = []
    if "from" in request.GET or "to" in request.GET:
        form = ReportPeriodForm(request.GET)
        if form.is_valid():
            start, end = form.cleaned_data["from"], form.cleaned_data["to"]
        else:
            period_errors = [message for errors in form.errors.values() for message in errors]
            form = ReportPeriodForm(initial={"from": start, "to": end})
    else:
        form = ReportPeriodForm(initial={"from": start, "to": end})

    complaints = visible_complaints(request.user)  # every complaint (Super Admin)
    departments = Department.objects.all()
    context = {
        "form": form,
        "period_errors": period_errors,
        "start": start,
        "end": end,
        "cards": summary_cards(complaints, User.objects.filter(role=User.Role.STUDENT), start, end),
        "scorecard": department_scorecard(complaints, departments, start, end),
        "hotspots": hotspots(complaints, start, end),
        "suspended": suspended_users(User.objects.select_related("department")),
        "department_rows": department_counts(complaints, departments, start, end),
        "monthly_rows": monthly_trend(complaints, start, end),
        "resolution_rows": resolution_by_department(complaints, departments, start, end),
    }
    return render(request, "console/reports.html", context)


# --- User accounts (SA-02, SA-03; C-12, VR-12, Sprint 4) ---------------------


def account_page(user):
    """Where a user's record lives: A-05 for students, SA-03 for admins."""
    if user.is_student():
        return redirect("console:student_detail", pk=user.pk)
    return redirect("console:user_edit", pk=user.pk)


def user_rows(params):
    """SA-02 rows for `params` (GET parameters): role, department and state filters
    and search, ordered by role then name (docs/04 SA-02).

    Returns (users, filters) with role, department, state and query. Moved unchanged
    from user_list() in Sprint 6 (CR-18), so the chat assistant gives the same rows.
    """
    users = User.objects.select_related("department")
    role = params.get("role", "")
    if role in User.Role.values:
        users = users.filter(role=role)
    department = params.get("department", "")
    if department.isdigit():
        users = users.filter(department_id=department)
    state = params.get("state", "")
    if state in User.AccountState.values:
        users = users.filter(account_state=state)
    query = params.get("q", "").strip()
    users = search_people(users, query).order_by("role", "full_name")
    return users, {"role": role, "department": department, "state": state, "query": query}


@super_admin_required
def user_list(request):
    """SA-02 Users: all accounts with role, department and state filters and search."""
    users, filters = user_rows(request.GET)
    context = {
        "users": users,
        **filters,
        "role_choices": User.Role.choices,
        "departments": Department.objects.all(),
        "state_choices": User.AccountState.choices,
        "tabs": search_tabs(request.user, filters["query"], "users"),
    }
    return render(request, "console/user_list.html", context)


@super_admin_required
def user_create(request):
    """SA-03 Add admin, with a temporary password (D3)."""
    form = UserCreateForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        user = form.save()
        messages.success(request, f"Account created for {user.full_name}. Give them the temporary password.")
        return redirect("console:user_list")
    return render(request, "console/user_form.html", {"form": form, "target": None})


@super_admin_required
def user_edit(request, pk):
    """SA-03 Edit user. The role of one's own account is locked (docs/07)."""
    target = get_object_or_404(User, pk=pk)
    can_manage = can_manage_account(request.user, target)
    form = UserEditForm(request.POST or None, instance=target, role_locked=not can_manage)
    if request.method == "POST" and form.is_valid():
        form.save()
        messages.success(request, f"Saved {target.full_name}.")
        return account_page(target) if target.is_student() else redirect("console:user_list")
    return render(request, "console/user_form.html", {"form": form, "target": target, "can_manage": can_manage})


# URL state action → User method (docs/05 §4 console:user_state).
STATE_ACTIONS = {"suspend": "suspend", "reactivate": "reactivate", "delete": "soft_delete"}
STATE_DONE = {"suspend": "suspended", "reactivate": "reactivated", "delete": "deleted"}


@super_admin_required
@require_POST
def user_state(request, pk, state_action):
    """Suspend, Reactivate or Delete (soft) an account (C-12, VR-11, VR-12).

    Never one's own account (403). The user is signed out on their next request.
    """
    if state_action not in STATE_ACTIONS:
        raise Http404
    target = get_object_or_404(User, pk=pk)
    if not can_manage_account(request.user, target):
        raise PermissionDenied
    try:
        getattr(target, STATE_ACTIONS[state_action])()
    except ValidationError as error:
        messages.error(request, error.messages[0])
    else:
        messages.success(request, f"{target.full_name}'s account was {STATE_DONE[state_action]}.")
    return account_page(target)
