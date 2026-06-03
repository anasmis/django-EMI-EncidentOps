"""Ticket workflow services: history logging, assignment, status changes.

Centralising these keeps views thin and guarantees that every state change is
recorded in :class:`TicketHistory` and triggers the right notification.
"""

from django.utils import timezone

from notifications.services import notify
from .models import Status, Ticket, TicketHistory


def log(ticket: Ticket, actor, action: str):
    TicketHistory.objects.create(ticket=ticket, actor=actor, action=action)


def create_ticket(ticket: Ticket, actor, auto_assign_enabled: bool = True):
    """Persist a freshly created ticket and run the assignment workflow."""
    ticket.requester = actor
    ticket.status = Status.OPEN
    ticket.save()
    log(ticket, actor, "Ticket créé")

    if auto_assign_enabled and ticket.assigned_to is None:
        from technicians.models import auto_assign

        tech = auto_assign(ticket)
        if tech:
            assign_ticket(ticket, tech, actor, automatic=True)
        else:
            ticket.status = Status.PENDING_ASSIGNMENT
            ticket.save(update_fields=["status"])

    # Notify managers of a new incident.
    notify_managers_new(ticket)
    return ticket


def assign_ticket(ticket: Ticket, technician, actor, automatic: bool = False):
    ticket.assigned_to = technician
    if ticket.status in (Status.OPEN, Status.PENDING_ASSIGNMENT):
        ticket.status = Status.ASSIGNED
    ticket.save(update_fields=["assigned_to", "status", "updated_at"])
    mode = "automatiquement" if automatic else "manuellement"
    log(ticket, actor, f"Affecté {mode} à {technician.display_name}")
    notify(
        recipient=technician,
        title="Nouveau ticket affecté",
        body=f"Le ticket {ticket.reference} vous a été affecté.",
        url=ticket.get_absolute_url(),
        ticket=ticket,
    )


def change_status(ticket: Ticket, new_status: str, actor):
    old = ticket.get_status_display()
    ticket.status = new_status
    if new_status == Status.RESOLVED and ticket.resolved_at is None:
        ticket.resolved_at = timezone.now()
    if new_status in (Status.OPEN, Status.IN_PROGRESS):
        ticket.resolved_at = None
    ticket.save(update_fields=["status", "resolved_at", "updated_at"])
    log(ticket, actor, f"Statut changé : {old} → {ticket.get_status_display()}")

    # Keep the requester informed.
    if ticket.requester_id != getattr(actor, "id", None):
        notify(
            recipient=ticket.requester,
            title="Mise à jour de votre ticket",
            body=f"{ticket.reference} est maintenant « {ticket.get_status_display()} ».",
            url=ticket.get_absolute_url(),
            ticket=ticket,
        )


def change_priority(ticket: Ticket, new_priority: str, actor):
    old = ticket.get_priority_display()
    ticket.priority = new_priority
    ticket.save(update_fields=["priority", "updated_at"])
    log(ticket, actor, f"Priorité changée : {old} → {ticket.get_priority_display()}")


def notify_managers_new(ticket: Ticket):
    from accounts.models import Role, User

    managers = User.objects.filter(role=Role.ADMIN, is_active=True)
    for manager in managers:
        notify(
            recipient=manager,
            title="Nouvel incident déclaré",
            body=f"{ticket.reference} — {ticket.title}",
            url=ticket.get_absolute_url(),
            ticket=ticket,
        )
