from django.test import TestCase
from django.urls import reverse

from .models import Profile, Role, User


class UserModelTests(TestCase):
    def test_profile_created_with_user(self):
        u = User.objects.create_user("bob", "bob@x.com", "pw12345!")
        self.assertTrue(Profile.objects.filter(user=u).exists())

    def test_role_helpers(self):
        u = User.objects.create_user("u", "u@x.com", "pw", role=Role.USER)
        t = User.objects.create_user("t", "t@x.com", "pw", role=Role.TECHNICIAN)
        a = User.objects.create_user("a", "a@x.com", "pw", role=Role.ADMIN)
        self.assertTrue(u.is_basic_user)
        self.assertTrue(t.is_technician)
        self.assertTrue(a.is_manager)

    def test_initials(self):
        u = User.objects.create_user(
            "jd", "jd@x.com", "pw", first_name="Jane", last_name="Doe"
        )
        self.assertEqual(u.initials, "JD")


class AuthFlowTests(TestCase):
    def test_signup_creates_basic_user(self):
        resp = self.client.post(reverse("accounts:signup"), {
            "username": "newbie", "first_name": "New", "last_name": "Bie",
            "email": "new@x.com", "department": "RH",
            "password1": "Sup3rStr0ng!", "password2": "Sup3rStr0ng!",
        })
        self.assertEqual(resp.status_code, 302)
        user = User.objects.get(username="newbie")
        self.assertEqual(user.role, Role.USER)  # cannot self-elevate

    def test_login_required_redirect(self):
        resp = self.client.get(reverse("dashboard:home"))
        self.assertEqual(resp.status_code, 302)
        self.assertIn("/accounts/login/", resp.url)
