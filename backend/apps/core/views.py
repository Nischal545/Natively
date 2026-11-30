import logging
from django.core.validators import EmailValidator
from django.core.exceptions import ValidationError
from django.db import connection
from django.utils import timezone
from django.http import JsonResponse
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from rest_framework.permissions import AllowAny
from .models import SystemSetting, AdminAuditLog
from apps.users.permissions import IsModeratorOrAdmin
from apps.dictionary.models import Language

logger = logging.getLogger(__name__)


def custom_404_view(request, exception=None):
    """Global JSON 404 handler for unmatched routes."""
    return JsonResponse(
        {
            "success": False,
            "data": None,
            "error": {
                "code": "NOT_FOUND",
                "message": "The requested API route was not found.",
                "details": None,
            },
        },
        status=404,
    )


def custom_500_view(request):
    """Global JSON 500 handler for unexpected root exceptions."""
    return JsonResponse(
        {
            "success": False,
            "data": None,
            "error": {
                "code": "INTERNAL_SERVER_ERROR",
                "message": "An unexpected server error occurred.",
                "details": None,
            },
        },
        status=500,
    )


class HealthCheckView(APIView):
    """
    System health check endpoint verifying backend and PostgreSQL database connectivity.
    Endpoint: GET /api/v1/health/
    """

    permission_classes = [AllowAny]

    def get(self, request, *args, **kwargs):
        db_healthy = True
        db_error = None

        try:
            with connection.cursor() as cursor:
                cursor.execute("SELECT 1;")
                cursor.fetchone()
        except Exception as e:
            db_healthy = False
            db_error = str(e)
            logger.error("Healthcheck DB connectivity failure: %s", e)

        payload = {
            "success": db_healthy,
            "data": {
                "service": "Natively Backend REST API",
                "status": "healthy" if db_healthy else "degraded",
                "timestamp": timezone.now().isoformat(),
                "database": {
                    "connected": db_healthy,
                    "engine": "PostgreSQL",
                    "error": db_error,
                },
            },
            "meta": None,
            "error": None if db_healthy else {
                "code": "DATABASE_UNAVAILABLE",
                "message": "PostgreSQL database connectivity check failed.",
                "details": db_error,
            },
        }

        response_status = status.HTTP_200_OK if db_healthy else status.HTTP_503_SERVICE_UNAVAILABLE
        return Response(payload, status=response_status)


class PublicConfigView(APIView):
    """
    Public configuration endpoint exposing non-sensitive global settings.
    Endpoint: GET /api/v1/config/public/
    """

    permission_classes = [AllowAny]

    def get(self, request, *args, **kwargs):
        # Fetch configured advertising email or fallback to initial placeholder
        try:
            email_setting = SystemSetting.objects.filter(key="ADVERTISING_CONTACT_EMAIL").first()
            advertising_email = email_setting.value if email_setting else "example@gmail.com"
        except Exception:
            advertising_email = "example@gmail.com"

        # Fetch active supported languages
        try:
            languages = list(
                Language.objects.filter(is_active=True).values(
                    "iso_639_1", "name", "native_name", "script_direction"
                )
            )
        except Exception:
            languages = []

        if not languages:
            languages = [
                {"iso_639_1": "ne", "name": "Nepali", "native_name": "नेपाली", "script_direction": "ltr"},
                {"iso_639_1": "en", "name": "English", "native_name": "English", "script_direction": "ltr"},
            ]

        data = {
            "app_name": "Natively",
            "advertising_contact_email": advertising_email,
            "default_source_language": "ne",
            "default_target_language": "en",
            "supported_languages": languages,
            "features": {
                "audio_pronunciation": True,
                "spaced_repetition": True,
                "translation": True,
            },
        }

        return Response({
            "success": True,
            "data": data,
            "meta": None,
            "error": None,
        })


class AdminSystemConfigView(APIView):
    """
    Administrative endpoint to view and update system configurations such as ADVERTISING_CONTACT_EMAIL.
    Endpoint: GET, PATCH /api/v1/admin/config/
    """

    permission_classes = [IsModeratorOrAdmin]

    def get(self, request):
        settings_qs = SystemSetting.objects.all().order_by("key")
        settings_dict = {}
        for s in settings_qs:
            settings_dict[s.key] = {
                "key": s.key,
                "value": s.value,
                "data_type": s.data_type,
                "is_public": s.is_public,
                "description": s.description,
                "updated_at": s.updated_at.isoformat() if s.updated_at else None,
            }

        # Ensure ADVERTISING_CONTACT_EMAIL is populated even if not yet in DB
        if "ADVERTISING_CONTACT_EMAIL" not in settings_dict:
            settings_dict["ADVERTISING_CONTACT_EMAIL"] = {
                "key": "ADVERTISING_CONTACT_EMAIL",
                "value": "example@gmail.com",
                "data_type": "string",
                "is_public": True,
                "description": "Public contact email address for advertising inquiries",
                "updated_at": None,
            }

        return Response({"success": True, "data": settings_dict, "meta": None, "error": None})

    def patch(self, request):
        data = request.data
        if not isinstance(data, dict):
            return Response(
                {"success": False, "data": None, "error": {"code": "INVALID_BODY", "message": "Expected JSON object."}},
                status=status.HTTP_400_BAD_REQUEST,
            )

        updated_settings = {}
        email_validator = EmailValidator()

        # Handle ADVERTISING_CONTACT_EMAIL specifically
        if "ADVERTISING_CONTACT_EMAIL" in data:
            new_email = str(data["ADVERTISING_CONTACT_EMAIL"]).strip()
            try:
                email_validator(new_email)
            except ValidationError:
                return Response(
                    {
                        "success": False,
                        "data": None,
                        "error": {
                            "code": "INVALID_EMAIL",
                            "message": f"'{new_email}' is not a valid email address.",
                            "details": {"field": "ADVERTISING_CONTACT_EMAIL"},
                        },
                    },
                    status=status.HTTP_400_BAD_REQUEST,
                )

            setting, created = SystemSetting.objects.get_or_create(
                key="ADVERTISING_CONTACT_EMAIL",
                defaults={
                    "value": new_email,
                    "data_type": "string",
                    "is_public": True,
                    "description": "Public contact email address for advertising inquiries",
                },
            )
            old_value = setting.value
            if not created:
                setting.value = new_email
                setting.is_public = True
                setting.save(update_fields=["value", "is_public", "updated_at"])

            # Log audit trail
            x_forwarded_for = request.META.get("HTTP_X_FORWARDED_FOR")
            ip_addr = x_forwarded_for.split(",")[0].strip() if x_forwarded_for else request.META.get("REMOTE_ADDR")

            AdminAuditLog.objects.create(
                user=request.user,
                action="UPDATE_SETTING",
                entity_name="SystemSetting",
                entity_id="ADVERTISING_CONTACT_EMAIL",
                diff_payload={"old_value": old_value, "new_value": new_email},
                ip_address=ip_addr,
            )

            updated_settings["ADVERTISING_CONTACT_EMAIL"] = new_email

        # Handle any other generic string settings passed
        for key, val in data.items():
            if key != "ADVERTISING_CONTACT_EMAIL":
                setting, _ = SystemSetting.objects.update_or_create(
                    key=key,
                    defaults={"value": str(val)},
                )
                updated_settings[key] = str(val)

        return Response(
            {
                "success": True,
                "data": {
                    "message": "System settings updated successfully.",
                    "updated": updated_settings,
                },
                "meta": None,
                "error": None,
            }
        )
