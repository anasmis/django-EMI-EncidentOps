"""AI endpoints: live classification (AJAX) + admin training console."""

import json

from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.http import JsonResponse
from django.shortcuts import redirect, render
from django.views.decorators.http import require_POST

from accounts.permissions import role_required

from .constants import PRIORITY_LABELS
from .engine import IncidentClassifier, classify
from .training import train_all


@login_required
@require_POST
def classify_api(request):
    """Return AI suggestions for a title/description (used on the ticket form)."""
    try:
        payload = json.loads(request.body or "{}")
    except json.JSONDecodeError:
        payload = {}
    title = (payload.get("title") or "").strip()
    description = (payload.get("description") or "").strip()
    if not title and not description:
        return JsonResponse({"ok": False, "error": "empty"}, status=400)

    suggestion = classify(title, description)
    data = suggestion.as_dict()

    # Resolve category name -> id for the form select.
    from categories.models import Category

    category_id = None
    if suggestion.category:
        cat = Category.objects.filter(name=suggestion.category).first()
        category_id = cat.id if cat else None

    data["category_id"] = category_id
    data["priority_label"] = PRIORITY_LABELS.get(suggestion.priority, "")
    return JsonResponse({"ok": True, "suggestion": data})


@login_required
@role_required("admin")
def ai_console(request):
    clf = IncidentClassifier.instance()
    context = {
        "is_trained": clf.is_trained,
        "metadata": clf.metadata(),
    }
    return render(request, "ai_classifier/console.html", context)


@login_required
@role_required("admin")
@require_POST
def train_view(request):
    meta = train_all()
    messages.success(
        request,
        "Modèles IA entraînés : "
        f"{meta.get('text_samples', 0)} exemples texte, "
        f"{meta.get('dataset_rows', 0)} lignes dataset.",
    )
    return redirect("ai_classifier:console")
