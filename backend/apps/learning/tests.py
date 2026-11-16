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
