"""Ticket domain models: incidents, comments, history and attachments."""

import os

from django.conf import settings
from django.db import models
from django.urls import reverse
from django.utils import timezone

from categories.models import Category


class Priority(models.TextChoices):
    LOW = "low", "Faible"
    MEDIUM = "medium", "Moyenne"
    HIGH = "high", "Élevée"
    CRITICAL = "critical", "Critique"


class Status(models.TextChoices):
    OPEN = "open", "Ouvert"
    PENDING_ASSIGNMENT = "pending_assignment", "En attente d'affectation"
    ASSIGNED = "assigned", "Affecté"
    IN_PROGRESS = "in_progress", "En cours de traitement"
    WAITING_INFO = "waiting_info", "En attente d'information"
    RESOLVED = "resolved", "Résolu"
    CLOSED = "closed", "Fermé"
    CANCELLED = "cancelled", "Annulé"


class TicketQuerySet(models.QuerySet):
    def open(self):
        return self.exclude(status__in=Ticket.CLOSED_STATES)

    def for_user(self, user):
        """Row-level access control applied at the queryset level."""
        if user.is_manager:
            return self
        if user.is_technician:
            return self.filter(
                models.Q(assigned_to=user) | models.Q(requester=user)
            )
        return self.filter(requester=user)


class Ticket(models.Model):
    PRIORITY_WEIGHT = {"low": 1, "medium": 2, "high": 3, "critical": 4}
    CLOSED_STATES = ["resolved", "closed", "cancelled"]

    reference = models.CharField(max_length=20, unique=True, editable=False, blank=True)
    title = models.CharField("titre", max_length=180)
    description = models.TextField("description")
    category = models.ForeignKey(
        Category,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="tickets",
    )
    priority = models.CharField(
        "priorité", max_length=12, choices=Priority.choices, default=Priority.MEDIUM
    )
    status = models.CharField(
        "statut", max_length=24, choices=Status.choices, default=Status.OPEN
    )
    requester = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="reported_tickets",
    )
    assigned_to = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="assigned_tickets",
    )
    location = models.CharField("localisation", max_length=120, blank=True)

    # AI suggestions kept for transparency / model evaluation.
    ai_suggested_category = models.ForeignKey(
        Category,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="+",
    )
    ai_suggested_priority = models.CharField(
        max_length=12, choices=Priority.choices, blank=True
    )
    ai_confidence = models.FloatField(null=True, blank=True)
    ai_estimated_hours = models.FloatField(null=True, blank=True)

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    resolved_at = models.DateTimeField(null=True, blank=True)

    objects = TicketQuerySet.as_manager()

    class Meta:
        verbose_name = "ticket"
        verbose_name_plural = "tickets"
        ordering = ["-created_at"]
        indexes = [
            models.Index(fields=["status"]),
            models.Index(fields=["priority"]),
        ]

    def __str__(self) -> str:
        return f"{self.reference} — {self.title}"

    def save(self, *args, **kwargs):
        if not self.reference:
            # Temporary placeholder; real reference set after we know the pk.
            super().save(*args, **kwargs)
            self.reference = f"INC-{self.pk:05d}"
            super().save(update_fields=["reference"])
        else:
            super().save(*args, **kwargs)

    def get_absolute_url(self):
        return reverse("tickets:detail", args=[self.pk])

    # -- workflow helpers ---------------------------------------------------
    @property
    def priority_weight(self) -> int:
        return self.PRIORITY_WEIGHT.get(self.priority, 0)

    @property
    def is_open(self) -> bool:
        return self.status not in self.CLOSED_STATES

    @property
    def is_critical(self) -> bool:
        return self.priority == Priority.CRITICAL

    @property
    def resolution_hours(self):
        if self.resolved_at:
            delta = self.resolved_at - self.created_at
            return round(delta.total_seconds() / 3600, 1)
        return None

    def mark_resolved(self):
        self.status = Status.RESOLVED
        self.resolved_at = timezone.now()

    # Badge color helpers used by templates.
    PRIORITY_BADGE = {
        "low": "bg-slate-100 text-slate-700",
        "medium": "bg-sky-100 text-sky-700",
        "high": "bg-amber-100 text-amber-700",
        "critical": "bg-rose-100 text-rose-700",
    }
    STATUS_BADGE = {
        "open": "bg-blue-100 text-blue-700",
        "pending_assignment": "bg-violet-100 text-violet-700",
        "assigned": "bg-indigo-100 text-indigo-700",
        "in_progress": "bg-cyan-100 text-cyan-700",
        "waiting_info": "bg-amber-100 text-amber-700",
        "resolved": "bg-emerald-100 text-emerald-700",
        "closed": "bg-slate-200 text-slate-700",
        "cancelled": "bg-rose-100 text-rose-700",
    }

    @property
    def priority_badge(self):
        return self.PRIORITY_BADGE.get(self.priority, "bg-slate-100 text-slate-700")

    @property
    def status_badge(self):
        return self.STATUS_BADGE.get(self.status, "bg-slate-100 text-slate-700")


def attachment_path(instance, filename):
    return f"attachments/ticket_{instance.ticket_id}/{filename}"


class Attachment(models.Model):
    ticket = models.ForeignKey(
        Ticket, on_delete=models.CASCADE, related_name="attachments"
    )
    file = models.FileField(upload_to=attachment_path)
    uploaded_by = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True
    )
    uploaded_at = models.DateTimeField(auto_now_add=True)

    def __str__(self) -> str:
        return os.path.basename(self.file.name)

    @property
    def filename(self):
        return os.path.basename(self.file.name)


class Comment(models.Model):
    ticket = models.ForeignKey(
        Ticket, on_delete=models.CASCADE, related_name="comments"
    )
    author = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="comments"
    )
    body = models.TextField("commentaire")
    # Internal notes are visible to technicians/admins only.
    is_internal = models.BooleanField("note interne", default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["created_at"]

    def __str__(self) -> str:
        return f"Commentaire de {self.author} sur {self.ticket.reference}"


class TicketHistory(models.Model):
    """Audit trail: every status / assignment / priority change is recorded."""

    ticket = models.ForeignKey(
        Ticket, on_delete=models.CASCADE, related_name="history"
    )
    actor = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True
    )
    action = models.CharField(max_length=200)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]
        verbose_name = "entrée d'historique"
        verbose_name_plural = "historique"

    def __str__(self) -> str:
        return f"{self.ticket.reference}: {self.action}"
