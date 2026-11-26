"""Student-facing views, URL namespace `student` (docs/05 §2, §4).

Views only read data and call Complaint methods; the rules live in the models
(CLAUDE.md). Every complaint page loads its complaint through
accounts.permissions.get_complaint_for_user(), so access is always checked.
"""

from urllib.parse import urlencode

from django.contrib import messages
from django.core.exceptions import ValidationError
from django.db.models import Q
from django.http import FileResponse, Http404
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse
from django.views.decorators.http import require_POST

from accounts.permissions import get_complaint_for_user, has_full_view, student_required
from notifications.views import with_links

from .forms import ComplaintForm, LocationForm, RateForm, ReopenForm
from .models import Attachment, Complaint, ComplaintUpdate, Rating, Support


def own_and_supported(user):
    """Complaints a student reported or supports (S-01, S-03)."""
    supported = Support.objects.filter(student=user).values("complaint")
    return Complaint.objects.filter(Q(reporter=user) | Q(pk__in=supported)).select_related(
        "category", "department"
    )


@student_required
def home(request):
    """S-01 Student home: cards, needs your action, recent complaints, latest notifications."""
    own = Complaint.objects.filter(reporter=request.user).select_related("department")
    awaiting = own.filter(status=Complaint.Status.RESOLVED).order_by("resolved_at")
    to_rate = own.filter(status=Complaint.Status.CLOSED, rating__isnull=True).order_by("-closed_at")
    # "Needs your action" (Sprint 4): Confirm fix / Reopen on Resolved, Rate on Closed and
    # unrated. The buttons come from student_actions() and link to S-04, where the action runs.
    needs_action = [
        {"complaint": c, "buttons": c.student_actions(request.user)} for c in list(awaiting) + list(to_rate)
    ]
    context = {
        "open_count": own.filter(status__in=Complaint.OPEN_STATUSES).count(),
        "awaiting_count": awaiting.count(),
        "closed_count": own.filter(status=Complaint.Status.CLOSED).count(),
        "supported_count": Support.objects.filter(student=request.user).count(),
        "needs_action": needs_action,
        "recent": own_and_supported(request.user).order_by("-updated_at")[:5],
        "latest_notifications": with_links(
            request.user, request.user.notifications.select_related("complaint")[:5]
        ),
    }
    return render(request, "student/home.html", context)


@student_required
def complaint_new(request):
    """S-02 New complaint, in two steps so files are uploaded only once (docs/03 §6).

    GET              step 1: category, building, room
    GET ?step=check  run the duplicate check; show matches, or step 2 if none
    GET ?step=details  step 2 (from "Continue with a new complaint")
    POST             Submit: check everything again, then Complaint.submit()
    """
    if request.method == "POST":
        form = ComplaintForm(request.POST, request.FILES)
        if form.is_valid():
            data = form.cleaned_data
            try:
                complaint = Complaint.submit(
                    reporter=request.user,
                    category=data["category"],
                    building=data["building"],
                    room=data["room"],
                    title=data["title"],
                    description=data["description"],
                    files=data["attachments"],
                )
            except ValidationError as error:
                form.add_error(None, error)
            else:
                messages.success(
                    request,
                    f"Complaint {complaint.tracking_id} submitted and sent to {complaint.department.name}.",
                )
                return redirect("student:complaint_detail", tracking_id=complaint.tracking_id)
        return render_step_two(request, form)

    step = request.GET.get("step", "")
    if step not in ("check", "details"):
        # Step 1, empty or filled in again from the "Change" link.
        location_form = LocationForm(initial=request.GET.dict())
        return render(request, "student/complaint_form.html", {"step": 1, "location_form": location_form})

    location_form = LocationForm(request.GET)
    if not location_form.is_valid():
        return render(request, "student/complaint_form.html", {"step": 1, "location_form": location_form})
    location = location_form.cleaned_data

    if step == "check":
        matches = Complaint.find_duplicates(location["category"], location["building"], location["room"])
        if matches:
            supported_ids = set(
                Support.objects.filter(student=request.user, complaint__in=matches).values_list(
                    "complaint_id", flat=True
                )
            )
            for match in matches:
                match.is_own = match.reporter_id == request.user.pk
                match.is_supported = match.pk in supported_ids
            return render(
                request,
                "student/complaint_form.html",
                {
                    "step": "matches",
                    "location": location,
                    "matches": matches,
                    "continue_url": step_url("details", location),
                    "change_url": step_url("1", location),
                },
            )

    form = ComplaintForm(
        initial={
            "category": str(location["category"].pk),
            "building": location["building"],
            "room": location["room"],
        }
    )
    return render_step_two(request, form, location)


