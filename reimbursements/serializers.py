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
        errors = {}

        instance = getattr(self, "instance", None)

        start_date = attrs.get("start_date", getattr(instance, "start_date", None))
        end_date = attrs.get("end_date", getattr(instance, "end_date", None))
        new_status = attrs.get("status", getattr(instance, "status", None))

        if start_date and end_date and start_date > end_date:
            errors.setdefault("end_date", []).append(
                "end_date must be greater than or equal to start_date."
            )

        if instance is None and new_status == RequestStatus.SUBMITTED:
            errors.setdefault("status", []).append(
                "You must add at least one expense before submitting this request."
            )

        if instance:
            current_status = instance.status
            if (
                current_status == RequestStatus.DRAFT
                and new_status == RequestStatus.SUBMITTED
            ):
                if instance.expenses.filter(deleted_at__isnull=True).count() == 0:
                    raise serializers.ValidationError(
                        {
                            "status": "You must add at least one expense before submitting this request."
                        }
                    )

            if (
                current_status == RequestStatus.SUBMITTED
                and new_status != current_status
            ):
                allowed = {
                    RequestStatus.APPROVED,
                    RequestStatus.REJECTED,
                    RequestStatus.SUBMITTED,
                }
                if new_status not in allowed:
                    raise serializers.ValidationError(
                        {
                            "status": "Submitted requests can only transition to approved or rejected."
                        }
                    )

        if errors:
            raise serializers.ValidationError(errors)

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

    def validate(self, attrs):
        errors = {}

        parent_request = self.context.get("parent_request") or getattr(
            self.instance, "request", None
        )

        if not parent_request:
            raise serializers.ValidationError({"request": "Parent request not found."})

        amount = attrs.get("amount", getattr(self.instance, "amount", None))
        if amount is not None and amount <= 0:
            errors.setdefault("amount", []).append("Amount must be greater than zero.")

        category = attrs.get("category", getattr(self.instance, "category", None))
        if category:
            category_value = str(category).lower()
            allowed_categories = [c.value for c in ExpenseCategory]
            if category_value not in allowed_categories:
                errors.setdefault("category", []).append(
                    f"Invalid category. Allowed: {allowed_categories}"
                )

        expense_dt = attrs.get(
            "expense_datetime", getattr(self.instance, "expense_datetime", None)
        )
        if expense_dt:
            d = expense_dt.date()
            if not (parent_request.start_date <= d <= parent_request.end_date):
                errors.setdefault("expense_datetime", []).append(
                    "Expense date must be within the request's start and end dates."
                )

        if parent_request.status != RequestStatus.DRAFT:
            raise serializers.ValidationError(
                {"status": "Cannot modify expenses once request is submitted."}
            )

        if errors:
            raise serializers.ValidationError(errors)

        return attrs
