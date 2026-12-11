"""Tests for the chat assistant (C-19, CR-18). IDs match docs/10_test_plan.md.

Sprint 6 steps 1 and 2: the endpoint and panel, chips, read answers, the
language model call and its fallback, and the field checks (TC-114 to TC-127).
The confirm cards and the ✓ Done line (TC-128 to TC-133) come with steps 3-5.

No test reaches the network (docs/07, Q6): settings leave LLM_API_KEY empty
while tests run, and every test here also patches requests.post to fail. Tests
that need a model reply patch parse_message() or requests.post with fixed JSON.
"""

import json
import re
from datetime import timedelta
from io import StringIO
from unittest import mock

import requests
from django.core.management import call_command
from django.test import Client, TestCase, override_settings
from django.urls import reverse
from django.utils import timezone

from accounts.models import User
from accounts.permissions import own_and_supported, visible_complaints
from complaints.management.commands.seed_demo import DEMO_PASSWORD
from complaints.models import Category, Complaint, ComplaintUpdate
from complaints.search import search_complaints
from complaints.tests import TempMediaMixin
from console.reports import default_period, overdue
from console.views import queue_rows, user_rows

from . import llm

STUDENT = "rafiq.hasan@northsouth.edu"
FAC_ADMIN = "fac.admin@northsouth.edu"
IT_ADMIN = "it.admin@northsouth.edu"
SUPER_ADMIN = "superadmin@northsouth.edu"
LLM_ON = {"LLM_BASE_URL": "https://llm.test/v1", "LLM_API_KEY": "test-key", "LLM_MODEL": "test-model"}


def text_of(html):
    """The visible text of a reply, with each chip written as [label|chip=value]."""
    html = re.sub(r'<button class="chat-chip"[^>]*data-chip="([^"]*)" data-value="([^"]*)">([^<]*)</button>',
                  r"[\3|\1=\2]", html)
    text = re.sub(r"<[^>]+>", " ", html).replace("&#x27;", "'").replace("&amp;", "&")
    return re.sub(r"\s+", " ", text).strip()


def model_reply(content, status=200):
    """A fake /chat/completions response whose message content is `content`."""
    response = mock.Mock(status_code=status)
    response.json.return_value = {"choices": [{"message": {"content": content}}]}
    if status >= 400:
        response.raise_for_status.side_effect = requests.HTTPError(response=response)
    return response


class AssistantTestCase(TempMediaMixin, TestCase):
    """Seed data, a signed-in user and a chat() helper. requests.post always fails here."""

    def setUp(self):
        # In setUp, not setUpTestData: the seed writes sample files (TempMediaMixin).
        call_command("seed_demo", stdout=StringIO())
        patcher = mock.patch("assistant.llm.requests.post", side_effect=requests.ConnectionError)
        self.post = patcher.start()
        self.addCleanup(patcher.stop)

    def login(self, email):
        self.user = User.objects.get(email=email)
        self.client.force_login(self.user)

    def html(self, **payload):
        """The HTML the panel adds for one request."""
        response = self.client.post(reverse("assistant:chat"), json.dumps(payload), content_type="application/json")
        self.assertEqual(response.status_code, 200)
        return response.json()["html"]

    def chat(self, **payload):
        return text_of(self.html(**payload))

    def say(self, message, parsed=None, raw=False):
        """A typed message; `parsed` is what the language model returns (None: model off)."""
        with mock.patch("assistant.llm.parse_message", return_value=parsed) as parse:
            reply = self.html(message=message)
        self.parse = parse
        return reply if raw else text_of(reply)

    def state(self):
        return self.client.session.get("assistant_state", {})


