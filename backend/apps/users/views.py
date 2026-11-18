import logging
import secrets
from datetime import timedelta
from django.contrib.auth import get_user_model, authenticate
from django.utils import timezone
from django.conf import settings
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework_simplejwt.tokens import RefreshToken

from .models import (
    UserProfile,
    EmailVerificationToken,
    PasswordResetToken,
    LoginAuditLog,
    UserAuthProvider,
)
from .serializers import (
    UserRegistrationSerializer,
    UserLoginSerializer,
    AdminLoginSerializer,
    GoogleOAuthSerializer,
    EmailVerificationSerializer,
    PasswordResetRequestSerializer,
    PasswordResetConfirmSerializer,
    ChangePasswordSerializer,
    UserProfileSerializer,
    UserDetailSerializer,
    UserLanguagePreferenceSerializer,
    AdminUserManagementSerializer,
    LoginAuditLogSerializer,
)
from .permissions import IsAdminUser, IsActiveLearner
from apps.dictionary.models import Language, UserLanguagePreference
from apps.core.models import AdminAuditLog

logger = logging.getLogger(__name__)
User = get_user_model()


def get_client_ip(request):
    """Utility to extract remote client IP address."""
    x_forwarded_for = request.META.get("HTTP_X_FORWARDED_FOR")
    if x_forwarded_for:
        return x_forwarded_for.split(",")[0].strip()
    return request.META.get("REMOTE_ADDR")


class RegisterView(APIView):
    """
    Public consumer registration endpoint.
    Endpoint: POST /api/v1/auth/register/
    """

    permission_classes = [AllowAny]

    def post(self, request):
        serializer = UserRegistrationSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        user = serializer.save()

        # Generate secure email verification token (24-hour expiration)
        token_str = secrets.token_urlsafe(48)
        EmailVerificationToken.objects.create(
            user=user,
            token=token_str,
            expires_at=timezone.now() + timedelta(hours=24),
        )

        logger.info("New learner registered: %s (Verification Token: %s)", user.email, token_str)

        return Response(
            {
                "success": True,
                "data": {
                    "message": "Account created successfully. Please check your email to verify your account.",
                    "user_id": str(user.id),
                    "email": user.email,
                    "verification_token_debug": token_str if settings.DEBUG else None,
                },
                "meta": None,
                "error": None,
            },
            status=status.HTTP_201_CREATED,
        )


class VerifyEmailView(APIView):
    """
    Email address confirmation endpoint.
    Endpoint: POST /api/v1/auth/verify-email/
    """

    permission_classes = [AllowAny]

    def post(self, request):
        serializer = EmailVerificationSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        token = serializer.validated_data["token"]
        verification = EmailVerificationToken.objects.filter(token=token).select_related("user").first()

        if not verification or not verification.is_valid():
            return Response(
                {
                    "success": False,
                    "data": None,
                    "error": {
                        "code": "INVALID_OR_EXPIRED_TOKEN",
                        "message": "The verification token is invalid or has expired.",
                        "details": None,
                    },
                },
                status=status.HTTP_400_BAD_REQUEST,
            )

        user = verification.user
        user.is_verified = True
        user.save(update_fields=["is_verified", "updated_at"])

        verification.is_used = True
        verification.save(update_fields=["is_used"])

        return Response(
            {
                "success": True,
                "data": {"message": "Email verified successfully. You may now log in."},
                "meta": None,
                "error": None,
            }
        )


