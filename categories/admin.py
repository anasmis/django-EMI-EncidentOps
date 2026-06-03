from django.contrib import admin

from .models import Category


@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ("name", "default_department", "is_active", "created_at")
    list_filter = ("is_active",)
    search_fields = ("name", "keywords")
    prepopulated_fields = {"slug": ("name",)}
