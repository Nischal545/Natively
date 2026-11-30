import uuid
from django.db import models
from django.utils import timezone
from apps.core.models import TimeStampedModel


class Advertiser(TimeStampedModel):
    """Business or individual sponsor funding advertising campaigns."""

    company_name = models.CharField(max_length=255)
    contact_name = models.CharField(max_length=255)
    contact_email = models.EmailField()
    contact_phone = models.CharField(max_length=50, blank=True, null=True)
    billing_address = models.TextField(blank=True, null=True)
    is_active = models.BooleanField(default=True)

    class Meta:
        db_table = "advertisers"
        ordering = ["company_name"]
        verbose_name = "Advertiser"
        verbose_name_plural = "Advertisers"

    def __str__(self):
        return f"{self.company_name} ({self.contact_email})"


class AdCampaign(TimeStampedModel):
    """Marketing campaign grouping creatives and budget windows."""

    advertiser = models.ForeignKey(Advertiser, on_delete=models.RESTRICT, related_name="campaigns")
    name = models.CharField(max_length=255)
    budget_total = models.DecimalField(max_digits=12, decimal_places=2, default=0.00)
    start_date = models.DateField()
    end_date = models.DateField()
    is_paused = models.BooleanField(default=False)

    class Meta:
        db_table = "ad_campaigns"
        ordering = ["-start_date"]
        constraints = [
            models.CheckConstraint(
                condition=models.Q(end_date__gte=models.F("start_date")),
                name="chk_campaign_dates",
            )
        ]
        verbose_name = "Ad Campaign"
        verbose_name_plural = "Ad Campaigns"

    def __str__(self):
        return f"{self.name} - {self.advertiser.company_name}"


class AdPlacement(models.Model):
    """Registered display slots across Web and Mobile interfaces."""

    PLATFORMS = [
        ("web", "Web Only"),
        ("mobile", "Mobile Only"),
        ("all", "All Platforms"),
    ]
    FORMATS = [
        ("image", "Static Image Banner"),
        ("video", "Video / Playback Creative"),
        ("text_banner", "Text-Based Editorial Banner"),
    ]

    id = models.CharField(
        max_length=50, primary_key=True, help_text="e.g. 'web_search_top', 'mobile_banner'"
    )
    name = models.CharField(max_length=100)
    platform = models.CharField(max_length=20, choices=PLATFORMS)
    supported_format = models.CharField(max_length=50, choices=FORMATS)
    max_playback_duration_seconds = models.PositiveIntegerField(default=30)
    is_active = models.BooleanField(default=True)

    class Meta:
        db_table = "ad_placements"
        ordering = ["id"]
        verbose_name = "Ad Placement"
        verbose_name_plural = "Ad Placements"

    def __str__(self):
        return f"{self.name} [{self.id}]"


class AdCreative(models.Model):
    """Creative media assets with explicit single-impression playback duration."""

    CREATIVE_TYPES = [
        ("image", "Image Banner"),
        ("video", "Video Creative"),
        ("html5", "HTML5 Interactive"),
    ]

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    campaign = models.ForeignKey(AdCampaign, on_delete=models.CASCADE, related_name="creatives")
    name = models.CharField(max_length=255)
    asset_file = models.FileField(upload_to="advertisements/", blank=True, null=True)
    asset_url = models.TextField(blank=True, default="")
    asset_type = models.CharField(max_length=20, choices=CREATIVE_TYPES)
    playback_duration_seconds = models.PositiveIntegerField(
        default=15,
        help_text="Exact duration in seconds for a single creative playback impression.",
    )
    click_destination_url = models.TextField()
    alt_text = models.CharField(max_length=255)
    is_approved = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = "ad_creatives"
        verbose_name = "Ad Creative"
        verbose_name_plural = "Ad Creatives"

    def __str__(self):
        return f"{self.name} ({self.playback_duration_seconds}s) [{self.asset_type}]"