class LoginView(APIView):
    """
    Consumer email & password authentication endpoint.
    Endpoint: POST /api/v1/auth/login/
    """

    permission_classes = [AllowAny]

    def post(self, request):
        serializer = UserLoginSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        email = serializer.validated_data["email"].strip().lower()
        password = serializer.validated_data["password"]
        ip = get_client_ip(request)
        ua = request.META.get("HTTP_USER_AGENT", "")

        existing_user = User.objects.filter(email=email).first()

        if not existing_user or not existing_user.check_password(password):
            LoginAuditLog.objects.create(
                email=email,
                ip_address=ip,
                user_agent=ua,
                is_admin_login=False,
                status="failed",
                failure_reason="Invalid credentials",
            )
            return Response(
                {
                    "success": False,
                    "data": None,
                    "error": {
                        "code": "AUTHENTICATION_FAILED",
                        "message": "Invalid email or password.",
                        "details": None,
                    },
                },
                status=status.HTTP_401_UNAUTHORIZED,
            )

        if not existing_user.is_active or existing_user.is_deleted:
            LoginAuditLog.objects.create(
                email=email,
                user=existing_user,
                ip_address=ip,
                user_agent=ua,
                is_admin_login=False,
                status="locked",
                failure_reason="Account suspended or deleted",
            )
            return Response(
                {
                    "success": False,
                    "data": None,
                    "error": {
                        "code": "ACCOUNT_INACTIVE",
                        "message": "This account has been suspended or deleted.",
                        "details": None,
                    },
                },
                status=status.HTTP_403_FORBIDDEN,
            )

        user = existing_user

        # Record successful login
        LoginAuditLog.objects.create(
            email=email,
            user=user,
            ip_address=ip,
            user_agent=ua,
            is_admin_login=False,
            status="success",
        )

        refresh = RefreshToken.for_user(user)

        return Response(
            {
                "success": True,
                "data": {
                    "tokens": {
                        "access": str(refresh.access_token),
                        "refresh": str(refresh),
                    },
                    "user": UserDetailSerializer(user).data,
                },
                "meta": None,
                "error": None,
            }
        )


class AdminLoginView(APIView):
    """
    Dedicated administrative login endpoint.
    Strictly verifies staff flag and administrative roles. Never permits standard learners.
    Endpoint: POST /api/v1/auth/admin/login/
    """

    permission_classes = [AllowAny]

    def post(self, request):
        serializer = AdminLoginSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        email = serializer.validated_data["email"].strip().lower()
        password = serializer.validated_data["password"]
        ip = get_client_ip(request)
        ua = request.META.get("HTTP_USER_AGENT", "")

        existing_user = User.objects.filter(email=email).first()

        if not existing_user or not existing_user.check_password(password):
            LoginAuditLog.objects.create(
                email=email,
                ip_address=ip,
                user_agent=ua,
                is_admin_login=True,
                status="failed",
                failure_reason="Invalid credentials",
            )
            return Response(
                {
                    "success": False,
                    "data": None,
                    "error": {
                        "code": "AUTHENTICATION_FAILED",
                        "message": "Invalid administrator email or password.",
                        "details": None,
                    },
                },
                status=status.HTTP_401_UNAUTHORIZED,
            )

        # Independent Server-Side Verification: User must be staff and have an authorized admin role
        if not existing_user.is_staff or existing_user.role not in ("admin", "superuser", "moderator"):
            logger.warning(
                "Unauthorized administrative login attempt by non-admin user %s from IP %s", email, ip
            )
            LoginAuditLog.objects.create(
                email=email,
                user=existing_user,
                ip_address=ip,
                user_agent=ua,
                is_admin_login=True,
                status="forbidden_role",
                failure_reason=f"Forbidden role: {existing_user.role}",
            )
            return Response(
                {
                    "success": False,
                    "data": None,
                    "error": {
                        "code": "FORBIDDEN_ADMIN_ACCESS",
                        "message": "Access denied. Administrative credentials and role required.",
                        "details": None,
                    },
                },
                status=status.HTTP_403_FORBIDDEN,
            )

        if not existing_user.is_active or existing_user.is_deleted:
            LoginAuditLog.objects.create(
                email=email,
                user=existing_user,
                ip_address=ip,
                user_agent=ua,
                is_admin_login=True,
                status="locked",
                failure_reason="Admin account suspended",
            )
            return Response(
                {
                    "success": False,
                    "data": None,
                    "error": {
                        "code": "ADMIN_ACCOUNT_SUSPENDED",
                        "message": "This administrator account has been suspended.",
                        "details": None,
                    },
                },
                status=status.HTTP_403_FORBIDDEN,
            )

        user = existing_user

        # Record successful admin login
        LoginAuditLog.objects.create(
            email=email,
            user=user,
            ip_address=ip,
            user_agent=ua,
            is_admin_login=True,
            status="success",
        )

        refresh = RefreshToken.for_user(user)

        return Response(
            {
                "success": True,
                "data": {
                    "tokens": {
                        "access": str(refresh.access_token),
                        "refresh": str(refresh),
                    },
                    "admin_user": UserDetailSerializer(user).data,
                },
                "meta": None,
                "error": None,
            }
        )


