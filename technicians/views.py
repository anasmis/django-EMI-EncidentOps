"""Technician directory & management (administrators)."""

from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.shortcuts import get_object_or_404, redirect, render

from accounts.models import Role, User
from accounts.permissions import role_required

from .forms import TechnicianProfileForm
from .models import TechnicianProfile


@login_required
def technician_list(request):
    technicians = (
        TechnicianProfile.objects.select_related("user")
        .prefetch_related("specialties")
        .all()
    )
    return render(
        request, "technicians/list.html", {"technicians": technicians}
    )


@login_required
@role_required("admin")
def technician_edit(request, pk):
    profile = get_object_or_404(TechnicianProfile, pk=pk)
    if request.method == "POST":
        form = TechnicianProfileForm(request.POST, instance=profile)
        if form.is_valid():
            form.save()
            messages.success(request, "Profil technicien mis à jour.")
            return redirect("technicians:list")
    else:
        form = TechnicianProfileForm(instance=profile)
    return render(
        request,
        "technicians/form.html",
        {"form": form, "profile": profile},
    )


@login_required
@role_required("admin")
def technician_promote(request, user_id):
    """Turn a regular user into a technician and create their profile."""
    target = get_object_or_404(User, pk=user_id)
    if request.method == "POST":
        target.role = Role.TECHNICIAN
        target.save(update_fields=["role"])
        TechnicianProfile.objects.get_or_create(user=target)
        messages.success(request, f"{target.display_name} est désormais technicien.")
    return redirect("technicians:list")
