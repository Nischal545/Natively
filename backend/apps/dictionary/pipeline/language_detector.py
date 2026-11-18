import logging
from typing import Tuple, Optional
from apps.dictionary.models import Language
from .normalizer import is_devanagari_script, normalize_unicode

logger = logging.getLogger("apps.dictionary")


def detect_or_resolve_languages(
    text: str,
    source_lang_code: Optional[str] = None,
    target_lang_code: Optional[str] = None,
) -> Tuple[Language, Language]:
    """
    Resolves source and target Language model instances.
    If explicit language codes are provided, validates them against the database.
    If not provided, automatically detects based on script characteristics:
      - Devanagari script -> Source: Nepali ('ne'), Target: English ('en')
      - Latin / other -> Source: English ('en'), Target: Nepali ('ne')
    Language-pair independent: can resolve any active language in the DB.
    """
    clean_text = normalize_unicode(text)

    # 1. Resolve or detect source language
    if source_lang_code:
        source_lang = Language.objects.filter(
            iso_639_1=source_lang_code.lower(), is_active=True
        ).first()
        if not source_lang:
            # Fallback by 3-letter code
            source_lang = Language.objects.filter(
                iso_639_3=source_lang_code.lower(), is_active=True
            ).first()
    else:
        # Script-based detection
        if is_devanagari_script(clean_text):
            source_lang = Language.objects.filter(iso_639_1="ne").first()
        else:
            source_lang = Language.objects.filter(iso_639_1="en").first()

    # Safety fallback if DB has no languages
    if not source_lang:
        source_lang, _ = Language.objects.get_or_create(
            iso_639_1="ne" if is_devanagari_script(clean_text) else "en",
            defaults={
                "iso_639_3": "nep" if is_devanagari_script(clean_text) else "eng",
                "name": "Nepali" if is_devanagari_script(clean_text) else "English",
                "native_name": "नेपाली" if is_devanagari_script(clean_text) else "English",
                "script_code": "Deva" if is_devanagari_script(clean_text) else "Latn",
            },
        )

    # 2. Resolve or detect target language
    if target_lang_code:
        target_lang = Language.objects.filter(
            iso_639_1=target_lang_code.lower(), is_active=True
        ).first()
        if not target_lang:
            target_lang = Language.objects.filter(
                iso_639_3=target_lang_code.lower(), is_active=True
            ).first()
    else:
        # If source is Nepali, default target is English; otherwise Nepali
        target_code = "en" if source_lang.iso_639_1 == "ne" else "ne"
        target_lang = Language.objects.filter(iso_639_1=target_code).first()

    if not target_lang:
        target_code = "en" if source_lang.iso_639_1 == "ne" else "ne"
        target_lang, _ = Language.objects.get_or_create(
            iso_639_1=target_code,
            defaults={
                "iso_639_3": "eng" if target_code == "en" else "nep",
                "name": "English" if target_code == "en" else "Nepali",
                "native_name": "English" if target_code == "en" else "नेपाली",
                "script_code": "Latn" if target_code == "en" else "Deva",
            },
        )

    return source_lang, target_lang
