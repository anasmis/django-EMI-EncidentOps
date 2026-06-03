"""Landing page and role-based dashboards."""

import json

from django.contrib.auth.decorators import login_required
from django.db import connection
from django.db.models import Avg, Count, F, FloatField
from django.db.models.functions import TruncDate
from django.http import JsonResponse
from django.shortcuts import redirect, render
from django.utils import timezone
from django.views.decorators.cache import never_cache

from tickets.models import Ticket


@never_cache
def healthcheck(request):
    """Liveness/readiness probe for load balancers and Docker healthchecks."""
    try:
        with connection.cursor() as cursor:
            cursor.execute("SELECT 1")
        return JsonResponse({"status": "ok", "database": "ok"})
    except Exception:
        return JsonResponse({"status": "error", "database": "down"}, status=503)


def landing(request):
    """Public home page; authenticated users go straight to their dashboard."""
    if request.user.is_authenticated:
        return redirect("dashboard:home")
    return render(request, "dashboard/landing.html")


@login_required
def home(request):
    user = request.user
    if user.is_manager:
        return _admin_dashboard(request)
    if user.is_technician:
        return _technician_dashboard(request)
    return _user_dashboard(request)


def _status_counts(qs):
    rows = qs.values("status").annotate(total=Count("id"))
    return {r["status"]: r["total"] for r in rows}


def _user_dashboard(request):
    qs = Ticket.objects.filter(requester=request.user)
    counts = _status_counts(qs)
    context = {
        "role": "user",
        "total": qs.count(),
        "open": qs.open().count(),
        "in_progress": counts.get("in_progress", 0),
        "resolved": counts.get("resolved", 0),
        "closed": counts.get("closed", 0),
        "recent": qs.select_related("category")[:6],
    }
    return render(request, "dashboard/user.html", context)


def _technician_dashboard(request):
    assigned = Ticket.objects.filter(assigned_to=request.user)
    resolved = assigned.filter(status="resolved")
    avg_hours = (
        resolved.exclude(resolved_at__isnull=True)
        .annotate(
            dur=(F("resolved_at") - F("created_at"))
        )
    )
    # Average resolution time in hours (computed in Python for portability).
    durations = [t.resolution_hours for t in resolved if t.resolution_hours is not None]
    avg_resolution = round(sum(durations) / len(durations), 1) if durations else None

    context = {
        "role": "technician",
        "assigned_total": assigned.count(),
        "active": assigned.open().count(),
        "critical": assigned.filter(priority="critical").exclude(
            status__in=Ticket.CLOSED_STATES
        ).count(),
        "resolved": resolved.count(),
        "avg_resolution": avg_resolution,
        "to_treat": assigned.filter(
            status__in=["assigned", "open", "in_progress", "waiting_info"]
        ).select_related("category", "requester")[:8],
        "unassigned": Ticket.objects.filter(assigned_to__isnull=True)
        .open()
        .select_related("category")[:5],
    }
    return render(request, "dashboard/technician.html", context)


def _admin_dashboard(request):
    qs = Ticket.objects.all()
    counts = _status_counts(qs)

    by_category = list(
        qs.values("category__name").annotate(total=Count("id")).order_by("-total")
    )
    by_priority = list(
        qs.values("priority").annotate(total=Count("id")).order_by("priority")
    )
    by_status = [
        {"status": k, "total": v} for k, v in counts.items()
    ]

    # Tickets created per day over the last 14 days (line chart).
    since = timezone.now() - timezone.timedelta(days=14)
    trend = list(
        qs.filter(created_at__gte=since)
        .annotate(day=TruncDate("created_at"))
        .values("day")
        .annotate(total=Count("id"))
        .order_by("day")
    )

    # Busiest technicians.
    top_techs = list(
        qs.filter(assigned_to__isnull=False)
        .values("assigned_to__first_name", "assigned_to__last_name",
                "assigned_to__username")
        .annotate(total=Count("id"))
        .order_by("-total")[:5]
    )

    durations = [
        t.resolution_hours
        for t in qs.filter(resolved_at__isnull=False)
        if t.resolution_hours is not None
    ]
    avg_resolution = round(sum(durations) / len(durations), 1) if durations else None

    from accounts.models import Role, User

    priority_labels = {"low": "Faible", "medium": "Moyenne",
                       "high": "Élevée", "critical": "Critique"}
    status_labels = dict(Ticket._meta.get_field("status").choices)

    context = {
        "role": "admin",
        "total": qs.count(),
        "open": qs.open().count(),
        "critical": qs.filter(priority="critical").exclude(
            status__in=Ticket.CLOSED_STATES
        ).count(),
        "resolved": counts.get("resolved", 0) + counts.get("closed", 0),
        "unassigned": qs.filter(assigned_to__isnull=True).open().count(),
        "user_count": User.objects.count(),
        "tech_count": User.objects.filter(role=Role.TECHNICIAN).count(),
        "avg_resolution": avg_resolution,
        "recent": qs.select_related("category", "requester", "assigned_to")[:8],
        "top_techs": top_techs,
        # Chart payloads (JSON-encoded for <script>).
        "chart_category": json.dumps({
            "labels": [c["category__name"] or "Non classé" for c in by_category],
            "data": [c["total"] for c in by_category],
        }),
        "chart_priority": json.dumps({
            "labels": [priority_labels.get(p["priority"], p["priority"]) for p in by_priority],
            "data": [p["total"] for p in by_priority],
        }),
        "chart_status": json.dumps({
            "labels": [status_labels.get(s["status"], s["status"]) for s in by_status],
            "data": [s["total"] for s in by_status],
        }),
        "chart_trend": json.dumps({
            "labels": [t["day"].strftime("%d/%m") for t in trend],
            "data": [t["total"] for t in trend],
        }),
    }
    return render(request, "dashboard/admin.html", context)
