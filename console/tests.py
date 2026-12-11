"""Tests for console/reports.py (Sprint 5, CR-17). IDs match docs/10_test_plan.md.

TC-101 A-01 chart functions, TC-102 to TC-104 SA-01 functions, TC-105 the
fresh seed through the same functions (mockups 01, 02 and 07).
"""

from datetime import date, datetime, time, timedelta
from io import StringIO

from django.core.management import call_command
from django.test import TestCase
from django.utils import timezone

from accounts.models import User
from complaints.models import Complaint, ComplaintUpdate, Department, Rating
from complaints.tests import TempMediaMixin, WorkflowFixtures, upload

from . import reports


def at(day, hour=12):
    """An aware datetime at `hour`:00 Dhaka time on `day`."""
    return timezone.make_aware(datetime.combine(day, time(hour)))


class ReportFixtures(WorkflowFixtures):
    def complaint(self, status="submitted", created=None, resolved=None, category=None, **fields):
        """An IT (or `category`) complaint with the given status and times (set-up only)."""
        files = [upload("photo.jpg")] if category is not None and category.requires_attachment else ()
        complaint = self.submit(category=category, files=files)  # VR-08 needs a file for Electrical
        changes = {"status": status, **fields}
        if created:
            changes["created_at"] = created
        if resolved:
            changes["resolved_at"] = resolved
        Complaint.objects.filter(pk=complaint.pk).update(**changes)
        complaint.refresh_from_db()
        return complaint


class ChartFunctionTests(ReportFixtures):
    """TC-101: status_counts(), category_counts(), weekly_trend(), with_percent()."""

    def test_tc101_a01_chart_functions(self):
        self.complaint("verified")
        self.complaint("verified")
        self.complaint("closed", category=self.network)
        self.complaint("in_progress", category=self.electrical)
        complaints = Complaint.objects.all()

        rows = reports.status_counts(complaints)
        self.assertEqual([row["key"] for row in rows], [
            "submitted", "under_review", "verified", "in_progress", "resolved",
            "closed", "reopened", "rejected", "withdrawn",
        ])
        self.assertEqual([row["value"] for row in rows], [0, 0, 2, 1, 0, 1, 0, 0, 0])
        self.assertEqual([row["percent"] for row in rows], [0, 0, 100, 50, 0, 50, 0, 0, 0])
        self.assertEqual(rows[2]["label"], "Verified")

        rows = reports.category_counts(complaints)  # only categories with complaints, ties by name
        self.assertEqual([(row["label"], row["value"], row["percent"]) for row in rows],
                         [("Projector & AV", 2, 100), ("Electrical", 1, 50), ("Network", 1, 50)])
        self.assertEqual(reports.category_counts(Complaint.objects.none()), [])

        today = date(2026, 12, 10)  # a Thursday; this week starts Monday 7 Dec
        Complaint.objects.all().delete()
        self.complaint(created=at(date(2026, 12, 7), 0))   # this week (just after midnight Monday)
        self.complaint(created=at(date(2026, 12, 9)))      # this week
        self.complaint(created=at(date(2026, 10, 19)))     # first week shown (Monday 19 Oct)
        self.complaint(created=at(date(2026, 10, 18)))     # a day too early: left out
        rows = reports.weekly_trend(Complaint.objects.all(), today)
        self.assertEqual([row["label"] for row in rows], [date(2026, 10, 19) + timedelta(weeks=w) for w in range(8)])
        self.assertEqual([row["bars"][0]["value"] for row in rows], [1, 0, 0, 0, 0, 0, 0, 2])
        self.assertEqual([row["bars"][0]["percent"] for row in rows], [42, 0, 0, 0, 0, 0, 0, 85])  # tallest 85 %

        self.assertEqual(reports.with_percent([{"value": 0}, {"value": None}]), [
            {"value": 0, "percent": 0}, {"value": None, "percent": 0}])
        self.assertEqual(reports.with_percent([{"value": 5}, {"value": 8}])[0]["percent"], 62)


