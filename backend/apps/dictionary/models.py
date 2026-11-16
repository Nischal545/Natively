import uuid
from django.db import models
from django.conf import settings
from apps.core.models import TimeStampedModel


class Language(TimeStampedModel):
    """Supported natural languages and native script configurations."""

    iso_639_1 = models.CharField(max_length=2, unique=True, help_text="2-letter ISO code e.g. 'ne', 'en'")
    iso_639_3 = models.CharField(max_length=3, unique=True, help_text="3-letter ISO code e.g. 'nep', 'eng'")
    name = models.CharField(max_length=100)
    native_name = models.CharField(max_length=100)
    script_code = models.CharField(max_length=10, default="Latn", help_text="e.g. 'Deva' for Devanagari")
    script_direction = models.CharField(
        max_length=3,
        choices=[("ltr", "Left-to-Right"), ("rtl", "Right-to-Left")],
        default="ltr",
    )
    is_active = models.BooleanField(default=True)

    class Meta:
        db_table = "languages"
        ordering = ["name"]
        verbose_name = "Language"
        verbose_name_plural = "Languages"

    def __str__(self):
        return f"{self.name} ({self.native_name}) [{self.iso_639_1}]"


class UserLanguagePreference(models.Model):
    """Learner language preferences (native language vs. target study languages)."""

    PREFERENCE_TYPES = [
        ("native", "Native Language"),
        ("target_learning", "Target Learning Language"),
        ("ui_interface", "UI Interface Language"),
    ]
    PROFICIENCY_LEVELS = [
        ("beginner", "Beginner"),
        ("intermediate", "Intermediate"),
        ("advanced", "Advanced"),
        ("native", "Native"),
    ]

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="language_preferences")
    language = models.ForeignKey(Language, on_delete=models.RESTRICT, related_name="user_preferences")
    preference_type = models.CharField(max_length=30, choices=PREFERENCE_TYPES)
    proficiency_level = models.CharField(max_length=30, choices=PROFICIENCY_LEVELS, default="beginner")
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = "user_language_preferences"
        constraints = [
            models.UniqueConstraint(
                fields=["user", "language", "preference_type"],
                name="uq_user_lang_pref",
            )
        ]
        verbose_name = "User Language Preference"
        verbose_name_plural = "User Language Preferences"

    def __str__(self):
        return f"{self.user} - {self.language} ({self.preference_type})"


class PartOfSpeech(models.Model):
    """Grammatical parts of speech (noun, verb, adjective, etc.)."""

    code = models.CharField(max_length=50, unique=True)
    name = models.CharField(max_length=100)
    description = models.TextField(blank=True, null=True)

    class Meta:
        db_table = "parts_of_speech"
        ordering = ["code"]
        verbose_name = "Part of Speech"
        verbose_name_plural = "Parts of Speech"

    def __str__(self):
        return f"{self.name} ({self.code})"


class LexicalEntry(TimeStampedModel):
    """Core headword and entry metadata with native script and Latin romanization."""

    language = models.ForeignKey(Language, on_delete=models.RESTRICT, related_name="lexical_entries")
    headword = models.CharField(max_length=255, db_index=True)
    romanization = models.CharField(max_length=255, blank=True, null=True, db_index=True)
    phonetics_ipa = models.CharField(max_length=255, blank=True, null=True)
    etymology = models.TextField(blank=True, null=True)
    lemma = models.ForeignKey(
        "self", on_delete=models.SET_NULL, null=True, blank=True, related_name="inflected_forms"
    )
    is_verified = models.BooleanField(default=False)

    class Meta:
        db_table = "lexical_entries"
        constraints = [
            models.UniqueConstraint(
                fields=["language", "headword"],
                name="uq_language_headword",
            )
        ]
        verbose_name = "Lexical Entry"
        verbose_name_plural = "Lexical Entries"

    def __str__(self):
        return f"{self.headword} [{self.language.iso_639_1}]"


