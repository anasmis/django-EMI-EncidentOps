"""CRUD for incident categories (administrators only)."""

from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.db.models import Count
from django.shortcuts import get_object_or_404, redirect, render

from accounts.permissions import role_required

from .forms import CategoryForm
from .models import Category


@login_required
def category_list(request):
    categories = Category.objects.annotate(ticket_count=Count("tickets")).order_by(
        "name"
    )
    return render(
        request, "categories/list.html", {"categories": categories}
    )


@login_required
@role_required("admin")
def category_create(request):
    if request.method == "POST":
        form = CategoryForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, "Catégorie créée.")
            return redirect("categories:list")
    else:
        form = CategoryForm()
    return render(
        request,
        "categories/form.html",
        {"form": form, "title": "Nouvelle catégorie"},
    )


@login_required
@role_required("admin")
def category_edit(request, pk):
    category = get_object_or_404(Category, pk=pk)
    if request.method == "POST":
        form = CategoryForm(request.POST, instance=category)
        if form.is_valid():
            form.save()
            messages.success(request, "Catégorie mise à jour.")
            return redirect("categories:list")
    else:
        form = CategoryForm(instance=category)
    return render(
        request,
        "categories/form.html",
        {"form": form, "title": f"Modifier « {category.name} »"},
    )


@login_required
@role_required("admin")
def category_delete(request, pk):
    category = get_object_or_404(Category, pk=pk)
    if request.method == "POST":
        category.delete()
        messages.success(request, "Catégorie supprimée.")
        return redirect("categories:list")
    return render(
        request, "categories/confirm_delete.html", {"category": category}
    )