class SummaryCardTests(ReportFixtures):
    """TC-102: default_period() and summary_cards(): "now" versus "in period"."""

    def test_tc102_default_period_and_summary_cards(self):
        self.assertEqual(reports.default_period(date(2026, 12, 11)), (date(2026, 7, 1), date(2026, 12, 11)))
        self.assertEqual(reports.default_period(date(2026, 3, 15)), (date(2025, 10, 1), date(2026, 3, 15)))

        start, end = date(2026, 11, 1), date(2026, 11, 30)
        yesterday = timezone.localdate() - timedelta(days=1)
        # Now: open (also outside the period) and overdue.
        self.complaint("in_progress", created=at(date(2026, 1, 5)), due_date=yesterday)
        self.complaint("submitted", category=self.electrical)
        # In period: resolved inside (2 days and 4 days), a reopened one keeps its resolved_at.
        self.complaint("closed", created=at(date(2026, 11, 1)), resolved=at(date(2026, 11, 3)))
        self.complaint("reopened", created=at(date(2026, 11, 10)), resolved=at(date(2026, 11, 14)))
        # Resolved outside the period (end day + 1 at 00:30): not counted.
        late = self.complaint("closed", created=at(date(2026, 11, 20)), resolved=at(date(2026, 12, 1), 0))
        early = self.complaint("closed", created=at(date(2026, 10, 1)), resolved=at(date(2026, 10, 2)))
        Rating.objects.create(complaint=late, student=self.reporter, stars=2)
        Rating.objects.filter(complaint=late).update(created_at=at(date(2026, 11, 30), 23))  # last day: inside
        Rating.objects.create(complaint=early, student=self.reporter, stars=5)
        Rating.objects.filter(complaint=early).update(created_at=at(date(2026, 10, 2)))       # outside
        self.other.suspend()

        cards = reports.summary_cards(Complaint.objects.all(), User.objects.filter(role="student"), start, end)
        self.assertEqual(cards["open"], 3)               # in progress, submitted, reopened
        self.assertEqual(cards["open_departments"], 2)   # IT and Facilities
        self.assertEqual(cards["overdue"], 1)
        self.assertEqual(cards["resolved"], 2)
        self.assertAlmostEqual(cards["resolution_days"], 3.0)
        self.assertEqual((cards["rating"], cards["ratings"]), (2.0, 1))
        self.assertEqual((cards["active_students"], cards["suspended_students"]), (2, 1))

        empty = reports.summary_cards(Complaint.objects.none(), User.objects.none(), start, end)
        self.assertEqual((empty["resolution_days"], empty["rating"], empty["open_departments"]), (None, None, 0))


