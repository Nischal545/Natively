import time
import hashlib
import logging
from typing import Optional, Dict, Any, List
from django.core.cache import cache
from django.db import transaction
from django.db.models import F

from apps.dictionary.models import (
    Language,
    PartOfSpeech,
    LexicalEntry,
    Meaning,
    Translation,
    ExampleSentence,
    GrammarExplanation,
    LexicalRelation,
    SearchHistory,
    MissingWordLog,
    SentenceTranslationRecord,
    PipelineExecutionLog,
)
from apps.dictionary.providers import get_dictionary_provider, get_translation_provider
from .normalizer import (
    normalize_unicode,
    transliterate_devanagari_to_roman,
    classify_query_type,
)
from .language_detector import detect_or_resolve_languages
from .duplicate_detector import DuplicateDetector

logger = logging.getLogger("apps.dictionary")


def _format_lexical_entry_response(
    entry: LexicalEntry,
    target_lang: Language,
    source_lang: Language,
    from_cache: bool = False,
    suggestions: Optional[List[Dict[str, Any]]] = None,
) -> Dict[str, Any]:
    """Format a 3NF LexicalEntry and its relational graphs into a unified dictionary response."""
    meanings_data = []
    meanings_qs = entry.meanings.all().select_related("part_of_speech").prefetch_related(
        "translations__target_language", "example_sentences"
    )

    for m in meanings_qs:
        # Filter translations matching target language
        translations_data = [
            {
                "id": str(t.id),
                "target_language": {
                    "code": t.target_language.iso_639_1,
                    "name": t.target_language.name,
                    "native_name": t.target_language.native_name,
                },
                "translated_text": t.translated_text,
                "transliteration": t.transliteration,
                "context_notes": t.context_notes,
                "confidence_score": t.confidence_score,
                "is_verified": t.is_verified,
                "source_type": t.source_type,
            }
            for t in m.translations.all()
            if t.target_language_id == target_lang.id
        ]

        examples_data = [
            {
                "id": str(e.id),
                "sentence_native": e.sentence_native,
                "sentence_translation": e.sentence_translation,
                "sort_order": e.sort_order,
                "audio_url": e.audio_resource.file_url if e.audio_resource else None,
            }
            for e in m.example_sentences.all()
        ]

        meanings_data.append(
            {
                "id": str(m.id),
                "part_of_speech": {
                    "code": m.part_of_speech.code,
                    "name": m.part_of_speech.name,
                },
                "definition_text": m.definition_text,
                "register": m.register,
                "sort_order": m.sort_order,
                "confidence_score": m.confidence_score,
                "source_type": m.source_type,
                "translations": translations_data,
                "examples": examples_data,
            }
        )

    # Grammar notes
    grammar_data = [
        {
            "id": str(g.id),
            "grammatical_category": g.grammatical_category,
            "explanation_text": g.explanation_text,
            "gender": g.gender,
            "number": g.number,
            "transitivity": g.transitivity,
        }
        for g in entry.grammar_explanations.all()
    ]

    # Pronunciations & Audio
    pronunciations_data = [
        {
            "id": str(p.id),
            "ipa_transcription": p.ipa_transcription,
            "romanization": p.romanization,
            "regional_dialect": p.regional_dialect,
            "is_primary": p.is_primary,
            "audio": {
                "file_url": p.audio_resource.file_url,
                "file_format": p.audio_resource.file_format,
                "duration_ms": p.audio_resource.duration_ms,
                "speaker_type": p.audio_resource.speaker_type,
            }
            if p.audio_resource
            else None,
        }
        for p in entry.pronunciations.all()
    ]

    # Synonyms and Antonyms
    synonyms = []
    antonyms = []
    for rel in entry.relations_as_source.all().select_related("target_entry"):
        item = {
            "headword": rel.target_entry.headword,
            "romanization": rel.target_entry.romanization,
            "confidence_score": rel.confidence_score,
        }
        if rel.relation_type == "synonym":
            synonyms.append(item)
        elif rel.relation_type == "antonym":
            antonyms.append(item)

    return {
        "id": str(entry.id),
        "headword": entry.headword,
        "entry_type": entry.entry_type,
        "source_language": {
            "code": entry.language.iso_639_1,
            "name": entry.language.name,
            "native_name": entry.language.native_name,
            "script_code": entry.language.script_code,
            "script_direction": entry.language.script_direction,
        },
        "target_language": {
            "code": target_lang.iso_639_1,
            "name": target_lang.name,
            "native_name": target_lang.native_name,
            "script_code": target_lang.script_code,
            "script_direction": target_lang.script_direction,
        },
        "romanization": entry.romanization,
        "phonetics_ipa": entry.phonetics_ipa,
        "etymology": entry.etymology,
        "meanings": meanings_data,
        "grammar_explanations": grammar_data,
        "pronunciations": pronunciations_data,
        "synonyms": synonyms,
        "antonyms": antonyms,
        "confidence": {
            "score": entry.confidence_score,
            "source_type": entry.source_type,
            "verification_status": entry.verification_status,
            "is_verified": entry.is_verified,
            "is_ai_generated": (entry.source_type in ["ai_generated", "automated_pipeline"]),
            "notice": (
                "Verified authentic lexicographical entry."
                if entry.is_verified
                else "Automated / AI-synthesized content. Under community and expert review."
            ),
        },
        "meta": {
            "from_cache": from_cache,
            "suggestions": suggestions or [],
        },
    }


