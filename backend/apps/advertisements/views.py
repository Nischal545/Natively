import logging
from datetime import timedelta
from django.db.models import Count, Sum, Q
from django.utils import timezone
from django.contrib.auth import get_user_model
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from rest_framework.parsers import MultiPartParser, FormParser, JSONParser

from apps.users.permissions import IsAdminUser, IsModeratorOrAdmin
from apps.users.models import UserReport
from apps.dictionary.models import (
    Language,
    SearchHistory,
    MissingWordLog,
    PipelineExecutionLog,
    LexicalEntry,
    UserLanguagePreference,
)
from .models import (
    Advertiser,
    AdCampaign,
    AdPlacement,
    AdCreative,
    AdSchedule,
    AdExecutionRecord,
    AdAnalyticsDaily,
    AdInquiry,
)
from .serializers import (
    AdvertiserSerializer,
    AdCampaignSerializer,
    AdPlacementSerializer,
    AdCreativeSerializer,
    AdScheduleSerializer,
    AdExecutionRecordSerializer,
    AdInquirySerializer,
)

logger = logging.getLogger(__name__)
User = get_user_model()


class AdminDashboardStatsView(APIView):
    """
    Aggregated operational statistics and health telemetry for the Admin Dashboard.
    Endpoint: GET /api/v1/admin/dashboard/stats/
    """

    permission_classes = [IsModeratorOrAdmin]

    def get(self, request):
        now = timezone.now()
        seven_days_ago = now - timedelta(days=7)
        thirty_days_ago = now - timedelta(days=30)
        twenty_four_hours_ago = now - timedelta(hours=24)

        # 1. User metrics
        total_users = User.objects.filter(is_deleted=False).count()
        active_users = User.objects.filter(is_deleted=False, is_active=True).count()
        new_users_7d = User.objects.filter(is_deleted=False, created_at__gte=seven_days_ago).count()
        new_users_30d = User.objects.filter(is_deleted=False, created_at__gte=thirty_days_ago).count()

        # 2. Language distribution
        native_lang_dist = list(
            UserLanguagePreference.objects.values("language__iso_639_1", "language__name")
            .annotate(count=Count("id"))
            .order_by("-count")[:5]
        )
        total_languages = Language.objects.filter(is_active=True).count()

        # 3. Search telemetry
        total_searches = SearchHistory.objects.count()
        searches_24h = SearchHistory.objects.filter(searched_at__gte=twenty_four_hours_ago).count()
        pending_missing_words = MissingWordLog.objects.filter(is_resolved=False).count()

        # 4. Advertisement pipeline
        # Auto-refresh active schedule statuses
        for sched in AdSchedule.objects.filter(schedule_status__in=["scheduled", "running"]):
            sched.refresh_computed_status()

        total_campaigns = AdCampaign.objects.count()
        active_campaigns = AdCampaign.objects.filter(is_paused=False).count()
        scheduled_ads = AdSchedule.objects.filter(schedule_status="scheduled").count()
        running_ads = AdSchedule.objects.filter(schedule_status="running").count()
        completed_ads = AdSchedule.objects.filter(schedule_status="completed").count()
        paused_ads = AdSchedule.objects.filter(schedule_status="paused").count()
        pending_inquiries = AdInquiry.objects.filter(status="pending").count()

        total_impressions = AdExecutionRecord.objects.filter(
            execution_status__in=["served", "completed_playback"]
        ).count()
        completed_playback_count = AdExecutionRecord.objects.filter(
            execution_status="completed_playback"
        ).count()
        failed_deliveries = AdExecutionRecord.objects.filter(
            execution_status__in=["failed", "missed_schedule"]
        ).count()

        # 5. Content pipeline health
        pipeline_runs_7d = PipelineExecutionLog.objects.filter(created_at__gte=seven_days_ago).count()
        pipeline_failures_7d = PipelineExecutionLog.objects.filter(
            created_at__gte=seven_days_ago, status="failed"
        ).count()
        unverified_entries = LexicalEntry.objects.filter(is_verified=False).count()
        pending_reports = UserReport.objects.filter(status="pending").count()

        # 6. Actionable notifications
        notifications = []
        if pending_inquiries > 0:
            notifications.append(
                {
                    "id": "inquiries",
                    "type": "warning",
                    "title": "Pending Advertising Inquiries",
                    "message": f"{pending_inquiries} advertiser inquiry record(s) need follow-up.",
                    "link": "/admin/inquiries",
                }
            )
        if pending_missing_words > 0:
            notifications.append(
                {
                    "id": "missing_words",
                    "type": "info",
                    "title": "Missing Word Ingestion Queue",
                    "message": f"{pending_missing_words} unmapped search term(s) queued for automated ingestion.",
                    "link": "/admin/content-monitoring",
                }
            )
        if unverified_entries > 0:
            notifications.append(
                {
                    "id": "unverified",
                    "type": "info",
                    "title": "Unverified AI Lexical Entries",
                    "message": f"{unverified_entries} AI-generated dictionary entry/entries awaiting 1-click verification.",
                    "link": "/admin/content-monitoring",
                }
            )
        if pending_reports > 0:
            notifications.append(
                {
                    "id": "reports",
                    "type": "warning",
                    "title": "Pending Content Reports",
                    "message": f"{pending_reports} community content correction report(s) need review.",
                    "link": "/admin/content-monitoring",
                }
            )

        data = {
            "users": {
                "total": total_users,
                "active": active_users,
                "new_7d": new_users_7d,
                "new_30d": new_users_30d,
            },
            "languages": {
                "total_supported": total_languages,
                "distribution": native_lang_dist,
            },
            "searches": {
                "total": total_searches,
                "searches_24h": searches_24h,
                "pending_missing_words": pending_missing_words,
            },
            "advertisements": {
                "total_campaigns": total_campaigns,
                "active_campaigns": active_campaigns,
                "scheduled_ads": scheduled_ads,
                "running_ads": running_ads,
                "completed_ads": completed_ads,
                "paused_ads": paused_ads,
                "pending_inquiries": pending_inquiries,
                "total_impressions": total_impressions,
                "completed_playbacks": completed_playback_count,
                "failed_deliveries": failed_deliveries,
            },
            "content_pipeline": {
                "runs_7d": pipeline_runs_7d,
                "failures_7d": pipeline_failures_7d,
                "unverified_entries": unverified_entries,
                "pending_reports": pending_reports,
            },
            "notifications": notifications,
        }

        return Response({"success": True, "data": data, "meta": None, "error": None})


