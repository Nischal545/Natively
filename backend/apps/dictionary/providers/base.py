import logging
from abc import ABC, abstractmethod
from typing import List, Dict, Any, Optional
from dataclasses import dataclass, field

logger = logging.getLogger("apps.dictionary")


@dataclass
class TranslationItem:
    target_lang: str
    translated_text: str
    transliteration: Optional[str] = None
    context_notes: Optional[str] = None
    confidence_score: float = 0.85


@dataclass
class ExampleItem:
    sentence_native: str
    sentence_translation: str
    translation_language: str = "en"


@dataclass
class MeaningPayload:
    part_of_speech: str  # e.g., 'noun', 'verb', 'adj', 'adv', 'interj', etc.
    definition_text: str
    register: str = "general"
    sort_order: int = 1
    translations: List[TranslationItem] = field(default_factory=list)
    example_sentences: List[ExampleItem] = field(default_factory=list)
    confidence_score: float = 0.85


@dataclass
class GrammarPayload:
    grammatical_category: str
    explanation_text: str
    gender: Optional[str] = None
    number: Optional[str] = None
    transitivity: Optional[str] = None


@dataclass
class DictionaryPayload:
    headword: str
    source_language: str
    target_language: str
    entry_type: str = "word"  # 'word' or 'phrase'
    romanization: Optional[str] = None
    phonetics_ipa: Optional[str] = None
    etymology: Optional[str] = None
    meanings: List[MeaningPayload] = field(default_factory=list)
    grammar_explanations: List[GrammarPayload] = field(default_factory=list)
    synonyms: List[str] = field(default_factory=list)
    antonyms: List[str] = field(default_factory=list)
    confidence_score: float = 0.85
    provider: str = "generic_provider"
    tokens_used: int = 0
    estimated_cost_usd: float = 0.0
    is_ai_generated: bool = True
    verification_status: str = "unverified"


@dataclass
class TranslationResult:
    source_text: str
    translated_text: str
    source_lang: str
    target_lang: str
    confidence_score: float = 0.85
    provider: str = "generic_provider"
    tokens_used: int = 0
    estimated_cost_usd: float = 0.0
    is_ai_generated: bool = True
    verification_status: str = "unverified"


class BaseDictionaryProvider(ABC):
    """Abstract provider for dictionary enrichment and linguistic synthesis."""

    @abstractmethod
    def lookup_word(
        self, query: str, source_lang: str, target_lang: str
    ) -> Optional[DictionaryPayload]:
        """Fetch or synthesize rich lexicographical data for query."""
        pass


class BaseTranslationProvider(ABC):
    """Abstract provider for phrase and sentence translation."""

    @abstractmethod
    def translate_text(
        self, text: str, source_lang: str, target_lang: str
    ) -> TranslationResult:
        """Translate text between source and target language pairs."""
        pass
