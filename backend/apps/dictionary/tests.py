from django.test import TestCase
from django.db import IntegrityError
from rest_framework.test import APIClient
from rest_framework import status
from django.contrib.auth import get_user_model
from django.core.cache import cache

from apps.dictionary.models import (
    Language,
    PartOfSpeech,
    LexicalEntry,
    Meaning,
    Translation,
    LexicalRelation,
    MissingWordLog,
    PipelineExecutionLog,
    SentenceTranslationRecord,
)
from apps.users.models import UserReport
from apps.dictionary.pipeline import (
    normalize_unicode,
    is_devanagari_script,
    transliterate_devanagari_to_roman,
    classify_query_type,
    detect_or_resolve_languages,
    PipelineOrchestrator,
)
from apps.dictionary.providers.offline_provider import OfflineRuleBasedProvider

User = get_user_model()


class DictionaryModelTests(TestCase):
    def setUp(self):
        self.lang_ne = Language.objects.create(
            iso_639_1="ne",
            iso_639_3="nep",
            name="Nepali",
            native_name="नेपाली",
            script_code="Deva",
            script_direction="ltr",
        )
        self.lang_en = Language.objects.create(
            iso_639_1="en",
            iso_639_3="eng",
            name="English",
            native_name="English",
            script_code="Latn",
            script_direction="ltr",
        )
        self.pos_noun = PartOfSpeech.objects.create(code="noun", name="Noun")
        self.pos_interj = PartOfSpeech.objects.create(code="interj", name="Interjection")

    def test_lexical_entry_creation_and_unicode(self):
        """Verify Devanagari script persistence and romanization."""
        entry = LexicalEntry.objects.create(
            language=self.lang_ne,
            headword="नमस्ते",
            romanization="namaste",
            phonetics_ipa="/nʌˈmʌs.teɪ/",
        )
        self.assertEqual(entry.headword, "नमस्ते")
        self.assertEqual(entry.romanization, "namaste")

    def test_duplicate_headword_in_same_language_rejected(self):
        """Verify unique constraint prevents duplicate headwords in the same language."""
        LexicalEntry.objects.create(
            language=self.lang_ne,
            headword="धन्यवाद",
            romanization="dhanyabad",
        )
        with self.assertRaises(IntegrityError):
            LexicalEntry.objects.create(
                language=self.lang_ne,
                headword="धन्यवाद",
                romanization="dhanyawad",
            )

    def test_meaning_level_translation_disambiguation(self):
        """Verify polysemy resolution: multiple distinct senses under the same word."""
        entry_spring = LexicalEntry.objects.create(
            language=self.lang_en,
            headword="spring",
            romanization="spring",
        )
        # Sense 1: Water source
        meaning_water = Meaning.objects.create(
            lexical_entry=entry_spring,
            part_of_speech=self.pos_noun,
            definition_text="A natural source of water emerging from the earth.",
            sort_order=1,
        )
        # Sense 2: Season
        meaning_season = Meaning.objects.create(
            lexical_entry=entry_spring,
            part_of_speech=self.pos_noun,
            definition_text="The season between winter and summer.",
            sort_order=2,
        )

        # Translations to Nepali
        trans_water = Translation.objects.create(
            source_meaning=meaning_water,
            target_language=self.lang_ne,
            translated_text="मुहान",
        )
        trans_season = Translation.objects.create(
            source_meaning=meaning_season,
            target_language=self.lang_ne,
            translated_text="वसन्त",
        )

        self.assertEqual(meaning_water.translations.first().translated_text, "मुहान")
        self.assertEqual(meaning_season.translations.first().translated_text, "वसन्त")
        self.assertNotEqual(trans_water.translated_text, trans_season.translated_text)

    def test_lexical_relation_no_self_link(self):
        """Verify check constraint prevents a word from linking to itself."""
        word = LexicalEntry.objects.create(
            language=self.lang_ne,
            headword="सफा",
            romanization="sapha",
        )
        with self.assertRaises(IntegrityError):
            LexicalRelation.objects.create(
                source_entry=word,
                target_entry=word,
                relation_type="synonym",
            )


