from django.urls import path
from rest_framework_simplejwt.views import TokenRefreshView
from .views import (
    RegisterView,
    VerifyEmailView,
    LoginView,
    AdminLoginView,
    GoogleOAuthView,
    PasswordResetRequestView,
    PasswordResetConfirmView,
    LogoutView,
    UserProfileView,
    UserLanguagePreferenceView,
    ChangePasswordView,
    DeleteAccountView,
    AdminUserListView,
    AdminUserDetailView,
    AdminAuditLogsView,
)

app_name = "users"

urlpatterns = [
    # Consumer Authentication Routes
    path("auth/register/", RegisterView.as_view(), name="register"),
    path("auth/verify-email/", VerifyEmailView.as_view(), name="verify_email"),
    path("auth/login/", LoginView.as_view(), name="login"),
    path("auth/google/", GoogleOAuthView.as_view(), name="google_oauth"),
    path("auth/password-reset-request/", PasswordResetRequestView.as_view(), name="password_reset_request"),
    path("auth/password-reset-confirm/", PasswordResetConfirmView.as_view(), name="password_reset_confirm"),
    path("auth/logout/", LogoutView.as_view(), name="logout"),
    path("auth/token/refresh/", TokenRefreshView.as_view(), name="token_refresh"),
    # Profile & Preference Routes
    path("auth/profile/", UserProfileView.as_view(), name="user_profile"),
    path("auth/languages/", UserLanguagePreferenceView.as_view(), name="user_languages"),
    path("auth/languages/<uuid:language_id>/", UserLanguagePreferenceView.as_view(), name="user_language_delete"),
    path("auth/change-password/", ChangePasswordView.as_view(), name="change_password"),
    path("auth/delete-account/", DeleteAccountView.as_view(), name="delete_account"),
    # Dedicated Administrative Routes
    path("auth/admin/login/", AdminLoginView.as_view(), name="admin_login"),
    path("admin/users/", AdminUserListView.as_view(), name="admin_user_list"),
    path("admin/users/<uuid:user_id>/", AdminUserDetailView.as_view(), name="admin_user_detail"),
    path("admin/audit-logs/", AdminAuditLogsView.as_view(), name="admin_audit_logs"),
]
