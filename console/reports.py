"""A-01 charts and SA-01 reports (C-14, Sprint 5, CR-17): plain functions.

Each function takes a complaint queryset that is already limited to what the
viewer may see (accounts.permissions.visible_complaints, VR-02) and, for SA-01,
a date range (`start`, `end`: dates, both inclusive, Dhaka time). It returns
plain dicts or lists of dicts, so the views only hand them to templates and the
Sprint 6 chat assistant can reuse them. Every definition is in docs/02 §4.

Bar rows are dicts with "label", "value" and "percent" (and sometimes "display",
the text printed beside the bar); column rows have "label" and "bars", a list
of {"value", "percent", "alt"}.
"""

from collections import Counter, defaultdict
from datetime import date, datetime, time, timedelta

from django.db.models import Avg, Count, F
from django.utils import timezone

from accounts.models import User
from complaints.models import Complaint, ComplaintUpdate, Rating, normalise_room

# By status order: the workflow order of mockups 01 and 02 (docs/02 §4).
STATUS_ORDER = [
    Complaint.Status.SUBMITTED,
    Complaint.Status.UNDER_REVIEW,
    Complaint.Status.VERIFIED,
    Complaint.Status.IN_PROGRESS,
    Complaint.Status.RESOLVED,
    Complaint.Status.CLOSED,
    Complaint.Status.REOPENED,
    Complaint.Status.REJECTED,
    Complaint.Status.WITHDRAWN,
]

# Statuses whose due date still matters (docs/03 §5 is_overdue).
DUE_STATUSES = [Complaint.Status.VERIFIED, Complaint.Status.IN_PROGRESS, Complaint.Status.REOPENED]

# The tallest column fills 85 % of the plot, leaving room for its number (docs/02 §4).
COLUMN_TOP = 85


# --- Helpers -------------------------------------------------------------------


def overdue(complaints):
    """The same rule as Complaint.is_overdue (docs/03 §5), as a database filter."""
    return complaints.filter(due_date__lt=timezone.localdate(), status__in=DUE_STATUSES)


# --- A-01 tables (moved unchanged from console/views.py dashboard(), Sprint 6) --


def due_soon(complaints, today, days=3):
    """Due from today to today + `days` (inclusive), statuses verified, in progress,
    reopened; soonest first (docs/02 §4 "Due in next 3 days")."""
    return complaints.filter(
        status__in=DUE_STATUSES, due_date__gte=today, due_date__lte=today + timedelta(days=days)
    ).order_by("due_date", "tracking_id")


def most_supported(complaints, limit=5):
    """Open complaints with at least one supporter, most students affected first
    (docs/02 §4 "Most supported"). Each row has `supporters`."""
    return (
        complaints.filter(status__in=Complaint.OPEN_STATUSES)
        .annotate(supporters=Count("supports"))
        .filter(supporters__gte=1)
        .order_by("-supporters", "due_date", "tracking_id")[:limit]
    )


def with_percent(rows, top=100):
    """Give each bar row its length: `value` / largest value × `top`, rounded.

    A missing value (None, e.g. nothing resolved) counts as 0. All 0 when empty.
    """
    largest = max((row["value"] or 0 for row in rows), default=0)
    for row in rows:
        row["percent"] = round((row["value"] or 0) * top / largest) if largest else 0
    return rows


def columns_with_percent(rows):
    """with_percent() for column rows: every bar of every column on one scale."""
    with_percent([bar for row in rows for bar in row["bars"]], top=COLUMN_TOP)
    return rows


def day_start(day):
    """00:00 Dhaka time on `day`, as an aware datetime."""
    return timezone.make_aware(datetime.combine(day, time.min))


def in_period(field, start, end):
    """Filter arguments: `field` (a DateTimeField) falls on a day from `start` to `end`."""
    return {f"{field}__gte": day_start(start), f"{field}__lt": day_start(end + timedelta(days=1))}


def mean_days(pairs):
    """Mean of (resolved_at − created_at) in days over (created_at, resolved_at) pairs, or None."""
    days = [(resolved - created).total_seconds() / 86400 for created, resolved in pairs]
    return sum(days) / len(days) if days else None