class NormalizerAndPipelineToolsTests(TestCase):
    def setUp(self):
        Language.objects.get_or_create(
            iso_639_1="ne",
            defaults={"iso_639_3": "nep", "name": "Nepali", "native_name": "नेपाली", "script_code": "Deva"},
        )
        Language.objects.get_or_create(
            iso_639_1="en",
            defaults={"iso_639_3": "eng", "name": "English", "native_name": "English", "script_code": "Latn"},
        )

    def test_unicode_normalization_and_devanagari_detection(self):
        """Verify Unicode NFC normalization and Devanagari detection."""
        raw_nepali = "पानी "
        norm = normalize_unicode(raw_nepali)
        self.assertEqual(norm, "पानी")
        self.assertTrue(is_devanagari_script(norm))
        self.assertFalse(is_devanagari_script("water"))

    def test_transliteration_devanagari_to_roman(self):
        """Verify algorithmic transliteration."""
        translit = transliterate_devanagari_to_roman("नमस्ते")
        self.assertIn("namaste", translit.lower())

    def test_query_classification(self):
        """Verify classifier distinguishes words, phrases, and sentences."""
        self.assertEqual(classify_query_type("पानी"), "word")
        self.assertEqual(classify_query_type("ख्याल राख्नु"), "phrase")
        self.assertEqual(classify_query_type("म घर जान्छु।"), "sentence")
        self.assertEqual(classify_query_type("Where are you going today?"), "sentence")

    def test_language_pair_detection(self):
        """Verify automatic detection and language pair resolution."""
        src_ne, tgt_en = detect_or_resolve_languages("पानी")
        self.assertEqual(src_ne.iso_639_1, "ne")
        self.assertEqual(tgt_en.iso_639_1, "en")

        src_en, tgt_ne = detect_or_resolve_languages("water")
        self.assertEqual(src_en.iso_639_1, "en")
        self.assertEqual(tgt_ne.iso_639_1, "ne")


class OfflineProviderUnitTests(TestCase):
    def setUp(self):
        self.provider = OfflineRuleBasedProvider()

    def test_offline_lookup_polysemy_spring(self):
        """Verify multi-meaning resolution for 'spring' (water source, season, coil)."""
        payload = self.provider.lookup_word("spring", "en", "ne")
        self.assertIsNotNone(payload)
        self.assertGreaterEqual(len(payload.meanings), 3)

        definitions = [m.definition_text for m in payload.meanings]
        self.assertTrue(any("water" in d.lower() for d in definitions))
        self.assertTrue(any("season" in d.lower() for d in definitions))
        self.assertTrue(any("coil" in d.lower() or "shape" in d.lower() for d in definitions))

    def test_offline_sentence_translation(self):
        """Verify translation of parallel sentences."""
        res = self.provider.translate_text("म घर जान्छु", "ne", "en")
        self.assertEqual(res.translated_text, "I go home.")
        self.assertGreaterEqual(res.confidence_score, 0.90)