class Meaning(TimeStampedModel):
    """Discrete word sense defining contextual meaning for a lexical entry."""

    REGISTERS = [
        ("general", "General"),
        ("formal", "Formal"),
        ("colloquial", "Colloquial"),
        ("literary", "Literary"),
        ("slang", "Slang"),
        ("archaic", "Archaic"),
        ("technical", "Technical"),
    ]

    lexical_entry = models.ForeignKey(LexicalEntry, on_delete=models.CASCADE, related_name="meanings")
    part_of_speech = models.ForeignKey(PartOfSpeech, on_delete=models.RESTRICT, related_name="meanings")
    definition_text = models.TextField()
    register = models.CharField(max_length=50, choices=REGISTERS, default="general")
    sort_order = models.PositiveIntegerField(default=1)

    class Meta:
        db_table = "meanings"
        ordering = ["sort_order", "created_at"]
        verbose_name = "Meaning"
        verbose_name_plural = "Meanings"

    def __str__(self):
        return f"{self.lexical_entry.headword} ({self.part_of_speech.code}): {self.definition_text[:50]}"


class Translation(models.Model):
    """Meaning-level language-pair mapping resolving polysemy accurately."""

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    source_meaning = models.ForeignKey(Meaning, on_delete=models.CASCADE, related_name="translations")
    target_language = models.ForeignKey(Language, on_delete=models.RESTRICT, related_name="received_translations")
    translated_text = models.TextField()
    transliteration = models.TextField(blank=True, null=True)
    context_notes = models.TextField(blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = "translations"
        constraints = [
            models.UniqueConstraint(
                fields=["source_meaning", "target_language", "translated_text"],
                name="uq_meaning_target_trans",
            )
        ]
        verbose_name = "Translation"
        verbose_name_plural = "Translations"

    def __str__(self):
        return f"{self.source_meaning.lexical_entry.headword} -> {self.translated_text} ({self.target_language.iso_639_1})"


class AudioResource(models.Model):
    """Audio assets hosting authentic speaker vocalizations."""

    FORMAT_CHOICES = [
        ("mp3", "MP3"),
        ("aac", "AAC"),
        ("ogg", "OGG"),
        ("wav", "WAV"),
    ]
    SPEAKER_TYPES = [
        ("native_human", "Native Human"),
        ("verified_contributor", "Verified Contributor"),
        ("tts", "Text to Speech"),
    ]

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    file_url = models.TextField()
    file_format = models.CharField(max_length=10, choices=FORMAT_CHOICES, default="mp3")
    duration_ms = models.PositiveIntegerField()
    file_size_bytes = models.PositiveIntegerField()
    checksum_sha256 = models.CharField(max_length=64)
    speaker_type = models.CharField(max_length=30, choices=SPEAKER_TYPES, default="native_human")
    speaker_gender = models.CharField(max_length=20, default="unspecified")
    speaker_dialect = models.CharField(max_length=100, blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = "audio_resources"
        verbose_name = "Audio Resource"
        verbose_name_plural = "Audio Resources"

    def __str__(self):
        return f"Audio {self.id} ({self.file_format}, {self.duration_ms}ms)"


class Pronunciation(models.Model):
    """Phonetic transcription and audio link for a lexical entry."""

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    lexical_entry = models.ForeignKey(LexicalEntry, on_delete=models.CASCADE, related_name="pronunciations")
    audio_resource = models.ForeignKey(
        AudioResource, on_delete=models.SET_NULL, null=True, blank=True, related_name="pronunciations"
    )
    ipa_transcription = models.CharField(max_length=255, blank=True, null=True)
    romanization = models.CharField(max_length=255, blank=True, null=True)
    regional_dialect = models.CharField(max_length=100, default="standard")
    is_primary = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = "pronunciations"
        verbose_name = "Pronunciation"
        verbose_name_plural = "Pronunciations"

    def __str__(self):
        return f"{self.lexical_entry.headword} - {self.ipa_transcription}"


class ExampleSentence(models.Model):
    """Usage examples illustrating word meaning with parallel translations."""

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    meaning = models.ForeignKey(Meaning, on_delete=models.CASCADE, related_name="example_sentences")
    sentence_native = models.TextField()
    sentence_translation = models.TextField()
    translation_language = models.ForeignKey(
        Language, on_delete=models.RESTRICT, related_name="example_translations"
    )
    audio_resource = models.ForeignKey(
        AudioResource, on_delete=models.SET_NULL, null=True, blank=True, related_name="example_sentences"
    )
    sort_order = models.PositiveIntegerField(default=1)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = "example_sentences"
        ordering = ["sort_order", "created_at"]
        verbose_name = "Example Sentence"
        verbose_name_plural = "Example Sentences"

    def __str__(self):
        return f"Example for {self.meaning.lexical_entry.headword}: {self.sentence_native[:40]}"


class GrammarExplanation(TimeStampedModel):
    """Detailed grammatical notes, conjugation, and declension patterns."""

    meaning = models.ForeignKey(
        Meaning, on_delete=models.CASCADE, null=True, blank=True, related_name="grammar_explanations"
    )
    lexical_entry = models.ForeignKey(
        LexicalEntry, on_delete=models.CASCADE, null=True, blank=True, related_name="grammar_explanations"
    )
    grammatical_category = models.CharField(max_length=100)
    explanation_text = models.TextField()
    gender = models.CharField(max_length=20, blank=True, null=True)
    number = models.CharField(max_length=20, blank=True, null=True)
    transitivity = models.CharField(max_length=20, blank=True, null=True)

    class Meta:
        db_table = "grammar_explanations"
        verbose_name = "Grammar Explanation"
        verbose_name_plural = "Grammar Explanations"

    def __str__(self):
        return f"Grammar ({self.grammatical_category}): {self.explanation_text[:40]}"


class LexicalRelation(models.Model):
    """Unified relational links (synonyms, antonyms, hypernyms, derived words)."""

    RELATION_TYPES = [
        ("synonym", "Synonym"),
        ("antonym", "Antonym"),
        ("hypernym", "Hypernym"),
        ("hyponym", "Hyponym"),
        ("derived", "Derived Term"),
    ]

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    source_entry = models.ForeignKey(LexicalEntry, on_delete=models.CASCADE, related_name="relations_as_source")
    target_entry = models.ForeignKey(LexicalEntry, on_delete=models.CASCADE, related_name="relations_as_target")
    relation_type = models.CharField(max_length=30, choices=RELATION_TYPES)
    confidence_score = models.FloatField(default=1.0)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = "lexical_relations"
        constraints = [
            models.UniqueConstraint(
                fields=["source_entry", "target_entry", "relation_type"],
                name="uq_lexical_relation",
            ),
            models.CheckConstraint(
                condition=~models.Q(source_entry=models.F("target_entry")),
                name="chk_no_self_relation",
            ),
        ]
        verbose_name = "Lexical Relation"
        verbose_name_plural = "Lexical Relations"

    def __str__(self):
        return f"{self.source_entry.headword} -> {self.relation_type} -> {self.target_entry.headword}"


class SearchHistory(models.Model):
    """Search query telemetry for analytics and trending discovery."""

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, null=True, blank=True, related_name="search_history"
    )
    session_key = models.CharField(max_length=64, blank=True, null=True)
    query_text = models.CharField(max_length=255)
    language = models.ForeignKey(Language, on_delete=models.SET_NULL, null=True, blank=True)
    resolved_entry = models.ForeignKey(
        LexicalEntry, on_delete=models.SET_NULL, null=True, blank=True, related_name="search_hits"
    )
    result_count = models.PositiveIntegerField(default=0)
    searched_at = models.DateTimeField(auto_now_add=True, db_index=True)

    class Meta:
        db_table = "search_history"
        ordering = ["-searched_at"]
        verbose_name = "Search History"
        verbose_name_plural = "Search History"

    def __str__(self):
        return f"Search: '{self.query_text}' ({self.result_count} hits)"


class MissingWordLog(models.Model):
    """Telemetry logging search queries returning 0 results for lexicographical ingestion."""

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    queried_term = models.CharField(max_length=255, db_index=True)
    language = models.ForeignKey(Language, on_delete=models.SET_NULL, null=True, blank=True)
    search_count = models.BigIntegerField(default=1)
    last_queried_at = models.DateTimeField(auto_now=True)
    is_resolved = models.BooleanField(default=False)

    class Meta:
        db_table = "missing_word_logs"
        ordering = ["-search_count", "-last_queried_at"]
        verbose_name = "Missing Word Log"
        verbose_name_plural = "Missing Word Logs"

    def __str__(self):
        return f"Missing '{self.queried_term}' (Searched {self.search_count} times)"
