import logging
from django.conf import settings
from typing import Optional
from .base import BaseDictionaryProvider, BaseTranslationProvider, DictionaryPayload, TranslationResult
from .offline_provider import OfflineRuleBasedProvider
from .gemini_provider import GeminiProvider
from .openai_provider import OpenAIProvider

logger = logging.getLogger("apps.dictionary")


class FallbackChainedDictionaryProvider(BaseDictionaryProvider):
    """
    Tries the primary provider; if unavailable, unconfigured, or fails,
    seamlessly falls back to the secondary (offline) provider.
    """

    def __init__(self, primary: BaseDictionaryProvider, fallback: BaseDictionaryProvider):
        self.primary = primary
        self.fallback = fallback

    def lookup_word(
        self, query: str, source_lang: str, target_lang: str
    ) -> Optional[DictionaryPayload]:
        # Attempt primary provider if configured
        if hasattr(self.primary, "is_configured") and self.primary.is_configured():
            try:
                res = self.primary.lookup_word(query, source_lang, target_lang)
                if res and res.meanings:
                    return res
            except Exception as e:
                logger.warning(
                    f"Primary provider {getattr(self.primary, 'model_name', 'external')} failed: {e}. Falling back."
                )

        # Fallback provider
        return self.fallback.lookup_word(query, source_lang, target_lang)


class FallbackChainedTranslationProvider(BaseTranslationProvider):
    """
    Tries primary translation provider; falls back to secondary on failure.
    """

    def __init__(self, primary: BaseTranslationProvider, fallback: BaseTranslationProvider):
        self.primary = primary
        self.fallback = fallback

    def translate_text(
        self, text: str, source_lang: str, target_lang: str
    ) -> TranslationResult:
        if hasattr(self.primary, "is_configured") and self.primary.is_configured():
            try:
                return self.primary.translate_text(text, source_lang, target_lang)
            except Exception as e:
                logger.warning(
                    f"Primary translation provider failed: {e}. Falling back to offline engine."
                )

        return self.fallback.translate_text(text, source_lang, target_lang)


def get_dictionary_provider() -> BaseDictionaryProvider:
    provider_name = getattr(settings, "DICTIONARY_AI_PROVIDER", "gemini").lower()
    offline = OfflineRuleBasedProvider()

    if provider_name == "openai":
        primary = OpenAIProvider()
        return FallbackChainedDictionaryProvider(primary=primary, fallback=offline)
    elif provider_name == "gemini":
        primary = GeminiProvider()
        return FallbackChainedDictionaryProvider(primary=primary, fallback=offline)
    else:
        return offline


def get_translation_provider() -> BaseTranslationProvider:
    provider_name = getattr(settings, "DICTIONARY_AI_PROVIDER", "gemini").lower()
    offline = OfflineRuleBasedProvider()

    if provider_name == "openai":
        primary = OpenAIProvider()
        return FallbackChainedTranslationProvider(primary=primary, fallback=offline)
    elif provider_name == "gemini":
        primary = GeminiProvider()
        return FallbackChainedTranslationProvider(primary=primary, fallback=offline)
    else:
        return offline
