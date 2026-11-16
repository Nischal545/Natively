import uuid
from django.db import models
from django.conf import settings
from django.utils import timezone
from apps.core.models import TimeStampedModel
from apps.dictionary.models import Language, LexicalEntry


class VocabularyCollection(TimeStampedModel):
    """Personalized study decks created by language learners."""

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="vocabulary_collections"
    )
    title = models.CharField(max_length=150)
    description = models.TextField(blank=True, null=True)
    source_language = models.ForeignKey(
        Language, on_delete=models.RESTRICT, related_name="source_collections"
    )
    target_language = models.ForeignKey(
        Language, on_delete=models.RESTRICT, related_name="target_collections"
    )
    is_public = models.BooleanField(default=False)

    class Meta:
        db_table = "vocabulary_collections"
        ordering = ["-created_at"]
        verbose_name = "Vocabulary Collection"
        verbose_name_plural = "Vocabulary Collections"

    def __str__(self):
        return f"{self.title} by {self.user.username}"


class CollectionItem(models.Model):
    """Lexical entries saved within a specific user vocabulary collection."""

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    collection = models.ForeignKey(
        VocabularyCollection, on_delete=models.CASCADE, related_name="items"
    )
    lexical_entry = models.ForeignKey(
        LexicalEntry, on_delete=models.CASCADE, related_name="in_collections"
    )
    user_custom_note = models.TextField(blank=True, null=True)
    added_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = "collection_items"
        constraints = [
            models.UniqueConstraint(
                fields=["collection", "lexical_entry"],
                name="uq_collection_entry",
            )
        ]
        ordering = ["-added_at"]
        verbose_name = "Collection Item"
        verbose_name_plural = "Collection Items"

    def __str__(self):
        return f"{self.lexical_entry.headword} in {self.collection.title}"


class LearningProgress(models.Model):
    """Spaced Repetition System (SRS) review schedule based on SuperMemo SM-2 algorithm."""

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="learning_progress"
    )
    lexical_entry = models.ForeignKey(
        LexicalEntry, on_delete=models.CASCADE, related_name="learner_progress"
    )
    sm2_repetition = models.PositiveIntegerField(
        default=0, help_text="Number of consecutive successful reviews"
    )
    sm2_interval_days = models.PositiveIntegerField(
        default=1, help_text="Days until the next review session"
    )
    sm2_ease_factor = models.FloatField(
        default=2.5, help_text="SM-2 difficulty modifier (minimum 1.3)"
    )
    last_grade = models.PositiveSmallIntegerField(
        blank=True, null=True, help_text="Recall grade 0 (blackout) to 5 (perfect recall)"
    )
    next_review_date = models.DateField(default=timezone.now, db_index=True)
    total_reviews = models.PositiveIntegerField(default=0)
    last_reviewed_at = models.DateTimeField(blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = "learning_progress"
        constraints = [
            models.UniqueConstraint(
                fields=["user", "lexical_entry"],
                name="uq_user_learning_entry",
            )
        ]
        verbose_name = "Learning Progress"
        verbose_name_plural = "Learning Progress"

    def __str__(self):
        return f"{self.user.username} - {self.lexical_entry.headword} (Due: {self.next_review_date})"

    def process_review(self, grade: int):
        """
        Executes SuperMemo SM-2 algorithm calculation based on user recall grade (0-5).
        """
        grade = max(0, min(5, grade))
        self.last_grade = grade
        self.total_reviews += 1
        self.last_reviewed_at = timezone.now()

        if grade >= 3:
            # Successful recall
            if self.sm2_repetition == 0:
                self.sm2_interval_days = 1
            elif self.sm2_repetition == 1:
                self.sm2_interval_days = 6
            else:
                self.sm2_interval_days = int(round(self.sm2_interval_days * self.sm2_ease_factor))
            self.sm2_repetition += 1
        else:
            # Failed recall (reset repetition count)
            self.sm2_repetition = 0
            self.sm2_interval_days = 1

        # Update Ease Factor
        self.sm2_ease_factor = max(
            1.3,
            self.sm2_ease_factor + (0.1 - (5 - grade) * (0.08 + (5 - grade) * 0.02)),
        )

        self.next_review_date = (timezone.now() + timezone.timedelta(days=self.sm2_interval_days)).date()
        self.save()
