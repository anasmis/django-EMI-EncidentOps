from django.contrib import admin

from .models import TechnicianProfile


@admin.register(TechnicianProfile)
class TechnicianProfileAdmin(admin.ModelAdmin):
    list_display = ("user", "department", "max_active_tickets", "is_available")
    list_filter = ("is_available", "department")
    filter_horizontal = ("specialties",)
    search_fields = ("user__username", "user__email")
