from rest_framework.permissions import BasePermission

from .models import Role


class IsAdminRole(BasePermission):
    """Allows access only to users with admin role."""

    def has_permission(self, request, view):
        return request.user.is_authenticated and request.user.role == Role.ADMIN
