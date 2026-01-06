from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from rest_framework.permissions import IsAuthenticated
from rest_framework_simplejwt.tokens import RefreshToken

from core.serializers.auth import RegisterSerializer,LoginSerializer

from core.models import AuditLog

class RegisterAPIView(APIView):

    def post(self, request):
        serializer = RegisterSerializer(data=request.data)

        if serializer.is_valid():
            user = serializer.save()

            return Response(
                {
                    "detail": "User registered successfully",
                    "user": {
                        "id": user.id,
                        "username": user.username,
                        "email": user.email,
                        "role": user.role,
                        "organization": user.organization.organization_id,
                    }
                },
                status=status.HTTP_201_CREATED
            )

        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class LoginAPIView(APIView):
    def post(self, request):
        serializer = LoginSerializer(data=request.data)

        if not serializer.is_valid():
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

        user = serializer.validated_data["user"]

        # Tenant safety check (CRITICAL)
        # Ensure user belongs to the tenant DB they are logging into
        request_tenant = request.tenant_db  # set by TenantMiddleware
        user_org_db = request.tenant_db     # same DB router context

        if request_tenant != user_org_db:
            return Response(
                {"detail": "Tenant mismatch. Access denied."},
                status=status.HTTP_403_FORBIDDEN
            )

        refresh = RefreshToken.for_user(user)

        # Add custom claims
        refresh["role"] = user.role
        refresh["organization_id"] = user.organization.organization_id
        refresh["tenant_db"] = request.tenant_db

        return Response(
            {
                "access": str(refresh.access_token),
                "refresh": str(refresh),
                "user": {
                    "id": user.id,
                    "username": user.username,
                    "email": user.email,
                    "role": user.role,
                    "organization": user.organization.organization_id,
                }
            },
            status=status.HTTP_200_OK
        )


class LogoutAPIView(APIView):

    permission_classes = [IsAuthenticated]

    def post(self, request):
        refresh_token = request.data.get("refresh")

        if not refresh_token:
            return Response(
                {"detail": "Refresh token is required"},
                status=status.HTTP_400_BAD_REQUEST
            )

        try:
            token = RefreshToken(refresh_token)
            token.blacklist()
        except Exception:
            return Response(
                {"detail": "Invalid or expired refresh token"},
                status=status.HTTP_400_BAD_REQUEST
            )

        # Audit logging
        AuditLog.objects.create(
            organization=request.user.organization,
            user=request.user,
            action="logout",
            model_name="User",
            object_id=request.user.id,
            changes={},
            ip_address=self.get_client_ip(request)
        )

        return Response(
            {"detail": "Logged out successfully"},
            status=status.HTTP_200_OK
        )

    def get_client_ip(self, request):
        x_forwarded_for = request.META.get("HTTP_X_FORWARDED_FOR")
        if x_forwarded_for:
            return x_forwarded_for.split(",")[0]
        return request.META.get("REMOTE_ADDR")
