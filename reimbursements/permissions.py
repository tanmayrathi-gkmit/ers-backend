from rest_framework.permissions import SAFE_METHODS, BasePermission

from reimbursements.common.choices import RequestStatus
from reimbursements.models import Request


class RequestPermission(BasePermission):
    """
    Permission rules for RequestViewSet.
    - All authenticated users may list/create (create assigns user in serializer).
    - Object-level rules:
      - Admin:
        - Can view non-draft requests.
        - Can modify (patch/delete) submitted requests only to approve/reject (serializer enforces exact transitions).
      - Employee:
        - Can view only own requests.
        - Can modify only their own requests.
        - Employee modifications are allowed:
            • Full edits when request is DRAFT.
            • A PATCH that only changes status from DRAFT -> SUBMITTED is allowed.
        - Cannot delete or edit once request is submitted/approved/rejected (except submit transition).
    """

    def has_permission(self, request, view):
        if not request.user or not request.user.is_authenticated:
            return False

        if view.action in ("list", "create"):
            return True
        return True

    def has_object_permission(self, request, view, obj: Request):
        user = request.user
        method = request.method
        if method in SAFE_METHODS:
            if user.is_admin:
                return obj.status != RequestStatus.DRAFT.value
            return obj.user_id == user.id

        if user.is_admin:
            return True

        if obj.user_id != user.id:
            return False

        if method == "DELETE":
            return obj.status == RequestStatus.DRAFT.value

        if method in ("PATCH", "PUT"):
            if obj.status == RequestStatus.DRAFT.value:
                return True
            incoming_keys = set(getattr(request, "data", {}).keys())

            if incoming_keys == {"status"}:
                incoming_status = str(request.data.get("status", "")).lower()
                return (
                    obj.status == RequestStatus.DRAFT.value
                    and incoming_status == RequestStatus.SUBMITTED.value
                )

            return False
        return False


class ExpensePermission(BasePermission):
    """
    Permission rules for ExpenseViewSet (nested under Request).

    - Admin:
      - Can view expenses for non-draft requests.
      - Cannot create/update/delete expenses (business rule).
    - Employee:
      - Can view/create/update/delete expenses only for their own request.
      - Expenses can only be modified while parent request is DRAFT.
    - For list/create actions we inspect parent_request via view.kwargs["request_pk"].
    """

    def _get_parent_request(self, view):
        """
        Helper to fetch parent Request object from view.kwargs.
        Returns a Request instance or None.
        """
        request_pk = view.kwargs.get("request_pk")
        if not request_pk:
            return None
        try:
            return Request.objects.filter(
                id=request_pk, deleted_at__isnull=True
            ).first()
        except Exception:
            return None

    def has_permission(self, request, view):
        if not request.user or not request.user.is_authenticated:
            return False

        parent = self._get_parent_request(view)
        if not parent:
            return False

        user = request.user
        method = request.method
        if view.action == "list" or method in SAFE_METHODS:
            if user.is_admin:
                return parent.status != RequestStatus.DRAFT.value
            return parent.user_id == user.id

        if view.action == "create":
            if user.is_admin:
                return False
            return (
                parent.user_id == user.id and parent.status == RequestStatus.DRAFT.value
            )
        return True

    def has_object_permission(self, request, view, obj):
        user = request.user
        method = request.method
        parent = getattr(obj, "request", None)

        if not parent:
            return False

        if user.is_admin:
            if method in SAFE_METHODS:
                return parent.status != RequestStatus.DRAFT.value
            return False

        if parent.user_id != user.id:
            return False

        if method in SAFE_METHODS:
            return True

        if parent.status != RequestStatus.DRAFT.value:
            return False

        return True