class AdScheduleQuerySet(models.QuerySet):
    """Custom queryset providing the algorithmic dynamic queue generation."""

    def active_candidates(self, placement_id: str, language_code: str = None):
        """
        Dynamically generates active candidate creatives for a placement:
        1. Schedule status is 'scheduled' or 'running'
        2. Campaign is not paused
        3. Current timestamp falls within scheduled_start and scheduled_end
        4. Dayparting hours match current time
        5. Ordered strictly by priority descending (10 down to 1)
        """
        now = timezone.now()
        current_time = now.time()

        qs = self.select_related("creative", "campaign", "placement").filter(
            placement_id=placement_id,
            schedule_status__in=["scheduled", "running"],
            campaign__is_paused=False,
            scheduled_start__lte=now,
            scheduled_end__gt=now,
        )

        # Dayparting filter: if daily start/end configured
        qs = qs.filter(
            models.Q(daily_start_time__isnull=True)
            | models.Q(daily_start_time__lte=current_time, daily_end_time__gte=current_time)
        )

        return qs.order_by("-priority", "created_at")


class AdSchedule(TimeStampedModel):
    """Flight scheduling windows, dayparting, and priority rankings."""

    STATUS_CHOICES = [
        ("pending", "Pending"),
        ("scheduled", "Scheduled"),
        ("running", "Running"),
        ("completed", "Completed"),
        ("paused", "Paused"),
        ("expired", "Expired"),
    ]

    campaign = models.ForeignKey(AdCampaign, on_delete=models.CASCADE, related_name="schedules")
    creative = models.ForeignKey(AdCreative, on_delete=models.RESTRICT, related_name="schedules")
    placement = models.ForeignKey(AdPlacement, on_delete=models.RESTRICT, related_name="schedules")
    scheduled_start = models.DateTimeField(help_text="Start datetime of campaign flight window.")
    scheduled_end = models.DateTimeField(help_text="End datetime of campaign flight window.")
    priority = models.PositiveSmallIntegerField(
        default=5,
        help_text="Scheduling priority weight from 1 (lowest) to 10 (highest).",
    )
    daily_start_time = models.TimeField(blank=True, null=True, help_text="Optional dayparting start.")
    daily_end_time = models.TimeField(blank=True, null=True, help_text="Optional dayparting end.")
    target_languages = models.JSONField(blank=True, null=True, help_text="Optional targeting e.g. ['ne', 'en']")
    schedule_status = models.CharField(max_length=20, choices=STATUS_CHOICES, default="scheduled")
    notes = models.TextField(blank=True, null=True)

    objects = AdScheduleQuerySet.as_manager()

    class Meta:
        db_table = "ad_schedules"
        ordering = ["-priority", "scheduled_start"]
        constraints = [
            models.CheckConstraint(
                condition=models.Q(scheduled_end__gt=models.F("scheduled_start")),
                name="chk_schedule_window",
            ),
            models.CheckConstraint(
                condition=models.Q(priority__gte=1) & models.Q(priority__lte=10),
                name="chk_priority_range",
            ),
        ]
        verbose_name = "Ad Schedule"
        verbose_name_plural = "Ad Schedules"

    def __str__(self):
        return f"{self.creative.name} @ {self.placement.id} (Pri: {self.priority}) [{self.schedule_status}]"

    def refresh_computed_status(self):
        """Automatically synchronizes lifecycle status based on current time."""
        now = timezone.now()
        if self.schedule_status in ("paused", "pending"):
            return self.schedule_status

        if now >= self.scheduled_end:
            self.schedule_status = "completed"
        elif now >= self.scheduled_start:
            self.schedule_status = "running"
        else:
            self.schedule_status = "scheduled"

        self.save(update_fields=["schedule_status", "updated_at"])
        return self.schedule_status


