from django.test import TestCase
from django.urls import reverse
from django.contrib.auth import get_user_model
from rest_framework.test import APIClient
from rest_framework import status
from apps.users.models import (
    UserProfile,
    EmailVerificationToken,
    PasswordResetToken,
    LoginAuditLog,
    UserAuthProvider,
)
from apps.dictionary.models import Language, UserLanguagePreference
from apps.core.models import AdminAuditLog

User = get_user_model()


class AuthenticationAPITests(TestCase):
    def setUp(self):
        self.client = APIClient()
        self.learner_password = "LearnerPass123!"
        self.learner = User.objects.create_user(
            email="learner@natively.com",
            username="nepali_learner",
            password=self.learner_password,
            role="learner",
            is_verified=True,
        )
        self.learner_profile = UserProfile.objects.create(user=self.learner, full_name="Aayush Shrestha")

        self.admin_password = "AdminSecretPass123!"
        self.admin_user = User.objects.create_user(
            email="admin@natively.com",
            username="admin_operator",
            password=self.admin_password,
            role="admin",
            is_staff=True,
            is_verified=True,
        )
        self.admin_profile = UserProfile.objects.create(user=self.admin_user, full_name="Platform Admin")

        self.lang_ne = Language.objects.create(
            iso_639_1="ne", iso_639_3="nep", name="Nepali", native_name="नेपाली"
        )
        self.lang_en = Language.objects.create(
            iso_639_1="en", iso_639_3="eng", name="English", native_name="English"
        )

    # --------------------------------------------------------------------------
    # 1. Registration & Email Verification
    # --------------------------------------------------------------------------
    def test_registration_creates_unverified_user_and_token(self):
        """Verify registration creates account with is_verified=False and issues token."""
        url = reverse("users:register")
        payload = {
            "email": "newuser@example.com",
            "username": "new_student",
            "password": "StrongPassword123!",
            "password_confirm": "StrongPassword123!",
        }
        response = self.client.post(url, payload)
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertTrue(response.data["success"])

        new_user = User.objects.get(email="newuser@example.com")
        self.assertFalse(new_user.is_verified)
        self.assertEqual(new_user.role, "learner")
        self.assertTrue(EmailVerificationToken.objects.filter(user=new_user).exists())

    def test_verify_email_endpoint(self):
        """Verify valid token marks user account verified."""
        from django.utils import timezone
        from datetime import timedelta
        unverified_user = User.objects.create_user(
            email="unverified@example.com",
            username="unverified_user",
            password="Password123!",
            is_verified=False,
        )
        token_obj = EmailVerificationToken.objects.create(
            user=unverified_user,
            token="test-verification-token-xyz",
            expires_at=timezone.now() + timedelta(hours=24),
        )

        url = reverse("users:verify_email")
        response = self.client.post(url, {"token": "test-verification-token-xyz"})
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertTrue(response.data["success"])

        unverified_user.refresh_from_db()
        self.assertTrue(unverified_user.is_verified)

    # --------------------------------------------------------------------------
    # 2. Consumer Login & Audit Telemetry
    # --------------------------------------------------------------------------
    def test_learner_login_success(self):
        """Verify valid credentials return JWT tokens and log success."""
        url = reverse("users:login")
        response = self.client.post(url, {"email": "learner@natively.com", "password": self.learner_password})
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertTrue(response.data["success"])
        self.assertIn("access", response.data["data"]["tokens"])
        self.assertIn("refresh", response.data["data"]["tokens"])

        # Check LoginAuditLog
        log = LoginAuditLog.objects.filter(email="learner@natively.com").latest("timestamp")
        self.assertEqual(log.status, "success")
        self.assertFalse(log.is_admin_login)

    def test_learner_login_invalid_password(self):
        """Verify wrong password fails and logs audit failure."""
        url = reverse("users:login")
        response = self.client.post(url, {"email": "learner@natively.com", "password": "WrongPassword"})
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)
        self.assertFalse(response.data["success"])

        log = LoginAuditLog.objects.filter(email="learner@natively.com").latest("timestamp")
        self.assertEqual(log.status, "failed")

    def test_suspended_user_login_blocked(self):
        """Verify suspended (is_active=False) accounts are blocked."""
        self.learner.is_active = False
        self.learner.save()

        url = reverse("users:login")
        response = self.client.post(url, {"email": "learner@natively.com", "password": self.learner_password})
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)
        self.assertEqual(response.data["error"]["code"], "ACCOUNT_INACTIVE")

    # --------------------------------------------------------------------------
    # 3. Dedicated Administrative Authentication & Security Isolation
    # --------------------------------------------------------------------------
    def test_admin_login_success_for_admin_role(self):
        """Verify administrative account successfully logs in via dedicated admin portal."""
        url = reverse("users:admin_login")
        response = self.client.post(url, {"email": "admin@natively.com", "password": self.admin_password})
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertTrue(response.data["success"])
        self.assertEqual(response.data["data"]["admin_user"]["role"], "admin")

        log = LoginAuditLog.objects.filter(email="admin@natively.com").latest("timestamp")
        self.assertEqual(log.status, "success")
        self.assertTrue(log.is_admin_login)

    def test_admin_login_strictly_blocks_normal_learner(self):
        """Verify a standard learner attempting to log into the admin portal receives 403 Forbidden."""
        url = reverse("users:admin_login")
        response = self.client.post(url, {"email": "learner@natively.com", "password": self.learner_password})
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)
        self.assertFalse(response.data["success"])
        self.assertEqual(response.data["error"]["code"], "FORBIDDEN_ADMIN_ACCESS")

        # Verify audit log captures unauthorized admin attempt
        log = LoginAuditLog.objects.filter(email="learner@natively.com", is_admin_login=True).latest("timestamp")
        self.assertEqual(log.status, "forbidden_role")

    # --------------------------------------------------------------------------
    # 4. Google OAuth Verification
    # --------------------------------------------------------------------------
    def test_google_oauth_login(self):
        """Verify Google OAuth creates verified account and links UserAuthProvider."""
        url = reverse("users:google_oauth")
        response = self.client.post(url, {"id_token": "mock-google-id-token-abc12345678"})
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertTrue(response.data["success"])
        self.assertIn("access", response.data["data"]["tokens"])

        # Verify provider linked
        self.assertTrue(UserAuthProvider.objects.filter(provider="google").exists())

    # --------------------------------------------------------------------------
    # 5. Password Recovery Workflow
    # --------------------------------------------------------------------------
    def test_password_recovery_full_flow(self):
        """Verify password reset request followed by password confirmation."""
        # 1. Request reset
        req_url = reverse("users:password_reset_request")
        response = self.client.post(req_url, {"email": "learner@natively.com"})
        self.assertEqual(response.status_code, status.HTTP_200_OK)

        reset_token = PasswordResetToken.objects.filter(user=self.learner, is_used=False).latest("created_at")

        # 2. Confirm reset
        confirm_url = reverse("users:password_reset_confirm")
        new_password = "BrandNewPassword123!"
        res_confirm = self.client.post(confirm_url, {
            "token": reset_token.token,
            "new_password": new_password,
            "new_password_confirm": new_password,
        })
        self.assertEqual(res_confirm.status_code, status.HTTP_200_OK)
        self.assertTrue(res_confirm.data["success"])

        # 3. Verify old password fails, new password succeeds
        self.client.logout()
        res_old = self.client.post(reverse("users:login"), {"email": "learner@natively.com", "password": self.learner_password})
        self.assertEqual(res_old.status_code, status.HTTP_401_UNAUTHORIZED)

        res_new = self.client.post(reverse("users:login"), {"email": "learner@natively.com", "password": new_password})
        self.assertEqual(res_new.status_code, status.HTTP_200_OK)

    # --------------------------------------------------------------------------
    # 6. Profile & Language Preferences
    # --------------------------------------------------------------------------
    def test_profile_and_language_preferences(self):
        """Verify profile updates and native/target language selection."""
        self.client.force_authenticate(user=self.learner)

        # GET Profile
        res_prof = self.client.get(reverse("users:user_profile"))
        self.assertEqual(res_prof.status_code, status.HTTP_200_OK)
        self.assertEqual(res_prof.data["data"]["profile"]["full_name"], "Aayush Shrestha")

        # PATCH Profile
        res_patch = self.client.patch(reverse("users:user_profile"), {
            "bio": "Studying Nepali literature.",
            "daily_study_goal_minutes": 30,
        })
        self.assertEqual(res_patch.status_code, status.HTTP_200_OK)
        self.assertEqual(res_patch.data["data"]["profile"]["daily_study_goal_minutes"], 30)

        # Set Native Language (English)
        res_lang_native = self.client.post(reverse("users:user_languages"), {
            "language_id": str(self.lang_en.id),
            "preference_type": "native",
            "proficiency_level": "native",
        })
        self.assertEqual(res_lang_native.status_code, status.HTTP_200_OK)

        # Set Target Learning Language (Nepali)
        res_lang_target = self.client.post(reverse("users:user_languages"), {
            "language_id": str(self.lang_ne.id),
            "preference_type": "target_learning",
            "proficiency_level": "beginner",
        })
        self.assertEqual(res_lang_target.status_code, status.HTTP_200_OK)

        # Verify preferences in database
        self.assertEqual(UserLanguagePreference.objects.filter(user=self.learner).count(), 2)

    # --------------------------------------------------------------------------
    # 7. Account Deletion (Soft Delete with 30-day grace period)
    # --------------------------------------------------------------------------
    def test_account_soft_delete(self):
        """Verify soft deletion sets is_deleted=True and is_active=False."""
        self.client.force_authenticate(user=self.learner)
        url = reverse("users:delete_account")
        response = self.client.post(url, {"password": self.learner_password})
        self.assertEqual(response.status_code, status.HTTP_200_OK)

        self.learner.refresh_from_db()
        self.assertTrue(self.learner.is_deleted)
        self.assertFalse(self.learner.is_active)
        self.assertIsNotNone(self.learner.deleted_at)

    # --------------------------------------------------------------------------
    # 8. Administrative Authorization & User Management
    # --------------------------------------------------------------------------
    def test_admin_api_independent_permission_enforcement(self):
        """Verify administrative API allows admin but rejects learners with 403."""
        list_url = reverse("users:admin_user_list")

        # Learner attempts to call admin API -> 403 Forbidden
        self.client.force_authenticate(user=self.learner)
        res_learner = self.client.get(list_url)
        self.assertEqual(res_learner.status_code, status.HTTP_403_FORBIDDEN)

        # Admin calls admin API -> 200 OK
        self.client.force_authenticate(user=self.admin_user)
        res_admin = self.client.get(list_url)
        self.assertEqual(res_admin.status_code, status.HTTP_200_OK)
        self.assertTrue(len(res_admin.data["data"]) >= 2)

    def test_admin_suspend_and_promote_user(self):
        """Verify admin can suspend a user and promote roles with audit log."""
        self.client.force_authenticate(user=self.admin_user)
        detail_url = reverse("users:admin_user_detail", kwargs={"user_id": self.learner.id})

        # Suspend user
        res_suspend = self.client.patch(detail_url, {"is_active": False}, format="json")
        self.assertEqual(res_suspend.status_code, status.HTTP_200_OK)
        self.learner.refresh_from_db()
        self.assertFalse(self.learner.is_active)

        # Promote to Contributor
        res_promote = self.client.patch(detail_url, {"role": "contributor"}, format="json")
        self.assertEqual(res_promote.status_code, status.HTTP_200_OK)
        self.learner.refresh_from_db()
        self.assertEqual(self.learner.role, "contributor")

        # Verify AdminAuditLog recorded
        self.assertTrue(AdminAuditLog.objects.filter(entity_id=str(self.learner.id)).exists())