class PipelineOrchestrator:
    """
    Automated Content Pipeline:
    1. Receive search request.
    2. Identify and resolve languages.
    3. Check Redis/memory cache.
    4. Check PostgreSQL database.
    5. Request missing info from configured AI / dictionary service.
    6. Validate, normalize, and detect duplicates.
    7. Persist reusable content to database.
    8. Telemetry logging & return structured results.
    """

    @classmethod
    def execute_dictionary_pipeline(
        cls,
        query: str,
        source_lang_code: Optional[str] = None,
        target_lang_code: Optional[str] = None,
        user=None,
    ) -> Dict[str, Any]:
        start_time = time.time()
        normalized_query = normalize_unicode(query)
        if not normalized_query:
            return {"error": "Query cannot be empty."}

        # Step 2: Language Resolution
        source_lang, target_lang = detect_or_resolve_languages(
            normalized_query, source_lang_code, target_lang_code
        )

        query_hash = hashlib.sha256(
            f"{source_lang.iso_639_1}:{target_lang.iso_639_1}:{normalized_query.lower()}".encode(
                "utf-8"
            )
        ).hexdigest()
        cache_key = f"natively:dict:{source_lang.iso_639_1}:{target_lang.iso_639_1}:{query_hash}"

        # Step 3: Cache Check
        cached_result = cache.get(cache_key)
        if cached_result:
            latency_ms = int((time.time() - start_time) * 1000)
            PipelineExecutionLog.objects.create(
                query_text=normalized_query,
                source_language=source_lang,
                target_language=target_lang,
                pipeline_stage="cache_hit",
                provider="cache",
                status="success",
                confidence_score=cached_result.get("confidence", {}).get("score", 1.0),
                latency_ms=latency_ms,
            )
            cached_result["meta"]["from_cache"] = True
            return cached_result

        # Step 4: Database Check
        entry = DuplicateDetector.find_exact_entry(source_lang, normalized_query)
        if not entry and source_lang != target_lang:
            # Check reverse translation
            reverse_entry = DuplicateDetector.find_reverse_translation_entry(
                source_lang, target_lang, normalized_query
            )
            if reverse_entry:
                entry = reverse_entry
                source_lang = reverse_entry.language

        # If found in DB, check if it has target language translations
        has_target_translations = False
        if entry:
            for m in entry.meanings.all():
                if m.translations.filter(target_language=target_lang).exists():
                    has_target_translations = True
                    break

        if entry and has_target_translations:
            latency_ms = int((time.time() - start_time) * 1000)
            result = _format_lexical_entry_response(
                entry, target_lang, source_lang, from_cache=False
            )

            # Record telemetry
            SearchHistory.objects.create(
                user=user if user and user.is_authenticated else None,
                query_text=normalized_query,
                language=source_lang,
                resolved_entry=entry,
                result_count=1,
            )
            PipelineExecutionLog.objects.create(
                query_text=normalized_query,
                source_language=source_lang,
                target_language=target_lang,
                pipeline_stage="db_hit",
                provider="postgresql_master",
                status="success",
                confidence_score=entry.confidence_score,
                latency_ms=latency_ms,
            )

            cache.set(cache_key, result, timeout=3600)
            return result

        # Step 5: Missing Information - Log & Request from Configured Services
        missing_log, _ = MissingWordLog.objects.get_or_create(
            queried_term=normalized_query,
            language=source_lang,
            defaults={"search_count": 1},
        )
        if not _:
            MissingWordLog.objects.filter(id=missing_log.id).update(
                search_count=F("search_count") + 1
            )

        provider = get_dictionary_provider()
        provider_start = time.time()
        try:
            payload = provider.lookup_word(
                normalized_query, source_lang.iso_639_1, target_lang.iso_639_1
            )
        except Exception as e:
            logger.error(f"Provider lookup error: {e}")
            payload = None

        provider_latency = int((time.time() - provider_start) * 1000)

        # Step 6 & 7: Validate, Normalize & Store Reusable Content
        if not payload or not payload.meanings:
            # Check for close spelling suggestions
            suggestions = DuplicateDetector.find_similar_suggestions(
                source_lang, normalized_query, limit=5
            )
            sugg_list = [
                {"headword": s.headword, "romanization": s.romanization} for s in suggestions
            ]

            PipelineExecutionLog.objects.create(
                query_text=normalized_query,
                source_language=source_lang,
                target_language=target_lang,
                pipeline_stage="validation_failed",
                provider=getattr(payload, "provider", "unknown") if payload else "unknown",
                status="warning",
                error_message="No valid definitions found from pipeline.",
                latency_ms=provider_latency,
            )
            return {
                "headword": normalized_query,
                "message": f"No entry found for '{normalized_query}'. Recorded in missing terms queue.",
                "meanings": [],
                "meta": {"suggestions": sugg_list, "from_cache": False},
            }

        with transaction.atomic():
            # Get or create lexical entry without duplicate collision
            if not entry:
                entry = LexicalEntry.objects.create(
                    language=source_lang,
                    headword=payload.headword,
                    entry_type=payload.entry_type,
                    romanization=payload.romanization
                    or transliterate_devanagari_to_roman(payload.headword),
                    phonetics_ipa=payload.phonetics_ipa,
                    etymology=payload.etymology,
                    source_type="ai_generated" if payload.is_ai_generated else "manual",
                    confidence_score=payload.confidence_score,
                    verification_status=payload.verification_status,
                    is_verified=not payload.is_ai_generated,
                )

            # Persist meanings and translations
            for m_item in payload.meanings:
                pos_code = m_item.part_of_speech.lower()[:50]
                pos_obj, _ = PartOfSpeech.objects.get_or_create(
                    code=pos_code,
                    defaults={"name": pos_code.capitalize()},
                )

                # Check if meaning already exists to prevent duplicate definitions
                meaning = DuplicateDetector.find_existing_meaning(
                    entry, pos_obj.id, m_item.definition_text
                )
                if not meaning:
                    meaning = Meaning.objects.create(
                        lexical_entry=entry,
                        part_of_speech=pos_obj,
                        definition_text=m_item.definition_text,
                        register=m_item.register,
                        sort_order=m_item.sort_order,
                        source_type="ai_generated" if payload.is_ai_generated else "manual",
                        confidence_score=m_item.confidence_score,
                    )

                # Add translations
                for t_item in m_item.translations:
                    t_lang = (
                        target_lang
                        if t_item.target_lang == target_lang.iso_639_1
                        else Language.objects.filter(iso_639_1=t_item.target_lang).first()
                        or target_lang
                    )
                    Translation.objects.get_or_create(
                        source_meaning=meaning,
                        target_language=t_lang,
                        translated_text=t_item.translated_text,
                        defaults={
                            "transliteration": t_item.transliteration,
                            "context_notes": t_item.context_notes,
                            "source_type": "ai_generated" if payload.is_ai_generated else "manual",
                            "confidence_score": t_item.confidence_score,
                            "is_verified": False,
                        },
                    )

                # Add example sentences
                for ex_item in m_item.example_sentences:
                    ExampleSentence.objects.get_or_create(
                        meaning=meaning,
                        sentence_native=ex_item.sentence_native,
                        translation_language=target_lang,
                        defaults={
                            "sentence_translation": ex_item.sentence_translation,
                        },
                    )

            # Grammar explanations
            for g_item in payload.grammar_explanations:
                GrammarExplanation.objects.get_or_create(
                    lexical_entry=entry,
                    grammatical_category=g_item.grammatical_category,
                    defaults={
                        "explanation_text": g_item.explanation_text,
                        "gender": g_item.gender,
                        "number": g_item.number,
                        "transitivity": g_item.transitivity,
                    },
                )

            # Synonyms & Antonyms
            for syn in payload.synonyms:
                target_syn = LexicalEntry.objects.filter(
                    language=source_lang, headword=syn
                ).first()
                if target_syn and target_syn.id != entry.id:
                    LexicalRelation.objects.get_or_create(
                        source_entry=entry,
                        target_entry=target_syn,
                        relation_type="synonym",
                        defaults={"confidence_score": 0.90},
                    )

            for ant in payload.antonyms:
                target_ant = LexicalEntry.objects.filter(
                    language=source_lang, headword=ant
                ).first()
                if target_ant and target_ant.id != entry.id:
                    LexicalRelation.objects.get_or_create(
                        source_entry=entry,
                        target_entry=target_ant,
                        relation_type="antonym",
                        defaults={"confidence_score": 0.90},
                    )

            # Mark missing word log resolved
            MissingWordLog.objects.filter(id=missing_log.id).update(is_resolved=True)

        total_latency = int((time.time() - start_time) * 1000)

        # Log pipeline storage
        PipelineExecutionLog.objects.create(
            query_text=normalized_query,
            source_language=source_lang,
            target_language=target_lang,
            pipeline_stage="saved_to_db",
            provider=payload.provider,
            status="success",
            confidence_score=payload.confidence_score,
            latency_ms=total_latency,
            tokens_used=payload.tokens_used,
            estimated_cost_usd=payload.estimated_cost_usd,
        )

        formatted_result = _format_lexical_entry_response(
            entry, target_lang, source_lang, from_cache=False
        )
        cache.set(cache_key, formatted_result, timeout=3600)
        return formatted_result

    @classmethod
    def execute_translation_pipeline(
        cls,
        text: str,
        source_lang_code: Optional[str] = None,
        target_lang_code: Optional[str] = None,
        user=None,
    ) -> Dict[str, Any]:
        """
        Translates phrases or sentences.
        Checks database cache (SentenceTranslationRecord), invokes translation
        provider on miss, stores reusable translation, and returns structured result.
        """
        start_time = time.time()
        normalized_text = normalize_unicode(text)
        if not normalized_text:
            return {"error": "Text to translate cannot be empty."}

        source_lang, target_lang = detect_or_resolve_languages(
            normalized_text, source_lang_code, target_lang_code
        )

        # Compute hash
        text_hash = hashlib.sha256(
            f"{source_lang.iso_639_1}:{target_lang.iso_639_1}:{normalized_text.lower()}".encode(
                "utf-8"
            )
        ).hexdigest()

        # Check DB sentence record cache
        cached_record = SentenceTranslationRecord.objects.filter(
            source_language=source_lang,
            target_language=target_lang,
            source_text_hash=text_hash,
        ).first()

        if cached_record:
            SentenceTranslationRecord.objects.filter(id=cached_record.id).update(
                usage_count=F("usage_count") + 1
            )
            latency_ms = int((time.time() - start_time) * 1000)

            PipelineExecutionLog.objects.create(
                query_text=normalized_text[:255],
                source_language=source_lang,
                target_language=target_lang,
                pipeline_stage="translation_served",
                provider="sentence_cache",
                status="success",
                confidence_score=cached_record.confidence_score,
                latency_ms=latency_ms,
            )

            return {
                "id": str(cached_record.id),
                "source_text": cached_record.source_text,
                "translated_text": cached_record.translated_text,
                "source_language": {
                    "code": source_lang.iso_639_1,
                    "name": source_lang.name,
                    "native_name": source_lang.native_name,
                },
                "target_language": {
                    "code": target_lang.iso_639_1,
                    "name": target_lang.name,
                    "native_name": target_lang.native_name,
                },
                "confidence_score": cached_record.confidence_score,
                "is_ai_generated": cached_record.is_ai_generated,
                "verification_status": cached_record.verification_status,
                "provider": cached_record.provider,
                "from_cache": True,
            }

        # Query translation provider
        provider = get_translation_provider()
        res = provider.translate_text(
            normalized_text, source_lang.iso_639_1, target_lang.iso_639_1
        )
        total_latency = int((time.time() - start_time) * 1000)

        # Store reusable translation
        record = SentenceTranslationRecord.objects.create(
            source_language=source_lang,
            target_language=target_lang,
            source_text=normalized_text,
            source_text_hash=text_hash,
            translated_text=res.translated_text,
            provider=res.provider,
            confidence_score=res.confidence_score,
            is_ai_generated=res.is_ai_generated,
            verification_status=res.verification_status,
            usage_count=1,
        )

        PipelineExecutionLog.objects.create(
            query_text=normalized_text[:255],
            source_language=source_lang,
            target_language=target_lang,
            pipeline_stage="translation_served",
            provider=res.provider,
            status="success",
            confidence_score=res.confidence_score,
            latency_ms=total_latency,
            tokens_used=res.tokens_used,
            estimated_cost_usd=res.estimated_cost_usd,
        )

        return {
            "id": str(record.id),
            "source_text": record.source_text,
            "translated_text": record.translated_text,
            "source_language": {
                "code": source_lang.iso_639_1,
                "name": source_lang.name,
                "native_name": source_lang.native_name,
            },
            "target_language": {
                "code": target_lang.iso_639_1,
                "name": target_lang.name,
                "native_name": target_lang.native_name,
            },
            "confidence_score": record.confidence_score,
            "is_ai_generated": record.is_ai_generated,
            "verification_status": record.verification_status,
            "provider": record.provider,
            "from_cache": False,
        }
