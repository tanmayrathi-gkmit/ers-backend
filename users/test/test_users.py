import pytest
from django.contrib.auth import get_user_model
from django.urls import reverse
from rest_framework import status
from rest_framework.test import APIClient
from rest_framework_simplejwt.tokens import RefreshToken

from users.models import Role

User = get_user_model()


@pytest.fixture
def api_client():
    return APIClient()


@pytest.fixture
def admin_user(db):
    """Superuser automatically gets role='admin' via CustomUserManager."""
    return User.objects.create_superuser(
        username="admin1", email="admin1@example.com", password="AdminPass123!"
    )


@pytest.fixture
def employee_user(db):
    """Regular employee user."""
    return User.objects.create_user(
        username="employee1",
        email="employee1@example.com",
        password="EmployeePass123!",
        role=Role.EMPLOYEE,
    )


@pytest.fixture
def admin_token(admin_user):
    refresh = RefreshToken.for_user(admin_user)
    return str(refresh.access_token)


@pytest.fixture
def employee_token(employee_user):
    refresh = RefreshToken.for_user(employee_user)
    return str(refresh.access_token)





def test_admin_can_login(api_client, admin_user):
    url = reverse("login")
    resp = api_client.post(url, {"username": "admin1", "password": "AdminPass123!"})
    assert resp.status_code == 200
    assert "access" in resp.data
    assert "refresh" in resp.data


def test_employee_can_login(api_client, employee_user):
    url = reverse("login")
    resp = api_client.post(
        url, {"username": "employee1", "password": "EmployeePass123!"}
    )
    assert resp.status_code == 200
    assert "access" in resp.data


def test_admin_can_create_user(api_client, admin_token):
    api_client.credentials(HTTP_AUTHORIZATION=f"Bearer {admin_token}")

    url = reverse("users-list")
    payload = {
        "username": "newuser",
        "emp_id": "E200",
        "email": "newuser@example.com",
        "role": "employee",
        "password": "NewUserPass123!",
        "confirm_password": "NewUserPass123!",
    }
    resp = api_client.post(url, payload, format="json")

    assert resp.status_code == status.HTTP_201_CREATED
    assert User.objects.filter(username="newuser").exists()


def test_employee_cannot_create_user(api_client, employee_token):
    api_client.credentials(HTTP_AUTHORIZATION=f"Bearer {employee_token}")

    url = reverse("users-list")
    payload = {
        "username": "blockeduser",
        "emp_id": "E201",
        "email": "blocked@example.com",
        "role": "employee",
        "password": "Pass12345!",
        "confirm_password": "Pass12345!",
    }
    resp = api_client.post(url, payload)

    assert resp.status_code in (403, 401)
    assert not User.objects.filter(username="blockeduser").exists()




def test_admin_can_list_users(api_client, admin_token):
    api_client.credentials(HTTP_AUTHORIZATION=f"Bearer {admin_token}")

    url = reverse("users-list")
    resp = api_client.get(url)

    assert resp.status_code == 200
    assert len(resp.data) >= 1  


def test_employee_cannot_list_users(api_client, employee_token):
    api_client.credentials(HTTP_AUTHORIZATION=f"Bearer {employee_token}")

    url = reverse("users-list")
    resp = api_client.get(url)

    assert resp.status_code in (403, 401)




def test_user_can_change_password(api_client, employee_user, employee_token):
    api_client.credentials(HTTP_AUTHORIZATION=f"Bearer {employee_token}")

    url = reverse("users-change-password")
    resp = api_client.post(
        url, {"old_password": "EmployeePass123!", "new_password": "NewPass456!"}
    )

    assert resp.status_code == 200

    api_client.credentials()
    login_url = reverse("login")
    resp = api_client.post(
        login_url, {"username": "employee1", "password": "NewPass456!"}
    )
    assert resp.status_code == 200
    assert "access" in resp.data


def test_soft_delete_user(api_client, admin_user, admin_token, db):
    api_client.credentials(HTTP_AUTHORIZATION=f"Bearer {admin_token}")


    user = User.objects.create_user(
        username="todelete", email="todelete@example.com", password="DeleteMe123!"
    )

    delete_url = reverse("users-detail", kwargs={"id": user.pk})
    resp = api_client.delete(delete_url)

    assert resp.status_code == 200

    user.refresh_from_db()
    assert user.deleted_at is not None
    assert user.is_active is False


    list_url = reverse("users-list")
    resp = api_client.get(list_url)
    usernames = [u["username"] for u in resp.data]

    assert "todelete" not in usernames


    api_client.credentials()
    login_url = reverse("login")
    resp = api_client.post(
        login_url, {"username": "todelete", "password": "DeleteMe123!"}
    )


    assert resp.status_code in (400, 401)