class AdExecutionRecord(models.Model):
    """Audit log tracking served impressions, completed playback, user dismissals, and missed/failed deliveries."""

    EXECUTION_STATUSES = [
        ("served", "Impression Served"),
        ("completed_playback", "Completed Full Playback Duration"),
        ("user_dismissed", "Dismissed by User"),
        ("failed", "Failed Execution / Asset Load Error"),
        ("missed_schedule", "Missed Schedule Window"),
    ]

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    schedule = models.ForeignKey(AdSchedule, on_delete=models.CASCADE, related_name="executions")
    creative = models.ForeignKey(AdCreative, on_delete=models.CASCADE, related_name="executions")
    placement = models.ForeignKey(AdPlacement, on_delete=models.RESTRICT, related_name="executions")
    execution_timestamp = models.DateTimeField(auto_now_add=True, db_index=True)
    execution_status = models.CharField(max_length=30, choices=EXECUTION_STATUSES)
    actual_playback_seconds = models.PositiveIntegerField(
        default=0, help_text="Actual tracked playback duration on client device."
    )
    failure_reason = models.TextField(blank=True, null=True)
    client_platform = models.CharField(max_length=20, choices=[("web", "Web"), ("mobile", "Mobile")])
    session_id = models.CharField(max_length=64)

    class Meta:
        db_table = "ad_execution_records"
        ordering = ["-execution_timestamp"]
        verbose_name = "Ad Execution Record"
        verbose_name_plural = "Ad Execution Records"

    def __str__(self):
        return f"Execution {self.id} [{self.execution_status}] @ {self.execution_timestamp}"


class AdAnalyticsDaily(models.Model):
    """Daily aggregated performance rollups for rapid reporting."""

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    schedule = models.ForeignKey(AdSchedule, on_delete=models.CASCADE, related_name="daily_analytics")
    date = models.DateField(db_index=True)
    impressions_count = models.BigIntegerField(default=0)
    clicks_count = models.BigIntegerField(default=0)
    completions_count = models.BigIntegerField(default=0)
    failures_count = models.BigIntegerField(default=0)

    class Meta:
        db_table = "ad_analytics_daily"
        constraints = [
            models.UniqueConstraint(
                fields=["schedule", "date"],
                name="uq_schedule_daily_stat",
            )
        ]
        ordering = ["-date"]
        verbose_name = "Ad Analytics Daily"
        verbose_name_plural = "Ad Analytics Daily"

    def __str__(self):
        return f"{self.schedule} on {self.date}: {self.impressions_count} impr, {self.clicks_count} clicks"


class AdInquiry(TimeStampedModel):
    """Incoming advertising inquiry submitted via contact form or logged from email inquiries."""

    STATUS_CHOICES = [
        ("pending", "Pending Review"),
        ("reviewing", "Under Review"),
        ("contacted", "Contacted"),
        ("converted", "Converted to Campaign"),
        ("rejected", "Rejected / Declined"),
    ]

    SOURCE_CHOICES = [
        ("email_inquiry", "Email Inquiry"),
        ("website_form", "Website Form"),
        ("direct_outreach", "Direct Outreach"),
    ]

    advertiser_name = models.CharField(max_length=255)
    company_name = models.CharField(max_length=255, blank=True, null=True)
    contact_email = models.EmailField()
    contact_phone = models.CharField(max_length=50, blank=True, null=True)
    message = models.TextField()
    requested_budget = models.DecimalField(max_digits=12, decimal_places=2, null=True, blank=True)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default="pending")
    source = models.CharField(max_length=30, choices=SOURCE_CHOICES, default="email_inquiry")
    internal_notes = models.TextField(blank=True, null=True)
    follow_up_date = models.DateField(blank=True, null=True)

    class Meta:
        db_table = "ad_inquiries"
        ordering = ["-created_at"]
        verbose_name = "Ad Inquiry"
        verbose_name_plural = "Ad Inquiries"

    def __str__(self):
        return f"Inquiry from {self.advertiser_name} ({self.contact_email}) [{self.status}]"
