"""Notification dispatch: persists an in-app notification and optionally emails."""

import logging

from django.conf import settings
from django.core.mail import send_mail

from .models import Notification

logger = logging.getLogger(__name__)


def notify(recipient, title, body="", url="", ticket=None, email=True):
    """Create an in-app notification and (optionally) send an email."""
    notification = Notification.objects.create(
        recipient=recipient, title=title, body=body, url=url, ticket=ticket
    )

    if email and getattr(recipient, "email", None):
        wants_email = getattr(
            getattr(recipient, "profile", None), "email_notifications", True
        )
        if wants_email:
            try:
                send_mail(
                    subject=f"[IncidentOps] {title}",
                    message=body,
                    from_email=settings.DEFAULT_FROM_EMAIL,
                    recipient_list=[recipient.email],
                    fail_silently=True,
                )
            except Exception as exc:  # never break the request over email
                logger.warning("Email notification failed: %s", exc)
    return notification
