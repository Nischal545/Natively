# Natively – Database Requirements & Schema Design

---

## 1. Entity-Relationship Diagram (ERD)

```mermaid
erDiagram
    LANGUAGES ||--o{ LEXICAL_ENTRIES : contains
    LEXICAL_ENTRIES ||--o{ DEFINITIONS : has
    PARTS_OF_SPEECH ||--o{ DEFINITIONS : categorizes
    DEFINITIONS ||--o{ EXAMPLE_SENTENCES : illustrates
    LEXICAL_ENTRIES ||--o{ AUDIO_PRONUNCIATIONS : vocalizes
    LEXICAL_ENTRIES ||--o{ LEXICAL_RELATIONS : links
    
    USERS ||--|| USER_PROFILES : has
    USERS ||--o{ STUDY_DECKS : owns
    STUDY_DECKS ||--o{ DECK_CARDS : contains
    LEXICAL_ENTRIES ||--o{ DECK_CARDS : references
    
    USERS ||--o{ ADVERTISEMENTS : creates
    SYSTEM_SETTINGS ||--o{ USERS : modifies
    LANGUAGES ||--o{ MISSING_WORD_LOGS : targets

    LANGUAGES {
        uuid id PK
        varchar_10 code UK "e.g. ne, en"
        varchar_100 name
        varchar_100 native_name "e.g. नेपाली"
        varchar_10 script_direction "ltr / rtl"
        boolean is_active
    }

    LEXICAL_ENTRIES {
        uuid id PK
        uuid language_id FK
        varchar_255 headword "UTF-8 / Devanagari"
        varchar_255 romanization "Phonetic Latin"
        varchar_255 phonetics_ipa
        text etymology
        timestamptz created_at
        timestamptz updated_at
    }

    PARTS_OF_SPEECH {
        int id PK
        varchar_50 code UK "noun, verb, adj"
        varchar_100 name
    }

    DEFINITIONS {
        uuid id PK
        uuid lexical_entry_id FK
        int part_of_speech_id FK
        text definition_text
        varchar_50 register "formal, colloquial, literary"
        int sort_order
    }

    EXAMPLE_SENTENCES {
        uuid id PK
        uuid definition_id FK
        text sentence_native
        text sentence_translation
        uuid translation_language_id FK
    }

    AUDIO_PRONUNCIATIONS {
        uuid id PK
        uuid lexical_entry_id FK
        text audio_url
        varchar_50 dialect "e.g. Kathmandu, Eastern"
        varchar_20 speaker_gender
        int duration_ms
    }

    USERS {
        uuid id PK
        varchar_255 email UK
        varchar_150 username UK
        varchar_128 password_hash
        varchar_50 role "learner, moderator, admin"
        boolean is_active
        timestamptz created_at
    }

    DECK_CARDS {
        uuid id PK
        uuid deck_id FK
        uuid lexical_entry_id FK
        int sm2_repetition "Consecutive successful reviews"
        int sm2_interval_days "Days until next review"
        float sm2_ease_factor "Difficulty modifier default 2.5"
        date next_review_date
        timestamptz last_reviewed_at
    }

    ADVERTISEMENTS {
        uuid id PK
        varchar_255 name "Internal identifier"
        varchar_255 advertiser_name
        varchar_255 campaign_name
        varchar_50 placement "search_top, dict_footer, mobile_interstitial"
        text creative_url
        varchar_20 creative_type "image, banner, video"
        int playback_duration_seconds "Display duration (e.g. 15s)"
        timestamptz scheduled_start "Campaign activation"
        timestamptz scheduled_end "Campaign termination"
        int priority "1 (lowest) to 10 (highest)"
        varchar_20 status "pending, scheduled, running, completed, paused, expired"
        text notes "Internal notes"
        bigint impressions_count
        bigint clicks_count
        uuid created_by_id FK
    }

    SYSTEM_SETTINGS {
        varchar_100 key PK "e.g. ADVERTISING_CONTACT_EMAIL"
        text value "e.g. example@gmail.com"
        boolean is_public "Safe to expose in /api/v1/config/public/"
        text description
        timestamptz updated_at
    }

    MISSING_WORD_LOGS {
        uuid id PK
        varchar_255 queried_term
        uuid language_id FK
        bigint search_count
        timestamptz last_queried_at
        boolean is_resolved
    }
```

---

## 2. Table Specifications & Indexing Strategy

### 2.1 Lexical Search Indexing (PostgreSQL)
To provide instant autocomplete and search across both Devanagari and Latin characters:
* **Extension**: `CREATE EXTENSION IF NOT EXISTS pg_trgm;`
* **Headword Trigram Index**:
  ```sql
  CREATE INDEX idx_lexical_headword_trgm ON lexical_entries USING gin (headword gin_trgm_ops);
  ```
* **Romanization Trigram Index**:
  ```sql
  CREATE INDEX idx_lexical_romanization_trgm ON lexical_entries USING gin (romanization gin_trgm_ops);
  ```
* **Exact Match & Language Compound Index**:
  ```sql
  CREATE INDEX idx_lexical_lang_headword ON lexical_entries (language_id, headword);
  ```

### 2.2 Advertisement Execution Indexing
The advertisement scheduling query executes frequently to retrieve active creatives for specific placements:
```sql
CREATE INDEX idx_ads_scheduling ON advertisements (
    status,
    placement,
    scheduled_start,
    scheduled_end,
    priority DESC
);
```
* **Active Ad Filter Logic**:
  ```sql
  SELECT * FROM advertisements
  WHERE status = 'running'
    AND placement = :placement
    AND scheduled_start <= NOW()
    AND scheduled_end > NOW()
  ORDER BY priority DESC, created_at ASC
  LIMIT 1;
  ```

### 2.3 Unicode & Devanagari Collation
* PostgreSQL database will be initialized with `ENCODING = 'UTF8'` and `LC_COLLATE = 'C'` (or ICU-based Nepali locale collation `ne-NP-x-icu`) to ensure correct sorting of Nepali vowels and consonants (`अ`, `आ`, `इ` ... `क`, `ख`, `ग`).