class EndpointTests(AssistantTestCase):
    def test_tc114_signed_out_get_and_csrf(self):
        url = reverse("assistant:chat")
        response = self.client.post(url, json.dumps({"open": True}), content_type="application/json")
        self.assertEqual(response.status_code, 302)  # to the login page, nothing answered
        self.assertIn(reverse("accounts:login"), response["Location"])
        self.login(STUDENT)
        self.assertEqual(self.client.get(url).status_code, 405)
        strict = Client(enforce_csrf_checks=True)
        strict.force_login(self.user)
        response = strict.post(url, json.dumps({"open": True}), content_type="application/json")
        self.assertEqual(response.status_code, 403)

    def test_tc115_panel_on_signed_in_pages_and_role_chips(self):
        page = self.client.get(reverse("accounts:login"))
        self.assertNotContains(page, "data-chat-open")
        self.assertNotContains(page, "js/assistant.js")
        pages = {STUDENT: "student:home", FAC_ADMIN: "console:dashboard", SUPER_ADMIN: "console:dashboard"}
        for email, name in pages.items():
            self.login(email)
            page = self.client.get(reverse(name))
            self.assertContains(page, "data-chat-open", count=1)
            self.assertContains(page, "js/assistant.js", count=1)
            self.assertContains(page, '<section class="chat-panel" id="chat-panel" aria-label="UniFix assistant" hidden>')

        self.login(STUDENT)
        opened = self.chat(open=True)
        for chip in ["New complaint", "Track a complaint", "My complaints", "Search", "Notifications", "Profile",
                     "What can I ask?"]:
            self.assertIn(f"[{chip}|", opened)
        for admin_chip in ["Needs attention", "Queue", "Reports", "Find a user"]:
            self.assertNotIn(f"[{admin_chip}|", opened)
        self.login(FAC_ADMIN)
        opened = self.chat(open=True)
        self.assertIn("[Needs attention|attention=]", opened)
        self.assertNotIn("[Reports|", opened)
        self.assertNotIn("[New complaint|", opened)
        self.login(SUPER_ADMIN)
        opened = self.chat(open=True)
        for chip in ["[Reports|report=]", "[Find a user|find_user=]", "[Add a user|create_user=]"]:
            self.assertIn(chip, opened)

        # The conversation so far comes back on the next page (session, docs/07 Q4).
        self.chat(chip="help")
        opened = self.chat(open=True)
        self.assertIn("You can ask me to:", opened)
        self.assertNotIn("What next?", opened)  # the help answer already ends with the chips
        self.chat(chip="search")
        self.chat(chip="cancel")
        self.assertIn("Cancelled. What next?", self.chat(open=True))

    def test_tc116_help_profile_notifications(self):
        self.login(STUDENT)
        reply = self.chat(chip="help")
        self.assertIn("withdraw a complaint that is still Submitted", reply)
        self.assertNotIn("verify a complaint", reply)
        reply = self.chat(chip="profile")
        self.assertIn("Never type a password in chat.", reply)
        self.assertIn("Open your profile", reply)
        html = self.html(chip="profile")
        self.assertIn(f'href="{reverse("accounts:profile")}"', html)
        unread = self.user.notifications.filter(is_read=False).count()
        total = self.user.notifications.count()
        reply = self.chat(chip="notifications")
        self.assertIn(f"You have {unread} unread notification", reply)
        self.assertIn(f"Showing 5 of {total}", reply)
        self.assertIn(self.user.notifications.first().message, reply)
        self.login(SUPER_ADMIN)
        reply = self.chat(chip="help")
        for line in ["campus-wide report figures", "suspend a user account", "move a complaint to another department"]:
            self.assertIn(line, reply)
        self.assertNotIn("withdraw a complaint", reply)


class StudentReadTests(AssistantTestCase):
    def setUp(self):
        super().setUp()
        self.login(STUDENT)

    def test_tc117_track_own_supported_other_and_typed_id(self):
        reply = self.chat(chip="track", value="UF-0003")
        self.assertIn("UF-0003 · Broken chair armrest", reply)
        self.assertIn("Location: NAC 208", reply)
        self.assertIn("Open UF-0003", reply)

        supported = Complaint.objects.get(tracking_id="UF-0007")  # Ayesha's; Rafiq supports it
        reply = self.chat(chip="track", value="UF-0007")
        self.assertIn("limited view", reply)
        self.assertNotIn(supported.description, reply)  # VR-01
        self.assertNotIn(supported.reporter.full_name, reply)
        for update in supported.updates.all():
            if update.actor_id != self.user.pk:
                self.assertNotIn(update.actor.full_name, reply)

        reply = self.chat(chip="track", value="UF-0008")  # another student's
        self.assertIn("I can't find that complaint.", reply)
        self.assertEqual(self.state()["asking"], "tracking_id")

        # A typed tracking ID is read without the language model.
        reply = self.say("uf-0003", parsed={"intent": "help", "fields": {}})
        self.parse.assert_not_called()
        self.assertIn("Location: NAC 208", reply)

    def test_tc118_my_complaints_and_search_match_s03(self):
        page = self.client.get(reverse("student:complaint_list"))
        total = page.context["complaints"].count()
        reply = self.chat(chip="my_complaints")
        self.assertIn(f"Your complaints: {total}.", reply)
        self.assertIn(f"Showing 5 of {total}", reply)
        self.assertEqual(reply.count("UF-0"), 5)

        reply = self.say("my verified complaints", {"intent": "my_complaints", "fields": {"status": "Verified"}})
        page = self.client.get(reverse("student:complaint_list"), {"status": "verified"})
        self.assertIn(f"Verified complaints: {page.context['complaints'].count()}.", reply)
        html = self.html(chip="my_complaints")
        self.assertIn(f'href="{reverse("student:complaint_list")}"', html)

        self.chat(chip="search")
        reply = self.say("ac")
        expected = search_complaints(own_and_supported(self.user), "ac").count()
        page = self.client.get(reverse("student:complaint_list"), {"q": "ac"})
        self.assertEqual(page.context["complaints"].count(), expected)
        self.assertIn(f"{expected} complaints match “ac”.", reply)
        self.assertIn("Open the full list", reply)


