from django.test import TestCase
from django.urls import reverse
from rest_framework.test import APIClient
from rest_framework import status
from apps.core.models import SystemSetting
from apps.core.exceptions import custom_exception_handler
from rest_framework.exceptions import ValidationError, NotFound


class CoreAPITests(TestCase):
    def setUp(self):
        self.client = APIClient()

    def test_health_check_endpoint(self):
        """Verify GET /api/v1/health/ returns healthy status and DB connection."""
        url = reverse("core:health_check")
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertTrue(response.data["success"])
        self.assertEqual(response.data["data"]["service"], "Natively Backend REST API")
        self.assertEqual(response.data["data"]["status"], "healthy")
        self.assertTrue(response.data["data"]["database"]["connected"])

    def test_public_config_endpoint_default(self):
        """Verify GET /api/v1/config/public/ returns default advertising email."""
        url = reverse("core:public_config")
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertTrue(response.data["success"])
        self.assertEqual(response.data["data"]["app_name"], "Natively")
        self.assertEqual(response.data["data"]["advertising_contact_email"], "example@gmail.com")
        self.assertTrue(len(response.data["data"]["supported_languages"]) >= 1)

    def test_public_config_endpoint_custom_email(self):
        """Verify public config dynamically reflects updated advertising contact email."""
        SystemSetting.objects.update_or_create(
            key="ADVERTISING_CONTACT_EMAIL",
            defaults={"value": "marketing@natively.com", "is_public": True},
        )
        url = reverse("core:public_config")
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["data"]["advertising_contact_email"], "marketing@natively.com")

    def test_custom_exception_handler_validation_error(self):
        """Verify custom_exception_handler transforms validation errors into standard envelope."""
        exc = ValidationError({"email": ["Enter a valid email address."]})
        response = custom_exception_handler(exc, {})
        self.assertIsNotNone(response)
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertFalse(response.data["success"])
        self.assertEqual(response.data["error"]["code"], "INVALID")
        self.assertEqual(
            response.data["error"]["details"][0]["field"], "email"
        )
        self.assertEqual(
            response.data["error"]["details"][0]["issue"], "Enter a valid email address."
        )

    def test_custom_exception_handler_not_found_error(self):
        """Verify custom_exception_handler transforms NotFound into standard envelope."""
        exc = NotFound("Requested lexical entry does not exist.")
        response = custom_exception_handler(exc, {})
        self.assertIsNotNone(response)
        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)
        self.assertFalse(response.data["success"])
        self.assertEqual(response.data["error"]["code"], "NOT_FOUND")
