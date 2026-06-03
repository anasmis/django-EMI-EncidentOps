"""Role-based access helpers used across the project.

All permission checks happen server-side. Views combine these with
``LoginRequiredMixin`` / ``login_required`` so every protected page enforces
authentication first, then role.
"""

from functools import wraps

from django.contrib.auth.mixins import UserPassesTestMixin
from django.core.exceptions import PermissionDenied


def role_required(*roles):
    """Decorator: allow only users whose ``role`` is in ``roles`` (or superuser)."""

    def decorator(view_func):
        @wraps(view_func)
        def _wrapped(request, *args, **kwargs):
            user = request.user
            if not user.is_authenticated:
                raise PermissionDenied
            if user.is_superuser or user.role in roles:
                return view_func(request, *args, **kwargs)
            raise PermissionDenied

        return _wrapped

    return decorator


class TechnicianRequiredMixin(UserPassesTestMixin):
    """Class-based-view mixin restricting access to technicians and managers."""

    def test_func(self):
        u = self.request.user
        return u.is_authenticated and (u.is_technician or u.is_manager)


class ManagerRequiredMixin(UserPassesTestMixin):
    """Class-based-view mixin restricting access to administrators / IT managers."""

    def test_func(self):
        u = self.request.user
        return u.is_authenticated and u.is_manager