class AdminReadTests(AssistantTestCase):
    def test_tc119_attention_and_queue_match_a01_a02(self):
        for email, scope in [(FAC_ADMIN, "Facilities Management"), (SUPER_ADMIN, "All departments")]:
            self.login(email)
            complaints = visible_complaints(self.user)
            reply = self.chat(chip="attention")
            self.assertIn(f"{scope} · as of", reply)
            self.assertIn(f"New: {complaints.filter(status='submitted').count()}", reply)
            self.assertIn(f"Overdue: {overdue(complaints).count()}", reply)
            page = self.client.get(reverse("console:queue"))
            self.assertEqual(page.context["complaints"].count(), queue_rows(self.user, {})[0].count())
            reply = self.chat(chip="queue")
            self.assertIn(f"{scope} · Open complaints: {page.context['complaints'].count()}.", reply)
        self.login(FAC_ADMIN)
        reply = self.chat(chip="queue")
        self.assertNotIn("UF-0012", reply)  # IT Services (VR-02)
        reply = self.say("overdue in my queue", {"intent": "queue", "fields": {"overdue": "1"}})
        page = self.client.get(reverse("console:queue"), {"overdue": "1"})
        self.assertIn(f"Open complaints, overdue: {page.context['complaints'].count()}.", reply)

    def test_tc120_show_complaint_actions_and_scope(self):
        self.login(FAC_ADMIN)
        reply = self.chat(chip="show_complaint", value="UF-0003")
        self.assertIn("Reporter: Rafiq Hasan", reply)
        self.assertIn("[Start work|start_work=UF-0003]", reply)
        self.assertIn("[Add note|note=UF-0003]", reply)
        self.assertIn("Start review (Done)", reply)
        self.assertIn("Mark resolved (Available after Start work)", reply)
        self.assertNotIn("reassign=", reply)  # Super Admin only
        reply = self.chat(chip="show_complaint", value="UF-0012")  # IT Services
        self.assertIn("I can't find that complaint.", reply)
        self.login(SUPER_ADMIN)
        reply = self.chat(chip="show_complaint", value="UF-0012")
        self.assertIn("[Verify|verify=UF-0012]", reply)
        self.assertIn("[Reassign|reassign=UF-0012]", reply)


