import pytest

from reimbursements.models import Expense, Request


@pytest.mark.django_db
def test_expense_date_must_be_within_request_range(auth_client_employee):
    user = auth_client_employee.handler._force_user

    # valid request
    r = Request.objects.create(
        user=user,
        title="Trip",
        start_date="2025-05-01",
        end_date="2025-05-03",
        status="draft",
    )

    payload = {
        "title": "Food",
        "amount": 100,
        "expense_datetime": "2025-05-10T10:00:00Z",  # outside range
        "category": "food",
    }

    url = f"/api/requests/{r.id}/expenses/"

    response = auth_client_employee.post(url, payload, format="json")
    assert response.status_code == 400
    assert "expense date" in str(response.data).lower()


@pytest.mark.django_db
def test_amount_must_be_positive(auth_client_employee):
    user = auth_client_employee.handler._force_user

    r = Request.objects.create(
        user=user,
        title="Trip",
        start_date="2025-05-01",
        end_date="2025-05-03",
        status="draft",
    )

    payload = {
        "title": "Taxi",
        "amount": -50,
        "expense_datetime": "2025-05-02T12:00:00Z",
        "category": "travel",
    }

    url = f"/api/requests/{r.id}/expenses/"

    response = auth_client_employee.post(url, payload, format="json")
    assert response.status_code == 400
    assert "greater than zero" in str(response.data).lower()


@pytest.mark.django_db
def test_employee_cannot_modify_expense_after_submit(auth_client_employee):
    user = auth_client_employee.handler._force_user

    r = Request.objects.create(
        user=user,
        title="Trip",
        start_date="2025-05-01",
        end_date="2025-05-03",
        status="draft",
    )

    exp = Expense.objects.create(
        request=r,
        title="Food",
        amount=100,
        expense_datetime="2025-05-02T10:00:00Z",
        category="food",
    )

    # submit the request
    r.status = "submitted"
    r.save()

    url = f"/api/requests/{r.id}/expenses/{exp.id}/"
    response = auth_client_employee.patch(url, {"amount": 200}, format="json")
    assert response.status_code == 403 or response.status_code == 400
