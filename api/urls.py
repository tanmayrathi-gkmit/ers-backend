from django.urls import path, include
from .views import health_check

urlpatterns = [
    path("health-check/", health_check),
    path("", include("users.urls")),
    path("", include("reimbursements.urls")),
]