class SuperAdminReadTests(AssistantTestCase):
    def test_tc121_report_figures_rule_and_link(self):
        self.login(SUPER_ADMIN)
        today = timezone.localdate()
        start, end = default_period(today)
        reply = self.chat(chip="report", value="overview")
        self.assertIn("5.8 days (5 resolved in period, including reopened)", reply)  # TC-110's figure
        self.assertIn("(now · across 3 departments)", reply)
        self.assertIn("1 rating in period", reply)
        html = self.html(chip="report", value="overview")
        self.assertIn(f'href="{reverse("console:reports")}?from={start.isoformat()}&amp;to={end.isoformat()}"', html)
        for name, words in [("scorecard", "Facilities Management Open 3"), ("hotspots", "top category"),
                            ("suspended", "Arif Mahmud"), ("by_department", "IT Services:"),
                            ("monthly", "submitted,"), ("resolution", "Housekeeping: 6.0")]:
            self.assertIn(words, self.chat(chip="report", value=name))

        given = today - timedelta(days=30)
        html = self.say("overview for the last 30 days", raw=True,
                        parsed={"intent": "report", "fields": {"report": "Overview", "from": given.isoformat()}})
        self.assertIn(f"?from={given.isoformat()}&amp;to={end.isoformat()}", html)
        self.assertIn(f"{given.day} {given:%b %Y} to", text_of(html))

        future = (today + timedelta(days=2)).isoformat()
        reply = self.say("overview", {"intent": "report", "fields": {"report": "Overview", "to": future}})
        self.assertIn("To cannot be in the future.", reply)
        self.assertIn("the default range, the last 6 months", reply)

        for email in [FAC_ADMIN, STUDENT]:
            self.login(email)
            reply = self.say("campus report", {"intent": "report", "fields": {"report": "Overview"}})
            self.assertIn("That isn't something you can do here.", reply)
            self.assertNotIn("5.8 days", reply)
            self.assertIn("I didn't catch that.", self.chat(chip="report", value="overview"))

    def test_tc122_find_user_and_student_record(self):
        self.login(SUPER_ADMIN)
        self.chat(chip="find_user")
        reply = self.say("admin")
        total = user_rows({"q": "admin"})[0].count()
        page = self.client.get(reverse("console:user_list"), {"q": "admin"})
        self.assertEqual(page.context["users"].count(), total)
        self.assertIn(f"{total} users found.", reply)
        self.assertIn("Department admin · Facilities Management · fac.admin@northsouth.edu", reply)

        self.login(FAC_ADMIN)
        self.chat(chip="student_record")
        html = self.say("rafiq", raw=True)
        rafiq = User.objects.get(email=STUDENT)
        self.assertIn(f'href="{reverse("console:student_detail", args=[rafiq.pk])}"', html)
        self.chat(chip="student_record")
        reply = self.say("farzana")  # filed with IT Services only: outside the Facilities scope
        self.assertIn("I can't find that person.", reply)
        reply = self.say("a")
        self.assertIn("Several people match. Pick one:", reply)
        self.assertIn("|choose=user:", reply)


class LanguageModelTests(AssistantTestCase):
    @override_settings(**LLM_ON)
    def test_tc123_parse_message_replies_and_failures(self):
        self.post.side_effect = None
        self.post.return_value = model_reply('{"intent": "track", "fields": {"tracking_id": "UF-0003"}}')
        self.assertEqual(llm.parse_message("student", "where is UF-0003", {}),
                         {"intent": "track", "fields": {"tracking_id": "UF-0003"}})
        self.assertEqual(self.post.call_args.kwargs["timeout"], llm.LLM_TIMEOUT)

        self.post.reset_mock()
        self.post.side_effect = [model_reply("", status=400), model_reply('```json\n{"intent": "help"}\n```')]
        self.assertEqual(llm.parse_message("student", "help me", {}), {"intent": "help", "fields": {}})
        self.assertEqual(self.post.call_count, 2)
        self.assertIn("response_format", self.post.call_args_list[0].kwargs["json"])
        self.assertNotIn("response_format", self.post.call_args_list[1].kwargs["json"])

        self.post.side_effect = [model_reply("", status=400), model_reply("", status=400)]
        with self.assertLogs("assistant.llm", "WARNING"):
            self.assertIsNone(llm.parse_message("student", "help me", {}))
        self.post.side_effect = requests.Timeout
        with self.assertLogs("assistant.llm", "WARNING") as logs:
            self.assertIsNone(llm.parse_message("student", "my secret words", {}))
        self.assertNotIn("my secret words", "\n".join(logs.output))  # nothing the user typed
        self.post.side_effect = None
        self.post.return_value = model_reply("Sure! The intent is track.")
        with self.assertLogs("assistant.llm", "WARNING"):
            self.assertIsNone(llm.parse_message("student", "track", {}))
        self.post.return_value = model_reply('{"intent": 3, "fields": {}}')
        self.assertIsNone(llm.parse_message("student", "track", {}))
        self.post.return_value = model_reply('{"intent": "queue", "fields": {"overdue": true, "q": ""}}')
        self.assertEqual(llm.parse_message("dept_admin", "overdue", {}),
                         {"intent": "queue", "fields": {"overdue": "1"}})

        self.post.reset_mock()
        with override_settings(LLM_API_KEY=""):
            self.assertIsNone(llm.parse_message("student", "track UF-0003", {}))
        self.post.assert_not_called()

    @override_settings(**LLM_ON)
    def test_tc124_what_reaches_the_language_model(self):
        self.post.side_effect = None
        self.post.return_value = model_reply('{"intent": "unknown", "fields": {}}')
        self.login(STUDENT)
        reply = self.chat(message="the fan in my room is broken")
        self.assertIn("I didn't catch that. Pick one:", reply)
        body = self.post.call_args.kwargs["json"]
        self.assertEqual([m["role"] for m in body["messages"]], ["system", "user"])
        self.assertEqual(body["messages"][1]["content"], "the fan in my room is broken")
        sent = json.dumps(body)
        self.assertIn("Furniture", sent)  # menu lists
        self.assertIn("- track:", body["messages"][0]["content"])
        self.assertNotIn("- verify:", body["messages"][0]["content"])  # the student's intents only
        self.assertNotIn("- support:", body["messages"][0]["content"])  # Me too: chip only
        for complaint in Complaint.objects.all():
            self.assertNotIn(complaint.description, sent)
        for person in User.objects.all():
            self.assertNotIn(person.full_name, sent)
            self.assertNotIn(person.email, sent)
        self.assertNotIn(DEMO_PASSWORD, sent)


