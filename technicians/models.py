"""Technician profiles, specializations and auto-assignment engine."""

from django.conf import settings
from django.db import models

from categories.models import Category


class TechnicianProfile(models.Model):
    """Extra information attached to a user whose role is *technician*."""

    user = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="technician_profile",
    )
    # Categories this technician is specialised in (drives auto-assignment).
    specialties = models.ManyToManyField(
        Category, blank=True, related_name="technicians"
    )
    department = models.CharField("service", max_length=120, blank=True)
    # Maximum tickets the technician should handle at once.
    max_active_tickets = models.PositiveIntegerField("charge maximale", default=10)
    is_available = models.BooleanField("disponible", default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = "profil technicien"
        verbose_name_plural = "profils techniciens"
        ordering = ["user__first_name", "user__last_name"]

    def __str__(self) -> str:
        return f"Technicien : {self.user.display_name}"

    # -- workload helpers ---------------------------------------------------
    @property
    def active_ticket_count(self) -> int:
        from tickets.models import Ticket

        return self.user.assigned_tickets.exclude(
            status__in=Ticket.CLOSED_STATES
        ).count()

    @property
    def resolved_ticket_count(self) -> int:
        return self.user.assigned_tickets.filter(status="resolved").count()

    @property
    def load_ratio(self) -> float:
        if not self.max_active_tickets:
            return 1.0
        return self.active_ticket_count / self.max_active_tickets


def auto_assign(ticket):
    """Pick the best technician for ``ticket`` and return them (or ``None``).

    Strategy (simple, explainable):
      1. Restrict to available technicians not over capacity.
      2. Prefer those specialised in the ticket's category.
      3. Among the candidates, pick the least-loaded one.
    """

    qs = (
        TechnicianProfile.objects.filter(is_available=True)
        .select_related("user")
        .prefetch_related("specialties")
    )
    candidates = [t for t in qs if t.active_ticket_count < t.max_active_tickets]
    if not candidates:
        candidates = list(qs)
    if not candidates:
        return None

    if ticket.category_id:
        specialised = [
            t for t in candidates if ticket.category in t.specialties.all()
        ]
        if specialised:
            candidates = specialised

    best = min(candidates, key=lambda t: t.load_ratio)
    return best.user
