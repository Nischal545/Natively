from django.test import TestCase
from django.db import IntegrityError
from django.utils import timezone
from datetime import timedelta
from apps.advertisements.models import (
    Advertiser,
    AdCampaign,
    AdPlacement,
    AdCreative,
    AdSchedule,
    AdExecutionRecord,
)


class AdvertisementEngineTests(TestCase):
    def setUp(self):
        self.advertiser = Advertiser.objects.create(
            company_name="Himalayan Publishing House",
            contact_name="Aarav Sharma",
            contact_email="aarav@himalayanbooks.com",
        )
        self.campaign = AdCampaign.objects.create(
            advertiser=self.advertiser,
            name="Autumn Literature Festival 2026",
            start_date=timezone.now().date(),
            end_date=(timezone.now() + timedelta(days=30)).date(),
        )
        self.placement = AdPlacement.objects.create(
            id="web_search_top",
            name="Web Search Top Banner",
            platform="web",
            supported_format="image",
            max_playback_duration_seconds=15,
        )
        self.creative_high = AdCreative.objects.create(
            campaign=self.campaign,
            name="Book Fair VIP Banner",
            asset_url="https://assets.natively.com/ads/book_fair_vip.png",
            asset_type="image",
            playback_duration_seconds=15,  # Explicit playback duration in seconds!
            click_destination_url="https://himalayanbooks.com/vip",
            alt_text="Himalayan Literature Festival VIP Tickets",
            is_approved=True,
        )
        self.creative_low = AdCreative.objects.create(
            campaign=self.campaign,
            name="General Book Fair Banner",
            asset_url="https://assets.natively.com/ads/book_fair_gen.png",
            asset_type="image",
            playback_duration_seconds=10,
            click_destination_url="https://himalayanbooks.com",
            alt_text="Himalayan Literature Festival 2026",
            is_approved=True,
        )

    def test_creative_stores_playback_duration(self):
        """Verify creative explicitly stores playback duration in seconds."""
        self.assertEqual(self.creative_high.playback_duration_seconds, 15)
        self.assertEqual(self.creative_low.playback_duration_seconds, 10)

    def test_campaign_end_date_constraint(self):
        """Verify check constraint prevents campaign end_date prior to start_date."""
        with self.assertRaises(IntegrityError):
            AdCampaign.objects.create(
                advertiser=self.advertiser,
                name="Invalid Date Campaign",
                start_date=timezone.now().date(),
                end_date=(timezone.now() - timedelta(days=5)).date(),
            )

    def test_schedule_flight_window_constraint(self):
        """Verify check constraint prevents scheduled_end prior to scheduled_start."""
        now = timezone.now()
        with self.assertRaises(IntegrityError):
            AdSchedule.objects.create(
                campaign=self.campaign,
                creative=self.creative_high,
                placement=self.placement,
                scheduled_start=now,
                scheduled_end=now - timedelta(hours=1),
                priority=5,
            )

    def test_algorithmic_queue_candidate_retrieval(self):
        """Verify the dynamic ad queue evaluates flight dates, priority weights, and paused status."""
        now = timezone.now()

        # Schedule 1: High Priority (Pri: 9) - Active window
        sched_high = AdSchedule.objects.create(
            campaign=self.campaign,
            creative=self.creative_high,
            placement=self.placement,
            scheduled_start=now - timedelta(hours=2),
            scheduled_end=now + timedelta(hours=10),
            priority=9,
            schedule_status="scheduled",
        )

        # Schedule 2: Low Priority (Pri: 4) - Active window
        sched_low = AdSchedule.objects.create(
            campaign=self.campaign,
            creative=self.creative_low,
            placement=self.placement,
            scheduled_start=now - timedelta(hours=1),
            scheduled_end=now + timedelta(hours=5),
            priority=4,
            schedule_status="scheduled",
        )

        # Schedule 3: Expired Window (Ended 1 hour ago)
        AdSchedule.objects.create(
            campaign=self.campaign,
            creative=self.creative_high,
            placement=self.placement,
            scheduled_start=now - timedelta(days=2),
            scheduled_end=now - timedelta(hours=1),
            priority=10,
            schedule_status="scheduled",
        )

        # Execute algorithmic candidate retrieval
        candidates = list(AdSchedule.objects.active_candidates(placement_id="web_search_top"))

        # Must return exactly 2 active schedules, ordered by priority descending (9 then 4)
        self.assertEqual(len(candidates), 2)
        self.assertEqual(candidates[0].id, sched_high.id)
        self.assertEqual(candidates[1].id, sched_low.id)
        self.assertEqual(candidates[0].priority, 9)
        self.assertEqual(candidates[1].priority, 4)

    def test_paused_campaign_excluded_from_active_queue(self):
        """Verify pausing a campaign immediately removes its schedules from active queue."""
        now = timezone.now()
        AdSchedule.objects.create(
            campaign=self.campaign,
            creative=self.creative_high,
            placement=self.placement,
            scheduled_start=now - timedelta(hours=1),
            scheduled_end=now + timedelta(hours=1),
            priority=8,
            schedule_status="scheduled",
        )
        # Verify active initially
        self.assertEqual(AdSchedule.objects.active_candidates("web_search_top").count(), 1)

        # Pause campaign
        self.campaign.is_paused = True
        self.campaign.save()

        # Must be immediately excluded from candidates without altering schedule records
        self.assertEqual(AdSchedule.objects.active_candidates("web_search_top").count(), 0)

    def test_ad_execution_telemetry_tracking(self):
        """Verify execution records track served impressions and failures."""
        now = timezone.now()
        schedule = AdSchedule.objects.create(
            campaign=self.campaign,
            creative=self.creative_high,
            placement=self.placement,
            scheduled_start=now - timedelta(hours=1),
            scheduled_end=now + timedelta(hours=5),
            priority=5,
        )

        # Log served execution
        exec_served = AdExecutionRecord.objects.create(
            schedule=schedule,
            creative=self.creative_high,
            placement=self.placement,
            execution_status="served",
            actual_playback_seconds=15,
            client_platform="web",
            session_id="test-session-123",
        )
        self.assertEqual(exec_served.execution_status, "served")
        self.assertEqual(exec_served.actual_playback_seconds, 15)

        # Log failed execution with reason
        exec_failed = AdExecutionRecord.objects.create(
            schedule=schedule,
            creative=self.creative_high,
            placement=self.placement,
            execution_status="failed",
            actual_playback_seconds=2,
            failure_reason="asset_load_timeout",
            client_platform="mobile",
            session_id="test-session-456",
        )
        self.assertEqual(exec_failed.execution_status, "failed")
        self.assertEqual(exec_failed.failure_reason, "asset_load_timeout")


