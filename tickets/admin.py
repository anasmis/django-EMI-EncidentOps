from django.contrib import admin

from .models import Attachment, Comment, Ticket, TicketHistory


class CommentInline(admin.TabularInline):
    model = Comment
    extra = 0


class AttachmentInline(admin.TabularInline):
    model = Attachment
    extra = 0


class HistoryInline(admin.TabularInline):
    model = TicketHistory
    extra = 0
    readonly_fields = ("actor", "action", "created_at")


@admin.register(Ticket)
class TicketAdmin(admin.ModelAdmin):
    list_display = (
        "reference", "title", "category", "priority", "status",
        "requester", "assigned_to", "created_at",
    )
    list_filter = ("status", "priority", "category")
    search_fields = ("reference", "title", "description")
    readonly_fields = ("reference", "created_at", "updated_at", "resolved_at")
    inlines = [CommentInline, AttachmentInline, HistoryInline]
    autocomplete_fields = ("requester", "assigned_to")


@admin.register(Comment)
class CommentAdmin(admin.ModelAdmin):
    list_display = ("ticket", "author", "is_internal", "created_at")
    list_filter = ("is_internal",)


@admin.register(TicketHistory)
class TicketHistoryAdmin(admin.ModelAdmin):
    list_display = ("ticket", "actor", "action", "created_at")
    search_fields = ("ticket__reference", "action")
