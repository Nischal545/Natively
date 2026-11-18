from rest_framework import serializers
from django.contrib.auth import get_user_model, authenticate
from django.contrib.auth.password_validation import validate_password
from .models import UserProfile, EmailVerificationToken, PasswordResetToken, LoginAuditLog
from apps.dictionary.models import Language, UserLanguagePreference

User = get_user_model()


class UserRegistrationSerializer(serializers.ModelSerializer):
    """Serializer for public consumer registration."""

    password = serializers.CharField(write_only=True, required=True, validators=[validate_password])
    password_confirm = serializers.CharField(write_only=True, required=True)

    class Meta:
        model = User
        fields = ["email", "username", "password", "password_confirm"]

    def validate(self, attrs):
        if attrs["password"] != attrs["password_confirm"]:
            raise serializers.ValidationError({"password_confirm": "Passwords do not match."})
        return attrs

    def create(self, validated_data):
        validated_data.pop("password_confirm")
        user = User.objects.create_user(
            email=validated_data["email"],
            username=validated_data["username"],
            password=validated_data["password"],
            role="learner",
            is_verified=False,  # Requires email confirmation
        )
        UserProfile.objects.create(user=user)
        return user


class UserLoginSerializer(serializers.Serializer):
    """Consumer login with email and password."""

    email = serializers.EmailField(required=True)
    password = serializers.CharField(write_only=True, required=True)


class AdminLoginSerializer(serializers.Serializer):
    """Dedicated administrative login serializer enforcing staff and admin role checks."""

    email = serializers.EmailField(required=True)
    password = serializers.CharField(write_only=True, required=True)


class GoogleOAuthSerializer(serializers.Serializer):
    """Google OAuth ID token verification serializer."""

    id_token = serializers.CharField(required=True)


class EmailVerificationSerializer(serializers.Serializer):
    """Email verification token submission."""

    token = serializers.CharField(required=True)


class PasswordResetRequestSerializer(serializers.Serializer):
    """Initiates password reset workflow by sending token."""

    email = serializers.EmailField(required=True)


class PasswordResetConfirmSerializer(serializers.Serializer):
    """Sets new password using verified recovery token."""

    token = serializers.CharField(required=True)
    new_password = serializers.CharField(write_only=True, required=True, validators=[validate_password])
    new_password_confirm = serializers.CharField(write_only=True, required=True)

    def validate(self, attrs):
        if attrs["new_password"] != attrs["new_password_confirm"]:
            raise serializers.ValidationError({"new_password_confirm": "Passwords do not match."})
        return attrs


class ChangePasswordSerializer(serializers.Serializer):
    """Authenticated password update serializer."""

    old_password = serializers.CharField(write_only=True, required=True)
    new_password = serializers.CharField(write_only=True, required=True, validators=[validate_password])
    new_password_confirm = serializers.CharField(write_only=True, required=True)

    def validate(self, attrs):
        if attrs["new_password"] != attrs["new_password_confirm"]:
            raise serializers.ValidationError({"new_password_confirm": "Passwords do not match."})
        return attrs


class UserProfileSerializer(serializers.ModelSerializer):
    """Profile detail and update serializer."""

    class Meta:
        model = UserProfile
        fields = [
            "full_name",
            "avatar_url",
            "bio",
            "daily_study_goal_minutes",
            "streak_count",
            "longest_streak",
            "last_active_at",
        ]
        read_only_fields = ["streak_count", "longest_streak", "last_active_at"]


class UserLanguagePreferenceSerializer(serializers.ModelSerializer):
    """User language preference serialization with language metadata."""

    language_name = serializers.CharField(source="language.name", read_only=True)
    language_native_name = serializers.CharField(source="language.native_name", read_only=True)
    language_code = serializers.CharField(source="language.iso_639_1", read_only=True)

    class Meta:
        model = UserLanguagePreference
        fields = [
            "id",
            "language",
            "language_code",
            "language_name",
            "language_native_name",
            "preference_type",
            "proficiency_level",
            "created_at",
        ]
        read_only_fields = ["id", "created_at"]


class UserDetailSerializer(serializers.ModelSerializer):
    """Complete authenticated user profile serialization."""

    profile = UserProfileSerializer(read_only=True)
    language_preferences = UserLanguagePreferenceSerializer(many=True, read_only=True)

    class Meta:
        model = User
        fields = [
            "id",
            "email",
            "username",
            "role",
            "is_verified",
            "is_active",
            "created_at",
            "profile",
            "language_preferences",
        ]
        read_only_fields = ["id", "email", "username", "role", "is_verified", "is_active", "created_at"]


class AdminUserManagementSerializer(serializers.ModelSerializer):
    """Administrative user management serializer for listing and updating roles/status."""

    profile = UserProfileSerializer(read_only=True)

    class Meta:
        model = User
        fields = [
            "id",
            "email",
            "username",
            "role",
            "is_staff",
            "is_active",
            "is_verified",
            "is_deleted",
            "created_at",
            "profile",
        ]
        read_only_fields = ["id", "email", "created_at"]


class LoginAuditLogSerializer(serializers.ModelSerializer):
    """Audit log inspection serializer for administrators."""

    class Meta:
        model = LoginAuditLog
        fields = "__all__"