def step_url(step, location):
    """S-02 URL for a step, carrying category, building and room in the query string."""
    query = {
        "step": step,
        "category": location["category"].pk,
        "building": location["building"],
        "room": location["room"],
    }
    return f"{reverse('student:complaint_new')}?{urlencode(query)}"


def render_step_two(request, form, location=None):
    """Step 2 page. After a failed POST the location comes from the form itself."""
    if location is None:
        if any(field in form.errors for field in ("category", "building", "room")):
            # The carried-over location is no longer valid (e.g. category deactivated): back to step 1.
            messages.error(request, "Please choose the category and location again.")
            return redirect("student:complaint_new")
        location = {field: form.cleaned_data[field] for field in ("category", "building", "room")}
    return render(
        request,
        "student/complaint_form.html",
        {
            "step": 2,
            "form": form,
            "detail_fields": [form["title"], form["description"], form["attachments"]],
            "location": location,
            "building_label": Complaint.Building(location["building"]).label,
            "change_url": step_url("1", location),
        },
    )


@student_required
def complaint_list(request):
    """S-03 My complaints: own and supported, with a status filter and search."""
    complaints = own_and_supported(request.user).order_by("-updated_at")
    status = request.GET.get("status", "")
    if status in Complaint.Status.values:
        complaints = complaints.filter(status=status)
    query = request.GET.get("q", "").strip()
    if query:
        complaints = complaints.filter(
            Q(tracking_id__icontains=query) | Q(title__icontains=query) | Q(room__icontains=query)
        )
    return render(
        request,
        "student/complaint_list.html",
        {
            "complaints": complaints,
            "status": status,
            "query": query,
            "status_choices": Complaint.Status.choices,
        },
    )


def public_actor(update, complaint, viewer):
    """Who did it, as a student may see it: a role or department, never a name (VR-01)."""
    actor = update.actor
    if actor.pk == viewer.pk:
        return "You"
    if update.action == ComplaintUpdate.Action.SUPPORT:
        return "A student"
    if actor.pk == complaint.reporter_id:
        return "Reporter"
    if actor.is_dept_admin() and actor.department:
        return actor.department.name
    return actor.get_role_display()


def update_detail(update, complaint):
    """Extra line for a history entry: the reject reason, or where a complaint moved (Sprint 4).

    Shared by S-04 and A-03. Department names are not personal data (VR-01).
    """
    if update.action == ComplaintUpdate.Action.REJECT and complaint.reject_reason:
        return f"Reason: {complaint.get_reject_reason_display()}"
    if update.action == ComplaintUpdate.Action.REASSIGN and update.to_department_id:
        return f"From {update.from_department.name} to {update.to_department.name}"
    return ""


@student_required
def complaint_detail(request, tracking_id):
    """S-04 Complaint detail: full view for the reporter, limited view for a supporter."""
    complaint = get_complaint_for_user(request.user, tracking_id)
    return render_student_detail(request, complaint)


def render_student_detail(request, complaint, open_action="", bound_form=None, status=200):
    """S-04 page. After a failed Reopen or Rate, `bound_form` is shown open with its errors."""
    full_view = has_full_view(request.user, complaint)
    updates = complaint.updates.filter(is_internal=False).select_related(
        "actor__department", "from_department", "to_department"
    )
    timeline = [
        {
            "action": update.get_action_display(),
            "actor": public_actor(update, complaint, request.user),
            "detail": update_detail(update, complaint),
            "note": update.note,
            "created_at": update.created_at,
        }
        for update in updates
    ]
    context = {
        "complaint": complaint,
        "full_view": full_view,
        "timeline": timeline,
    }
    if full_view:
        attachments = list(complaint.attachments.all())
        context["evidence"] = [a for a in attachments if a.kind == Attachment.Kind.EVIDENCE]
        context["proof"] = [a for a in attachments if a.kind == Attachment.Kind.PROOF_OF_FIX]
        # Sprint 4: Confirm fix, Reopen and Rate (empty for anyone but the reporter).
        context["buttons"] = {b["slug"]: b for b in complaint.student_actions(request.user)}
        context["open_action"] = open_action
        context["reopen_form"] = bound_form if open_action == "reopen" else ReopenForm()
        context["rate_form"] = bound_form if open_action == "rate" else RateForm()
        context["rating"] = Rating.objects.filter(complaint=complaint).first()
    return render(request, "student/complaint_detail.html", context, status=status)