# ============================================================================
# ADVERTISERS & CAMPAIGNS
# ============================================================================


class AdminAdvertiserListCreateView(APIView):
    """List and register advertisers."""

    permission_classes = [IsModeratorOrAdmin]

    def get(self, request):
        advertisers = Advertiser.objects.annotate(campaigns_count=Count("campaigns")).order_by("company_name")
        serializer = AdvertiserSerializer(advertisers, many=True)
        return Response({"success": True, "data": serializer.data, "meta": None, "error": None})

    def post(self, request):
        serializer = AdvertiserSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        instance = serializer.save()
        return Response(
            {"success": True, "data": AdvertiserSerializer(instance).data, "meta": None, "error": None},
            status=status.HTTP_201_CREATED,
        )


class AdminAdvertiserDetailView(APIView):
    """Retrieve, update, or soft-deactivate an advertiser."""

    permission_classes = [IsModeratorOrAdmin]

    def get(self, request, pk):
        advertiser = Advertiser.objects.filter(pk=pk).first()
        if not advertiser:
            return Response(
                {"success": False, "data": None, "error": {"code": "NOT_FOUND", "message": "Advertiser not found."}},
                status=status.HTTP_404_NOT_FOUND,
            )
        return Response({"success": True, "data": AdvertiserSerializer(advertiser).data})

    def patch(self, request, pk):
        advertiser = Advertiser.objects.filter(pk=pk).first()
        if not advertiser:
            return Response(
                {"success": False, "data": None, "error": {"code": "NOT_FOUND", "message": "Advertiser not found."}},
                status=status.HTTP_404_NOT_FOUND,
            )
        serializer = AdvertiserSerializer(advertiser, data=request.data, partial=True)
        serializer.is_valid(raise_exception=True)
        instance = serializer.save()
        return Response({"success": True, "data": AdvertiserSerializer(instance).data})

    def delete(self, request, pk):
        advertiser = Advertiser.objects.filter(pk=pk).first()
        if not advertiser:
            return Response(
                {"success": False, "data": None, "error": {"code": "NOT_FOUND", "message": "Advertiser not found."}},
                status=status.HTTP_404_NOT_FOUND,
            )
        advertiser.is_active = False
        advertiser.save(update_fields=["is_active", "updated_at"])
        return Response({"success": True, "data": {"message": "Advertiser deactivated successfully."}})


