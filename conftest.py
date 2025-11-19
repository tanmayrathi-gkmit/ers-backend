import pytest
from django.contrib.auth import get_user_model
from rest_framework.test import APIClient


User = get_user_model()


# Auto-enable DB
@pytest.fixture(autouse=True)
def enable_db_access_for_all_tests(db):
    pass


# Base API client
@pytest.fixture
def api_client():
    return APIClient()


# Employee user fixture
@pytest.fixture
def employee_user():
    return User.objects.create_user(
        username="employee",
        email="employee@example.com",
        password="pass123",
        role="employee",
    )


# Admin user fixture
@pytest.fixture
def admin_user():
    return User.objects.create_user(
        username="admin",
        email="admin@example.com",
        password="admin123",
        role="admin",
    )


# Employee authenticated client
@pytest.fixture
def auth_client_employee(api_client, employee_user):
    api_client.force_authenticate(employee_user)
    # DRF stores authenticated user here
    api_client.handler._force_user = employee_user
    return api_client


# Admin authenticated client
@pytest.fixture
def auth_client_admin(api_client, admin_user):
    api_client.force_authenticate(admin_user)
    api_client.handler._force_user = admin_user
    return api_client
