from django.test import TestCase
from django.contrib.auth import get_user_model
from django.utils import timezone
from apps.dictionary.models import Language, LexicalEntry
from apps.learning.models import VocabularyCollection, CollectionItem, LearningProgress

User = get_user_model()


class LearningModelTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            email="learner_test@example.com",
            username="learner_test",
            password="Password123!",
        )
        self.lang_ne = Language.objects.create(
            iso_639_1="ne",
            iso_639_3="nep",
            name="Nepali",
            native_name="नेपाली",
        )
        self.lang_en = Language.objects.create(
            iso_639_1="en",
            iso_639_3="eng",
            name="English",
            native_name="English",
        )
        self.word = LexicalEntry.objects.create(
            language=self.lang_ne,
            headword="पानी",
            romanization="pani",
        )

    def test_vocabulary_collection_and_saved_items(self):
        """Verify saving words to personal study collections."""
        deck = VocabularyCollection.objects.create(
            user=self.user,
            title="Daily Essentials",
            source_language=self.lang_ne,
            target_language=self.lang_en,
        )
        item = CollectionItem.objects.create(
            collection=deck,
            lexical_entry=self.word,
            user_custom_note="Remember this means water",
        )
        self.assertEqual(deck.items.count(), 1)
        self.assertEqual(item.lexical_entry.headword, "पानी")

    def test_sm2_spaced_repetition_progression(self):
        """Verify SuperMemo SM-2 interval expansion on successful review grades."""
        progress = LearningProgress.objects.create(
            user=self.user,
            lexical_entry=self.word,
        )
        self.assertEqual(progress.sm2_repetition, 0)
        self.assertEqual(progress.sm2_interval_days, 1)

        # 1st Successful Review (Grade: 4 - Good)
        progress.process_review(grade=4)
        self.assertEqual(progress.sm2_repetition, 1)
        self.assertEqual(progress.sm2_interval_days, 1)

        # 2nd Successful Review (Grade: 4)
        progress.process_review(grade=4)
        self.assertEqual(progress.sm2_repetition, 2)
        self.assertEqual(progress.sm2_interval_days, 6)

        # 3rd Successful Review (Grade: 5 - Perfect)
        progress.process_review(grade=5)
        self.assertEqual(progress.sm2_repetition, 3)
        self.assertTrue(progress.sm2_interval_days > 6)

        # Failed Recall (Grade: 1 - Forgot)
        progress.process_review(grade=1)
        self.assertEqual(progress.sm2_repetition, 0)
        self.assertEqual(progress.sm2_interval_days, 1)


class LearningAPITests(TestCase):
    def setUp(self):
        from rest_framework.test import APIClient
        self.client = APIClient()
        self.user = User.objects.create_user(
            email="learner_api@example.com",
            username="learner_api",
            password="Password123!",
            is_active=True,
            is_verified=True,
        )
        self.lang_ne = Language.objects.create(
            iso_639_1="ne",
            iso_639_3="nep",
            name="Nepali",
            native_name="नेपाली",
        )
        self.lang_en = Language.objects.create(
            iso_639_1="en",
            iso_639_3="eng",
            name="English",
            native_name="English",
        )
        self.word = LexicalEntry.objects.create(
            language=self.lang_ne,
            headword="किताब",
            romanization="kitaab",
        )
        self.client.force_authenticate(user=self.user)

    def test_collection_create_and_item_addition(self):
        """Verify collection creation and adding word items."""
        # Create collection
        res = self.client.post(
            "/api/v1/learning/collections/",
            data={"title": "My Travel Words", "description": "Useful travel terms"},
            format="json",
        )
        self.assertEqual(res.status_code, 201)
        col_id = res.json()["id"]

        # Add word to collection
        res_item = self.client.post(
            f"/api/v1/learning/collections/{col_id}/items/",
            data={"lexical_entry_id": str(self.word.id), "user_custom_note": "A book"},
            format="json",
        )
        self.assertEqual(res_item.status_code, 201)

        # Check detail includes item
        res_detail = self.client.get(f"/api/v1/learning/collections/{col_id}/")
        self.assertEqual(res_detail.status_code, 200)
        self.assertEqual(len(res_detail.json()["items"]), 1)

    def test_favorites_toggle(self):
        """Verify toggling favorite word."""
        # 1. Save word
        res = self.client.post(
            "/api/v1/learning/favorites/",
            data={"lexical_entry_id": str(self.word.id)},
            format="json",
        )
        self.assertEqual(res.status_code, 200)
        self.assertTrue(res.json()["is_saved"])

        # 2. Verify in list
        res_list = self.client.get("/api/v1/learning/favorites/")
        self.assertEqual(res_list.status_code, 200)
        self.assertEqual(len(res_list.json()), 1)

        # 3. Unsave word
        res_unsave = self.client.post(
            "/api/v1/learning/favorites/",
            data={"lexical_entry_id": str(self.word.id)},
            format="json",
        )
        self.assertEqual(res_unsave.status_code, 200)
        self.assertFalse(res_unsave.json()["is_saved"])

    def test_learning_stats(self):
        """Verify learning statistics overview."""
        res = self.client.get("/api/v1/learning/stats/")
        self.assertEqual(res.status_code, 200)
        self.assertIn("total_collections", res.json())
        self.assertIn("cards_due_today", res.json())
