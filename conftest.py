import pytest
from django.contrib.auth import get_user_model
from rest_framework.test import APIClient
from rest_framework_simplejwt.tokens import RefreshToken

User = get_user_model()


@pytest.fixture(autouse=True)
def enable_db_access_for_all_tests(db):
    """Automatically enable DB access for all tests."""
    pass


@pytest.fixture
def api_client():
    return APIClient()


@pytest.fixture
def employee_user():
    return User.objects.create_user(
        username="employee",
        email="employee@example.com",
        password="pass123",
        role="employee",
    )


@pytest.fixture
def admin_user():
    return User.objects.create_user(
        username="admin",
        email="admin@example.com",
        password="admin123",
        role="admin",
    )


@pytest.fixture
def auth_client_employee(api_client, employee_user):
    api_client.force_authenticate(employee_user)
    api_client.handler._force_user = employee_user
    return api_client


@pytest.fixture
def auth_client_admin(api_client, admin_user):
    api_client.force_authenticate(admin_user)
    api_client.handler._force_user = admin_user
    return api_client


@pytest.fixture
def admin_token(admin_user):
    """Return JWT access token for admin."""
    refresh = RefreshToken.for_user(admin_user)
    return str(refresh.access_token)


@pytest.fixture
def employee_token(employee_user):
    """Return JWT access token for employee."""
    refresh = RefreshToken.for_user(employee_user)
    return str(refresh.access_token)
