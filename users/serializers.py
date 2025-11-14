from django.contrib.auth import get_user_model
from django.contrib.auth.password_validation import validate_password
from django.db import transaction
from rest_framework import serializers
from .models import Role

User = get_user_model()


class UserSerializer(serializers.ModelSerializer):
    """For listing and retrieving users."""

    class Meta:
        model = User
        fields = (
            "id",
            "username",
            "emp_id",
            "email",
            "role",
            "created_at",
            "updated_at",
        )
        read_only_fields = ("id", "created_at", "updated_at")


class UserCreateSerializer(serializers.ModelSerializer):
    """Used by admin to create new users."""

    password = serializers.CharField(write_only=True, validators=[validate_password])
    confirm_password = serializers.CharField(write_only=True)

    class Meta:
        model = User
        fields = ("username", "emp_id", "email", "role", "password", "confirm_password")

    def validate_role(self, value):
        """Normalize and verify role using StrEnum."""
        value = value.lower()
        try:
            return Role(value).value 
        except ValueError:
            valid = [r.value for r in Role]
            raise serializers.ValidationError(f"Invalid role. Allowed: {valid}")

    def validate(self, attrs):
        if attrs["password"] != attrs["confirm_password"]:
            raise serializers.ValidationError({"password": "Passwords do not match"})
        return attrs

    def create(self, validated_data):
        validated_data.pop("confirm_password")
        with transaction.atomic():
            user = User.objects.create_user(**validated_data)
        return user



class ChangePasswordSerializer(serializers.Serializer):
    old_password = serializers.CharField(required=True)
    new_password = serializers.CharField(required=True, validators=[validate_password])
