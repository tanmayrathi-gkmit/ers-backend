from rest_framework_nested import routers
from reimbursements.views import RequestViewSet, ExpenseViewSet

# Main router -> /api/requests/
router = routers.DefaultRouter()
router.register(
    r"requests",
    RequestViewSet,
    basename="requests"
)

# Nested router -> /api/requests/{request_pk}/expenses/
requests_router = routers.NestedDefaultRouter(
    router,
    r"requests",
    lookup="request"  
)

requests_router.register(
    r"expenses",
    ExpenseViewSet,
    basename="request-expenses"
)

urlpatterns = [
    *router.urls,
    *requests_router.urls,
]
