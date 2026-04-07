import pytest

from reimbursements.models import Request


@pytest.mark.django_db
def test_employee_creates_request(auth_client_employee):
    payload = {
        "title": "Trip",
        "description": "Business trip",
        "start_date": "2025-05-01",
        "end_date": "2025-05-03",
    }
    response = auth_client_employee.post("/api/requests/", payload, format="json")
    assert response.status_code == 201
    assert Request.objects.count() == 1


@pytest.mark.django_db
def test_start_date_must_be_before_end_date(auth_client_employee):
    payload = {
        "title": "Invalid",
        "description": "Invalid dates",
        "start_date": "2025-05-10",
        "end_date": "2025-05-01",
    }
    response = auth_client_employee.post("/api/requests/", payload, format="json")
    assert response.status_code == 400
    assert "end_date" in response.data


@pytest.mark.django_db
def test_cannot_submit_without_expenses(auth_client_employee):
    # create draft request
    r = Request.objects.create(
        user=auth_client_employee.handler._force_user,
        title="Trip",
        start_date="2025-05-01",
        end_date="2025-05-03",
        status="draft",
    )

    response = auth_client_employee.patch(
        f"/api/requests/{r.id}/", {"status": "submitted"}, format="json"
    )
    assert response.status_code == 400
    assert "must add at least one expense" in str(response.data).lower()


@pytest.mark.django_db
def test_admin_cannot_see_draft_requests(auth_client_admin, employee_user):
    r = Request.objects.create(
        user=employee_user,
        title="Trip",
        start_date="2025-05-01",
        end_date="2025-05-03",
        status="draft",
    )
    response = auth_client_admin.get("/api/requests/")
    assert r.id not in [req["id"] for req in response.data]
