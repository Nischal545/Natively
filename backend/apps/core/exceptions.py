import logging
from rest_framework.views import exception_handler
from rest_framework.response import Response
from rest_framework import status

logger = logging.getLogger(__name__)


def custom_exception_handler(exc, context):
    """
    Custom exception handler returning a consistent API envelope for all error responses:
    {
        "success": False,
        "data": None,
        "error": {
            "code": "ERROR_CODE",
            "message": "Human-readable message",
            "details": [...]
        }
    }
    """
    response = exception_handler(exc, context)

    if response is not None:
        error_code = getattr(exc, "default_code", "API_ERROR").upper()
        details = []

        if isinstance(response.data, dict):
            for field, messages in response.data.items():
                if isinstance(messages, list):
                    for msg in messages:
                        details.append({"field": field, "issue": str(msg)})
                else:
                    details.append({"field": field, "issue": str(messages)})
            message = "Validation or request processing error."
        elif isinstance(response.data, list):
            for msg in response.data:
                details.append({"field": "non_field", "issue": str(msg)})
            message = "Request processing error."
        else:
            message = str(response.data)

        custom_data = {
            "success": False,
            "data": None,
            "error": {
                "code": error_code,
                "message": message,
                "details": details if details else None,
            },
        }
        response.data = custom_data
    else:
        # Unhandled server errors (500)
        logger.exception("Unhandled server exception encountered: %s", exc)
        custom_data = {
            "success": False,
            "data": None,
            "error": {
                "code": "INTERNAL_SERVER_ERROR",
                "message": "An unexpected internal server error occurred.",
                "details": None,
            },
        }
        response = Response(custom_data, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

    return response