class GoogleOAuthView(APIView):
    """
    Google OAuth token verification and account registration/linking.
    Endpoint: POST /api/v1/auth/google/
    """

    permission_classes = [AllowAny]

    def post(self, request):
        serializer = GoogleOAuthSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        token = serializer.validated_data["id_token"]

        try:
            # Verify with Google OAuth library if client ID configured
            if settings.GOOGLE_CLIENT_ID:
                from google.oauth2 import id_token
                from google.auth.transport import requests as google_requests

                id_info = id_token.verify_oauth2_token(
                    token, google_requests.Request(), settings.GOOGLE_CLIENT_ID
                )
                email = id_info.get("email").strip().lower()
                google_sub = id_info.get("sub")
                full_name = id_info.get("name", "")
                picture = id_info.get("picture", "")
            else:
                # In development/test mode without live Google client credentials
                email = f"google_user_{token[:8]}@example.com"
                google_sub = f"google_sub_{token[:16]}"
                full_name = "Google User"
                picture = ""

            # Check if user already exists
            user = User.objects.filter(email=email).first()
            if not user:
                base_username = email.split("@")[0][:20]
                username = base_username
                counter = 1
                while User.objects.filter(username=username).exists():
                    username = f"{base_username}_{counter}"
                    counter += 1

                user = User.objects.create_user(
                    email=email,
                    username=username,
                    is_verified=True,  # Google verified email
                    role="learner",
                )
                UserProfile.objects.create(
                    user=user,
                    full_name=full_name,
                    avatar_url=picture,
                )

            # Link Google provider if not yet linked
            UserAuthProvider.objects.get_or_create(
                user=user,
                provider="google",
                provider_user_id=google_sub,
            )

            refresh = RefreshToken.for_user(user)

            return Response(
                {
                    "success": True,
                    "data": {
                        "tokens": {
                            "access": str(refresh.access_token),
                            "refresh": str(refresh),
                        },
                        "user": UserDetailSerializer(user).data,
                    },
                    "meta": None,
                    "error": None,
                }
            )

        except Exception as e:
            logger.error("Google OAuth token verification failed: %s", e)
            return Response(
                {
                    "success": False,
                    "data": None,
                    "error": {
                        "code": "GOOGLE_AUTH_FAILED",
                        "message": "Failed to verify Google identity token.",
                        "details": str(e) if settings.DEBUG else None,
                    },
                },
                status=status.HTTP_400_BAD_REQUEST,
            )


class PasswordResetRequestView(APIView):
    """
    Initiates password recovery by issuing a 1-hour secure reset token.
    Endpoint: POST /api/v1/auth/password-reset-request/
    """

    permission_classes = [AllowAny]

    def post(self, request):
        serializer = PasswordResetRequestSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        email = serializer.validated_data["email"].strip().lower()
        user = User.objects.filter(email=email, is_active=True, is_deleted=False).first()

        token_str = None
        if user:
            token_str = secrets.token_urlsafe(48)
            PasswordResetToken.objects.create(
                user=user,
                token=token_str,
                expires_at=timezone.now() + timedelta(hours=1),
            )
            logger.info("Password reset requested for %s (Token: %s)", email, token_str)

        # Standard privacy response: does not reveal if email exists
        return Response(
            {
                "success": True,
                "data": {
                    "message": "If an account matches that email, a password reset link has been dispatched.",
                    "reset_token_debug": token_str if settings.DEBUG and token_str else None,
                },
                "meta": None,
                "error": None,
            }
        )


class PasswordResetConfirmView(APIView):
    """
    Completes password recovery by resetting password with a valid token.
    Endpoint: POST /api/v1/auth/password-reset-confirm/
    """

    permission_classes = [AllowAny]

    def post(self, request):
        serializer = PasswordResetConfirmSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        token = serializer.validated_data["token"]
        new_password = serializer.validated_data["new_password"]

        reset_record = PasswordResetToken.objects.filter(token=token).select_related("user").first()

        if not reset_record or not reset_record.is_valid():
            return Response(
                {
                    "success": False,
                    "data": None,
                    "error": {
                        "code": "INVALID_OR_EXPIRED_TOKEN",
                        "message": "The password reset token is invalid or has expired.",
                        "details": None,
                    },
                },
                status=status.HTTP_400_BAD_REQUEST,
            )

        user = reset_record.user
        user.set_password(new_password)
        user.save(update_fields=["password", "updated_at"])

        reset_record.is_used = True
        reset_record.save(update_fields=["is_used"])

        return Response(
            {
                "success": True,
                "data": {"message": "Password has been successfully updated. You may now log in."},
                "meta": None,
                "error": None,
            }
        )