class DepartmentReportTests(ReportFixtures):
    """TC-103: department_scorecard(), department_counts(), resolution_by_department(), monthly_trend()."""

    def test_tc103_department_functions_and_monthly_trend(self):
        start, end = date(2026, 10, 1), date(2026, 11, 30)
        self.complaint("submitted", created=at(date(2026, 10, 5)))
        self.complaint("verified", created=at(date(2026, 11, 5)), due_date=timezone.localdate() - timedelta(days=1))
        fixed = self.complaint("reopened", created=at(date(2026, 11, 1)), resolved=at(date(2026, 11, 6)),
                               category=self.electrical)
        self.complaint("closed", created=at(date(2026, 9, 1)), resolved=at(date(2026, 9, 2)), category=self.electrical)
        reopen = ComplaintUpdate.objects.create(complaint=fixed, actor=self.reporter, action="reopen")
        ComplaintUpdate.objects.filter(pk=reopen.pk).update(created_at=at(date(2026, 11, 7)))
        old = ComplaintUpdate.objects.create(complaint=fixed, actor=self.reporter, action="reopen")
        ComplaintUpdate.objects.filter(pk=old.pk).update(created_at=at(date(2026, 9, 20)))  # outside
        hk = Department.objects.create(name="Housekeeping", code="HK")
        complaints, departments = Complaint.objects.all(), Department.objects.all()

        rows = reports.department_scorecard(complaints, departments, start, end)
        self.assertEqual([row["department"].name for row in rows], ["Facilities Management", "Housekeeping", "IT Services"])
        fac, housekeeping, it = rows
        self.assertEqual((fac["open"], fac["overdue"], fac["resolution_days"], fac["rating"], fac["reopened"]),
                         (1, 0, 5.0, None, 1))
        self.assertEqual((it["open"], it["overdue"], it["resolution_days"], it["reopened"]), (2, 1, None, 0))
        self.assertEqual((housekeeping["open"], housekeeping["resolution_days"]), (0, None))

        rows = reports.department_counts(complaints, departments, start, end)  # most first, then by name
        self.assertEqual([(row["label"], row["value"], row["percent"]) for row in rows],
                         [("IT Services", 2, 100), ("Facilities Management", 1, 50), ("Housekeeping", 0, 0)])
        rows = reports.resolution_by_department(complaints, departments, start, end)  # same order
        self.assertEqual([(row["label"], row["display"], row["percent"]) for row in rows],
                         [("IT Services", "–", 0), ("Facilities Management", "5.0 d", 100), ("Housekeeping", "–", 0)])
        self.assertEqual(hk.pk, departments.get(code="HK").pk)

        rows = reports.monthly_trend(complaints, start, end)
        self.assertEqual([row["label"] for row in rows], ["Oct", "Nov"])
        self.assertEqual([[bar["value"] for bar in row["bars"]] for row in rows], [[1, 0], [2, 1]])
        self.assertEqual([[bar["alt"] for bar in row["bars"]] for row in rows], [[False, True], [False, True]])
        self.assertEqual(rows[1]["bars"][0]["percent"], 85)
        rows = reports.monthly_trend(complaints, date(2025, 12, 1), date(2026, 1, 31))
        self.assertEqual([row["label"] for row in rows], ["Dec 2025", "Jan 2026"])


class HotspotAndSuspendedTests(ReportFixtures):
    """TC-104: hotspots() and suspended_users()."""

    def test_tc104_hotspots(self):
        start, end = date(2026, 11, 1), date(2026, 11, 30)
        self.complaint(created=at(date(2026, 11, 2)), room="L 3", building="library", category=self.network)
        self.complaint(created=at(date(2026, 11, 3)), room="l3", building="library")             # same room
        self.complaint(created=at(date(2026, 11, 20)), room="", building="nac")                   # blank room
        self.complaint(created=at(date(2026, 11, 21)), room="", building="nac", status="withdrawn")
        for day in range(4, 9):  # five single rooms, the newest last
            self.complaint(created=at(date(2026, 11, day)), room=f"{day}01")
        self.complaint(created=at(date(2026, 10, 30)), room="L3", building="library")             # outside
        rows = reports.hotspots(Complaint.objects.all(), start, end)
        self.assertEqual(len(rows), 5)  # top 5
        self.assertEqual([(row["location"], row["complaints"]) for row in rows],
                         [("NAC", 2), ("Library l3", 2), ("NAC 801", 1), ("NAC 701", 1), ("NAC 601", 1)])
        # The library tie (Network, then Projector & AV) goes to the most recent: Projector & AV.
        self.assertEqual(rows[1]["top_category"], "Projector & AV")
        self.assertEqual(timezone.localdate(rows[0]["last_reported"]), date(2026, 11, 21))

    def test_tc104_suspended_users(self):
        moments = {"other": at(date(2026, 11, 1)), "stranger": at(date(2026, 11, 5))}
        for name, moment in moments.items():
            user = getattr(self, name)
            User.objects.filter(pk=user.pk).update(account_state="suspended", suspended_at=moment)
        User.objects.filter(pk=self.reporter.pk).update(account_state="suspended")  # no date: last
        User.objects.filter(pk=self.it_admin.pk).update(account_state="suspended", suspended_at=at(date(2026, 11, 3)))
        self.submit(reporter=self.stranger)
        rows = reports.suspended_users(User.objects.all())
        self.assertEqual([row["user"].pk for row in rows],
                         [self.stranger.pk, self.it_admin.pk, self.other.pk, self.reporter.pk])
        self.assertEqual([row["complaints"] for row in rows], [1, None, 0, 0])  # None for an admin
        self.assertEqual(len(reports.suspended_users(User.objects.all(), limit=2)), 2)


