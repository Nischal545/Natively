import logging
from typing import Optional, List, Tuple
from django.db.models import Q
from apps.dictionary.models import Language, LexicalEntry, Meaning, Translation
from .normalizer import normalize_unicode

logger = logging.getLogger("apps.dictionary")


class DuplicateDetector:
    """
    Prevents duplicate entries across automated ingestion, ensures meaning-level
    disambiguation, and provides fuzzy suggestion discovery.
    """

    @staticmethod
    def find_exact_entry(language: Language, term: str) -> Optional[LexicalEntry]:
        """
        Check for exact headword match in the given language.
        Normalizes Unicode NFC to ensure accurate byte comparison.
        """
        clean_term = normalize_unicode(term)
        # 1. Exact case match or case-insensitive for Latin
        entry = LexicalEntry.objects.filter(language=language, headword=clean_term).first()
        if entry:
            return entry

        if language.script_code != "Deva":
            entry = LexicalEntry.objects.filter(
                language=language, headword__iexact=clean_term
            ).first()
            if entry:
                return entry

        # 2. Match by romanization
        entry = LexicalEntry.objects.filter(
            language=language, romanization__iexact=clean_term
        ).first()
        return entry

    @staticmethod
    def find_reverse_translation_entry(
        source_lang: Language, target_lang: Language, term: str
    ) -> Optional[LexicalEntry]:
        """
        Bi-directional traversal: If user queries a word in Target Language,
        find if any Translation text in Source Language maps to it.
        """
        clean_term = normalize_unicode(term)
        trans = (
            Translation.objects.filter(
                target_language=source_lang,
                source_meaning__lexical_entry__language=target_lang,
                translated_text__iexact=clean_term,
            )
            .select_related("source_meaning__lexical_entry")
            .first()
        )
        if trans and trans.source_meaning and trans.source_meaning.lexical_entry:
            return trans.source_meaning.lexical_entry
        return None

    @staticmethod
    def find_similar_suggestions(
        language: Language, term: str, limit: int = 5
    ) -> List[LexicalEntry]:
        """
        Discovers near-matches or spelling variants using trigram similarity or icontains.
        """
        clean_term = normalize_unicode(term)
        try:
            # PostgreSQL pg_trgm similarity lookup
            suggestions = list(
                LexicalEntry.objects.filter(
                    language=language, headword__trigram_similar=clean_term
                ).exclude(headword=clean_term)[:limit]
            )
            if suggestions:
                return suggestions
        except Exception:
            # Fallback to standard substring matching
            pass

        return list(
            LexicalEntry.objects.filter(
                language=language, headword__icontains=clean_term
            ).exclude(headword=clean_term)[:limit]
        )

    @staticmethod
    def find_existing_meaning(
        lexical_entry: LexicalEntry, part_of_speech_id: Any, definition_text: str
    ) -> Optional[Meaning]:
        """
        Checks whether a sense/meaning already exists under the lexical entry
        to avoid creating duplicate definitions.
        """
        clean_def = normalize_unicode(definition_text).lower()
        for m in lexical_entry.meanings.all():
            if (
                m.part_of_speech_id == part_of_speech_id
                and normalize_unicode(m.definition_text).lower() == clean_def
            ):
                return m
        return None
