from rest_framework.permissions import BasePermission

from .utils import Role


class IsAdminRole(BasePermission):
    """Allows access only to users with admin role."""

    def has_permission(self, request, view):
        return bool(request.user.is_authenticated and request.user.role == Role.ADMIN)
