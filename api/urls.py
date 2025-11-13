from django.urls import path
from .views import health_check
urlpatterns = [
    path("api/health-check/", health_check)
]
