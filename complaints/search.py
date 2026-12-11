"""C-18 search (Sprint 5, CR-17): plain functions shared by every list page.

The views pass in a queryset that is already limited to what the user may see
(accounts.permissions.visible_complaints, VR-14), so a search can only narrow it.
Matching is "contains", case-insensitive (docs/04 Search). The Sprint 6 chat
assistant reuses these functions.
"""

from django.db.models import Q

from accounts.permissions import visible_complaints

# Fields each search looks at (docs/04 Search table).
COMPLAINT_FIELDS = ("tracking_id", "title", "room")
REPORTER_FIELDS = ("reporter__full_name", "reporter__student_id", "reporter__email")
PEOPLE_FIELDS = ("full_name", "student_id", "email")


def contains_any(fields, query):
    """One Q object: `query` is contained in any of `fields`, ignoring case."""
    condition = Q()
    for field in fields:
        condition |= Q(**{f"{field}__icontains": query})
    return condition


def search_complaints(complaints, query, people=False):
    """Complaints matching `query` on tracking ID, title or room.

    people=True (admin lists) also matches the reporter's name, student ID and email.
    An empty query returns the queryset unchanged.
    """
    query = (query or "").strip()
    if not query:
        return complaints
    fields = COMPLAINT_FIELDS + (REPORTER_FIELDS if people else ())
    return complaints.filter(contains_any(fields, query))


def search_people(users, query):
    """Users matching `query` on name, student ID or email (A-04, SA-02)."""
    query = (query or "").strip()
    if not query:
        return users
    return users.filter(contains_any(PEOPLE_FIELDS, query))


def find_complaint(user, query):
    """The complaint whose tracking ID is exactly `query` (any letter case), if the
    user may see it; otherwise None (docs/04 Search, VR-14).

    Used only by the complaint lists (S-03, A-02) to open the complaint directly.
    """
    query = (query or "").strip()
    if not query:
        return None
    return visible_complaints(user).filter(tracking_id__iexact=query).first()