class DictionaryAPITests(TestCase):
    def setUp(self):
        cache.clear()
        self.client = APIClient()

        # Seed initial languages
        self.lang_ne, _ = Language.objects.get_or_create(
            iso_639_1="ne",
            defaults={"iso_639_3": "nep", "name": "Nepali", "native_name": "नेपाली", "script_code": "Deva"},
        )
        self.lang_en, _ = Language.objects.get_or_create(
            iso_639_1="en",
            defaults={"iso_639_3": "eng", "name": "English", "native_name": "English", "script_code": "Latn"},
        )

        # Seed standard parts of speech
        PartOfSpeech.objects.get_or_create(code="noun", defaults={"name": "Noun"})
        PartOfSpeech.objects.get_or_create(code="verb", defaults={"name": "Verb"})
        PartOfSpeech.objects.get_or_create(code="interj", defaults={"name": "Interjection"})

        # Users
        self.learner = User.objects.create_user(
            email="learner@natively.com",
            username="learner",
            password="LearnerPass123!",
            role="learner",
            is_active=True,
            is_verified=True,
        )
        self.admin = User.objects.create_user(
            email="admin@natively.com",
            username="admin",
            password="AdminPass123!",
            role="admin",
            is_staff=True,
            is_active=True,
            is_verified=True,
        )

    def test_word_search_pipeline_execution_and_storage(self):
        """Verify search query executes automated pipeline and persists 3NF entry."""
        res = self.client.get("/api/v1/dictionary/search/?q=पानी")
        self.assertEqual(res.status_code, status.HTTP_200_OK)
        data = res.json()

        self.assertEqual(data["headword"], "पानी")
        self.assertEqual(data["source_language"]["code"], "ne")
        self.assertEqual(data["target_language"]["code"], "en")
        self.assertGreaterEqual(len(data["meanings"]), 1)

        # Check translation present
        first_meaning = data["meanings"][0]
        self.assertGreaterEqual(len(first_meaning["translations"]), 1)
        self.assertEqual(first_meaning["translations"][0]["translated_text"], "water")

        # Verify persisted in database
        entry_in_db = LexicalEntry.objects.filter(language=self.lang_ne, headword="पानी").first()
        self.assertIsNotNone(entry_in_db)
        self.assertTrue(entry_in_db.meanings.exists())

        # Verify pipeline execution telemetry logged
        log = PipelineExecutionLog.objects.filter(query_text="पानी").first()
        self.assertIsNotNone(log)
        self.assertEqual(log.status, "success")

    def test_cached_search_response(self):
        """Verify subsequent search for the same word returns cached result."""
        # First call populates cache
        res1 = self.client.get("/api/v1/dictionary/search/?q=पानी")
        self.assertEqual(res1.status_code, status.HTTP_200_OK)

        # Second call hits cache
        res2 = self.client.get("/api/v1/dictionary/search/?q=पानी")
        self.assertEqual(res2.status_code, status.HTTP_200_OK)
        data2 = res2.json()
        self.assertTrue(data2["meta"]["from_cache"])

    def test_phrase_search_pipeline(self):
        """Verify phrase search handles multi-word idioms."""
        res = self.client.get("/api/v1/dictionary/search/?q=ख्याल राख्नु")
        self.assertEqual(res.status_code, status.HTTP_200_OK)
        data = res.json()
        self.assertEqual(data["headword"], "ख्याल राख्नु")
        self.assertEqual(data["entry_type"], "phrase")
        self.assertGreaterEqual(len(data["meanings"]), 1)

    def test_sentence_translation_auto_routing(self):
        """Verify query containing sentence punctuation routes to translation."""
        res = self.client.get("/api/v1/dictionary/search/?q=म घर जान्छु।")
        self.assertEqual(res.status_code, status.HTTP_200_OK)
        data = res.json()
        self.assertEqual(data.get("query_type"), "sentence")
        self.assertIn("I go home", data["translation"]["translated_text"])

    def test_dedicated_sentence_translation_endpoint(self):
        """Verify POST /api/v1/dictionary/translate/ stores and retrieves translations."""
        payload = {
            "text": "म घर जान्छु",
            "source_lang": "ne",
            "target_lang": "en",
        }
        res = self.client.post("/api/v1/dictionary/translate/", data=payload, format="json")
        self.assertEqual(res.status_code, status.HTTP_200_OK)
        data = res.json()
        self.assertEqual(data["translated_text"], "I go home.")
        self.assertFalse(data["from_cache"])

        # Check DB persistent record
        record = SentenceTranslationRecord.objects.filter(
            source_language=self.lang_ne, target_language=self.lang_en
        ).first()
        self.assertIsNotNone(record)

        # Second call returns from cache
        res2 = self.client.post("/api/v1/dictionary/translate/", data=payload, format="json")
        self.assertEqual(res2.status_code, status.HTTP_200_OK)
        data2 = res2.json()
        self.assertTrue(data2["from_cache"])

    def test_content_reporting_endpoint(self):
        """Verify authenticated user can report a lexical entry or meaning."""
        # Create a test entry
        entry = LexicalEntry.objects.create(language=self.lang_en, headword="testword")
        self.client.force_authenticate(user=self.learner)

        report_payload = {
            "target_entity_type": "lexical_entry",
            "target_entity_id": str(entry.id),
            "report_type": "lexical_error",
            "description": "Definition contains typo.",
        }
        res = self.client.post("/api/v1/dictionary/report/", data=report_payload, format="json")
        self.assertEqual(res.status_code, status.HTTP_201_CREATED)

        report = UserReport.objects.filter(target_entity_id=entry.id).first()
        self.assertIsNotNone(report)
        self.assertEqual(report.reporter, self.learner)

    def test_admin_monitoring_and_automation_logs(self):
        """Verify admin can inspect pipeline execution logs while learner is forbidden."""
        # Trigger an execution to generate log
        self.client.get("/api/v1/dictionary/search/?q=घर")

        # 1. Learner attempt -> 403 Forbidden
        self.client.force_authenticate(user=self.learner)
        res_learner = self.client.get("/api/v1/admin/dictionary/automation-logs/")
        self.assertEqual(res_learner.status_code, status.HTTP_403_FORBIDDEN)

        # 2. Admin attempt -> 200 OK
        self.client.force_authenticate(user=self.admin)
        res_admin = self.client.get("/api/v1/admin/dictionary/automation-logs/")
        self.assertEqual(res_admin.status_code, status.HTTP_200_OK)
        logs = res_admin.json()
        self.assertGreaterEqual(logs["count"], 1)

    def test_admin_1click_missing_word_trigger_and_verification(self):
        """Verify admin 1-click trigger to auto-ingest missing words and verify them."""
        # Create a missing word log
        missing = MissingWordLog.objects.create(
            queried_term="किताब",
            language=self.lang_ne,
            search_count=10,
            is_resolved=False,
        )

        self.client.force_authenticate(user=self.admin)

        # Trigger ingestion
        res_trigger = self.client.post(
            f"/api/v1/admin/dictionary/missing-words/{missing.id}/trigger/"
        )
        self.assertEqual(res_trigger.status_code, status.HTTP_200_OK)

        # Verify entry created in DB
        entry = LexicalEntry.objects.filter(language=self.lang_ne, headword="किताब").first()
        self.assertIsNotNone(entry)
        missing.refresh_from_db()
        self.assertTrue(missing.is_resolved)

        # 1-click verify entry
        res_verify = self.client.patch(
            f"/api/v1/admin/dictionary/entries/{entry.id}/verify/",
            data={"action": "verify"},
            format="json",
        )
        self.assertEqual(res_verify.status_code, status.HTTP_200_OK)
        entry.refresh_from_db()
        self.assertTrue(entry.is_verified)
        self.assertEqual(entry.verification_status, "expert_verified")
        self.assertEqual(entry.confidence_score, 1.0)
