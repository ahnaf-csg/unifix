"""Custom user model (docs/05 §3 accounts.User).

Users log in with their email address. One `role` field separates students,
department admins and the super admin. Accounts are never hard-deleted:
`account_state` records suspended and deleted accounts, and `is_active` is kept
in sync so Django blocks them from logging in (VR-11).
"""

from django.contrib.auth.models import AbstractUser, BaseUserManager
from django.core.exceptions import ValidationError
from django.db import models
from django.utils import timezone

NSU_EMAIL_DOMAIN = "@northsouth.edu"


class UserManager(BaseUserManager):
    """Creates users by email, because the model has no `username` field."""

    use_in_migrations = True

    def create_user(self, email, password=None, **extra_fields):
        if not email:
            raise ValueError("An email address is required.")
        user = self.model(email=email, **extra_fields)
        user.set_password(password)
        user.save(using=self._db)
        return user

    def create_superuser(self, email, password=None, **extra_fields):
        # Used by `manage.py createsuperuser`; a superuser is always a Super Admin.
        extra_fields["role"] = User.Role.SUPER_ADMIN
        return self.create_user(email, password, **extra_fields)


class User(AbstractUser):
    class Role(models.TextChoices):
        STUDENT = "student", "Student"
        DEPT_ADMIN = "dept_admin", "Department admin"
        SUPER_ADMIN = "super_admin", "Super admin"

    class AccountState(models.TextChoices):
        ACTIVE = "active", "Active"
        SUSPENDED = "suspended", "Suspended"
        DELETED = "deleted", "Deleted"

    class Gender(models.TextChoices):  # optional, CR-13
        MALE = "male", "Male"
        FEMALE = "female", "Female"
        OTHER = "other", "Other"
        PREFER_NOT_TO_SAY = "prefer_not_to_say", "Prefer not to say"

    # Remove the inherited name fields; full_name replaces them (docs/05 §3).
    username = None
    first_name = None
    last_name = None

    email = models.EmailField(unique=True)
    full_name = models.CharField(max_length=120)
    # NULL (not "") when empty, so many non-students can share "no student ID".
    student_id = models.CharField(max_length=20, null=True, blank=True, unique=True)
    phone = models.CharField(max_length=20, blank=True)
    role = models.CharField(max_length=20, choices=Role.choices, default=Role.STUDENT)
    department = models.ForeignKey(
        "complaints.Department",
        on_delete=models.PROTECT,
        null=True,
        blank=True,
        related_name="admins",
    )
    account_state = models.CharField(
        max_length=20, choices=AccountState.choices, default=AccountState.ACTIVE
    )
    # Sprint 5 (CR-17): when the account was last suspended, for SA-01 "Recently suspended
    # users". Set by suspend(), cleared by reactivate(), kept by soft_delete(). NULL for
    # accounts suspended before this field existed (date unknown).
    suspended_at = models.DateTimeField(null=True, blank=True)
    # VR-16: only the user themselves ever sees this (own profile, own avatar).
    gender = models.CharField(
        max_length=20, choices=Gender.choices, default=Gender.PREFER_NOT_TO_SAY
    )

    USERNAME_FIELD = "email"
    REQUIRED_FIELDS = ["full_name"]

    objects = UserManager()

    class Meta:
        ordering = ["full_name"]

    def __str__(self):
        return f"{self.full_name} <{self.email}>"

    # --- Role checks -----------------------------------------------------

    def is_student(self):
        return self.role == self.Role.STUDENT

    def is_dept_admin(self):
        return self.role == self.Role.DEPT_ADMIN

    def is_super_admin(self):
        return self.role == self.Role.SUPER_ADMIN

    def can_view_complaint(self, complaint):
        """Who may open a complaint at all (VR-01, VR-02).

        Students: their own complaints (full view) and ones they support
        (limited view; the view decides which). Dept Admins: their department.
        """
        if self.is_super_admin():
            return True
        if self.is_dept_admin():
            return complaint.department_id == self.department_id
        return complaint.reporter_id == self.pk or complaint.supports.filter(student=self).exists()

    def can_act_on_complaint(self, complaint):
        """Who may use the admin action buttons and add notes (VR-02, C-13)."""
        if self.is_super_admin():
            return True
        return self.is_dept_admin() and complaint.department_id == self.department_id

    @property
    def avatar_kind(self):
        """Avatar file for this user's own pages: male, female or neutral (CR-13).

        Templates use it only for the signed-in user; everyone else is shown
        with the neutral avatar (VR-16).
        """
        if self.gender in (self.Gender.MALE, self.Gender.FEMALE):
            return self.gender
        return "neutral"

    # --- Validation and saving -------------------------------------------

    def clean(self):
        """Role rules from docs/05 §3, checked by forms and the Django admin."""
        super().clean()
        self.email = (self.email or "").strip().lower()
        if self.is_student() and not self.email.endswith(NSU_EMAIL_DOMAIN):
            raise ValidationError({"email": f"Students must use an {NSU_EMAIL_DOMAIN} email address."})
        if self.is_dept_admin() and not self.department_id:
            raise ValidationError({"department": "A department admin needs a department."})
        if not self.is_dept_admin() and self.department_id:
            raise ValidationError({"department": "Only department admins have a department."})
        if not self.is_student() and self.student_id:
            raise ValidationError({"student_id": "Only students have a student ID."})

    def save(self, *args, **kwargs):
        self.email = (self.email or "").strip().lower()
        self.student_id = self.student_id or None  # store NULL, never ""
        # Derived flags, so they can never disagree with role and account_state:
        self.is_active = self.account_state == self.AccountState.ACTIVE  # VR-11
        self.is_staff = self.is_superuser = self.is_super_admin()  # Django admin (C-16)
        super().save(*args, **kwargs)

    # --- Account state (C-12, used by the Super Admin from Sprint 4) -----
    #
    # Who may call these (VR-12, not on one's own account) is checked by
    # accounts.permissions.can_manage_account(); here only the starting state.

    def suspend(self):
        """Active → suspended, stamped with suspended_at. The user is signed out on their next request (VR-11)."""
        self._change_state(
            [self.AccountState.ACTIVE], self.AccountState.SUSPENDED, "Only active accounts can be suspended.",
            suspended_at=timezone.now(),
        )

    def reactivate(self):
        """Suspended → active, suspended_at cleared. A deleted account is final in the console (docs/07)."""
        self._change_state(
            [self.AccountState.SUSPENDED], self.AccountState.ACTIVE, "Only suspended accounts can be reactivated.",
            suspended_at=None,
        )

    def soft_delete(self):
        """Active or suspended → deleted. Keeps the row so complaint history stays intact (docs/07);
        suspended_at is kept as it is."""
        self._change_state(
            [self.AccountState.ACTIVE, self.AccountState.SUSPENDED],
            self.AccountState.DELETED,
            "This account is already deleted.",
        )

    def _change_state(self, allowed_from, new_state, error, **changes):
        if self.account_state not in allowed_from:
            raise ValidationError(error)
        self.account_state = new_state
        for field, value in changes.items():  # e.g. suspended_at (Sprint 5)
            setattr(self, field, value)
        self.save()  # save() keeps is_active in step
