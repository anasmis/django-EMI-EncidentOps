"""Reporting & exports (managers only)."""

import csv

from django.contrib.auth.decorators import login_required
from django.db.models import Avg, Count
from django.http import HttpResponse
from django.shortcuts import render
from django.utils import timezone

from accounts.permissions import role_required
from tickets.models import Ticket


@login_required
@role_required("admin")
def reports_home(request):
    by_category = (
        Ticket.objects.values("category__name")
        .annotate(total=Count("id"))
        .order_by("-total")
    )
    by_status = (
        Ticket.objects.values("status").annotate(total=Count("id")).order_by("-total")
    )
    by_priority = (
        Ticket.objects.values("priority").annotate(total=Count("id")).order_by("-total")
    )
    context = {
        "total": Ticket.objects.count(),
        "by_category": by_category,
        "by_status": by_status,
        "by_priority": by_priority,
    }
    return render(request, "reports/home.html", context)


@login_required
@role_required("admin")
def export_csv(request):
    response = HttpResponse(content_type="text/csv")
    stamp = timezone.now().strftime("%Y%m%d_%H%M")
    response["Content-Disposition"] = f'attachment; filename="incidents_{stamp}.csv"'

    writer = csv.writer(response)
    writer.writerow(
        ["Reference", "Titre", "Catégorie", "Priorité", "Statut",
         "Demandeur", "Technicien", "Créé le", "Résolu le", "Durée (h)"]
    )
    qs = Ticket.objects.select_related(
        "category", "requester", "assigned_to"
    ).all()
    for t in qs:
        writer.writerow([
            t.reference, t.title,
            t.category.name if t.category else "",
            t.get_priority_display(), t.get_status_display(),
            t.requester.display_name if t.requester else "",
            t.assigned_to.display_name if t.assigned_to else "",
            t.created_at.strftime("%Y-%m-%d %H:%M"),
            t.resolved_at.strftime("%Y-%m-%d %H:%M") if t.resolved_at else "",
            t.resolution_hours if t.resolution_hours is not None else "",
        ])
    return response


@login_required
@role_required("admin")
def export_pdf(request):
    from reportlab.lib import colors
    from reportlab.lib.pagesizes import A4
    from reportlab.lib.styles import getSampleStyleSheet
    from reportlab.platypus import (
        Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle,
    )

    response = HttpResponse(content_type="application/pdf")
    stamp = timezone.now().strftime("%Y%m%d_%H%M")
    response["Content-Disposition"] = (
        f'attachment; filename="rapport_incidents_{stamp}.pdf"'
    )

    doc = SimpleDocTemplate(response, pagesize=A4, title="Rapport incidents")
    styles = getSampleStyleSheet()
    story = [
        Paragraph("IncidentOps Campus — Rapport des incidents", styles["Title"]),
        Paragraph(
            f"Généré le {timezone.now().strftime('%d/%m/%Y %H:%M')}",
            styles["Normal"],
        ),
        Spacer(1, 16),
    ]

    stats = Ticket.objects.aggregate(
        total=Count("id"),
        avg_res=Avg("ai_estimated_hours"),
    )
    resolved = Ticket.objects.filter(resolved_at__isnull=False).count()
    story.append(
        Paragraph(
            f"Total incidents : <b>{stats['total']}</b> — Résolus : <b>{resolved}</b>",
            styles["Normal"],
        )
    )
    story.append(Spacer(1, 16))

    data = [["Réf.", "Titre", "Catégorie", "Priorité", "Statut"]]
    for t in Ticket.objects.select_related("category")[:200]:
        data.append([
            t.reference, t.title[:40],
            t.category.name if t.category else "-",
            t.get_priority_display(), t.get_status_display(),
        ])
    table = Table(data, repeatRows=1, colWidths=[60, 180, 90, 70, 90])
    table.setStyle(
        TableStyle([
            ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#4f46e5")),
            ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
            ("FONTSIZE", (0, 0), (-1, -1), 8),
            ("GRID", (0, 0), (-1, -1), 0.4, colors.HexColor("#cbd5e1")),
            ("ROWBACKGROUNDS", (0, 1), (-1, -1),
             [colors.white, colors.HexColor("#f1f5f9")]),
            ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ])
    )
    story.append(table)
    doc.build(story)
    return response
