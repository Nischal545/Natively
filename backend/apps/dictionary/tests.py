from django.test import TestCase
from django.db import IntegrityError
from apps.dictionary.models import (
    Language,
    PartOfSpeech,
    LexicalEntry,
    Meaning,
    Translation,
    LexicalRelation,
)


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
