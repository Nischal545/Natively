import uuid
from django.db import models
from django.conf import settings


class TimeStampedModel(models.Model):
    """Abstract base model providing UUID primary keys and timestamps."""

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    created_at = models.DateTimeField(auto_now_add=True, db_index=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        abstract = True


class SystemSetting(models.Model):
    """Global database-backed application settings (e.g. advertising contact email)."""

    DATA_TYPES = [
        ("string", "String"),
        ("int", "Integer"),
        ("boolean", "Boolean"),
        ("json", "JSON"),
    ]

    key = models.CharField(max_length=100, primary_key=True)
    value = models.TextField()
    data_type = models.CharField(max_length=20, choices=DATA_TYPES, default="string")
    is_public = models.BooleanField(
        default=False,
        help_text="If True, safe to expose via unauthenticated /api/v1/config/public/",
    )
    description = models.TextField(blank=True, null=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = "system_settings"
        verbose_name = "System Setting"
        verbose_name_plural = "System Settings"

    def __str__(self):
        return f"{self.key} = {self.value}"


class AdminAuditLog(models.Model):
    """Immutable audit trail for all administrative and operational modifications."""

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        related_name="audit_logs",
    )
    action = models.CharField(max_length=100)
    entity_name = models.CharField(max_length=100)
    entity_id = models.CharField(max_length=100)
    diff_payload = models.JSONField(blank=True, null=True)
    ip_address = models.GenericIPAddressField(blank=True, null=True)
    performed_at = models.DateTimeField(auto_now_add=True, db_index=True)

    class Meta:
        db_table = "admin_audit_logs"
        ordering = ["-performed_at"]
        verbose_name = "Admin Audit Log"
        verbose_name_plural = "Admin Audit Logs"

    def __str__(self):
        return f"[{self.performed_at}] {self.user} - {self.action} on {self.entity_name}:{self.entity_id}"