class AdminCampaignListCreateView(APIView):
    """List and create advertising campaigns."""

    permission_classes = [IsModeratorOrAdmin]

    def get(self, request):
        qs = (
            AdCampaign.objects.select_related("advertiser")
            .annotate(creatives_count=Count("creatives"), schedules_count=Count("schedules"))
            .order_by("-start_date")
        )
        advertiser_id = request.query_params.get("advertiser")
        if advertiser_id:
            qs = qs.filter(advertiser_id=advertiser_id)

        serializer = AdCampaignSerializer(qs, many=True)
        return Response({"success": True, "data": serializer.data, "meta": None, "error": None})

    def post(self, request):
        serializer = AdCampaignSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        instance = serializer.save()
        return Response(
            {"success": True, "data": AdCampaignSerializer(instance).data, "meta": None, "error": None},
            status=status.HTTP_201_CREATED,
        )


class AdminCampaignDetailView(APIView):
    """Retrieve, update, or toggle pause on a campaign."""

    permission_classes = [IsModeratorOrAdmin]

    def get(self, request, pk):
        campaign = AdCampaign.objects.filter(pk=pk).first()
        if not campaign:
            return Response(
                {"success": False, "data": None, "error": {"code": "NOT_FOUND", "message": "Campaign not found."}},
                status=status.HTTP_404_NOT_FOUND,
            )
        return Response({"success": True, "data": AdCampaignSerializer(campaign).data})

    def patch(self, request, pk):
        campaign = AdCampaign.objects.filter(pk=pk).first()
        if not campaign:
            return Response(
                {"success": False, "data": None, "error": {"code": "NOT_FOUND", "message": "Campaign not found."}},
                status=status.HTTP_404_NOT_FOUND,
            )
        serializer = AdCampaignSerializer(campaign, data=request.data, partial=True)
        serializer.is_valid(raise_exception=True)
        instance = serializer.save()
        return Response({"success": True, "data": AdCampaignSerializer(instance).data})

    def delete(self, request, pk):
        campaign = AdCampaign.objects.filter(pk=pk).first()
        if not campaign:
            return Response(
                {"success": False, "data": None, "error": {"code": "NOT_FOUND", "message": "Campaign not found."}},
                status=status.HTTP_404_NOT_FOUND,
            )
        campaign.is_paused = True
        campaign.save(update_fields=["is_paused", "updated_at"])
        return Response({"success": True, "data": {"message": "Campaign paused."}})


# ============================================================================
# PLACEMENTS & CREATIVES (With Playback Duration & Secure Media Storage)
# ============================================================================


class AdminPlacementListView(APIView):
    """List all registered display slots."""

    permission_classes = [IsModeratorOrAdmin]

    def get(self, request):
        placements = AdPlacement.objects.filter(is_active=True).order_by("id")
        serializer = AdPlacementSerializer(placements, many=True)
        return Response({"success": True, "data": serializer.data, "meta": None, "error": None})

    def post(self, request):
        serializer = AdPlacementSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        instance = serializer.save()
        return Response(
            {"success": True, "data": AdPlacementSerializer(instance).data, "meta": None, "error": None},
            status=status.HTTP_201_CREATED,
        )


