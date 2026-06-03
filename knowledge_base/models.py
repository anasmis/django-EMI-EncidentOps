"""Knowledge base: help articles and frequent solutions."""

from django.conf import settings
from django.db import models
from django.urls import reverse
from django.utils.text import slugify

from categories.models import Category


class Article(models.Model):
    title = models.CharField("titre", max_length=200)
    slug = models.SlugField(max_length=220, unique=True, blank=True)
    category = models.ForeignKey(
        Category,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="articles",
    )
    summary = models.CharField("résumé", max_length=300, blank=True)
    content = models.TextField("contenu")
    keywords = models.CharField("mots-clés", max_length=300, blank=True)
    is_published = models.BooleanField("publié", default=True)
    author = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True
    )
    views = models.PositiveIntegerField(default=0)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-updated_at"]
        verbose_name = "article"

    def __str__(self) -> str:
        return self.title

    def save(self, *args, **kwargs):
        if not self.slug:
            base = slugify(self.title)[:200] or "article"
            slug = base
            i = 1
            while Article.objects.filter(slug=slug).exclude(pk=self.pk).exists():
                i += 1
                slug = f"{base}-{i}"
            self.slug = slug
        super().save(*args, **kwargs)

    def get_absolute_url(self):
        return reverse("knowledge_base:detail", args=[self.slug])
