from django.urls import path
from .views import health_check
urlpatterns = [
    path("api/", health_check)
]
