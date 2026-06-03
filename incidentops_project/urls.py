"""Root URL configuration for IncidentOps Campus."""

from django.conf import settings
from django.conf.urls.static import static
from django.contrib import admin
from django.urls import include, path

urlpatterns = [
    path("admin/", admin.site.urls),
    path("", include("dashboard.urls")),
    path("accounts/", include("accounts.urls")),
    path("tickets/", include("tickets.urls")),
    path("categories/", include("categories.urls")),
    path("technicians/", include("technicians.urls")),
    path("notifications/", include("notifications.urls")),
    path("knowledge-base/", include("knowledge_base.urls")),
    path("ai/", include("ai_classifier.urls")),
    path("reports/", include("reports.urls")),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
    urlpatterns += static(settings.STATIC_URL, document_root=settings.STATICFILES_DIRS[0])