class FieldCheckTests(AssistantTestCase):
    def test_tc125_model_fields_checked_again(self):
        self.login(STUDENT)
        reply = self.say("verify UF-0006", {"intent": "verify", "fields": {"tracking_id": "UF-0006"}})
        self.assertIn("That isn't something you can do here.", reply)
        self.assertEqual(self.state()["intent"], "")

        Category.objects.filter(name="Furniture").update(is_active=False)
        reply = self.say("broken chair", {"intent": "new_complaint",
                                          "fields": {"category": "Furniture", "building": "Moon base"}})
        self.assertIn("“Furniture” is not one of the choices.", reply)
        self.assertIn("“Moon base” is not one of the choices.", reply)
        self.assertIn("Which category?", reply)
        self.assertNotIn("[Furniture|", reply)
        self.assertEqual(self.state()["fields"], {})

        self.login(IT_ADMIN)
        yesterday = (timezone.localdate() - timedelta(days=1)).isoformat()
        updates = ComplaintUpdate.objects.count()
        reply = self.say("verify UF-0012", {"intent": "verify", "fields": {
            "tracking_id": "UF-0012", "priority": "High", "due_date": yesterday}})
        self.assertIn("Due by when?", reply)  # VR-05, from VerifyForm
        self.assertEqual(self.state()["fields"], {"tracking_id": "UF-0012", "priority": "high"})
        self.assertEqual(ComplaintUpdate.objects.count(), updates)  # nothing written
        self.assertEqual(Complaint.objects.get(tracking_id="UF-0012").status, Complaint.Status.UNDER_REVIEW)

    def test_tc126_slot_filling_without_the_model_and_cancel(self):
        self.login(STUDENT)
        reply = self.chat(chip="new_complaint")
        self.assertIn("Which category?", reply)
        self.assertIn("[Cancel|cancel=]", reply)
        reply = self.say("furniture")  # a typed label, any letter case
        self.parse.assert_not_called()
        self.assertIn("Which building?", reply)
        reply = self.say("the big one")
        self.assertIn("“the big one” is not one of the choices.", reply)
        self.assertIn("Which building?", reply)
        self.assertIn("[NAC|choose=nac]", reply)
        reply = self.chat(chip="choose", value="nac")
        self.assertIn("Which room?", reply)
        self.assertEqual(self.state()["fields"]["building"], "nac")
        reply = self.chat(chip="cancel")
        self.assertIn("Cancelled. What next?", reply)
        self.assertEqual((self.state()["intent"], self.state()["fields"], self.state()["asking"]), ("", {}, ""))

    def test_tc127_fallback_when_model_off_or_failing(self):
        self.login(STUDENT)
        reply = self.chat(message="the fan is making noise")
        self.assertIn("I didn't catch that. Pick one:", reply)
        self.assertIn("[New complaint|new_complaint=]", reply)
        with override_settings(**LLM_ON), self.assertLogs("assistant.llm", "WARNING"):
            reply = self.chat(message="the fan is making noise")  # requests.post fails (setUp)
        self.assertTrue(self.post.called)
        self.assertIn("I didn't catch that. Pick one:", reply)
        self.assertIn("[Track a complaint|track=]", reply)
