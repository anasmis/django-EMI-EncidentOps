"""Ticket views — list, detail, create, workflow actions.

Row-level security is enforced everywhere through ``Ticket.objects.for_user``.
"""

from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied
from django.core.paginator import Paginator
from django.db.models import Q
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST

from categories.models import Category

from . import services
from .forms import CommentForm, TicketAssignForm, TicketForm
from .models import Attachment, Priority, Status, Ticket


def _get_ticket_or_403(request, pk):
    ticket = get_object_or_404(Ticket, pk=pk)
    if not Ticket.objects.for_user(request.user).filter(pk=pk).exists():
        raise PermissionDenied
    return ticket


@login_required
def ticket_list(request):
    tickets = (
        Ticket.objects.for_user(request.user)
        .select_related("category", "requester", "assigned_to")
    )

    status = request.GET.get("status", "")
    priority = request.GET.get("priority", "")
    category = request.GET.get("category", "")
    q = request.GET.get("q", "").strip()
    scope = request.GET.get("scope", "")

    if status:
        tickets = tickets.filter(status=status)
    if priority:
        tickets = tickets.filter(priority=priority)
    if category:
        tickets = tickets.filter(category_id=category)
    if q:
        tickets = tickets.filter(
            Q(title__icontains=q)
            | Q(description__icontains=q)
            | Q(reference__icontains=q)
        )
    # Technician quick scopes.
    if scope == "mine" and request.user.is_technician:
        tickets = tickets.filter(assigned_to=request.user)
    elif scope == "unassigned" and (request.user.is_technician or request.user.is_manager):
        tickets = tickets.filter(assigned_to__isnull=True)

    paginator = Paginator(tickets, 12)
    page = paginator.get_page(request.GET.get("page"))

    context = {
        "page_obj": page,
        "tickets": page.object_list,
        "categories": Category.objects.filter(is_active=True),
        "statuses": Status.choices,
        "priorities": Priority.choices,
        "filters": {
            "status": status, "priority": priority,
            "category": category, "q": q, "scope": scope,
        },
    }
    return render(request, "tickets/list.html", context)


@login_required
def ticket_create(request):
    if request.method == "POST":
        form = TicketForm(request.POST, request.FILES)
        if form.is_valid():
            ticket = form.save(commit=False)

            # Run the AI engine and store its suggestions for transparency.
            from ai_classifier.engine import classify

            suggestion = classify(ticket.title, ticket.description)
            if suggestion.category:
                sug_cat = Category.objects.filter(name=suggestion.category).first()
                ticket.ai_suggested_category = sug_cat
                # If the user left category blank, accept the AI proposal.
                if ticket.category is None:
                    ticket.category = sug_cat
            ticket.ai_suggested_priority = suggestion.priority
            ticket.ai_confidence = suggestion.category_confidence
            ticket.ai_estimated_hours = suggestion.estimated_hours
            if not form.cleaned_data.get("priority"):
                ticket.priority = suggestion.priority

            services.create_ticket(ticket, request.user)

            upload = form.cleaned_data.get("attachment")
            if upload:
                Attachment.objects.create(
                    ticket=ticket, file=upload, uploaded_by=request.user
                )

            messages.success(
                request, f"Incident {ticket.reference} déclaré avec succès."
            )
            return redirect(ticket.get_absolute_url())
    else:
        form = TicketForm()
    return render(request, "tickets/form.html", {"form": form})


@login_required
def ticket_detail(request, pk):
    ticket = _get_ticket_or_403(request, pk)
    user = request.user
    can_manage = user.is_manager or (user.is_technician and ticket.assigned_to_id == user.id)

    comment_form = CommentForm(allow_internal=can_manage)
    assign_form = TicketAssignForm() if user.is_manager else None

    comments = ticket.comments.select_related("author")
    if not can_manage:
        comments = comments.filter(is_internal=False)

    context = {
        "ticket": ticket,
        "comments": comments,
        "history": ticket.history.select_related("actor"),
        "attachments": ticket.attachments.all(),
        "comment_form": comment_form,
        "assign_form": assign_form,
        "can_manage": can_manage,
        "statuses": Status.choices,
        "priorities": Priority.choices,
    }
    return render(request, "tickets/detail.html", context)


