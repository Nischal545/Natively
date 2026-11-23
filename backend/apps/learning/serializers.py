from rest_framework import serializers
from apps.learning.models import VocabularyCollection, CollectionItem, LearningProgress
from apps.dictionary.models import LexicalEntry, Language
from apps.dictionary.serializers import LanguageSerializer


class LexicalEntryBriefSerializer(serializers.ModelSerializer):
    language_code = serializers.CharField(source="language.iso_639_1", read_only=True)
    primary_definition = serializers.SerializerMethodField()
    primary_translation = serializers.SerializerMethodField()

    class Meta:
        model = LexicalEntry
        fields = [
            "id",
            "headword",
            "romanization",
            "language_code",
            "entry_type",
            "primary_definition",
            "primary_translation",
        ]

    def get_primary_definition(self, obj):
        first_m = obj.meanings.first()
        return first_m.definition_text if first_m else ""

    def get_primary_translation(self, obj):
        first_m = obj.meanings.first()
        if first_m:
            first_t = first_m.translations.first()
            return first_t.translated_text if first_t else ""
        return ""


class CollectionItemSerializer(serializers.ModelSerializer):
    lexical_entry = LexicalEntryBriefSerializer(read_only=True)
    lexical_entry_id = serializers.UUIDField(write_only=True)

    class Meta:
        model = CollectionItem
        fields = ["id", "lexical_entry", "lexical_entry_id", "user_custom_note", "added_at"]


class VocabularyCollectionSerializer(serializers.ModelSerializer):
    source_language_code = serializers.CharField(source="source_language.iso_639_1", read_only=True)
    target_language_code = serializers.CharField(source="target_language.iso_639_1", read_only=True)
    items_count = serializers.IntegerField(source="items.count", read_only=True)

    class Meta:
        model = VocabularyCollection
        fields = [
            "id",
            "title",
            "description",
            "source_language_code",
            "target_language_code",
            "is_public",
            "items_count",
            "created_at",
            "updated_at",
        ]


class VocabularyCollectionDetailSerializer(VocabularyCollectionSerializer):
    items = CollectionItemSerializer(many=True, read_only=True)

    class Meta(VocabularyCollectionSerializer.Meta):
        fields = VocabularyCollectionSerializer.Meta.fields + ["items"]


class LearningProgressSerializer(serializers.ModelSerializer):
    lexical_entry = LexicalEntryBriefSerializer(read_only=True)

    class Meta:
        model = LearningProgress
        fields = [
            "id",
            "lexical_entry",
            "sm2_repetition",
            "sm2_interval_days",
            "sm2_ease_factor",
            "next_review_date",
            "total_reviews",
            "last_reviewed_at",
        ]


class ReviewSubmissionSerializer(serializers.Serializer):
    grade = serializers.IntegerField(min_value=0, max_value=5, help_text="Recall grade 0 (blackout) to 5 (perfect)")
