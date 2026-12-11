"""Inline action forms on A-03 (docs/04 A-03, docs/05 §2).

The forms only collect and tidy the input. The rules (VR-03 to VR-05, who may
act) are checked again by the Complaint methods, which the view calls.
"""

from datetime import timedelta

from django import forms
from django.contrib.auth.forms import BaseUserCreationForm
from django.core.exceptions import ValidationError
from django.utils import timezone

from accounts.models import NSU_EMAIL_DOMAIN, User
from complaints.models import PROOF_FILE_TYPES, Complaint, Department


class VerifyForm(forms.Form):
    """Verify: priority and a due date later than today (C-06, VR-05)."""

    priority = forms.ChoiceField(choices=Complaint.Priority.choices)
    due_date = forms.DateField(widget=forms.DateInput(attrs={"type": "date"}))

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # The browser's date picker starts at tomorrow; the server still checks (VR-05).
        tomorrow = timezone.localdate() + timedelta(days=1)
        self.fields["due_date"].widget.attrs["min"] = tomorrow.isoformat()

    def clean_due_date(self):
        due_date = self.cleaned_data["due_date"]
        if due_date <= timezone.localdate():
            raise forms.ValidationError("The due date must be later than today.")
        return due_date


class RejectForm(forms.Form):
    """Reject: a reason from the list is required (VR-04, FB-17); details are
    optional, except for "Other" (D1). The reporter sees both."""

    reason = forms.ChoiceField(choices=[("", "Choose a reason")] + Complaint.RejectReason.choices)
    details = forms.CharField(
        required=False,
        widget=forms.Textarea(attrs={"rows": 3}),
        label="Details (optional)",
        help_text="The student sees the reason and these details. Required for Other.",
    )

    def clean(self):
        cleaned = super().clean()
        if cleaned.get("reason") == Complaint.RejectReason.OTHER and not cleaned.get("details", "").strip():
            self.add_error("details", "Add details when the reason is Other.")
        return cleaned


class StartWorkForm(forms.Form):
    note = forms.CharField(
        required=False,
        widget=forms.Textarea(attrs={"rows": 2}),
        label="Note (optional)",
        help_text="Shown to the student in the timeline.",
    )


class ResolveForm(forms.Form):
    """Mark resolved: a note is required (VR-04); one proof photo is optional (C-07)."""

    note = forms.CharField(
        widget=forms.Textarea(attrs={"rows": 3}),
        label="What was done",
        help_text="Shown to the student in the timeline.",
    )
    proof_file = forms.FileField(
        required=False,
        label="Proof photo (optional)",
        help_text="One JPG, PNG or WEBP photo, at most 15 MB.",
        widget=forms.ClearableFileInput(attrs={"accept": ",".join(sorted(PROOF_FILE_TYPES))}),
    )


class NoteForm(forms.Form):
    """Add note: public (the reporter sees it) or internal (admins only), C-08."""

    VISIBILITY_CHOICES = [("public", "Public: the student sees it"), ("internal", "Internal: admins only")]

    note = forms.CharField(widget=forms.Textarea(attrs={"rows": 3}))
    visibility = forms.ChoiceField(choices=VISIBILITY_CHOICES, initial="public", widget=forms.RadioSelect)


