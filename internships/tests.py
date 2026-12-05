from django.test import TestCase
from django.urls import reverse

from accounts.tests import PASSWORD, make_user

from .models import InternshipRequest


class InternshipRequestTests(TestCase):  # Challenge D
    def setUp(self):
        self.student = make_user("stud1", "Student")
        self.other = make_user("stud2", "Student")
        self.lecturer = make_user("lect1", "Lecturer")
        self.admin = make_user("admin1", "Admin")

    def login(self, username):
        self.assertTrue(self.client.login(username=username, password=PASSWORD))

    def make_request(self, student, company="ACME Co.", position="Intern"):
        return InternshipRequest.objects.create(
            student=student, company_name=company, position=position
        )

    # ---- students create requests
    def test_student_can_create_request(self):
        self.login("stud1")
        response = self.client.post(
            reverse("request_create"),
            {"company_name": "Bangkok Tech", "position": "Backend Intern"},
        )
        self.assertRedirects(response, reverse("my_requests"))
        item = InternshipRequest.objects.get()
        self.assertEqual(item.student, self.student)
        self.assertEqual(item.status, InternshipRequest.Status.PENDING)

    def test_invalid_request_is_not_saved(self):
        self.login("stud1")
        response = self.client.post(
            reverse("request_create"), {"company_name": "", "position": ""}
        )
        self.assertEqual(response.status_code, 200)
        self.assertEqual(InternshipRequest.objects.count(), 0)

    def test_lecturer_cannot_create_request(self):
        self.login("lect1")
        self.assertEqual(self.client.get(reverse("request_create")).status_code, 403)

    def test_anonymous_redirected_to_login(self):
        response = self.client.get(reverse("my_requests"))
        self.assertRedirects(response, "/login/?next=/requests/mine/")

    def test_student_sees_only_own_requests(self):
        self.make_request(self.student, company="Mine Co.")
        self.make_request(self.other, company="Theirs Co.")
        self.login("stud1")
        response = self.client.get(reverse("my_requests"))
        self.assertContains(response, "Mine Co.")
        self.assertNotContains(response, "Theirs Co.")

    # ---- lecturers evaluate requests
    def test_lecturer_sees_review_queue(self):
        self.make_request(self.student, company="Queue Co.")
        self.login("lect1")
        response = self.client.get(reverse("review_queue"))
        self.assertContains(response, "Queue Co.")

    def test_lecturer_can_approve(self):
        item = self.make_request(self.student)
        self.login("lect1")
        response = self.client.post(
            reverse("request_decide", args=[item.pk]), {"action": "approve"}
        )
        self.assertRedirects(response, reverse("review_queue"))
        item.refresh_from_db()
        self.assertEqual(item.status, InternshipRequest.Status.APPROVED)
        self.assertEqual(item.reviewed_by, self.lecturer)
        self.assertIsNotNone(item.reviewed_at)

    def test_lecturer_can_reject(self):
        item = self.make_request(self.student)
        self.login("lect1")
        self.client.post(
            reverse("request_decide", args=[item.pk]), {"action": "reject"}
        )
        item.refresh_from_db()
        self.assertEqual(item.status, InternshipRequest.Status.REJECTED)

    def test_decided_request_cannot_be_changed_again(self):
        item = self.make_request(self.student)
        self.login("lect1")
        url = reverse("request_decide", args=[item.pk])
        self.client.post(url, {"action": "approve"})
        self.client.post(url, {"action": "reject"})
        item.refresh_from_db()
        self.assertEqual(item.status, InternshipRequest.Status.APPROVED)

    def test_student_cannot_decide(self):
        item = self.make_request(self.student)
        self.login("stud1")
        response = self.client.post(
            reverse("request_decide", args=[item.pk]), {"action": "approve"}
        )
        self.assertEqual(response.status_code, 403)
        item.refresh_from_db()
        self.assertEqual(item.status, InternshipRequest.Status.PENDING)

    def test_decide_requires_post(self):
        item = self.make_request(self.student)
        self.login("lect1")
        response = self.client.get(reverse("request_decide", args=[item.pk]))
        self.assertEqual(response.status_code, 405)

    def test_invalid_action_rejected(self):
        item = self.make_request(self.student)
        self.login("lect1")
        response = self.client.post(
            reverse("request_decide", args=[item.pk]), {"action": "delete"}
        )
        self.assertEqual(response.status_code, 400)

    # ---- admin monitors everything
    def test_admin_sees_all_requests(self):
        self.make_request(self.student, company="One Co.")
        self.make_request(self.other, company="Two Co.")
        self.login("admin1")
        response = self.client.get(reverse("all_requests"))
        self.assertContains(response, "One Co.")
        self.assertContains(response, "Two Co.")

    def test_lecturer_cannot_open_admin_list(self):
        self.login("lect1")
        self.assertEqual(self.client.get(reverse("all_requests")).status_code, 403)

    def test_student_dashboard_lists_own_requests_only(self):
        self.make_request(self.student, company="Mine Co.")
        self.make_request(self.other, company="Theirs Co.")
        self.login("stud1")
        response = self.client.get(reverse("dashboard"))
        self.assertContains(response, "Mine Co.")
        self.assertNotContains(response, "Theirs Co.")
