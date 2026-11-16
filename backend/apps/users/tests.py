from django.test import TestCase
from django.contrib.auth import get_user_model
from apps.users.models import UserProfile

User = get_user_model()


class UserModelTests(TestCase):
    def test_create_learner_user(self):
        """Verify normal learner account creation with email and hashed password."""
        user = User.objects.create_user(
            email="learner@example.com",
            username="nepali_learner",
            password="SecurePassword123!",
            role="learner",
        )
        self.assertEqual(user.email, "learner@example.com")
        self.assertEqual(user.username, "nepali_learner")
        self.assertEqual(user.role, "learner")
        self.assertFalse(user.is_staff)
        self.assertTrue(user.check_password("SecurePassword123!"))

    def test_create_admin_user_sets_is_staff(self):
        """Verify admin user creation automatically sets is_staff=True."""
        admin = User.objects.create_user(
            email="admin@natively.com",
            username="platform_admin",
            password="AdminPassword123!",
            role="admin",
        )
        self.assertTrue(admin.is_staff)
        self.assertEqual(admin.role, "admin")

    def test_create_superuser(self):
        """Verify superuser creation with all permissions."""
        superuser = User.objects.create_superuser(
            email="root@natively.com",
            username="root",
            password="RootPassword123!",
        )
        self.assertTrue(superuser.is_staff)
        self.assertTrue(superuser.is_superuser)
        self.assertEqual(superuser.role, "superuser")

    def test_user_profile_link(self):
        """Verify 1-to-1 link between User and UserProfile."""
        user = User.objects.create_user(
            email="student@example.com",
            username="student_user",
            password="Password123!",
        )
        profile = UserProfile.objects.create(
            user=user,
            full_name="Nischal Learner",
            daily_study_goal_minutes=25,
        )
        self.assertEqual(user.profile.full_name, "Nischal Learner")
        self.assertEqual(user.profile.daily_study_goal_minutes, 25)