class AdminCreativeListCreateView(APIView):
    """
    List and upload creative assets.
    Supports multipart media file upload with format and size validation.
    Stores files in media storage rather than Postgres.
    """

    permission_classes = [IsModeratorOrAdmin]
    parser_classes = [MultiPartParser, FormParser, JSONParser]

    def get(self, request):
        qs = AdCreative.objects.select_related("campaign", "campaign__advertiser").order_by("-created_at")
        campaign_id = request.query_params.get("campaign")
        if campaign_id:
            qs = qs.filter(campaign_id=campaign_id)
        asset_type = request.query_params.get("asset_type")
        if asset_type:
            qs = qs.filter(asset_type=asset_type)

        serializer = AdCreativeSerializer(qs, many=True, context={"request": request})
        return Response({"success": True, "data": serializer.data, "meta": None, "error": None})

    def post(self, request):
        serializer = AdCreativeSerializer(data=request.data, context={"request": request})
        serializer.is_valid(raise_exception=True)
        instance = serializer.save()
        return Response(
            {"success": True, "data": AdCreativeSerializer(instance, context={"request": request}).data},
            status=status.HTTP_201_CREATED,
        )


class AdminCreativeDetailView(APIView):
    """Retrieve, update, or toggle approval for a creative."""

    permission_classes = [IsModeratorOrAdmin]
    parser_classes = [MultiPartParser, FormParser, JSONParser]

    def get(self, request, pk):
        creative = AdCreative.objects.filter(pk=pk).first()
        if not creative:
            return Response(
                {"success": False, "data": None, "error": {"code": "NOT_FOUND", "message": "Creative not found."}},
                status=status.HTTP_404_NOT_FOUND,
            )
        return Response(
            {"success": True, "data": AdCreativeSerializer(creative, context={"request": request}).data}
        )

    def patch(self, request, pk):
        creative = AdCreative.objects.filter(pk=pk).first()
        if not creative:
            return Response(
                {"success": False, "data": None, "error": {"code": "NOT_FOUND", "message": "Creative not found."}},
                status=status.HTTP_404_NOT_FOUND,
            )
        serializer = AdCreativeSerializer(
            creative, data=request.data, partial=True, context={"request": request}
        )
        serializer.is_valid(raise_exception=True)
        instance = serializer.save()
        return Response(
            {"success": True, "data": AdCreativeSerializer(instance, context={"request": request}).data}
        )

    def delete(self, request, pk):
        creative = AdCreative.objects.filter(pk=pk).first()
        if not creative:
            return Response(
                {"success": False, "data": None, "error": {"code": "NOT_FOUND", "message": "Creative not found."}},
                status=status.HTTP_404_NOT_FOUND,
            )
        creative.delete()
        return Response({"success": True, "data": {"message": "Creative asset deleted successfully."}})


# ============================================================================
# AD EXECUTION QUEUE & SCHEDULING (Algorithmic Queue & Control)
# ============================================================================


class AdminExecutionQueueView(APIView):
    """
    Central Ad Execution Queue returning dynamically ordered candidate ads:
    1. Filtered by placement slot (or all active placements)
    2. Verified campaign is not paused
    3. Current timestamp falls within scheduled flight window
    4. Dayparting hours match
    5. Ordered strictly by priority descending (10 down to 1)
    """

    permission_classes = [IsModeratorOrAdmin]

    def get(self, request):
        placement_id = request.query_params.get("placement")
        now = timezone.now()
        current_time = now.time()

        # Synchronize lifecycle status for all active schedules
        active_schedules = AdSchedule.objects.filter(schedule_status__in=["scheduled", "running", "paused"])
        for s in active_schedules:
            s.refresh_computed_status()

        qs = (
            AdSchedule.objects.select_related("creative", "campaign", "campaign__advertiser", "placement")
            .filter(
                schedule_status__in=["scheduled", "running"],
                campaign__is_paused=False,
                scheduled_start__lte=now,
                scheduled_end__gt=now,
            )
            .filter(
                Q(daily_start_time__isnull=True)
                | Q(daily_start_time__lte=current_time, daily_end_time__gte=current_time)
            )
        )

        if placement_id:
            qs = qs.filter(placement_id=placement_id)

        # Order strictly by priority descending (10 down to 1), then created_at
        qs = qs.order_by("-priority", "created_at")

        serializer = AdScheduleSerializer(qs, many=True, context={"request": request})
        return Response(
            {
                "success": True,
                "data": {
                    "count": qs.count(),
                    "timestamp": now.isoformat(),
                    "queue": serializer.data,
                },
                "meta": None,
                "error": None,
            }
        )


