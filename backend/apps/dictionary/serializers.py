from rest_framework import serializers
from apps.dictionary.models import (
    Language,
    PartOfSpeech,
    LexicalEntry,
    Meaning,
    Translation,
    MissingWordLog,
    PipelineExecutionLog,
    SentenceTranslationRecord,
)
from apps.users.models import UserReport


class DictionarySearchQuerySerializer(serializers.Serializer):
    q = serializers.CharField(
        max_length=255,
        required=True,
        help_text="Word or phrase to search",
    )
    source = serializers.CharField(
        max_length=10,
        required=False,
        allow_blank=True,
        help_text="Optional source language code (e.g. 'ne', 'en')",
    )
    target = serializers.CharField(
        max_length=10,
        required=False,
        allow_blank=True,
        help_text="Optional target language code (e.g. 'en', 'ne')",
    )


class SentenceTranslationRequestSerializer(serializers.Serializer):
    text = serializers.CharField(
        required=True,
        help_text="Sentence or multi-word text to translate",
    )
    source_lang = serializers.CharField(
        max_length=10,
        required=False,
        allow_blank=True,
        help_text="Optional source language code",
    )
    target_lang = serializers.CharField(
        max_length=10,
        required=False,
        allow_blank=True,
        help_text="Optional target language code",
    )


class LanguageSerializer(serializers.ModelSerializer):
    class Meta:
        model = Language
        fields = [
            "id",
            "iso_639_1",
            "iso_639_3",
            "name",
            "native_name",
            "script_code",
            "script_direction",
            "is_active",
        ]


class PartOfSpeechSerializer(serializers.ModelSerializer):
    class Meta:
        model = PartOfSpeech
        fields = ["id", "code", "name", "description"]


class ContentReportRequestSerializer(serializers.Serializer):
    target_entity_type = serializers.ChoiceField(
        choices=["lexical_entry", "meaning", "translation", "example_sentence"]
    )
    target_entity_id = serializers.UUIDField()
    report_type = serializers.ChoiceField(
        choices=["lexical_error", "offensive_content", "bug"]
    )
    description = serializers.CharField(min_length=5)


class MissingWordLogSerializer(serializers.ModelSerializer):
    language_code = serializers.CharField(source="language.iso_639_1", read_only=True)

    class Meta:
        model = MissingWordLog
        fields = [
            "id",
            "queried_term",
            "language_code",
            "search_count",
            "last_queried_at",
            "is_resolved",
        ]


class PipelineExecutionLogSerializer(serializers.ModelSerializer):
    source_lang_code = serializers.CharField(source="source_language.iso_639_1", read_only=True)
    target_lang_code = serializers.CharField(source="target_language.iso_639_1", read_only=True)

    class Meta:
        model = PipelineExecutionLog
        fields = [
            "id",
            "query_text",
            "source_lang_code",
            "target_lang_code",
            "pipeline_stage",
            "provider",
            "status",
            "confidence_score",
            "latency_ms",
            "tokens_used",
            "estimated_cost_usd",
            "error_message",
            "created_at",
        ]


class LexicalEntryAdminSerializer(serializers.ModelSerializer):
    language_code = serializers.CharField(source="language.iso_639_1", read_only=True)
    meanings_count = serializers.IntegerField(source="meanings.count", read_only=True)

    class Meta:
        model = LexicalEntry
        fields = [
            "id",
            "headword",
            "entry_type",
            "language_code",
            "romanization",
            "source_type",
            "confidence_score",
            "verification_status",
            "is_verified",
            "meanings_count",
            "created_at",
            "updated_at",
        ]


class UserReportDetailSerializer(serializers.ModelSerializer):
    reporter_email = serializers.CharField(source="reporter.email", read_only=True)

    class Meta:
        model = UserReport
        fields = [
            "id",
            "reporter_email",
            "report_type",
            "target_entity_type",
            "target_entity_id",
            "description",
            "status",
            "created_at",
            "resolved_at",
        ]
