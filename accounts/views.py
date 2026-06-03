"""Authentication, profile and user-management views."""

from django.contrib import messages
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.contrib.auth.views import LoginView, LogoutView
from django.db.models import Q
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse_lazy

from .forms import (
    AdminUserForm,
    LoginForm,
    ProfileUpdateForm,
    SignUpForm,
    UserUpdateForm,
)
from .models import User
from .permissions import role_required


class AppLoginView(LoginView):
    template_name = "accounts/login.html"
    authentication_form = LoginForm
    redirect_authenticated_user = True


class AppLogoutView(LogoutView):
    next_page = reverse_lazy("accounts:login")


def signup(request):
    if request.user.is_authenticated:
        return redirect("dashboard:home")
    if request.method == "POST":
        form = SignUpForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            messages.success(
                request, "Bienvenue ! Votre compte a été créé avec succès."
            )
            return redirect("dashboard:home")
    else:
        form = SignUpForm()
    return render(request, "accounts/signup.html", {"form": form})


@login_required
def profile(request):
    user = request.user
    if request.method == "POST":
        uform = UserUpdateForm(request.POST, instance=user)
        pform = ProfileUpdateForm(request.POST, request.FILES, instance=user.profile)
        if uform.is_valid() and pform.is_valid():
            uform.save()
            pform.save()
            messages.success(request, "Profil mis à jour.")
            return redirect("accounts:profile")
    else:
        uform = UserUpdateForm(instance=user)
        pform = ProfileUpdateForm(instance=user.profile)
    return render(
        request, "accounts/profile.html", {"uform": uform, "pform": pform}
    )


# --------------------------------------------------------------------------
# User management (administrators only)
# --------------------------------------------------------------------------
@login_required
@role_required("admin")
def user_list(request):
    role = request.GET.get("role", "")
    q = request.GET.get("q", "").strip()
    users = User.objects.all()
    if role:
        users = users.filter(role=role)
    if q:
        users = users.filter(Q(username__icontains=q) | Q(email__icontains=q))
    return render(
        request,
        "accounts/user_list.html",
        {"users": users.order_by("-date_joined"), "role": role, "q": q},
    )


@login_required
@role_required("admin")
def user_edit(request, pk):
    target = get_object_or_404(User, pk=pk)
    if request.method == "POST":
        form = AdminUserForm(request.POST, instance=target)
        if form.is_valid():
            form.save()
            messages.success(request, f"Utilisateur « {target} » mis à jour.")
            return redirect("accounts:user_list")
    else:
        form = AdminUserForm(instance=target)
    return render(
        request, "accounts/user_edit.html", {"form": form, "target": target}
    )
