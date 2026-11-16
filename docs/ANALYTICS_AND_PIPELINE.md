# Natively – Analytics & Automated Dictionary Pipeline

---

## 1. Analytics Requirements

### 1.1 Lexical & Search Intelligence
* **Search Volume & Trending Terms**: Aggregates top queried words by daily, weekly, and monthly intervals to power the "Trending Words" discovery section.
* **Missing Word Logging**: Every search returning 0 results automatically increments or creates a record in `missing_word_logs`.
  * Allows lexicographers to identify high-demand words currently absent from the dictionary.
  * Captures timestamp, queried term, source script (Latin vs. Devanagari), and target language.

### 1.2 Advertisement Performance Metrics
* **Impression Tracking**: Incremented when an active ad is delivered and rendered in viewport for at least 1 second.
* **Click-Through Tracking**: Incremented when a user clicks the creative to navigate to the target advertiser destination.
* **Playback Completion Tracking**: For video or timed creative assets, track 25%, 50%, 75%, and 100% playback duration milestones.
* **Click-Through Rate (CTR)**: Automatically calculated as `(Clicks / Impressions) * 100`.

### 1.3 Learner Retention Analytics
* **Daily Active Learners (DAL)**: Count of unique authenticated users completing at least one flashcard review.
* **Retention Curve**: Aggregate distribution of ease factors and repetition counts across all users.
* **Deck Completion Rate**: Percentage of scheduled review cards completed per user.

### 1.4 Privacy & Compliance
* All analytics events record anonymized identifiers (e.g., hashed user IDs or truncated IP addresses).
* Zero tracking of personal user identifiers to third-party ad brokers.

---

## 2. Automated Dictionary Pipeline Requirements

```mermaid
flowchart TD
    RawData["Raw Lexical Sources<br/>(CSV / JSON / Submissions)"] --> IngestionWorker["Batch Ingestion Worker"]
    
    subgraph Pipeline ["Automated Normalization & Verification Pipeline"]
        IngestionWorker --> UnicodeNorm["Unicode NFC Normalization<br/>(Nepali Devanagari Standardization)"]
        UnicodeNorm --> TranslitGen["Automated Transliteration Engine<br/>(Devanagari to Romanized Phonetics)"]
        TranslitGen --> SanityChecks["Sanity & Quality Audits<br/>(No broken glyphs, POS validation)"]
        SanityChecks --> Deduplication["Duplicate Detection & Merge Logic"]
    end
    
    Deduplication --> Confidence{"High Confidence & Clean?"}
    Confidence -->|"Yes (> 95% Confidence)"| AutoStaging["Staged for Quick Approval"]
    Confidence -->|"Flagged / Ambiguous"| ModerationQueue["Direct to Lexicographer Review Queue"]
    
    AutoStaging --> AdminPublish["Admin 1-Click Publish"]
    ModerationQueue --> ManualReview["Lexicographer Edit & Approve"]
    
    AdminPublish --> LiveDB[("PostgreSQL Master Dictionary")]
    ManualReview --> LiveDB
    LiveDB --> InvalidateCache["Invalidate Redis Cache & Re-index"]
```

### 2.1 Unicode Normalization Standard
* All incoming Nepali text must undergo Unicode Normalization Form C (`NFC`) to ensure consistent byte representation of combined vowel signs and halants:
  ```python
  import unicodedata
  normalized_text = unicodedata.normalize('NFC', raw_text)
  ```
* Reject any strings containing non-standard ASCII font encodings (e.g., legacy Preeti / Kantipur font encodings) unless pre-converted through an official Unicode transliteration parser.

### 2.2 Automated Transliteration
* When a Devanagari word is ingested without a phonetic romanization, the pipeline executes an automated rule-based transliterator mapping Devanagari graphemes to standardized Latin phonetics (e.g. `नमस्कार` -> `namaskar`).
* Transliteration outputs remain editable by editors in the curation interface.

### 2.3 Quality Gate & Sanity Checks
* Verify presence of at least one valid Part of Speech (`POS`).
* Ensure definition is non-empty and contains at least 3 characters.
* Detect and eliminate duplicate entries sharing the same headword and language code by automatically attaching new definitions as additional senses under the existing lexical entry.
