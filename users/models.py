import uuid
from enum import StrEnum

from django.contrib.auth.models import AbstractUser, UserManager
from django.db import models
from django.utils import timezone


class Role(StrEnum):
    ADMIN = "admin"
    EMPLOYEE = "employee"


class CustomUserManager(UserManager):

    def create_superuser(self, username, email=None, password=None, **extra_fields):
        """
        Create and return a superuser with role='admin' automatically.
        """
        extra_fields.setdefault("is_staff", True)
        extra_fields.setdefault("is_superuser", True)
        extra_fields.setdefault("role", "admin")
        if extra_fields.get("is_staff") is not True:
            raise ValueError("Superuser must have is_staff=True.")
        if extra_fields.get("is_superuser") is not True:
            raise ValueError("Superuser must have is_superuser=True.")

        return super().create_superuser(username, email, password, **extra_fields)


class User(AbstractUser):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    emp_id = models.CharField(max_length=10, blank=True, null=True)
    email = models.EmailField(unique=True)
    role = models.CharField(
        max_length=32,
        default=Role.EMPLOYEE,
    )

    created_at = models.DateTimeField(default=timezone.now)
    updated_at = models.DateTimeField(auto_now=True)
    deleted_at = models.DateTimeField(blank=True, null=True)

    def soft_delete(self):
        """Mark record as deleted without removing it"""
        self.deleted_at = timezone.now()
        self.is_active = False
        self.save()

    def delete(self, *args, **kwargs):
        """Override hard delete"""
        self.soft_delete()

    objects = CustomUserManager()

    def __str__(self):
        return f"{self.username} ({self.role})"

    @property
    def is_admin(self):
        return self.role == Role.ADMIN

    class Meta:
        db_table = "users"