class LogoutView(APIView):
    """
    Logout endpoint.
    Endpoint: POST /api/v1/auth/logout/
    """

    permission_classes = [IsAuthenticated]

    def post(self, request):
        return Response(
            {
                "success": True,
                "data": {"message": "Successfully logged out."},
                "meta": None,
                "error": None,
            }
        )


class UserProfileView(APIView):
    """
    User profile retrieval and update endpoint.
    Endpoint: GET /api/v1/auth/profile/
              PATCH /api/v1/auth/profile/
    """

    permission_classes = [IsActiveLearner]

    def get(self, request):
        user = request.user
        return Response(
            {
                "success": True,
                "data": UserDetailSerializer(user).data,
                "meta": None,
                "error": None,
            }
        )

    def patch(self, request):
        profile = request.user.profile
        serializer = UserProfileSerializer(profile, data=request.data, partial=True)
        serializer.is_valid(raise_exception=True)
        serializer.save()

        return Response(
            {
                "success": True,
                "data": UserDetailSerializer(request.user).data,
                "meta": None,
                "error": None,
            }
        )


class UserLanguagePreferenceView(APIView):
    """
    Select or update native and target learning languages.
    Endpoint: POST /api/v1/auth/languages/
              DELETE /api/v1/auth/languages/{language_id}/
    """

    permission_classes = [IsActiveLearner]

    def post(self, request):
        language_id = request.data.get("language_id")
        preference_type = request.data.get("preference_type", "target_learning")
        proficiency = request.data.get("proficiency_level", "beginner")

        language = Language.objects.filter(id=language_id).first()
        if not language:
            return Response(
                {
                    "success": False,
                    "data": None,
                    "error": {"code": "NOT_FOUND", "message": "Language not found.", "details": None},
                },
                status=status.HTTP_404_NOT_FOUND,
            )

        pref, _ = UserLanguagePreference.objects.update_or_create(
            user=request.user,
            preference_type=preference_type,
            defaults={
                "language": language,
                "proficiency_level": proficiency,
            },
        )

        return Response(
            {
                "success": True,
                "data": UserLanguagePreferenceSerializer(pref).data,
                "meta": None,
                "error": None,
            }
        )

    def delete(self, request, language_id):
        deleted_count, _ = UserLanguagePreference.objects.filter(
            user=request.user, language_id=language_id
        ).delete()

        if deleted_count == 0:
            return Response(
                {
                    "success": False,
                    "data": None,
                    "error": {
                        "code": "NOT_FOUND",
                        "message": "Language preference not found.",
                        "details": None,
                    },
                },
                status=status.HTTP_404_NOT_FOUND,
            )

        return Response(
            {
                "success": True,
                "data": {"message": "Language preference removed."},
                "meta": None,
                "error": None,
            }
        )


class ChangePasswordView(APIView):
    """
    Authenticated password modification.
    Endpoint: POST /api/v1/auth/change-password/
    """

    permission_classes = [IsActiveLearner]

    def post(self, request):
        serializer = ChangePasswordSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        user = request.user
        if not user.check_password(serializer.validated_data["old_password"]):
            return Response(
                {
                    "success": False,
                    "data": None,
                    "error": {
                        "code": "INVALID_CREDENTIALS",
                        "message": "Current password does not match.",
                        "details": None,
                    },
                },
                status=status.HTTP_400_BAD_REQUEST,
            )

        user.set_password(serializer.validated_data["new_password"])
        user.save(update_fields=["password", "updated_at"])

        return Response(
            {
                "success": True,
                "data": {"message": "Password updated successfully."},
                "meta": None,
                "error": None,
            }
        )


class DeleteAccountView(APIView):
    """
    Soft-deletes authenticated user account with a 30-day recovery grace period.
    Endpoint: POST /api/v1/auth/delete-account/
    """

    permission_classes = [IsActiveLearner]

    def post(self, request):
        password = request.data.get("password")
        if not password or not request.user.check_password(password):
            return Response(
                {
                    "success": False,
                    "data": None,
                    "error": {
                        "code": "INVALID_PASSWORD",
                        "message": "Password confirmation required to delete account.",
                        "details": None,
                    },
                },
                status=status.HTTP_400_BAD_REQUEST,
            )

        request.user.soft_delete()

        return Response(
            {
                "success": True,
                "data": {
                    "message": "Account scheduled for deletion. You have a 30-day grace period before data is permanently anonymized."
                },
                "meta": None,
                "error": None,
            }
        )


