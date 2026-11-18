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

# OpenAI GPT-4o-mini Pricing (Per 1 Million Tokens)
# Input: $0.15 / 1M tokens ($0.00000015 / token)
# Output: $0.60 / 1M tokens ($0.00000060 / token)
OPENAI_INPUT_COST_PER_TOKEN = 0.00000015
OPENAI_OUTPUT_COST_PER_TOKEN = 0.00000060


class OpenAIProvider(BaseDictionaryProvider, BaseTranslationProvider):
    """
    OpenAI GPT-4o-mini provider for dictionary synthesis and translation.
    """

    def __init__(self, api_key: Optional[str] = None):
        self.api_key = api_key or getattr(settings, "OPENAI_API_KEY", "")
        self.model_name = getattr(settings, "OPENAI_MODEL", "gpt-4o-mini")
        self.endpoint = "https://api.openai.com/v1/chat/completions"

    def is_configured(self) -> bool:
        return bool(self.api_key and self.api_key.strip())

    def _execute_api_call_with_retry(self, prompt: str, max_retries: int = 2) -> Dict[str, Any]:
        if not self.is_configured():
            raise ValueError("OPENAI_API_KEY is not configured in settings or environment.")

        payload_data = {
            "model": self.model_name,
            "messages": [
                {
                    "role": "system",
                    "content": "You are a professional computational lexicographer and linguist. Output ONLY valid JSON adhering to the specified schema.",
                },
                {"role": "user", "content": prompt},
            ],
            "response_format": {"type": "json_object"},
            "temperature": 0.2,
        }
        json_bytes = json.dumps(payload_data).encode("utf-8")
        headers = {
            "Content-Type": "application/json",
            "Authorization": f"Bearer {self.api_key}",
        }

        for attempt in range(max_retries + 1):
            try:
                req = urllib.request.Request(
                    self.endpoint, data=json_bytes, headers=headers, method="POST"
                )
                with urllib.request.urlopen(req, timeout=12) as response:
                    body = response.read().decode("utf-8")
                    return json.loads(body)
            except urllib.error.HTTPError as e:
                status_code = e.code
                error_body = e.read().decode("utf-8", errors="replace")
                logger.warning(
                    f"OpenAI API HTTP {status_code} on attempt {attempt+1}: {error_body[:200]}"
                )
                if status_code in (429, 500, 503) and attempt < max_retries:
                    sleep_time = (2**attempt) * 0.8
                    time.sleep(sleep_time)
                    continue
                raise RuntimeError(f"OpenAI API returned HTTP {status_code}: {error_body[:200]}")
            except Exception as e:
                logger.warning(f"OpenAI API connection error on attempt {attempt+1}: {e}")
                if attempt < max_retries:
                    time.sleep(1.0)
                    continue
                raise

        raise RuntimeError("OpenAI API call failed after retries.")

    def lookup_word(
        self, query: str, source_lang: str, target_lang: str
    ) -> Optional[DictionaryPayload]:
        if not self.is_configured():
            return None

        prompt = f"""Generate a structured, accurate bilingual dictionary entry for:
Term: "{query}"
Source Language: "{source_lang}"
Target Language: "{target_lang}"

Adhere strictly to this JSON schema:
{{
  "headword": "{query}",
  "entry_type": "word" or "phrase",
  "romanization": "Latin phonetic romanization",
  "phonetics_ipa": "IPA notation or null",
  "etymology": "Brief origin or null",
  "meanings": [
    {{
      "part_of_speech": "noun | verb | adj | adv | interj",
      "definition_text": "Definition in {source_lang}",
      "register": "general | formal | colloquial | slang | literary | technical",
      "translations": [
        {{
          "target_lang": "{target_lang}",
          "translated_text": "Translation in {target_lang}",
          "transliteration": "Romanization or null",
          "context_notes": "Usage nuances or register in target language"
        }}
      ],
      "example_sentences": [
        {{
          "sentence_native": "Example sentence in {source_lang}",
          "sentence_translation": "Translation in {target_lang}"
        }}
      ]
    }}
  ],
  "grammar_explanations": [
    {{
      "grammatical_category": "Category name",
      "explanation_text": "Brief explanation"
    }}
  ],
  "synonyms": ["synonym1"],
  "antonyms": ["antonym1"]
}}"""

        try:
            res = self._execute_api_call_with_retry(prompt)
            choice = res.get("choices", [{}])[0]
            raw_json = choice.get("message", {}).get("content", "{}")
            data = json.loads(raw_json)

            usage = res.get("usage", {})
            prompt_tokens = usage.get("prompt_tokens", 0)
            completion_tokens = usage.get("completion_tokens", 0)
            total_tokens = usage.get("total_tokens", prompt_tokens + completion_tokens)
            cost = (prompt_tokens * OPENAI_INPUT_COST_PER_TOKEN) + (
                completion_tokens * OPENAI_OUTPUT_COST_PER_TOKEN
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
                provider=f"openai_{self.model_name}",
                tokens_used=total_tokens,
                estimated_cost_usd=round(cost, 6),
                is_ai_generated=True,
                verification_status="unverified",
            )
        except Exception as e:
            logger.error(f"OpenAI dictionary lookup failed: {e}")
            return None

    def translate_text(
        self, text: str, source_lang: str, target_lang: str
    ) -> TranslationResult:
        if not self.is_configured():
            raise ValueError("OPENAI_API_KEY is not configured.")

        prompt = f"""Translate accurately from {source_lang} to {target_lang}:
"{text}"

Return JSON:
{{
  "translated_text": "...",
  "confidence_score": 0.90
}}"""

        res = self._execute_api_call_with_retry(prompt)
        choice = res.get("choices", [{}])[0]
        raw_json = choice.get("message", {}).get("content", "{}")
        data = json.loads(raw_json)

        usage = res.get("usage", {})
        prompt_tokens = usage.get("prompt_tokens", 0)
        completion_tokens = usage.get("completion_tokens", 0)
        total_tokens = usage.get("total_tokens", prompt_tokens + completion_tokens)
        cost = (prompt_tokens * OPENAI_INPUT_COST_PER_TOKEN) + (
            completion_tokens * OPENAI_OUTPUT_COST_PER_TOKEN
        )

        return TranslationResult(
            source_text=text,
            translated_text=data.get("translated_text", ""),
            source_lang=source_lang,
            target_lang=target_lang,
            confidence_score=float(data.get("confidence_score", 0.90)),
            provider=f"openai_{self.model_name}",
            tokens_used=total_tokens,
            estimated_cost_usd=round(cost, 6),
            is_ai_generated=True,
            verification_status="unverified",
        )
