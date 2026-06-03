from django.test import TestCase
from django.urls import reverse

from accounts.models import Role, User
from categories.models import Category
from technicians.models import TechnicianProfile, auto_assign

from . import services
from .models import Status, Ticket


class TicketWorkflowTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user("u", "u@x.com", "pw", role=Role.USER)
        self.other = User.objects.create_user("o", "o@x.com", "pw", role=Role.USER)
        self.admin = User.objects.create_user("a", "a@x.com", "pw", role=Role.ADMIN)
        self.tech = User.objects.create_user(
            "t", "t@x.com", "pw", role=Role.TECHNICIAN
        )
        self.cat = Category.objects.create(name="Réseau", default_department="Net")
        prof = TechnicianProfile.objects.create(user=self.tech)
        prof.specialties.add(self.cat)

    def _new_ticket(self, requester=None):
        t = Ticket(title="Wifi HS", description="pas de wifi", category=self.cat)
        return services.create_ticket(t, requester or self.user)

    def test_reference_generated(self):
        t = self._new_ticket()
        self.assertTrue(t.reference.startswith("INC-"))

    def test_create_logs_history(self):
        t = self._new_ticket()
        self.assertTrue(t.history.filter(action__icontains="créé").exists())

    def test_auto_assignment_prefers_specialist(self):
        t = self._new_ticket()
        self.assertEqual(t.assigned_to, self.tech)
        self.assertEqual(t.status, Status.ASSIGNED)

    def test_resolution_sets_timestamp(self):
        t = self._new_ticket()
        services.change_status(t, Status.RESOLVED, self.tech)
        t.refresh_from_db()
        self.assertIsNotNone(t.resolved_at)

    def test_queryset_row_level_security(self):
        mine = self._new_ticket(self.user)
        theirs = self._new_ticket(self.other)
        visible = Ticket.objects.for_user(self.user)
        self.assertIn(mine, visible)
        self.assertNotIn(theirs, visible)
        # Admin sees everything.
        self.assertEqual(Ticket.objects.for_user(self.admin).count(), 2)

    def test_user_cannot_view_others_ticket(self):
        theirs = self._new_ticket(self.other)
        self.client.force_login(self.user)
        resp = self.client.get(reverse("tickets:detail", args=[theirs.pk]))
        self.assertEqual(resp.status_code, 403)

    def test_basic_user_cannot_change_status_to_in_progress(self):
        mine = self._new_ticket(self.user)
        self.client.force_login(self.user)
        resp = self.client.post(
            reverse("tickets:change_status", args=[mine.pk]),
            {"status": Status.IN_PROGRESS},
        )
        self.assertEqual(resp.status_code, 403)