class AdminAdvertisementAPITests(TestCase):
    def setUp(self):
        from django.contrib.auth import get_user_model
        from rest_framework.test import APIClient
        from apps.advertisements.models import AdInquiry

        User = get_user_model()
        self.client = APIClient()

        # Create admin user
        self.admin = User.objects.create_superuser(
            username="testadmin",
            email="admin@natively.com",
            password="SecureAdminPassword123!",
            role="admin",
        )
        self.client.force_authenticate(user=self.admin)

        # Create learner user (non-admin)
        self.learner = User.objects.create_user(
            username="testlearner",
            email="learner@natively.com",
            password="LearnerPassword123!",
            role="learner",
        )

        # Seed advertiser & campaign
        self.advertiser = Advertiser.objects.create(
            company_name="Everest Teas",
            contact_name="Sunil Adhikari",
            contact_email="sunil@everesttea.com",
        )
        self.campaign = AdCampaign.objects.create(
            advertiser=self.advertiser,
            name="Spring Harvest Promo",
            start_date=timezone.now().date(),
            end_date=(timezone.now() + timedelta(days=60)).date(),
        )
        self.placement = AdPlacement.objects.create(
            id="web_banner",
            name="Web Top Banner",
            platform="web",
            supported_format="image",
            max_playback_duration_seconds=15,
        )
        self.creative = AdCreative.objects.create(
            campaign=self.campaign,
            name="Spring Tea Banner",
            asset_url="https://assets.natively.com/ads/tea.png",
            asset_type="image",
            playback_duration_seconds=12,
            click_destination_url="https://everesttea.com",
            alt_text="Fresh organic tea from Nepal",
            is_approved=True,
        )
        now = timezone.now()
        self.schedule = AdSchedule.objects.create(
            campaign=self.campaign,
            creative=self.creative,
            placement=self.placement,
            scheduled_start=now - timedelta(hours=2),
            scheduled_end=now + timedelta(hours=48),
            priority=8,
            schedule_status="scheduled",
        )

    def test_admin_dashboard_stats_endpoint(self):
        """Admin dashboard returns aggregated operational metrics."""
        response = self.client.get("/api/v1/admin/dashboard/stats/")
        self.assertEqual(response.status_code, 200)
        data = response.json()["data"]
        self.assertIn("users", data)
        self.assertIn("advertisements", data)
        self.assertIn("content_pipeline", data)
        self.assertIn("notifications", data)
        self.assertGreaterEqual(data["users"]["total"], 1)

    def test_admin_execution_queue_prioritization(self):
        """Ad execution queue returns active candidates in priority order."""
        response = self.client.get("/api/v1/admin/advertisements/queue/?placement=web_banner")
        self.assertEqual(response.status_code, 200)
        queue = response.json()["data"]["queue"]
        self.assertGreaterEqual(len(queue), 1)
        self.assertEqual(queue[0]["priority"], 8)
        self.assertEqual(queue[0]["playback_duration_seconds"], 12)

    def test_admin_schedule_pause_and_resume(self):
        """Admin can pause and resume active flight schedules."""
        # Pause
        pause_resp = self.client.post(f"/api/v1/admin/advertisements/schedules/{self.schedule.id}/pause/")
        self.assertEqual(pause_resp.status_code, 200)
        self.schedule.refresh_from_db()
        self.assertEqual(self.schedule.schedule_status, "paused")

        # Resume
        resume_resp = self.client.post(f"/api/v1/admin/advertisements/schedules/{self.schedule.id}/resume/")
        self.assertEqual(resume_resp.status_code, 200)
        self.schedule.refresh_from_db()
        self.assertIn(self.schedule.schedule_status, ["scheduled", "running"])

    def test_admin_inquiry_management(self):
        """Admin can record, view, and update advertiser inquiries."""
        post_resp = self.client.post(
            "/api/v1/admin/advertisements/inquiries/",
            {
                "advertiser_name": "Rita Gurung",
                "company_name": "Pokhara Adventures",
                "contact_email": "rita@pokhara.com",
                "message": "Interested in mobile banner placement for trekking season.",
                "requested_budget": "1500.00",
                "status": "pending",
                "source": "email_inquiry",
            },
            format="json",
        )
        self.assertEqual(post_resp.status_code, 201)
        inquiry_id = post_resp.json()["data"]["id"]

        # Update status and internal notes
        patch_resp = self.client.patch(
            f"/api/v1/admin/advertisements/inquiries/{inquiry_id}/",
            {"status": "contacted", "internal_notes": "Sent rate card on Nov 24."},
            format="json",
        )
        self.assertEqual(patch_resp.status_code, 200)
        self.assertEqual(patch_resp.json()["data"]["status"], "contacted")
        self.assertEqual(patch_resp.json()["data"]["internal_notes"], "Sent rate card on Nov 24.")

    def test_admin_config_email_update_and_validation(self):
        """Admin can update advertising contact email with validation, reflected publicly."""
        # Invalid email rejected
        bad_resp = self.client.patch(
            "/api/v1/admin/config/",
            {"ADVERTISING_CONTACT_EMAIL": "invalid-not-an-email"},
            format="json",
        )
        self.assertEqual(bad_resp.status_code, 400)
        self.assertEqual(bad_resp.json()["error"]["code"], "INVALID_EMAIL")

        # Valid email accepted
        good_resp = self.client.patch(
            "/api/v1/admin/config/",
            {"ADVERTISING_CONTACT_EMAIL": "sponsor@natively.com"},
            format="json",
        )
        self.assertEqual(good_resp.status_code, 200)

        # Check public config endpoint reflects change immediately
        public_resp = self.client.get("/api/v1/config/public/")
        self.assertEqual(public_resp.status_code, 200)
        self.assertEqual(public_resp.json()["data"]["advertising_contact_email"], "sponsor@natively.com")

    def test_non_admin_forbidden_from_admin_endpoints(self):
        """Learners without staff/admin role are rejected with 403 Forbidden."""
        self.client.force_authenticate(user=self.learner)
        resp = self.client.get("/api/v1/admin/dashboard/stats/")
        self.assertEqual(resp.status_code, 403)

