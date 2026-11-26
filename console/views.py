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
from django.utils import timezone
from django.views.decorators.http import require_POST

from accounts.models import User
from accounts.permissions import admin_required, can_manage_account, get_complaint_for_user, super_admin_required
from complaints.models import Attachment, Category, Complaint, ComplaintUpdate, Department, Rating, Support
from complaints.views import send_attachment, update_detail

from .forms import ACTION_FORMS, ReassignForm, UserCreateForm, UserEditForm

# Statuses that have a due date that still matters (docs/03 §5 is_overdue).
DUE_STATUSES = [Complaint.Status.VERIFIED, Complaint.Status.IN_PROGRESS, Complaint.Status.REOPENED]


def visible_complaints(user):
    """Own department for a Dept Admin, all for the Super Admin (VR-02)."""
    complaints = Complaint.objects.select_related("category", "department", "reporter")
    if user.is_super_admin():
        return complaints
    return complaints.filter(department_id=user.department_id)


def overdue(complaints):
    """The same rule as Complaint.is_overdue (docs/03 §5), as a database filter."""
    return complaints.filter(due_date__lt=timezone.localdate(), status__in=DUE_STATUSES)


def resolved_this_week(complaints):
    """resolved_at in the last 7 days, whatever the status is now (docs/02 §4, CR-16)."""
    return complaints.filter(resolved_at__gte=timezone.now() - timedelta(days=7))


@admin_required
def dashboard(request):
    """A-01 Dashboard: cards and tables (Sprint 4); charts follow in Sprint 5 (C-14).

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
        "due_soon_rows": complaints.filter(
            status__in=DUE_STATUSES, due_date__gte=today, due_date__lte=today + timedelta(days=3)
        ).order_by("due_date", "tracking_id"),
        "most_supported_rows": complaints.filter(status__in=Complaint.OPEN_STATUSES)
        .annotate(supporters=Count("supports"))
        .filter(supporters__gte=1)
        .order_by("-supporters", "due_date", "tracking_id")[:5],
        "today": today,
    }
    return render(request, "console/dashboard.html", context)


@admin_required
def queue(request):
    """A-02 Complaint queue with filters, search and sort (docs/04 A-02).

    All filters are GET parameters, so a filtered queue can be bookmarked.
    """
    complaints = visible_complaints(request.user).annotate(supporters=Count("supports"))
    params = request.GET

    status = params.get("status", "open")
    if status == "open":
        complaints = complaints.filter(status__in=Complaint.OPEN_STATUSES)
    elif status in Complaint.Status.values:
        complaints = complaints.filter(status=status)
    else:
        status = "all"

    categories = Category.objects.select_related("department")
    departments = Department.objects.all()
    if not request.user.is_super_admin():
        categories = categories.filter(department_id=request.user.department_id)
    department = params.get("department", "")
    if request.user.is_super_admin() and department.isdigit():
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
    query = params.get("q", "").strip()
    if query:
        complaints = complaints.filter(
            Q(tracking_id__icontains=query)
            | Q(title__icontains=query)
            | Q(room__icontains=query)
            | Q(reporter__full_name__icontains=query)
            | Q(reporter__student_id__icontains=query)
            | Q(reporter__email__icontains=query)
        )

    sort = "updated" if params.get("sort") == "updated" else "due"
    if sort == "due":
        # Soonest due date first; complaints without a due date (not verified yet) last.
        complaints = complaints.order_by(F("due_date").asc(nulls_last=True), "-updated_at")
    else:
        complaints = complaints.order_by("-updated_at")

    return render(
        request,
        "console/queue.html",
        {
            "complaints": complaints,
            "status": status,
            "status_choices": Complaint.Status.choices,
            "category": category,
            "categories": categories,
            "department": department,
            "departments": departments,
            "priority": priority,
            "priority_choices": Complaint.Priority.choices,
            "overdue": overdue_only,
            "resolved_week": resolved_week,
            "query": query,
            "sort": sort,
        },
    )


def history_entries(complaint):
    """Full history for A-03 with actor names; consecutive "Me too" entries grouped (docs/04 A-03)."""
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


def student_scope(user):
    """(students the viewer may see, complaints counted for them).

    Dept Admin: students who filed in their department, counting that department's
    complaints only (VR-02). Super Admin: every student and every complaint.
    """
    students = User.objects.filter(role=User.Role.STUDENT)
    if user.is_super_admin():
        return students, Complaint.objects.all()
    own = Complaint.objects.filter(department_id=user.department_id)
    return students.filter(pk__in=own.values("reporter")), own


def search_people(users, query):
    """?q= on name, student ID or email ("contains", case-insensitive)."""
    if not query:
        return users
    return users.filter(Q(full_name__icontains=query) | Q(student_id__icontains=query) | Q(email__icontains=query))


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
    return render(request, "console/student_list.html", {"students": students, "query": query})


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


# --- User accounts (SA-02, SA-03; C-12, VR-12, Sprint 4) ---------------------


def account_page(user):
    """Where a user's record lives: A-05 for students, SA-03 for admins."""
    if user.is_student():
        return redirect("console:student_detail", pk=user.pk)
    return redirect("console:user_edit", pk=user.pk)


@super_admin_required
def user_list(request):
    """SA-02 Users: all accounts with role, department and state filters and search."""
    params = request.GET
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
    context = {
        "users": users,
        "role": role,
        "role_choices": User.Role.choices,
        "department": department,
        "departments": Department.objects.all(),
        "state": state,
        "state_choices": User.AccountState.choices,
        "query": query,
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
