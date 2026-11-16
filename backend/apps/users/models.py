import uuid
from django.db import models
from django.contrib.auth.models import AbstractBaseUser, PermissionsMixin, BaseUserManager
from apps.core.models import TimeStampedModel


class UserManager(BaseUserManager):
    """Custom user manager supporting email-based authentication."""

    def create_user(self, email, username, password=None, **extra_fields):
        if not email:
            raise ValueError("The Email field must be set.")
        if not username:
            raise ValueError("The Username field must be set.")

        email = self.normalize_email(email)
        extra_fields.setdefault("is_active", True)
        user = self.model(email=email, username=username, **extra_fields)
        if password:
            user.set_password(password)
        else:
            user.set_unusable_password()
        user.save(using=self._db)
        return user

    def create_superuser(self, email, username, password=None, **extra_fields):
        extra_fields.setdefault("is_staff", True)
        extra_fields.setdefault("is_superuser", True)
        extra_fields.setdefault("role", "superuser")
        extra_fields.setdefault("is_verified", True)

        if extra_fields.get("is_staff") is not True:
            raise ValueError("Superuser must have is_staff=True.")
        if extra_fields.get("is_superuser") is not True:
            raise ValueError("Superuser must have is_superuser=True.")

        return self.create_user(email, username, password, **extra_fields)


class User(AbstractBaseUser, PermissionsMixin):
    """Custom user model for Natively."""

    ROLE_CHOICES = [
        ("learner", "Learner"),
        ("contributor", "Contributor"),
        ("moderator", "Moderator"),
        ("admin", "Admin"),
        ("superuser", "Superuser"),
    ]

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    email = models.EmailField(unique=True, db_index=True)
    username = models.CharField(max_length=150, unique=True, db_index=True)
    role = models.CharField(max_length=50, choices=ROLE_CHOICES, default="learner")
    is_active = models.BooleanField(default=True)
    is_staff = models.BooleanField(default=False)
    is_verified = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True, db_index=True)
    updated_at = models.DateTimeField(auto_now=True)

    objects = UserManager()

    USERNAME_FIELD = "email"
    REQUIRED_FIELDS = ["username"]

    class Meta:
        db_table = "users"
        verbose_name = "User"
        verbose_name_plural = "Users"

    def __str__(self):
        return f"{self.username} ({self.email}) [{self.role}]"

    def save(self, *args, **kwargs):
        # Automatically align is_staff if role is admin or superuser
        if self.role in ("admin", "superuser"):
            self.is_staff = True
        super().save(*args, **kwargs)


class UserProfile(TimeStampedModel):
    """Extended user profile tracking gamified learning stats and goals."""

    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name="profile")
    full_name = models.CharField(max_length=150, blank=True, null=True)
    avatar_url = models.TextField(blank=True, null=True)
    bio = models.TextField(blank=True, null=True)
    daily_study_goal_minutes = models.PositiveIntegerField(default=15)
    streak_count = models.PositiveIntegerField(default=0)
    longest_streak = models.PositiveIntegerField(default=0)
    last_active_at = models.DateTimeField(blank=True, null=True)

    class Meta:
        db_table = "user_profiles"
        verbose_name = "User Profile"
        verbose_name_plural = "User Profiles"

    def __str__(self):
        return f"Profile of {self.user.username}"


class UserAuthProvider(models.Model):
    """Third-party OAuth providers linked to user accounts."""

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name="auth_providers")
    provider = models.CharField(
        max_length=50,
        choices=[("google", "Google"), ("apple", "Apple"), ("email", "Email")],
    )
    provider_user_id = models.CharField(max_length=255)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = "user_auth_providers"
        constraints = [
            models.UniqueConstraint(
                fields=["provider", "provider_user_id"], name="uq_user_provider"
            )
        ]
        verbose_name = "User Auth Provider"
        verbose_name_plural = "User Auth Providers"

    def __str__(self):
        return f"{self.user.username} via {self.provider}"


class UserReport(TimeStampedModel):
    """Community flags and reports on definitions, offensive content, or issues."""

    REPORT_TYPES = [
        ("lexical_error", "Lexical Error"),
        ("offensive_content", "Offensive Content"),
        ("ad_issue", "Advertisement Issue"),
        ("bug", "Software Bug"),
    ]
    STATUS_CHOICES = [
        ("pending", "Pending"),
        ("investigating", "Investigating"),
        ("resolved", "Resolved"),
        ("dismissed", "Dismissed"),
    ]

    reporter = models.ForeignKey(
        User, on_delete=models.SET_NULL, null=True, blank=True, related_name="submitted_reports"
    )
    report_type = models.CharField(max_length=50, choices=REPORT_TYPES)
    target_entity_type = models.CharField(max_length=50)
    target_entity_id = models.UUIDField()
    description = models.TextField()
    status = models.CharField(max_length=30, choices=STATUS_CHOICES, default="pending")
    reviewed_by = models.ForeignKey(
        User, on_delete=models.SET_NULL, null=True, blank=True, related_name="reviewed_reports"
    )
    resolved_at = models.DateTimeField(blank=True, null=True)

    class Meta:
        db_table = "user_reports"
        ordering = ["-created_at"]
        verbose_name = "User Report"
        verbose_name_plural = "User Reports"

    def __str__(self):
        return f"Report {self.id} [{self.report_type}] - {self.status}"