class ReassignForm(forms.Form):
    """Reassign (Super Admin, C-13): a new active department other than the current one, and a reason."""

    department = forms.ModelChoiceField(queryset=Department.objects.none(), label="New department",
                                        empty_label="Choose a department")
    reason = forms.CharField(widget=forms.Textarea(attrs={"rows": 3}),
                             help_text="The student and the new department's admins are notified.")

    def __init__(self, complaint, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["department"].queryset = Department.objects.filter(is_active=True).exclude(pk=complaint.department_id)
        self.fields["department"].help_text = (
            f"Currently: {complaint.department.name}. The complaint returns to Submitted in the new department."
        )


# --- SA-03 Add / edit user (C-12, Sprint 4) -----------------------------------

ADMIN_ROLE_CHOICES = [
    (User.Role.DEPT_ADMIN, User.Role.DEPT_ADMIN.label),
    (User.Role.SUPER_ADMIN, User.Role.SUPER_ADMIN.label),
]


class NsuEmailMixin:
    """VR-13 (CR-16): every account created or edited in the app uses an @northsouth.edu address."""

    def clean_email(self):
        email = self.cleaned_data["email"].strip().lower()
        if not email.endswith(NSU_EMAIL_DOMAIN):
            raise forms.ValidationError(f"Use an {NSU_EMAIL_DOMAIN} email address.")
        if User.objects.filter(email__iexact=email).exclude(pk=self.instance.pk).exists():
            raise forms.ValidationError("An account with this email already exists.")
        return email

    def clean(self):
        cleaned = super().clean()
        # Only Dept admins have a department (User.clean()); drop it for other roles.
        if "role" in self.fields and cleaned.get("role") != User.Role.DEPT_ADMIN:
            cleaned["department"] = None
        return cleaned


class UserCreateForm(NsuEmailMixin, BaseUserCreationForm):
    """Add admin: a Dept admin or Super admin with a temporary password (D3).

    The password is checked by Django's validators; the admin changes it on Profile.
    """

    role = forms.ChoiceField(choices=ADMIN_ROLE_CHOICES, initial=User.Role.DEPT_ADMIN)
    account_state = forms.ChoiceField(
        choices=[(User.AccountState.ACTIVE, "Active"), (User.AccountState.SUSPENDED, "Suspended")],
        initial=User.AccountState.ACTIVE,
    )

    class Meta:
        model = User
        fields = ["full_name", "email", "phone", "role", "department", "account_state"]
        help_texts = {"email": f"Must end in {NSU_EMAIL_DOMAIN}.", "department": "Required for a Dept admin."}

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["department"].queryset = Department.objects.filter(is_active=True)
        self.fields["department"].empty_label = "Choose a department"
        self.fields["password1"].label = "Temporary password"
        self.fields["password2"].label = "Confirm temporary password"
        self.fields["password2"].help_text = "The new admin changes it on their Profile page."


class UserEditForm(NsuEmailMixin, forms.ModelForm):
    """Edit user. An admin: name, email, phone, role, department. A student: name,
    email, student ID, phone; the role stays Student. Never the password or the
    account state (those have their own buttons). `role_locked` is set on one's
    own account (docs/07)."""

    class Meta:
        model = User
        fields = ["full_name", "email", "student_id", "phone", "role", "department"]
        labels = {"student_id": "Student ID"}

    def __init__(self, *args, role_locked=False, **kwargs):
        super().__init__(*args, **kwargs)
        if self.instance.is_student():
            del self.fields["role"], self.fields["department"]
            self.fields["student_id"].required = True
        else:
            del self.fields["student_id"]
            self.fields["role"].choices = ADMIN_ROLE_CHOICES
            self.fields["department"].queryset = Department.objects.filter(is_active=True)
            self.fields["department"].empty_label = "Choose a department"
            self.fields["department"].help_text = "Required for a Dept admin."
            if role_locked:
                self.fields["role"].disabled = True
                self.fields["role"].help_text = "You cannot change the role of your own account."


class ReportPeriodForm(forms.Form):
    """SA-01 date filter (Sprint 5, CR-17): `from` and `to`, both inclusive (docs/02 §4).

    "from" is a Python keyword, so the two fields are added in __init__ under their
    URL names. Refused: From after To, To after today, a range over 24 months.
    """

    MAX_MONTHS = 24

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["from"] = forms.DateField(label="From", widget=forms.DateInput(attrs={"type": "date"}))
        self.fields["to"] = forms.DateField(label="To", widget=forms.DateInput(attrs={"type": "date"}))

    def clean(self):
        cleaned = super().clean()
        start, end = cleaned.get("from"), cleaned.get("to")
        if start is None or end is None:
            return cleaned
        if start > end:
            raise ValidationError("From must be on or before To.")
        if end > timezone.localdate():
            raise ValidationError("To cannot be in the future.")
        # Whole months from `start` to `end`, counting a month once its day is reached.
        months = (end.year - start.year) * 12 + end.month - start.month + (1 if end.day >= start.day else 0)
        if months > self.MAX_MONTHS:
            raise ValidationError(f"Choose a range of at most {self.MAX_MONTHS} months.")
        return cleaned


# URL action slug → form (docs/05 action mapping). Start review needs no input.
ACTION_FORMS = {
    "verify": VerifyForm,
    "reject": RejectForm,
    "start_work": StartWorkForm,
    "resolve": ResolveForm,
    "note": NoteForm,
}