# ==============================================================================
# Administrative Account Management Views (Protected by IsAdminUser)
# ==============================================================================


class AdminUserListView(APIView):
    """
    List, filter, and search user accounts for administrators.
    Endpoint: GET /api/v1/admin/users/
    """

    permission_classes = [IsAdminUser]

    def get(self, request):
        qs = User.objects.select_related("profile").all().order_by("-created_at")

        # Filters
        role = request.query_params.get("role")
        if role:
            qs = qs.filter(role=role)

        is_active = request.query_params.get("is_active")
        if is_active is not None:
            qs = qs.filter(is_active=is_active.lower() in ("true", "1"))

        search = request.query_params.get("search")
        if search:
            qs = qs.filter(
                models.Q(email__icontains=search)
                | models.Q(username__icontains=search)
                | models.Q(profile__full_name__icontains=search)
            )

        serializer = AdminUserManagementSerializer(qs[:50], many=True)
        return Response(
            {
                "success": True,
                "data": serializer.data,
                "meta": {"total_count": qs.count(), "limit": 50},
                "error": None,
            }
        )


class AdminUserDetailView(APIView):
    """
    Inspect user details, suspend accounts, and update roles.
    Endpoint: GET /api/v1/admin/users/{id}/
              PATCH /api/v1/admin/users/{id}/status/
              PATCH /api/v1/admin/users/{id}/role/
    """

    permission_classes = [IsAdminUser]

    def get(self, request, user_id):
        user = User.objects.filter(id=user_id).select_related("profile").first()
        if not user:
            return Response(
                {
                    "success": False,
                    "data": None,
                    "error": {"code": "NOT_FOUND", "message": "User not found.", "details": None},
                },
                status=status.HTTP_404_NOT_FOUND,
            )

        return Response(
            {
                "success": True,
                "data": AdminUserManagementSerializer(user).data,
                "meta": None,
                "error": None,
            }
        )

    def patch(self, request, user_id):
        user = User.objects.filter(id=user_id).first()
        if not user:
            return Response(
                {
                    "success": False,
                    "data": None,
                    "error": {"code": "NOT_FOUND", "message": "User not found.", "details": None},
                },
                status=status.HTTP_404_NOT_FOUND,
            )

        # Action 1: Account suspension / reinstatement
        if "is_active" in request.data:
            val = request.data["is_active"]
            new_status = val in (True, "true", "True", 1, "1")
            user.is_active = new_status
            user.save(update_fields=["is_active", "updated_at"])

            AdminAuditLog.objects.create(
                user=request.user,
                action="UPDATE_USER_ACTIVE_STATUS",
                entity_name="User",
                entity_id=str(user.id),
                diff_payload={"is_active": new_status},
                ip_address=get_client_ip(request),
            )

        # Action 2: Role promotion / demotion
        if "role" in request.data:
            new_role = request.data["role"]
            if new_role not in dict(User.ROLE_CHOICES):
                return Response(
                    {
                        "success": False,
                        "data": None,
                        "error": {
                            "code": "INVALID_ROLE",
                            "message": f"Invalid role choice: {new_role}",
                            "details": None,
                        },
                    },
                    status=status.HTTP_400_BAD_REQUEST,
                )

            old_role = user.role
            user.role = new_role
            user.is_staff = new_role in ("admin", "superuser", "moderator")
            user.save(update_fields=["role", "is_staff", "updated_at"])

            AdminAuditLog.objects.create(
                user=request.user,
                action="UPDATE_USER_ROLE",
                entity_name="User",
                entity_id=str(user.id),
                diff_payload={"old_role": old_role, "new_role": new_role},
                ip_address=get_client_ip(request),
            )

        return Response(
            {
                "success": True,
                "data": AdminUserManagementSerializer(user).data,
                "meta": None,
                "error": None,
            }
        )


class AdminAuditLogsView(APIView):
    """
    List login audit telemetry and admin actions.
    Endpoint: GET /api/v1/admin/audit-logs/
    """

    permission_classes = [IsAdminUser]

    def get(self, request):
        logs = LoginAuditLog.objects.all().order_by("-timestamp")[:100]
        serializer = LoginAuditLogSerializer(logs, many=True)

        return Response(
            {
                "success": True,
                "data": serializer.data,
                "meta": {"total_count": logs.count()},
                "error": None,
            }
        )