class AdminScheduleListCreateView(APIView):
    """Comprehensive flight schedule management with multi-criteria filtering."""

    permission_classes = [IsModeratorOrAdmin]

    def get(self, request):
        # Refresh statuses before returning
        for s in AdSchedule.objects.filter(schedule_status__in=["scheduled", "running"]):
            s.refresh_computed_status()

        qs = (
            AdSchedule.objects.select_related("creative", "campaign", "campaign__advertiser", "placement")
            .order_by("-priority", "-created_at")
        )

        status_filter = request.query_params.get("status")
        if status_filter:
            qs = qs.filter(schedule_status=status_filter)

        placement_filter = request.query_params.get("placement")
        if placement_filter:
            qs = qs.filter(placement_id=placement_filter)

        campaign_filter = request.query_params.get("campaign")
        if campaign_filter:
            qs = qs.filter(campaign_id=campaign_filter)

        serializer = AdScheduleSerializer(qs, many=True, context={"request": request})
        return Response({"success": True, "data": serializer.data, "meta": None, "error": None})

    def post(self, request):
        serializer = AdScheduleSerializer(data=request.data, context={"request": request})
        serializer.is_valid(raise_exception=True)
        instance = serializer.save()
        instance.refresh_computed_status()
        return Response(
            {"success": True, "data": AdScheduleSerializer(instance, context={"request": request}).data},
            status=status.HTTP_201_CREATED,
        )


class AdminScheduleDetailView(APIView):
    """Retrieve, update, or delete a flight schedule."""

    permission_classes = [IsModeratorOrAdmin]

    def get(self, request, pk):
        schedule = AdSchedule.objects.filter(pk=pk).first()
        if not schedule:
            return Response(
                {"success": False, "data": None, "error": {"code": "NOT_FOUND", "message": "Schedule not found."}},
                status=status.HTTP_404_NOT_FOUND,
            )
        schedule.refresh_computed_status()
        return Response(
            {"success": True, "data": AdScheduleSerializer(schedule, context={"request": request}).data}
        )

    def patch(self, request, pk):
        schedule = AdSchedule.objects.filter(pk=pk).first()
        if not schedule:
            return Response(
                {"success": False, "data": None, "error": {"code": "NOT_FOUND", "message": "Schedule not found."}},
                status=status.HTTP_404_NOT_FOUND,
            )
        serializer = AdScheduleSerializer(
            schedule, data=request.data, partial=True, context={"request": request}
        )
        serializer.is_valid(raise_exception=True)
        instance = serializer.save()
        instance.refresh_computed_status()
        return Response(
            {"success": True, "data": AdScheduleSerializer(instance, context={"request": request}).data}
        )

    def delete(self, request, pk):
        schedule = AdSchedule.objects.filter(pk=pk).first()
        if not schedule:
            return Response(
                {"success": False, "data": None, "error": {"code": "NOT_FOUND", "message": "Schedule not found."}},
                status=status.HTTP_404_NOT_FOUND,
            )
        schedule.delete()
        return Response({"success": True, "data": {"message": "Schedule deleted successfully."}})


