"""User accounts, roles and profiles for IncidentOps Campus."""

from django.contrib.auth.models import AbstractUser
from django.db import models
from django.utils.translation import gettext_lazy as _


class Role(models.TextChoices):
    """Application roles. `is_staff`/`is_superuser` remain Django-level flags."""

    USER = "user", _("Utilisateur")
    TECHNICIAN = "technician", _("Technicien")
    ADMIN = "admin", _("Administrateur")


class User(AbstractUser):
    """Custom user with an application role.

    Email is required and used as the main contact channel for notifications.
    """

    email = models.EmailField(_("adresse email"), unique=True)
    role = models.CharField(
        _("rôle"), max_length=20, choices=Role.choices, default=Role.USER
    )
    phone = models.CharField(_("téléphone"), max_length=30, blank=True)
    department = models.CharField(_("département / service"), max_length=120, blank=True)

    REQUIRED_FIELDS = ["email"]  # username still required by AbstractUser

    class Meta:
        verbose_name = _("utilisateur")
        verbose_name_plural = _("utilisateurs")
        ordering = ["-date_joined"]

    def __str__(self) -> str:
        full = self.get_full_name()
        return full or self.username

    # -- role helpers -------------------------------------------------------
    @property
    def is_technician(self) -> bool:
        return self.role == Role.TECHNICIAN

    @property
    def is_manager(self) -> bool:
        """Application administrator / IT manager."""
        return self.role == Role.ADMIN or self.is_superuser

    @property
    def is_basic_user(self) -> bool:
        return self.role == Role.USER and not self.is_superuser

    @property
    def initials(self) -> str:
        first = (self.first_name or self.username or "?")[:1]
        last = (self.last_name or "")[:1]
        return (first + last).upper()

    @property
    def display_name(self) -> str:
        return self.get_full_name() or self.username


class Profile(models.Model):
    """Complementary information about a user."""

    user = models.OneToOneField(
        User, on_delete=models.CASCADE, related_name="profile"
    )
    avatar = models.ImageField(upload_to="avatars/", blank=True, null=True)
    bio = models.TextField(_("biographie"), blank=True)
    location = models.CharField(_("localisation"), max_length=120, blank=True)
    email_notifications = models.BooleanField(
        _("notifications par email"), default=True
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self) -> str:
        return f"Profil de {self.user}"
