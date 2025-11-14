from django.contrib.auth import get_user_model
from rest_framework import status, viewsets
from rest_framework.decorators import action
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework_simplejwt.tokens import RefreshToken

from .permissions import IsAdminRole
from .serializers import ChangePasswordSerializer, UserCreateSerializer, UserSerializer

User = get_user_model()


class UserViewSet(viewsets.ModelViewSet):
    queryset = User.objects.filter(deleted_at__isnull=True).order_by("created_at")
    serializer_class = UserSerializer
    lookup_field = "id"
    http_method_names = ['get', 'post', 'patch', 'delete', 'head', 'options', 'trace']
    def get_permissions(self):
        if self.action in [
            "create",
            "list",
            "retrieve",
            "update",
            "partial_update",
            "destroy",
        ]:
            return [IsAuthenticated(), IsAdminRole()]

        if self.action in ["me", "change_password"]:
            return [IsAuthenticated()]

        return [IsAuthenticated()]

    def get_serializer_class(self):
        """
        Use a dedicated serializer for user creation, and the default serializer
        for all other actions.
        """
        if self.action == "create":
            return UserCreateSerializer
        return UserSerializer

    @action(detail=False, methods=["get"])
    def me(self, request):
        """
        Retrieve and return the currently authenticated user's information.
        """
        serializer = UserSerializer(request.user)
        return Response(serializer.data)

    @action(detail=False, methods=["post"])
    def change_password(self, request):
        """
        Allow the authenticated user to change their password after validating the old password.
        """

        serializer = ChangePasswordSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        user = request.user
        if not user.check_password(serializer.validated_data["old_password"]):
            return Response(
                {"detail": "Old password incorrect."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        user.set_password(serializer.validated_data["new_password"])
        user.save()
        return Response({"detail": "Password changed successfully."})

    def destroy(self, request, *args, **kwargs):
        user = self.get_object()

        if user.deleted_at:
            return Response({"detail": "User already deleted."}, status=400)

        user.soft_delete()
        return Response({"detail": "User deleted successfully."}, status=200)


class LogoutView(APIView):
    """
    Logout by blacklisting the refresh token.
    Requires an authenticated user and a valid refresh token in the body.
    """

    permission_classes = [IsAuthenticated]

    def post(self, request):
        refresh_token = request.data.get("refresh")

        if not refresh_token:
            return Response(
                {"detail": "Refresh token required."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        try:
            token = RefreshToken(refresh_token)
            token.blacklist()
            return Response(
                {"detail": "Successfully logged out."},
                status=status.HTTP_205_RESET_CONTENT,
            )
        except Exception:
            return Response(
                {"detail": "Invalid or expired token."},
                status=status.HTTP_400_BAD_REQUEST,
            )