class SeedReportTests(TempMediaMixin, TestCase):
    """TC-105: a fresh seed gives the figures of mockups 01, 02 and 07, with the
    UF-0015 differences listed in docs/mockups/final/README.md. Trend buckets
    depend on the day the tests run, so trends are checked by their totals (I-92)."""

    def test_tc105_fresh_seed_figures(self):
        call_command("seed_demo", stdout=StringIO())
        today = timezone.localdate()
        everything = Complaint.objects.all()
        facilities = everything.filter(department__code="FAC")

        def values(rows):
            return [(row["label"], row["value"]) for row in rows]

        # Mockup 01 (Facilities): unchanged by UF-0015.
        self.assertEqual([row["value"] for row in reports.status_counts(facilities)], [0, 0, 1, 1, 0, 2, 1, 0, 0])
        self.assertEqual(values(reports.category_counts(facilities)),
                         [("Electrical", 2), ("Air conditioning", 1), ("Furniture", 1), ("Plumbing", 1)])
        self.assertEqual(sum(row["bars"][0]["value"] for row in reports.weekly_trend(facilities, today)), 5)
        # Mockup 02 (all departments): Resolved 1 → 2 and Waste & bins 1 → 2 (UF-0015).
        self.assertEqual([row["value"] for row in reports.status_counts(everything)], [2, 1, 3, 2, 2, 2, 1, 1, 1])
        self.assertEqual(values(reports.category_counts(everything))[:4],
                         [("Electrical", 2), ("Network", 2), ("Projector & AV", 2), ("Waste & bins", 2)])
        self.assertEqual(sum(row["bars"][0]["value"] for row in reports.weekly_trend(everything, today)), 15)

        # Mockup 07 (SA-01, default period).
        start, end = reports.default_period(today)
        departments = Department.objects.all()
        cards = reports.summary_cards(everything, User.objects.filter(role="student"), start, end)
        self.assertEqual(
            (cards["open"], cards["open_departments"], cards["overdue"], round(cards["resolution_days"], 1),
             cards["resolved"], cards["rating"], cards["ratings"], cards["active_students"], cards["suspended_students"]),
            (9, 3, 4, 5.8, 5, 4.0, 1, 9, 1),
        )
        scorecard = {
            row["department"].code: (row["open"], row["overdue"], row["resolution_days"], row["rating"], row["reopened"])
            for row in reports.department_scorecard(everything, departments, start, end)
        }
        self.assertEqual(scorecard, {
            "FAC": (3, 2, 5.0, 4.0, 1), "HK": (0, 0, 6.0, None, 0), "IT": (4, 1, 8.0, None, 0), "SEC": (2, 1, None, None, 0),
        })
        self.assertEqual(values(reports.department_counts(everything, departments, start, end)),
                         [("Facilities Management", 5), ("IT Services", 5), ("Housekeeping", 3), ("Security", 2)])
        self.assertEqual(
            [(row["label"], row["display"]) for row in reports.resolution_by_department(everything, departments, start, end)],
            [("Facilities Management", "5.0 d"), ("IT Services", "8.0 d"), ("Housekeeping", "6.0 d"), ("Security", "–")],
        )
        months = reports.monthly_trend(everything, start, end)
        self.assertEqual(len(months), 6)
        self.assertEqual([sum(row["bars"][i]["value"] for row in months) for i in (0, 1)], [15, 5])
        self.assertEqual(
            [(row["location"], row["complaints"], row["top_category"]) for row in reports.hotspots(everything, start, end)],
            [("NAC 512", 2, "Projector & AV"), ("NAC 712", 1, "Lab computers"), ("Admin Building", 1, "Lost access card"),
             ("Library Stairs B", 1, "Safety hazard"), ("NAC 208", 1, "Furniture")],
        )
        suspended = reports.suspended_users(User.objects.all())
        self.assertEqual([(row["user"].full_name, row["complaints"]) for row in suspended], [("Arif Mahmud", 0)])
        self.assertIsNotNone(suspended[0]["user"].suspended_at)
