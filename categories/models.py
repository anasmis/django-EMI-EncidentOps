"""Incident categories.

Each category carries a list of keywords used by the AI keyword-baseline and a
default routing department, so the classifier and the auto-assignment engine
share a single source of truth.
"""

from django.db import models
from django.utils.text import slugify


class Category(models.Model):
    name = models.CharField("nom", max_length=80, unique=True)
    slug = models.SlugField(max_length=90, unique=True, blank=True)
    description = models.TextField("description", blank=True)
    # Bootstrap-icons / heroicon name rendered in templates.
    icon = models.CharField("icône", max_length=50, default="folder")
    color = models.CharField("couleur (hex)", max_length=7, default="#6366f1")
    # Comma-separated keywords feeding the AI keyword baseline.
    keywords = models.TextField(
        "mots-clés", blank=True, help_text="Mots-clés séparés par des virgules"
    )
    # Default department used for auto-assignment when no better signal exists.
    default_department = models.CharField(
        "service par défaut", max_length=120, blank=True
    )
    is_active = models.BooleanField("active", default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = "catégorie"
        verbose_name_plural = "catégories"
        ordering = ["name"]

    def __str__(self) -> str:
        return self.name

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.name)
        super().save(*args, **kwargs)

    @property
    def keyword_list(self):
        return [k.strip().lower() for k in self.keywords.split(",") if k.strip()]
