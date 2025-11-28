from rest_framework import serializers

from reimbursements.common.choices import ExpenseCategory, RequestStatus
from reimbursements.models import Expense, Request


class RequestSerializer(serializers.ModelSerializer):
    """
    Serializer responsibilities:
    - Validate fields (dates, status values).
    - Enforce business rules (submit requires >=1 expense, allowed status transitions).
    - NOT responsible for 'who' may do the action (permission classes handle that).
    """

    user = serializers.CharField(source="user.username", read_only=True)

    class Meta:
        model = Request
        fields = (
            "id",
            "user",
            "title",
            "description",
            "start_date",
            "end_date",
            "status",
            "created_at",
            "updated_at",
        )
        read_only_fields = ("id", "created_at", "updated_at")

    def validate_status(self, value):
        if value is None:
            return value
        value = str(value).lower()
        allowed = [s.value for s in RequestStatus]
        if value not in allowed:
            raise serializers.ValidationError(f"Invalid status. Allowed: {allowed}")
        return value

    def validate(self, attrs):
        instance = getattr(self, "instance", None)
        start_date = attrs.get("start_date", getattr(instance, "start_date", None))
        end_date = attrs.get("end_date", getattr(instance, "end_date", None))

        if start_date and end_date and start_date > end_date:
            raise serializers.ValidationError(
                {"end_date": "end_date must be greater than or equal to start_date."}
            )

        new_status = attrs.get("status", getattr(instance, "status", None))

        if instance:
            current_status = instance.status

            if (
                current_status == RequestStatus.DRAFT.value
                and new_status == RequestStatus.SUBMITTED.value
            ):
                if instance.expenses.filter(deleted_at__isnull=True).count() == 0:
                    raise serializers.ValidationError(
                        "You must add at least one expense before submitting this request."
                    )

            if (
                current_status == RequestStatus.SUBMITTED.value
                and new_status != current_status
            ):
                allowed = {
                    RequestStatus.APPROVED.value,
                    RequestStatus.REJECTED.value,
                    RequestStatus.SUBMITTED.value,
                }
                if new_status not in allowed:
                    raise serializers.ValidationError(
                        "Submitted requests can only transition to approved or rejected."
                    )

        return attrs

    def create(self, validated_data):
        validated_data["user"] = self.context["request"].user
        return super().create(validated_data)


class ExpenseSerializer(serializers.ModelSerializer):
    """
    Serializer responsibilities:
    - Validate amount, category, expense_datetime range.
    - Enforce business rule: cannot modify expenses if parent request not DRAFT.
    - The permission layer enforces WHO may perform the action.
    """

    class Meta:
        model = Expense
        fields = (
            "id",
            "request",
            "title",
            "description",
            "expense_datetime",
            "category",
            "amount",
            "doc_url",
            "created_at",
            "updated_at",
        )
        read_only_fields = ("id", "created_at", "updated_at", "request")

    def validate_category(self, value):
        if value is None:
            return value
        value = str(value).lower()
        allowed = [c.value for c in ExpenseCategory]
        if value not in allowed:
            raise serializers.ValidationError(f"Invalid category. Allowed: {allowed}")
        return value

    def validate_amount(self, value):
        if value is not None and value <= 0:
            raise serializers.ValidationError("Amount must be greater than zero.")
        return value

    def validate(self, attrs):
        parent_request = self.context.get("parent_request") or getattr(
            self.instance, "request", None
        )
        if not parent_request:
            raise serializers.ValidationError("Parent request not found.")

        expense_dt = attrs.get(
            "expense_datetime", getattr(self.instance, "expense_datetime", None)
        )
        if expense_dt:
            expense_date = expense_dt.date()
            if not (
                parent_request.start_date <= expense_date <= parent_request.end_date
            ):
                raise serializers.ValidationError(
                    {
                        "expense_datetime": "Expense date must be within the request's start and end dates."
                    }
                )

        if parent_request.status != RequestStatus.DRAFT.value:
            raise serializers.ValidationError(
                "Cannot modify expenses once request is submitted."
            )

        return attrs
