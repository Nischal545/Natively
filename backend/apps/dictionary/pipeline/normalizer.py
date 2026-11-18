import re
import unicodedata
from typing import Tuple

# Standard Devanagari character mappings to Latin phonetics
DEVANAGARI_CONSONANTS = {
    "क": "k", "ख": "kh", "ग": "g", "घ": "gh", "ङ": "ng",
    "च": "ch", "छ": "chh", "ज": "j", "झ": "jh", "ञ": "ny",
    "ट": "t", "ठ": "th", "ड": "d", "ढ": "dh", "ण": "n",
    "त": "t", "थ": "th", "द": "d", "ध": "dh", "न": "n",
    "प": "p", "फ": "ph", "ब": "b", "भ": "bh", "म": "m",
    "य": "y", "र": "r", "ल": "l", "व": "w", "श": "sh",
    "ष": "sh", "स": "s", "ह": "h", "क्ष": "ksh", "त्र": "tr", "ज्ञ": "gy",
}

DEVANAGARI_VOWELS = {
    "अ": "a", "आ": "aa", "इ": "i", "ई": "ee", "उ": "u", "ऊ": "oo",
    "ऋ": "ri", "ए": "e", "ऐ": "ai", "ओ": "o", "औ": "au",
    "ा": "aa", "ि": "i", "ी": "ee", "ु": "u", "ू": "oo",
    "ृ": "ri", "े": "e", "ै": "ai", "ो": "o", "ौ": "au",
    "ं": "n", "ँ": "n", "ः": "h", "्": "",
}


def normalize_unicode(text: str) -> str:
    """Normalize text to Unicode Form C (NFC) and strip trailing/leading whitespace."""
    if not text:
        return ""
    return unicodedata.normalize("NFC", text).strip()


def is_devanagari_script(text: str) -> bool:
    """Check if the string primarily contains Devanagari characters (U+0900 to U+097F)."""
    for ch in text:
        if "\u0900" <= ch <= "\u097f":
            return True
    return False


def transliterate_devanagari_to_roman(text: str) -> str:
    """
    Algorithmic rule-based transliterator for Devanagari to standardized Latin phonetics.
    """
    normalized = normalize_unicode(text)
    output = []
    i = 0
    chars = list(normalized)
    length = len(chars)

    while i < length:
        ch = chars[i]
        next_ch = chars[i + 1] if i + 1 < length else None

        if ch in DEVANAGARI_CONSONANTS:
            base_cons = DEVANAGARI_CONSONANTS[ch]
            if next_ch == "्":  # Halant (suppresses inherent 'a')
                output.append(base_cons)
                i += 2
                continue
            elif next_ch in DEVANAGARI_VOWELS and next_ch != "्":  # Matra vowel sign
                output.append(base_cons + DEVANAGARI_VOWELS[next_ch])
                i += 2
                continue
            else:
                # Inherent vowel 'a'
                output.append(base_cons + ("a" if next_ch else ""))
                i += 1
                continue
        elif ch in DEVANAGARI_VOWELS:
            output.append(DEVANAGARI_VOWELS[ch])
            i += 1
        elif ch.isspace() or ch in "-_/.,!?।":
            output.append(ch)
            i += 1
        else:
            output.append(ch)
            i += 1

    result = "".join(output).strip()
    return re.sub(r"\s+", " ", result)


def classify_query_type(query: str) -> str:
    """
    Classify query into 'word', 'phrase', or 'sentence'.
    """
    normalized = normalize_unicode(query)
    # Check for sentence terminators: '.', '!', '?', '।', '\n'
    if any(p in normalized for p in [".", "!", "?", "।", "\n"]):
        return "sentence"

    words = normalized.split()
    if len(words) == 1:
        return "word"
    elif len(words) <= 4:
        return "phrase"
    else:
        return "sentence"
