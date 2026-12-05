from django.contrib.auth.models import Group
from django.test import TestCase
from django.urls import reverse

from .models import CustomUser

PASSWORD = "Pass@12345-Test"


def make_user(username, role=None, **extra):
    """Create a user and put them into the Django Group for `role`."""
    if role == "Admin":
        return CustomUser.objects.create_superuser(
            username, f"{username}@example.com", PASSWORD, **extra
        )
    user = CustomUser.objects.create_user(
        username, f"{username}@example.com", PASSWORD, **extra
    )
    if role:
        group, _ = Group.objects.get_or_create(name=role)
        user.groups.add(group)
    return user


class RoleGroupTests(TestCase):
    def test_default_groups_exist_after_migrate(self):
        names = set(Group.objects.values_list("name", flat=True))
        self.assertTrue({"Student", "Lecturer", "Admin"} <= names)

    def test_role_property(self):
        self.assertEqual(make_user("s", "Student").role, "Student")
        self.assertEqual(make_user("l", "Lecturer").role, "Lecturer")
        self.assertEqual(make_user("a", "Admin").role, "Admin")
        self.assertEqual(make_user("n").role, "No role assigned")


class AuthenticationTests(TestCase):
    def test_login_success_redirects_to_dashboard(self):
        make_user("stud1", "Student")
        response = self.client.post(
            reverse("login"), {"username": "stud1", "password": PASSWORD}
        )
        self.assertRedirects(response, reverse("dashboard"))

    def test_login_wrong_password_stays_on_login(self):
        make_user("stud1", "Student")
        response = self.client.post(
            reverse("login"), {"username": "stud1", "password": "wrong"}
        )
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Invalid username or password.")

    def test_logout(self):
        make_user("stud1", "Student")
        self.client.login(username="stud1", password=PASSWORD)
        response = self.client.get(reverse("logout"))
        self.assertRedirects(response, reverse("login"))
        self.assertNotIn("_auth_user_id", self.client.session)

    def test_dashboard_requires_login(self):
        response = self.client.get(reverse("dashboard"))
        self.assertRedirects(response, "/login/?next=/dashboard/")


class ProfileTests(TestCase):  # Challenge A
    def test_anonymous_redirected_to_login(self):
        response = self.client.get(reverse("profile"))
        self.assertRedirects(response, "/login/?next=/profile/")

    def test_profile_shows_account_details(self):
        make_user(
            "stud1",
            "Student",
            student_id="240702403770",
            faculty="Digital Technology",
        )
        self.client.login(username="stud1", password=PASSWORD)
        response = self.client.get(reverse("profile"))
        self.assertEqual(response.status_code, 200)
        for text in (
            "stud1",
            "stud1@example.com",
            "240702403770",
            "Digital Technology",
            "Student",
        ):
            self.assertContains(response, text)


class RegistrationTests(TestCase):  # Challenge B
    def form_data(self, **overrides):
        data = {
            "username": "newstudent",
            "email": "new@example.com",
            "student_id": "240702403653",
            "faculty": "Digital Technology",
            "password1": "Str0ng!Pass#2026",
            "password2": "Str0ng!Pass#2026",
        }
        data.update(overrides)
        return data

    def test_register_page_loads(self):
        response = self.client.get(reverse("register"))
        self.assertEqual(response.status_code, 200)

    def test_register_creates_student_user(self):
        response = self.client.post(reverse("register"), self.form_data())
        self.assertRedirects(response, reverse("login"))
        user = CustomUser.objects.get(username="newstudent")
        self.assertEqual(user.student_id, "240702403653")
        self.assertEqual(user.faculty, "Digital Technology")
        self.assertEqual(user.role, "Student")
        self.assertTrue(user.groups.filter(name="Student").exists())

    def test_new_user_can_log_in(self):
        self.client.post(reverse("register"), self.form_data())
        logged_in = self.client.login(
            username="newstudent", password="Str0ng!Pass#2026"
        )
        self.assertTrue(logged_in)
        response = self.client.get(reverse("dashboard"))
        self.assertEqual(response.status_code, 200)

    def test_password_mismatch_rejected(self):
        response = self.client.post(
            reverse("register"), self.form_data(password2="Different!Pass1")
        )
        self.assertEqual(response.status_code, 200)
        self.assertFalse(CustomUser.objects.filter(username="newstudent").exists())

    def test_non_numeric_student_id_rejected(self):
        response = self.client.post(
            reverse("register"), self.form_data(student_id="ABC123")
        )
        self.assertEqual(response.status_code, 200)
        self.assertFalse(CustomUser.objects.filter(username="newstudent").exists())

    def test_duplicate_student_id_rejected(self):
        make_user("old", "Student", student_id="240702403653")
        response = self.client.post(reverse("register"), self.form_data())
        self.assertEqual(response.status_code, 200)
        self.assertFalse(CustomUser.objects.filter(username="newstudent").exists())


class DynamicDashboardTests(TestCase):  # Challenge C
    def get_dashboard(self, username, role):
        make_user(username, role)
        self.client.login(username=username, password=PASSWORD)
        return self.client.get(reverse("dashboard"))

    def test_student_widgets(self):
        response = self.get_dashboard("stud1", "Student")
        self.assertContains(response, "Student Dashboard")
        self.assertContains(response, "My Requests")
        self.assertNotContains(response, "Review Queue")
        self.assertNotContains(response, "User Controls")

    def test_lecturer_widgets(self):
        response = self.get_dashboard("lect1", "Lecturer")
        self.assertContains(response, "Lecturer Dashboard")
        self.assertContains(response, "Review Queue")
        self.assertNotContains(response, "My Requests")
        self.assertNotContains(response, "User Controls")

    def test_admin_widgets(self):
        response = self.get_dashboard("admin1", "Admin")
        self.assertContains(response, "Admin Dashboard")
        self.assertContains(response, "User Controls")
        self.assertNotContains(response, "My Requests")
        self.assertNotContains(response, "Review Queue")


class RBACTests(TestCase):  # Part 5 - 403 Forbidden tests
    def login_as(self, username, role):
        make_user(username, role)
        self.client.login(username=username, password=PASSWORD)

    def test_lecturer_area_anonymous_redirects_to_login(self):
        response = self.client.get(reverse("lecturer_dashboard"))
        self.assertRedirects(response, "/login/?next=/lecturer/")

    def test_lecturer_area_forbidden_for_student(self):
        self.login_as("stud1", "Student")
        self.assertEqual(self.client.get("/lecturer/").status_code, 403)

    def test_lecturer_area_allowed_for_lecturer(self):
        self.login_as("lect1", "Lecturer")
        self.assertEqual(self.client.get("/lecturer/").status_code, 200)

    def test_lecturer_area_allowed_for_superuser(self):
        self.login_as("admin1", "Admin")
        self.assertEqual(self.client.get("/lecturer/").status_code, 200)

    def test_admin_controls_forbidden_for_student(self):
        self.login_as("stud1", "Student")
        self.assertEqual(self.client.get("/admin-controls/").status_code, 403)

    def test_admin_controls_forbidden_for_lecturer(self):
        self.login_as("lect1", "Lecturer")
        self.assertEqual(self.client.get("/admin-controls/").status_code, 403)

    def test_admin_controls_allowed_for_admin(self):
        self.login_as("admin1", "Admin")
        response = self.client.get("/admin-controls/")
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "admin1")
