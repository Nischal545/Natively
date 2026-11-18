import json
import logging
import time
import urllib.request
import urllib.error
from django.conf import settings
from typing import Optional, Dict, Any
from .base import (
    BaseDictionaryProvider,
    BaseTranslationProvider,
    DictionaryPayload,
    MeaningPayload,
    TranslationItem,
    ExampleItem,
    GrammarPayload,
    TranslationResult,
)

logger = logging.getLogger("apps.dictionary")

# Gemini 1.5 Flash Pricing (Per 1 Million Tokens)
# Input: $0.075 / 1M tokens ($0.000000075 / token)
# Output: $0.30 / 1M tokens ($0.00000030 / token)
GEMINI_INPUT_COST_PER_TOKEN = 0.000000075
GEMINI_OUTPUT_COST_PER_TOKEN = 0.000000300


class GeminiProvider(BaseDictionaryProvider, BaseTranslationProvider):
    """
    Google Gemini 1.5 Flash provider for contextual dictionary enrichment
    and neural machine translation.
    """

    def __init__(self, api_key: Optional[str] = None):
        self.api_key = api_key or getattr(settings, "GEMINI_API_KEY", "")
        self.model_name = getattr(settings, "GEMINI_MODEL", "gemini-1.5-flash")
        self.endpoint = (
            f"https://generativelanguage.googleapis.com/v1beta/models/{self.model_name}:generateContent"
        )

    def is_configured(self) -> bool:
        return bool(self.api_key and self.api_key.strip())

    def _execute_api_call_with_retry(self, prompt: str, max_retries: int = 2) -> Dict[str, Any]:
        if not self.is_configured():
            raise ValueError("GEMINI_API_KEY is not configured in settings or environment.")

        url = f"{self.endpoint}?key={self.api_key}"
        payload_data = {
            "contents": [{"parts": [{"text": prompt}]}],
            "generationConfig": {
                "temperature": 0.2,
                "responseMimeType": "application/json",
            },
        }
        json_bytes = json.dumps(payload_data).encode("utf-8")
        headers = {"Content-Type": "application/json"}

        for attempt in range(max_retries + 1):
            try:
                req = urllib.request.Request(url, data=json_bytes, headers=headers, method="POST")
                with urllib.request.urlopen(req, timeout=12) as response:
                    body = response.read().decode("utf-8")
                    return json.loads(body)
            except urllib.error.HTTPError as e:
                status_code = e.code
                error_body = e.read().decode("utf-8", errors="replace")
                logger.warning(
                    f"Gemini API HTTP {status_code} on attempt {attempt+1}: {error_body[:200]}"
                )
                if status_code in (429, 500, 503) and attempt < max_retries:
                    sleep_time = (2**attempt) * 0.8
                    time.sleep(sleep_time)
                    continue
                raise RuntimeError(f"Gemini API returned HTTP {status_code}: {error_body[:200]}")
            except Exception as e:
                logger.warning(f"Gemini API connection error on attempt {attempt+1}: {e}")
                if attempt < max_retries:
                    time.sleep(1.0)
                    continue
                raise

        raise RuntimeError("Gemini API call failed after retries.")

    def lookup_word(
        self, query: str, source_lang: str, target_lang: str
    ) -> Optional[DictionaryPayload]:
        if not self.is_configured():
            logger.info("Gemini provider not configured; skipping.")
            return None

        prompt = f"""You are an expert bilingual lexicographer and linguist for Natively.
Generate a structured, accurate bilingual dictionary entry for:
Term: "{query}"
Source Language: "{source_lang}"
Target Language: "{target_lang}"

Return valid JSON adhering strictly to this schema:
{{
  "headword": "{query}",
  "entry_type": "word" or "phrase",
  "romanization": "Latin phonetic romanization",
  "phonetics_ipa": "IPA notation e.g. /.../ or null",
  "etymology": "Brief historical origin or null",
  "meanings": [
    {{
      "part_of_speech": "noun | verb | adj | adv | interj | pronoun | prep | conj",
      "definition_text": "Precise definition in {source_lang}",
      "register": "general | formal | colloquial | slang | literary | technical",
      "translations": [
        {{
          "target_lang": "{target_lang}",
          "translated_text": "Primary translation in {target_lang}",
          "transliteration": "Optional romanization or null",
          "context_notes": "Usage nuances or register in target language"
        }}
      ],
      "example_sentences": [
        {{
          "sentence_native": "Authentic example sentence in {source_lang}",
          "sentence_translation": "Natural translation in {target_lang}"
        }}
      ]
    }}
  ],
  "grammar_explanations": [
    {{
      "grammatical_category": "Grammatical feature name",
      "explanation_text": "Brief educational explanation of inflection, gender, or transitivity"
    }}
  ],
  "synonyms": ["synonym1", "synonym2"],
  "antonyms": ["antonym1"]
}}"""

        try:
            start_time = time.time()
            res = self._execute_api_call_with_retry(prompt)
            latency_ms = int((time.time() - start_time) * 1000)

            candidates = res.get("candidates", [])
            if not candidates:
                return None

            content_text = candidates[0].get("content", {}).get("parts", [{}])[0].get("text", "{}")
            data = json.loads(content_text)

            # Token usage & cost estimation
            usage_metadata = res.get("usageMetadata", {})
            prompt_tokens = usage_metadata.get("promptTokenCount", 0)
            candidates_tokens = usage_metadata.get("candidatesTokenCount", 0)
            total_tokens = prompt_tokens + candidates_tokens
            cost = (prompt_tokens * GEMINI_INPUT_COST_PER_TOKEN) + (
                candidates_tokens * GEMINI_OUTPUT_COST_PER_TOKEN
            )

            meanings = []
            for i, m in enumerate(data.get("meanings", []), start=1):
                trans_items = [
                    TranslationItem(
                        target_lang=t.get("target_lang", target_lang),
                        translated_text=t.get("translated_text", ""),
                        transliteration=t.get("transliteration"),
                        context_notes=t.get("context_notes"),
                        confidence_score=0.88,
                    )
                    for t in m.get("translations", [])
                ]
                ex_items = [
                    ExampleItem(
                        sentence_native=e.get("sentence_native", ""),
                        sentence_translation=e.get("sentence_translation", ""),
                        translation_language=target_lang,
                    )
                    for e in m.get("example_sentences", [])
                ]
                meanings.append(
                    MeaningPayload(
                        part_of_speech=m.get("part_of_speech", "noun"),
                        definition_text=m.get("definition_text", ""),
                        register=m.get("register", "general"),
                        sort_order=i,
                        translations=trans_items,
                        example_sentences=ex_items,
                        confidence_score=0.88,
                    )
                )

            grammar_items = [
                GrammarPayload(
                    grammatical_category=g.get("grammatical_category", "General"),
                    explanation_text=g.get("explanation_text", ""),
                )
                for g in data.get("grammar_explanations", [])
            ]

            return DictionaryPayload(
                headword=data.get("headword", query),
                source_language=source_lang,
                target_language=target_lang,
                entry_type=data.get("entry_type", "word"),
                romanization=data.get("romanization"),
                phonetics_ipa=data.get("phonetics_ipa"),
                etymology=data.get("etymology"),
                meanings=meanings,
                grammar_explanations=grammar_items,
                synonyms=data.get("synonyms", []),
                antonyms=data.get("antonyms", []),
                confidence_score=0.88,
                provider=f"gemini_{self.model_name}",
                tokens_used=total_tokens,
                estimated_cost_usd=round(cost, 6),
                is_ai_generated=True,
                verification_status="unverified",
            )
        except Exception as e:
            logger.error(f"Gemini dictionary lookup failed: {e}")
            return None

    def translate_text(
        self, text: str, source_lang: str, target_lang: str
    ) -> TranslationResult:
        if not self.is_configured():
            raise ValueError("GEMINI_API_KEY is not configured.")

        prompt = f"""You are a professional machine translator.
Translate the following text from {source_lang} to {target_lang}.
Maintain tone, idiomatic accuracy, and natural syntax.

Text: "{text}"

Return valid JSON adhering strictly to:
{{
  "translated_text": "accurate translation in {target_lang}",
  "confidence_score": 0.90
}}"""

        res = self._execute_api_call_with_retry(prompt)
        candidates = res.get("candidates", [])
        content_text = candidates[0].get("content", {}).get("parts", [{}])[0].get("text", "{}")
        data = json.loads(content_text)

        usage = res.get("usageMetadata", {})
        prompt_tokens = usage.get("promptTokenCount", 0)
        candidates_tokens = usage.get("candidatesTokenCount", 0)
        total_tokens = prompt_tokens + candidates_tokens
        cost = (prompt_tokens * GEMINI_INPUT_COST_PER_TOKEN) + (
            candidates_tokens * GEMINI_OUTPUT_COST_PER_TOKEN
        )

        return TranslationResult(
            source_text=text,
            translated_text=data.get("translated_text", ""),
            source_lang=source_lang,
            target_lang=target_lang,
            confidence_score=float(data.get("confidence_score", 0.90)),
            provider=f"gemini_{self.model_name}",
            tokens_used=total_tokens,
            estimated_cost_usd=round(cost, 6),
            is_ai_generated=True,
            verification_status="unverified",
        )