# --- A-01 charts ---------------------------------------------------------------


def status_counts(complaints):
    """By status: every complaint by current status, all nine, zeros included."""
    counts = dict(complaints.order_by().values_list("status").annotate(n=Count("pk")))
    return with_percent([
        {"key": status, "label": Complaint.Status(status).label, "value": counts.get(status, 0)}
        for status in STATUS_ORDER
    ])


def category_counts(complaints):
    """By category: categories with at least one complaint, most first, then by name."""
    counts = complaints.order_by().values_list("category__name").annotate(n=Count("pk"))
    rows = [{"label": name, "value": n} for name, n in counts]
    rows.sort(key=lambda row: (-row["value"], row["label"]))
    return with_percent(rows)


def weekly_trend(complaints, today, weeks=8):
    """New complaints per week (Monday start): the current week and the `weeks` − 1 before.

    Each column is labelled with its Monday (a date; the template writes "7 Sep").
    """
    first = today - timedelta(days=today.weekday()) - timedelta(weeks=weeks - 1)
    counts = Counter()
    for created in complaints.filter(created_at__gte=day_start(first)).values_list("created_at", flat=True):
        counts[(timezone.localdate(created) - first).days // 7] += 1
    rows = [
        {"label": first + timedelta(weeks=week), "bars": [{"value": counts[week], "alt": False}]}
        for week in range(weeks)
    ]
    return columns_with_percent(rows)


# --- SA-01 reports -------------------------------------------------------------


def default_period(today):
    """"Last 6 months": the first day of the month five months back, to today."""
    month = today.month - 5
    year = today.year
    if month < 1:
        month += 12
        year -= 1
    return date(year, month, 1), today


def summary_cards(complaints, students, start, end):
    """The five SA-01 cards. Open, overdue and students are "now"; the averages "in period"."""
    open_complaints = complaints.filter(status__in=Complaint.OPEN_STATUSES)
    resolved = complaints.filter(**in_period("resolved_at", start, end))
    ratings = Rating.objects.filter(complaint__in=complaints, **in_period("created_at", start, end)).aggregate(
        average=Avg("stars"), count=Count("pk")
    )
    return {
        "open": open_complaints.count(),
        "open_departments": open_complaints.order_by().values("department").distinct().count(),
        "overdue": overdue(complaints).count(),
        "resolution_days": mean_days(resolved.values_list("created_at", "resolved_at")),
        "resolved": resolved.count(),
        "rating": ratings["average"],
        "ratings": ratings["count"],
        "active_students": students.filter(account_state=User.AccountState.ACTIVE).count(),
        "suspended_students": students.filter(account_state=User.AccountState.SUSPENDED).count(),
    }


def department_scorecard(complaints, departments, start, end):
    """One row per department, by name: open and overdue now; the rest in the period.

    "reopened" counts Reopen actions in the period; averages are None when there is none.
    """
    open_by = Counter(
        complaints.filter(status__in=Complaint.OPEN_STATUSES).values_list("department_id", flat=True)
    )
    overdue_by = Counter(overdue(complaints).values_list("department_id", flat=True))
    resolved_by = defaultdict(list)
    for department_id, created, resolved in complaints.filter(**in_period("resolved_at", start, end)).values_list(
        "department_id", "created_at", "resolved_at"
    ):
        resolved_by[department_id].append((created, resolved))
    stars_by = defaultdict(list)
    for department_id, stars in Rating.objects.filter(
        complaint__in=complaints, **in_period("created_at", start, end)
    ).values_list("complaint__department_id", "stars"):
        stars_by[department_id].append(stars)
    reopened_by = Counter(
        ComplaintUpdate.objects.filter(
            complaint__in=complaints, action=ComplaintUpdate.Action.REOPEN, **in_period("created_at", start, end)
        ).values_list("complaint__department_id", flat=True)
    )
    return [
        {
            "department": department,
            "open": open_by[department.pk],
            "overdue": overdue_by[department.pk],
            "resolution_days": mean_days(resolved_by[department.pk]),
            "rating": sum(stars_by[department.pk]) / len(stars_by[department.pk]) if stars_by[department.pk] else None,
            "reopened": reopened_by[department.pk],
        }
        for department in departments.order_by("name")
    ]


def department_counts(complaints, departments, start, end):
    """By department: complaints submitted in the period, most first, then by name.

    This order is also used by resolution_by_department() (docs/02 §4).
    """
    counts = Counter(
        complaints.filter(**in_period("created_at", start, end)).values_list("department_id", flat=True)
    )
    rows = [{"label": d.name, "value": counts[d.pk], "department_id": d.pk} for d in departments]
    rows.sort(key=lambda row: (-row["value"], row["label"]))
    return with_percent(rows)


def resolution_by_department(complaints, departments, start, end):
    """Average resolution time per department (in period), in the By department order.

    "display" is "5.0 d", or "–" when nothing was resolved in the period.
    """
    days = {row["department"].pk: row["resolution_days"] for row in department_scorecard(complaints, departments, start, end)}
    rows = []
    for row in department_counts(complaints, departments, start, end):
        value = days[row["department_id"]]
        rows.append({
            "label": row["label"],
            "value": value,
            "display": f"{value:.1f} d" if value is not None else "–",
        })
    return with_percent(rows)


def monthly_trend(complaints, start, end):
    """Submitted (created_at) and resolved (resolved_at) per calendar month of the period.

    Labels are "Sep", or "Sep 2026" when the period spans more than one year.
    """
    months = []
    year, month = start.year, start.month
    while (year, month) <= (end.year, end.month):
        months.append((year, month))
        year, month = (year + 1, 1) if month == 12 else (year, month + 1)
    submitted = Counter(
        (day.year, day.month)
        for day in map(timezone.localdate, complaints.filter(**in_period("created_at", start, end)).values_list(
            "created_at", flat=True))
    )
    resolved = Counter(
        (day.year, day.month)
        for day in map(timezone.localdate, complaints.filter(**in_period("resolved_at", start, end)).values_list(
            "resolved_at", flat=True))
    )
    label = "%b %Y" if start.year != end.year else "%b"
    rows = [
        {
            "label": date(y, m, 1).strftime(label),
            "bars": [
                {"value": submitted[(y, m)], "alt": False},
                {"value": resolved[(y, m)], "alt": True},
            ],
        }
        for y, m in months
    ]
    return columns_with_percent(rows)


def hotspots(complaints, start, end, limit=5):
    """Locations with the most complaints submitted in the period (any status).

    Grouped by building + room, rooms compared as in the duplicate rule (docs/03 §6);
    a blank room is its own group. Most complaints first, then most recently
    reported; the top category is the most frequent one, ties to the most recent.
    """
    groups = {}
    for building, room, category, created in complaints.filter(**in_period("created_at", start, end)).order_by(
        "created_at"
    ).values_list("building", "room", "category__name", "created_at"):
        key = (building, normalise_room(room))
        group = groups.setdefault(key, {"count": 0, "categories": Counter(), "category_last": {}})
        group["count"] += 1
        group["last"] = created  # oldest first, so the last one seen is the newest
        group["location"] = f"{Complaint.Building(building).label} {room}".strip()
        group["categories"][category] += 1
        group["category_last"][category] = created
    rows = sorted(groups.values(), key=lambda group: (-group["count"], -group["last"].timestamp()))[:limit]
    return [
        {
            "location": group["location"],
            "complaints": group["count"],
            "top_category": max(
                group["categories"], key=lambda name: (group["categories"][name], group["category_last"][name])
            ),
            "last_reported": group["last"],
        }
        for group in rows
    ]


def suspended_users(users, limit=5):
    """Accounts suspended now (students and admins), latest suspended_at first,
    unknown dates last, then by name. Not filtered by the period (docs/02 §4).

    "complaints" is the number filed, or None for an admin.
    """
    suspended = (
        users.filter(account_state=User.AccountState.SUSPENDED)
        .annotate(filed=Count("complaints"))
        .order_by(F("suspended_at").desc(nulls_last=True), "full_name")[:limit]
    )
    return [{"user": user, "complaints": user.filed if user.is_student() else None} for user in suspended]