# Student action slug → form (docs/05 action mapping). Confirm fix needs no input.
STUDENT_FORMS = {"reopen": ReopenForm, "rate": RateForm}


@student_required
@require_POST
def complaint_action(request, tracking_id, action):
    """Student actions (docs/05 action mapping): "Me too" (support, Sprint 2),
    withdraw (C-10, Sprint 3), and confirm, reopen and rate (C-09, C-17, Sprint 4)."""
    if action == "withdraw":
        return withdraw(request, tracking_id)
    if action in ("confirm", "reopen", "rate"):
        return reporter_action(request, tracking_id, action)
    if action != "support":
        raise Http404
    complaint = get_object_or_404(Complaint, tracking_id=tracking_id)
    try:
        complaint.support(request.user)  # VR-09
    except ValidationError as error:
        messages.error(request, error.messages[0])
    else:
        messages.success(
            request, f"You now support {complaint.tracking_id}. You'll find it under My complaints."
        )
    if request.user.can_view_complaint(complaint):
        return redirect("student:complaint_detail", tracking_id=complaint.tracking_id)
    return redirect("student:complaint_new")


def withdraw(request, tracking_id):
    """C-10: the reporter withdraws a complaint that is still Submitted."""
    complaint = get_complaint_for_user(request.user, tracking_id)  # 404 for others
    try:
        complaint.withdraw(request.user)
    except ValidationError as error:
        messages.error(request, error.messages[0])
    else:
        messages.success(request, f"{complaint.tracking_id} was withdrawn.")
    return redirect("student:complaint_detail", tracking_id=complaint.tracking_id)


def reporter_action(request, tracking_id, action):
    """Confirm fix, Reopen or Rate on S-04 (C-09, C-17). The reporter only: anyone
    else gets 404, as for the full view (VR-01). The methods check the rules again.

    Success: a message and a redirect. A form error, or a rule the method refuses,
    shows S-04 again with that form open (400); if its button is gone by now (e.g.
    the reopen window ended), the error is shown as a message instead.
    """
    complaint = get_complaint_for_user(request.user, tracking_id)
    if not has_full_view(request.user, complaint):
        raise Http404
    form = None
    if action in STUDENT_FORMS:
        form = STUDENT_FORMS[action](request.POST)
        if not form.is_valid():
            return render_student_detail(request, complaint, action, form, status=400)
    try:
        if action == "confirm":
            complaint.confirm(request.user)
            done = f"Thanks. {complaint.tracking_id} is now Closed."
        elif action == "reopen":
            complaint.reopen(request.user, form.cleaned_data["reason"])
            done = f"{complaint.tracking_id} was reopened. {complaint.department.name} has been told."
        else:
            complaint.rate(request.user, form.cleaned_data["stars"], form.cleaned_data["comment"])
            done = "Thank you for rating the service."
    except ValidationError as error:
        complaint.refresh_from_db()
        enabled = {b["slug"] for b in complaint.student_actions(request.user) if b["enabled"]}
        if form is not None and action in enabled:
            form.add_error(None, error)
            return render_student_detail(request, complaint, action, form, status=400)
        messages.error(request, error.messages[0])
    else:
        messages.success(request, done)
    return redirect("student:complaint_detail", tracking_id=complaint.tracking_id)


def send_attachment(complaint, pk):
    """Send one of the complaint's files (NFR-03). Used by student:attachment and
    console:attachment, which check permissions first."""
    file = get_object_or_404(complaint.attachments, pk=pk)
    response = FileResponse(file.file.open("rb"), content_type=file.mime_type, filename=file.original_name)
    response["Cache-Control"] = "private"
    return response


@student_required
def attachment(request, tracking_id, pk):
    """Send an evidence or proof file after the permission check (NFR-03).

    Supporters have the limited view, which has no files (VR-01), so they get 404.
    """
    complaint = get_complaint_for_user(request.user, tracking_id)
    if not has_full_view(request.user, complaint):
        raise Http404
    return send_attachment(complaint, pk)
