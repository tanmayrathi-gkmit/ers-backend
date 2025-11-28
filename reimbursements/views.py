from rest_framework import viewsets
from rest_framework.exceptions import PermissionDenied
from rest_framework.permissions import IsAuthenticated

from reimbursements.common.choices import RequestStatus
from reimbursements.models import Expense, Request
from reimbursements.permissions import ExpensePermission, RequestPermission
from reimbursements.serializers import ExpenseSerializer, RequestSerializer


class RequestViewSet(viewsets.ModelViewSet):
    """
    ModelViewSet for Request.
    - Uses RequestPermission for all object-level permission logic.
    - get_queryset filters list appropriately (admin vs employee).
    - Business rules (status transitions, date checks, submit-requires-expense)
      are enforced inside the serializer.
    """

    serializer_class = RequestSerializer
    permission_classes = [IsAuthenticated, RequestPermission]
    http_method_names = ["get", "post", "patch", "delete"]

    def get_queryset(self):
        user = self.request.user
        base_qs = Request.objects.filter(deleted_at__isnull=True)

        if user.is_admin:
            return base_qs.exclude(status=RequestStatus.DRAFT.value)

        return base_qs.filter(user=user)

    def perform_create(self, serializer):
        serializer.save()

    def perform_update(self, serializer):
        serializer.save()

    def perform_destroy(self, instance):
        instance.delete()


class ExpenseViewSet(viewsets.ModelViewSet):
    """
    Nested ModelViewSet for Expense under Request.
    - URL pattern expected: /requests/{request_pk}/expenses/
    - Uses ExpensePermission to enforce who can view/create/modify/delete.
    - Serializer receives parent_request in context for validation.
    """

    serializer_class = ExpenseSerializer
    permission_classes = [IsAuthenticated, ExpensePermission]
    http_method_names = ["get", "post", "patch", "delete"]

    def get_parent_request(self):
        request_pk = self.kwargs.get("request_pk")
        if not request_pk:
            return None
        return Request.objects.filter(id=request_pk, deleted_at__isnull=True).first()

    def get_queryset(self):
        parent_request = self.get_parent_request()
        if not parent_request:
            return Expense.objects.none()

        qs = Expense.objects.filter(
            deleted_at__isnull=True, request_id=parent_request.id
        )

        user = self.request.user
        if user.is_admin:
            if parent_request.status == RequestStatus.DRAFT.value:
                return Expense.objects.none()
            return qs

        if parent_request.user_id != user.id:
            return Expense.objects.none()

        return qs

    def get_serializer_context(self):
        context = super().get_serializer_context()
        context["parent_request"] = self.get_parent_request()
        return context

    def perform_create(self, serializer):
        parent_request = self.get_parent_request()
        if not parent_request:
            raise PermissionDenied("Parent request does not exist.")
        serializer.save(request=parent_request)

    def perform_update(self, serializer):
        serializer.save()

    def perform_destroy(self, instance):
        instance.delete()