@login_required
@require_POST
def add_comment(request, pk):
    ticket = _get_ticket_or_403(request, pk)
    can_manage = request.user.is_manager or (
        request.user.is_technician and ticket.assigned_to_id == request.user.id
    )
    form = CommentForm(request.POST, allow_internal=can_manage)
    if form.is_valid():
        comment = form.save(commit=False)
        comment.ticket = ticket
        comment.author = request.user
        comment.save()
        services.log(ticket, request.user, "Commentaire ajouté")
        messages.success(request, "Commentaire ajouté.")
    else:
        messages.error(request, "Commentaire invalide.")
    return redirect(ticket.get_absolute_url())


@login_required
@require_POST
def add_attachment(request, pk):
    ticket = _get_ticket_or_403(request, pk)
    from .forms import validate_upload

    upload = request.FILES.get("file")
    try:
        validate_upload(upload)
    except Exception as exc:
        messages.error(request, str(exc))
        return redirect(ticket.get_absolute_url())
    if upload:
        Attachment.objects.create(
            ticket=ticket, file=upload, uploaded_by=request.user
        )
        services.log(ticket, request.user, f"Pièce jointe ajoutée : {upload.name}")
        messages.success(request, "Pièce jointe ajoutée.")
    return redirect(ticket.get_absolute_url())


@login_required
@require_POST
def change_status(request, pk):
    ticket = _get_ticket_or_403(request, pk)
    user = request.user
    new_status = request.POST.get("status")
    valid = dict(Status.choices)
    if new_status not in valid:
        raise PermissionDenied

    # Permission rules per role.
    if user.is_basic_user:
        # Requesters can only close/cancel their own resolved tickets.
        if new_status not in (Status.CLOSED, Status.CANCELLED):
            raise PermissionDenied
        if ticket.requester_id != user.id:
            raise PermissionDenied
    elif user.is_technician and not user.is_manager:
        if ticket.assigned_to_id != user.id:
            raise PermissionDenied

    services.change_status(ticket, new_status, user)
    messages.success(request, "Statut mis à jour.")
    return redirect(ticket.get_absolute_url())


@login_required
@require_POST
def change_priority(request, pk):
    ticket = _get_ticket_or_403(request, pk)
    if not (request.user.is_manager or request.user.is_technician):
        raise PermissionDenied
    new_priority = request.POST.get("priority")
    if new_priority not in dict(Priority.choices):
        raise PermissionDenied
    services.change_priority(ticket, new_priority, request.user)
    messages.success(request, "Priorité mise à jour.")
    return redirect(ticket.get_absolute_url())


@login_required
@require_POST
def assign(request, pk):
    ticket = get_object_or_404(Ticket, pk=pk)
    if not request.user.is_manager:
        raise PermissionDenied
    form = TicketAssignForm(request.POST)
    if form.is_valid():
        services.assign_ticket(
            ticket, form.cleaned_data["technician"], request.user
        )
        messages.success(request, "Ticket affecté.")
    return redirect(ticket.get_absolute_url())


@login_required
@require_POST
def assign_auto(request, pk):
    ticket = get_object_or_404(Ticket, pk=pk)
    if not request.user.is_manager:
        raise PermissionDenied
    from technicians.models import auto_assign

    tech = auto_assign(ticket)
    if tech:
        services.assign_ticket(ticket, tech, request.user, automatic=True)
        messages.success(request, f"Affecté automatiquement à {tech.display_name}.")
    else:
        messages.warning(request, "Aucun technicien disponible.")
    return redirect(ticket.get_absolute_url())
