import logging
from django.db import connection
from django.utils import timezone
from django.http import JsonResponse
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from rest_framework.permissions import AllowAny
from .models import SystemSetting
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