class AdminSchedulePauseView(APIView):
    """Pause an active or scheduled advertisement flight."""

    permission_classes = [IsModeratorOrAdmin]

    def post(self, request, pk):
        schedule = AdSchedule.objects.filter(pk=pk).first()
        if not schedule:
            return Response(
                {"success": False, "data": None, "error": {"code": "NOT_FOUND", "message": "Schedule not found."}},
                status=status.HTTP_404_NOT_FOUND,
            )
        schedule.schedule_status = "paused"
        schedule.save(update_fields=["schedule_status", "updated_at"])
        return Response(
            {
                "success": True,
                "data": {
                    "message": f"Schedule '{schedule.creative.name}' paused successfully.",
                    "schedule_status": "paused",
                },
            }
        )


class AdminScheduleResumeView(APIView):
    """Resume a paused advertisement flight."""

    permission_classes = [IsModeratorOrAdmin]

    def post(self, request, pk):
        schedule = AdSchedule.objects.filter(pk=pk).first()
        if not schedule:
            return Response(
                {"success": False, "data": None, "error": {"code": "NOT_FOUND", "message": "Schedule not found."}},
                status=status.HTTP_404_NOT_FOUND,
            )
        # Reset to scheduled then refresh computed status
        schedule.schedule_status = "scheduled"
        schedule.save(update_fields=["schedule_status", "updated_at"])
        new_status = schedule.refresh_computed_status()
        return Response(
            {
                "success": True,
                "data": {
                    "message": f"Schedule '{schedule.creative.name}' resumed successfully.",
                    "schedule_status": new_status,
                },
            }
        )


class AdminScheduleRescheduleView(APIView):
    """Reschedule start and end flight window datetimes."""

    permission_classes = [IsModeratorOrAdmin]

    def post(self, request, pk):
        schedule = AdSchedule.objects.filter(pk=pk).first()
        if not schedule:
            return Response(
                {"success": False, "data": None, "error": {"code": "NOT_FOUND", "message": "Schedule not found."}},
                status=status.HTTP_404_NOT_FOUND,
            )
        scheduled_start = request.data.get("scheduled_start")
        scheduled_end = request.data.get("scheduled_end")
        priority = request.data.get("priority")

        data_to_update = {}
        if scheduled_start:
            data_to_update["scheduled_start"] = scheduled_start
        if scheduled_end:
            data_to_update["scheduled_end"] = scheduled_end
        if priority is not None:
            data_to_update["priority"] = priority

        serializer = AdScheduleSerializer(schedule, data=data_to_update, partial=True)
        serializer.is_valid(raise_exception=True)
        instance = serializer.save()
        instance.refresh_computed_status()

        return Response(
            {
                "success": True,
                "data": {
                    "message": "Flight window rescheduled successfully.",
                    "schedule": AdScheduleSerializer(instance).data,
                },
            }
        )


class AdminExecutionRecordListView(APIView):
    """Audit log of actual served ad impressions, playback durations, and missed/failed deliveries."""

    permission_classes = [IsModeratorOrAdmin]

    def get(self, request):
        qs = AdExecutionRecord.objects.select_related("schedule", "creative", "placement").order_by(
            "-execution_timestamp"
        )

        schedule_id = request.query_params.get("schedule")
        if schedule_id:
            qs = qs.filter(schedule_id=schedule_id)

        status_filter = request.query_params.get("status")
        if status_filter:
            qs = qs.filter(execution_status=status_filter)

        limit = min(int(request.query_params.get("limit", 100)), 200)
        serializer = AdExecutionRecordSerializer(qs[:limit], many=True)
        return Response({"success": True, "data": serializer.data, "meta": {"count": qs.count()}})


# ============================================================================
# ADVERTISEMENT REQUEST MANAGEMENT (Inquiries & Notes)
# ============================================================================


class AdminInquiryListCreateView(APIView):
    """Manage incoming advertiser inquiries."""

    permission_classes = [IsModeratorOrAdmin]

    def get(self, request):
        qs = AdInquiry.objects.all().order_by("-created_at")
        status_filter = request.query_params.get("status")
        if status_filter:
            qs = qs.filter(status=status_filter)

        serializer = AdInquirySerializer(qs, many=True)
        return Response({"success": True, "data": serializer.data, "meta": None, "error": None})

    def post(self, request):
        serializer = AdInquirySerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        instance = serializer.save()
        return Response(
            {"success": True, "data": AdInquirySerializer(instance).data, "meta": None, "error": None},
            status=status.HTTP_201_CREATED,
        )


class AdminInquiryDetailView(APIView):
    """Retrieve or update an advertising inquiry status, notes, and follow-up."""

    permission_classes = [IsModeratorOrAdmin]

    def get(self, request, pk):
        inquiry = AdInquiry.objects.filter(pk=pk).first()
        if not inquiry:
            return Response(
                {"success": False, "data": None, "error": {"code": "NOT_FOUND", "message": "Inquiry not found."}},
                status=status.HTTP_404_NOT_FOUND,
            )
        return Response({"success": True, "data": AdInquirySerializer(inquiry).data})

    def patch(self, request, pk):
        inquiry = AdInquiry.objects.filter(pk=pk).first()
        if not inquiry:
            return Response(
                {"success": False, "data": None, "error": {"code": "NOT_FOUND", "message": "Inquiry not found."}},
                status=status.HTTP_404_NOT_FOUND,
            )
        serializer = AdInquirySerializer(inquiry, data=request.data, partial=True)
        serializer.is_valid(raise_exception=True)
        instance = serializer.save()
        return Response({"success": True, "data": AdInquirySerializer(instance).data})

    def delete(self, request, pk):
        inquiry = AdInquiry.objects.filter(pk=pk).first()
        if not inquiry:
            return Response(
                {"success": False, "data": None, "error": {"code": "NOT_FOUND", "message": "Inquiry not found."}},
                status=status.HTTP_404_NOT_FOUND,
            )
        inquiry.delete()
        return Response({"success": True, "data": {"message": "Inquiry deleted successfully."}})


# ============================================================================
# AD ANALYTICS
# ============================================================================


class AdminAdAnalyticsView(APIView):
    """Aggregate advertisement performance KPIs (Impressions, Clicks, CTR, Playback Completions)."""

    permission_classes = [IsModeratorOrAdmin]

    def get(self, request):
        now = timezone.now()
        thirty_days_ago = now - timedelta(days=30)

        # Query daily rollups
        rollups = AdAnalyticsDaily.objects.filter(date__gte=thirty_days_ago.date()).order_by("date")
        total_impressions = rollups.aggregate(total=Sum("impressions_count"))["total"] or 0
        total_clicks = rollups.aggregate(total=Sum("clicks_count"))["total"] or 0
        total_completions = rollups.aggregate(total=Sum("completions_count"))["total"] or 0
        total_failures = rollups.aggregate(total=Sum("failures_count"))["total"] or 0

        # Also aggregate directly from AdExecutionRecord if rollups are fresh
        record_impressions = AdExecutionRecord.objects.filter(
            execution_status__in=["served", "completed_playback"]
        ).count()
        record_completions = AdExecutionRecord.objects.filter(
            execution_status="completed_playback"
        ).count()
        record_failures = AdExecutionRecord.objects.filter(
            execution_status__in=["failed", "missed_schedule"]
        ).count()

        display_impressions = max(total_impressions, record_impressions)
        display_completions = max(total_completions, record_completions)
        display_failures = max(total_failures, record_failures)

        ctr = round((total_clicks / display_impressions * 100), 2) if display_impressions > 0 else 0.0
        completion_rate = (
            round((display_completions / display_impressions * 100), 2) if display_impressions > 0 else 0.0
        )

        # Placements breakdown
        placement_stats = list(
            AdExecutionRecord.objects.values("placement_id", "placement__name")
            .annotate(impressions=Count("id"))
            .order_by("-impressions")
        )

        data = {
            "summary": {
                "total_impressions": display_impressions,
                "total_clicks": total_clicks,
                "ctr_percentage": ctr,
                "playback_completions": display_completions,
                "completion_rate_percentage": completion_rate,
                "failures_count": display_failures,
            },
            "placement_breakdown": placement_stats,
            "period_days": 30,
        }

        return Response({"success": True, "data": data, "meta": None, "error": None})
