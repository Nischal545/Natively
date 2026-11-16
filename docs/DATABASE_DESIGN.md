# Natively – Database Design & Schema Specification

> Document Version: `2.0.0`  
> Ecosystem: PostgreSQL 15+ (UTF-8, `pg_trgm`, ICU Collation)  
> Status: **Awaiting User Review & Approval (No migrations executed)**

---

## 1. Architectural Philosophy & Normalization

The Natively database is designed under **Third Normal Form (3NF)** principles to guarantee referential integrity, eliminate data redundancy, and natively support complex non-Latin scripts (specifically **Nepali Unicode / Devanagari**) alongside English and global languages.

### Core Schema Principles:
1. **Meaning-Level Translations (Polysemy Disambiguation)**: Translations are linked directly to discrete word senses (`meanings`), not the broad headword. A word like English *spring* maps accurately to *मुहान* (water spring), *वसन्त* (season), and *कमानी* (metal coil) without translation collisions.
2. **Algorithmic Advertisement Queue**: Advertisements are strictly derived from normalized `ad_campaigns`, `ad_creatives`, `ad_placements`, and `ad_schedules`. The delivery queue is computed on-the-fly based on flight windows, priorities, and dayparting—**never as an unlinked, manually edited list**.
3. **Unified Relational Structures**: Synonyms, antonyms, and derived terms use a unified `lexical_relations` table rather than fragmented duplicate tables. Administrative users are represented via role-based access control (RBAC) on the core `users` entity rather than isolated duplicate user tables.
4. **Temporal Separation in Advertising**: Explicit separation between `playback_duration_seconds` (length of single impression) and `scheduled_start` / `scheduled_end` (campaign flight window).

---

## 2. Complete Entity-Relationship Diagram (ERD)

```mermaid
erDiagram
    LANGUAGES ||--o{ LEXICAL_ENTRIES : catalogs
    LEXICAL_ENTRIES ||--o{ MEANINGS : defines
    PARTS_OF_SPEECH ||--o{ MEANINGS : classifies
    MEANINGS ||--o{ TRANSLATIONS : translates
    LANGUAGES ||--o{ TRANSLATIONS : targets
    MEANINGS ||--o{ EXAMPLE_SENTENCES : illustrates
    LEXICAL_ENTRIES ||--o{ PRONUNCIATIONS : vocalizes
    AUDIO_RESOURCES ||--o{ PRONUNCIATIONS : hosts
    MEANINGS ||--o{ GRAMMAR_EXPLANATIONS : details
    LEXICAL_ENTRIES ||--o{ LEXICAL_RELATIONS : source
    LEXICAL_ENTRIES ||--o{ LEXICAL_RELATIONS : target

    USERS ||--|| USER_PROFILES : profiles
    USERS ||--o{ USER_AUTH_PROVIDERS : authenticates
    USERS ||--o{ USER_LANGUAGE_PREFERENCES : prefers
    LANGUAGES ||--o{ USER_LANGUAGE_PREFERENCES : references
    USERS ||--o{ VOCABULARY_COLLECTIONS : creates
    VOCABULARY_COLLECTIONS ||--o{ COLLECTION_ITEMS : contains
    LEXICAL_ENTRIES ||--o{ COLLECTION_ITEMS : references
    USERS ||--o{ LEARNING_PROGRESS : tracks
    LEXICAL_ENTRIES ||--o{ LEARNING_PROGRESS : learns
    USERS ||--o{ SEARCH_HISTORY : records
    USERS ||--o{ USER_REPORTS : reports
    USERS ||--o{ ADMIN_AUDIT_LOGS : audits

    ADVERTISERS ||--o{ AD_CAMPAIGNS : funds
    AD_CAMPAIGNS ||--o{ AD_CREATIVES : contains
    AD_CAMPAIGNS ||--o{ AD_SCHEDULES : schedules
    AD_CREATIVES ||--o{ AD_SCHEDULES : renders
    AD_PLACEMENTS ||--o{ AD_SCHEDULES : targets
    AD_SCHEDULES ||--o{ AD_EXECUTION_RECORDS : generates
    AD_SCHEDULES ||--o{ AD_ANALYTICS_DAILY : aggregates
    
    APPLICATION_CONFIGURATION {
        varchar key PK
        text value
        varchar data_type
        boolean is_public
        timestamptz updated_at
    }
```

---

## 3. Normalized Relational Schema Details

### 3.1 Authentication, Users & Identity

#### `users`
Core user identity supporting learners, contributors, moderators, and system administrators.
```sql
CREATE TABLE users (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    email VARCHAR(255) NOT NULL UNIQUE,
    username VARCHAR(150) NOT NULL UNIQUE,
    password_hash VARCHAR(255) NOT NULL,
    role VARCHAR(50) NOT NULL DEFAULT 'learner' 
        CHECK (role IN ('learner', 'contributor', 'moderator', 'admin', 'superuser')),
    is_active BOOLEAN NOT NULL DEFAULT TRUE,
    is_verified BOOLEAN NOT NULL DEFAULT FALSE,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);
```

#### `user_profiles`
Personalization and gamified learning statistics.
```sql
CREATE TABLE user_profiles (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id UUID NOT NULL UNIQUE REFERENCES users(id) ON DELETE CASCADE,
    full_name VARCHAR(150),
    avatar_url TEXT,
    bio TEXT,
    daily_study_goal_minutes INT NOT NULL DEFAULT 15,
    streak_count INT NOT NULL DEFAULT 0,
    longest_streak INT NOT NULL DEFAULT 0,
    last_active_at TIMESTAMPTZ,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);
```

#### `user_auth_providers`
Third-party OAuth identity links (e.g. Google, Apple).
```sql
CREATE TABLE user_auth_providers (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id UUID NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    provider VARCHAR(50) NOT NULL CHECK (provider IN ('google', 'apple', 'email')),
    provider_user_id VARCHAR(255) NOT NULL,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    CONSTRAINT uq_user_provider UNIQUE (provider, provider_user_id)
);
```

#### `user_reports`
User feedback, flag reports on incorrect definitions, or advertising complaints.
```sql
CREATE TABLE user_reports (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    reporter_user_id UUID REFERENCES users(id) ON DELETE SET NULL,
    report_type VARCHAR(50) NOT NULL CHECK (report_type IN ('lexical_error', 'offensive_content', 'ad_issue', 'bug')),
    target_entity_type VARCHAR(50) NOT NULL,
    target_entity_id UUID NOT NULL,
    description TEXT NOT NULL,
    status VARCHAR(30) NOT NULL DEFAULT 'pending' CHECK (status IN ('pending', 'investigating', 'resolved', 'dismissed')),
    reviewed_by_user_id UUID REFERENCES users(id) ON DELETE SET NULL,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    resolved_at TIMESTAMPTZ
);
```

---

### 3.2 Languages & Localization

#### `languages`
```sql
CREATE TABLE languages (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    iso_639_1 VARCHAR(2) NOT NULL UNIQUE,
    iso_639_3 VARCHAR(3) NOT NULL UNIQUE,
    name VARCHAR(100) NOT NULL,
    native_name VARCHAR(100) NOT NULL,
    script_code VARCHAR(10) NOT NULL DEFAULT 'Latn',
    script_direction VARCHAR(3) NOT NULL DEFAULT 'ltr' CHECK (script_direction IN ('ltr', 'rtl')),
    is_active BOOLEAN NOT NULL DEFAULT TRUE,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);
```

#### `user_language_preferences`
Tracks native tongue and target learning languages.
```sql
CREATE TABLE user_language_preferences (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id UUID NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    language_id UUID NOT NULL REFERENCES languages(id) ON DELETE RESTRICT,
    preference_type VARCHAR(30) NOT NULL CHECK (preference_type IN ('native', 'target_learning', 'ui_interface')),
    proficiency_level VARCHAR(30) NOT NULL DEFAULT 'beginner' 
        CHECK (proficiency_level IN ('beginner', 'intermediate', 'advanced', 'native')),
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    CONSTRAINT uq_user_lang_pref UNIQUE (user_id, language_id, preference_type)
);
```

---

### 3.3 Lexical Core, Translations & Linguistic Relations

#### `lexical_entries`
Headwords with UTF-8 Devanagari and Latin romanizations.
```sql
CREATE TABLE lexical_entries (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    language_id UUID NOT NULL REFERENCES languages(id) ON DELETE RESTRICT,
    headword VARCHAR(255) NOT NULL,
    romanization VARCHAR(255),
    phonetics_ipa VARCHAR(255),
    etymology TEXT,
    lemma_id UUID REFERENCES lexical_entries(id) ON DELETE SET NULL,
    is_verified BOOLEAN NOT NULL DEFAULT FALSE,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    CONSTRAINT uq_language_headword UNIQUE (language_id, headword)
);
```

#### `parts_of_speech`
```sql
CREATE TABLE parts_of_speech (
    id INT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    code VARCHAR(50) NOT NULL UNIQUE,
    name VARCHAR(100) NOT NULL,
    description TEXT
);
```

#### `meanings` (Word Senses)
Discrete semantic senses of a lexical entry.
```sql
CREATE TABLE meanings (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    lexical_entry_id UUID NOT NULL REFERENCES lexical_entries(id) ON DELETE CASCADE,
    part_of_speech_id INT NOT NULL REFERENCES parts_of_speech(id) ON DELETE RESTRICT,
    definition_text TEXT NOT NULL,
    register VARCHAR(50) DEFAULT 'general' 
        CHECK (register IN ('general', 'formal', 'colloquial', 'literary', 'slang', 'archaic', 'technical')),
    sort_order INT NOT NULL DEFAULT 1,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);
```

#### `translations`
Language-pair representations mapped semantically to specific word meanings.
```sql
CREATE TABLE translations (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    source_meaning_id UUID NOT NULL REFERENCES meanings(id) ON DELETE CASCADE,
    target_language_id UUID NOT NULL REFERENCES languages(id) ON DELETE RESTRICT,
    translated_text TEXT NOT NULL,
    transliteration TEXT,
    context_notes TEXT,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    CONSTRAINT uq_meaning_target_trans UNIQUE (source_meaning_id, target_language_id, translated_text)
);
```

#### `example_sentences`
Contextual usage sentences with parallel translations.
```sql
CREATE TABLE example_sentences (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    meaning_id UUID NOT NULL REFERENCES meanings(id) ON DELETE CASCADE,
    sentence_native TEXT NOT NULL,
    sentence_translation TEXT NOT NULL,
    translation_language_id UUID NOT NULL REFERENCES languages(id) ON DELETE RESTRICT,
    audio_resource_id UUID REFERENCES audio_resources(id) ON DELETE SET NULL,
    sort_order INT NOT NULL DEFAULT 1,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);
```

#### `grammar_explanations`
Grammar notes, declensions, genders, or conjugations.
```sql
CREATE TABLE grammar_explanations (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    meaning_id UUID REFERENCES meanings(id) ON DELETE CASCADE,
    lexical_entry_id UUID REFERENCES lexical_entries(id) ON DELETE CASCADE,
    grammatical_category VARCHAR(100) NOT NULL,
    explanation_text TEXT NOT NULL,
    gender VARCHAR(20),
    number VARCHAR(20),
    transitivity VARCHAR(20),
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);
```

#### `audio_resources` & `pronunciations`
High-fidelity authentic audio recordings.
```sql
CREATE TABLE audio_resources (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    file_url TEXT NOT NULL,
    file_format VARCHAR(10) NOT NULL DEFAULT 'mp3' CHECK (file_format IN ('mp3', 'aac', 'ogg', 'wav')),
    duration_ms INT NOT NULL,
    file_size_bytes INT NOT NULL,
    checksum_sha256 VARCHAR(64) NOT NULL,
    speaker_type VARCHAR(30) NOT NULL DEFAULT 'native_human' 
        CHECK (speaker_type IN ('native_human', 'verified_contributor', 'tts')),
    speaker_gender VARCHAR(20) DEFAULT 'unspecified',
    speaker_dialect VARCHAR(100),
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE TABLE pronunciations (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    lexical_entry_id UUID NOT NULL REFERENCES lexical_entries(id) ON DELETE CASCADE,
    audio_resource_id UUID REFERENCES audio_resources(id) ON DELETE SET NULL,
    ipa_transcription VARCHAR(255),
    romanization VARCHAR(255),
    regional_dialect VARCHAR(100) DEFAULT 'standard',
    is_primary BOOLEAN NOT NULL DEFAULT FALSE,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);
```

#### `lexical_relations` (Synonyms, Antonyms & Roots)
Unified table linking words symmetrically or directed.
```sql
CREATE TABLE lexical_relations (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    source_entry_id UUID NOT NULL REFERENCES lexical_entries(id) ON DELETE CASCADE,
    target_entry_id UUID NOT NULL REFERENCES lexical_entries(id) ON DELETE CASCADE,
    relation_type VARCHAR(30) NOT NULL 
        CHECK (relation_type IN ('synonym', 'antonym', 'hypernym', 'hyponym', 'derived')),
    confidence_score FLOAT NOT NULL DEFAULT 1.0,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    CONSTRAINT uq_lexical_relation UNIQUE (source_entry_id, target_entry_id, relation_type),
    CONSTRAINT chk_no_self_relation CHECK (source_entry_id <> target_entry_id)
);
```

---

### 3.4 Personalization, Study Decks & Learning Progress

#### `vocabulary_collections` & `collection_items`
Personal word decks created by learners.
```sql
CREATE TABLE vocabulary_collections (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id UUID NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    title VARCHAR(150) NOT NULL,
    description TEXT,
    source_language_id UUID NOT NULL REFERENCES languages(id) ON DELETE RESTRICT,
    target_language_id UUID NOT NULL REFERENCES languages(id) ON DELETE RESTRICT,
    is_public BOOLEAN NOT NULL DEFAULT FALSE,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE TABLE collection_items (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    collection_id UUID NOT NULL REFERENCES vocabulary_collections(id) ON DELETE CASCADE,
    lexical_entry_id UUID NOT NULL REFERENCES lexical_entries(id) ON DELETE CASCADE,
    user_custom_note TEXT,
    added_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    CONSTRAINT uq_collection_entry UNIQUE (collection_id, lexical_entry_id)
);
```

#### `learning_progress` (Spaced Repetition System)
Tracks SM-2 interval progress per user and word.
```sql
CREATE TABLE learning_progress (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id UUID NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    lexical_entry_id UUID NOT NULL REFERENCES lexical_entries(id) ON DELETE CASCADE,
    sm2_repetition INT NOT NULL DEFAULT 0,
    sm2_interval_days INT NOT NULL DEFAULT 1,
    sm2_ease_factor FLOAT NOT NULL DEFAULT 2.5,
    last_grade INT CHECK (last_grade BETWEEN 0 AND 5),
    next_review_date DATE NOT NULL DEFAULT CURRENT_DATE,
    total_reviews INT NOT NULL DEFAULT 0,
    last_reviewed_at TIMESTAMPTZ,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    CONSTRAINT uq_user_learning_entry UNIQUE (user_id, lexical_entry_id)
);
```

#### `search_history`
```sql
CREATE TABLE search_history (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id UUID REFERENCES users(id) ON DELETE CASCADE,
    session_key VARCHAR(64),
    query_text VARCHAR(255) NOT NULL,
    language_id UUID REFERENCES languages(id) ON DELETE SET NULL,
    resolved_entry_id UUID REFERENCES lexical_entries(id) ON DELETE SET NULL,
    result_count INT NOT NULL DEFAULT 0,
    searched_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);
```

---

### 3.5 Advertisement System (Engine & Execution Tracking)

#### `advertisers` & `ad_campaigns`
```sql
CREATE TABLE advertisers (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    company_name VARCHAR(255) NOT NULL,
    contact_name VARCHAR(255) NOT NULL,
    contact_email VARCHAR(255) NOT NULL,
    contact_phone VARCHAR(50),
    billing_address TEXT,
    is_active BOOLEAN NOT NULL DEFAULT TRUE,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE TABLE ad_campaigns (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    advertiser_id UUID NOT NULL REFERENCES advertisers(id) ON DELETE RESTRICT,
    name VARCHAR(255) NOT NULL,
    budget_total DECIMAL(12, 2) NOT NULL DEFAULT 0.00,
    start_date DATE NOT NULL,
    end_date DATE NOT NULL,
    is_paused BOOLEAN NOT NULL DEFAULT FALSE,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    CONSTRAINT chk_campaign_dates CHECK (end_date >= start_date)
);
```

#### `ad_placements`
```sql
CREATE TABLE ad_placements (
    id VARCHAR(50) PRIMARY KEY, -- e.g. 'web_search_top', 'web_dict_footer', 'mobile_banner'
    name VARCHAR(100) NOT NULL,
    platform VARCHAR(20) NOT NULL CHECK (platform IN ('web', 'mobile', 'all')),
    supported_format VARCHAR(50) NOT NULL CHECK (supported_format IN ('image', 'video', 'text_banner')),
    max_playback_duration_seconds INT NOT NULL DEFAULT 30,
    is_active BOOLEAN NOT NULL DEFAULT TRUE
);
```

#### `ad_creatives`
Stores creative reference and exact playback duration.
```sql
CREATE TABLE ad_creatives (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    campaign_id UUID NOT NULL REFERENCES ad_campaigns(id) ON DELETE CASCADE,
    name VARCHAR(255) NOT NULL,
    asset_url TEXT NOT NULL,
    asset_type VARCHAR(20) NOT NULL CHECK (asset_type IN ('image', 'video', 'html5')),
    playback_duration_seconds INT NOT NULL DEFAULT 15, -- Actual impression display duration!
    click_destination_url TEXT NOT NULL,
    alt_text VARCHAR(255) NOT NULL,
    is_approved BOOLEAN NOT NULL DEFAULT FALSE,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);
```

#### `ad_schedules`
Defines flight windows, priorities, and daily dayparting windows.
```sql
CREATE TABLE ad_schedules (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    campaign_id UUID NOT NULL REFERENCES ad_campaigns(id) ON DELETE CASCADE,
    creative_id UUID NOT NULL REFERENCES ad_creatives(id) ON DELETE RESTRICT,
    placement_id VARCHAR(50) NOT NULL REFERENCES ad_placements(id) ON DELETE RESTRICT,
    scheduled_start TIMESTAMPTZ NOT NULL,
    scheduled_end TIMESTAMPTZ NOT NULL,
    priority INT NOT NULL DEFAULT 5 CHECK (priority BETWEEN 1 AND 10),
    daily_start_time TIME,
    daily_end_time TIME,
    target_languages JSONB, -- e.g. ["ne", "en"]
    schedule_status VARCHAR(20) NOT NULL DEFAULT 'scheduled'
        CHECK (schedule_status IN ('pending', 'scheduled', 'running', 'completed', 'paused', 'expired')),
    notes TEXT,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    CONSTRAINT chk_schedule_window CHECK (scheduled_end > scheduled_start)
);
```

#### `ad_execution_records`
Detailed audit log tracking served impressions, completed playback, user dismissals, and missed/failed deliveries.
```sql
CREATE TABLE ad_execution_records (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    schedule_id UUID NOT NULL REFERENCES ad_schedules(id) ON DELETE CASCADE,
    creative_id UUID NOT NULL REFERENCES ad_creatives(id) ON DELETE CASCADE,
    placement_id VARCHAR(50) NOT NULL REFERENCES ad_placements(id) ON DELETE RESTRICT,
    execution_timestamp TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    execution_status VARCHAR(30) NOT NULL 
        CHECK (execution_status IN ('served', 'completed_playback', 'user_dismissed', 'failed', 'missed_schedule')),
    actual_playback_seconds INT NOT NULL DEFAULT 0,
    failure_reason TEXT, -- e.g. 'timeout', 'asset_404', 'client_network_error'
    client_platform VARCHAR(20) NOT NULL CHECK (client_platform IN ('web', 'mobile')),
    session_id VARCHAR(64) NOT NULL
);
```

#### `ad_analytics_daily`
Rollup aggregation for rapid dashboard queries.
```sql
CREATE TABLE ad_analytics_daily (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    schedule_id UUID NOT NULL REFERENCES ad_schedules(id) ON DELETE CASCADE,
    date DATE NOT NULL,
    impressions_count BIGINT NOT NULL DEFAULT 0,
    clicks_count BIGINT NOT NULL DEFAULT 0,
    completions_count BIGINT NOT NULL DEFAULT 0,
    failures_count BIGINT NOT NULL DEFAULT 0,
    CONSTRAINT uq_schedule_daily_stat UNIQUE (schedule_id, date)
);
```

---

### 3.6 Configuration & Administration

#### `application_configuration` (System Settings)
```sql
CREATE TABLE application_configuration (
    key VARCHAR(100) PRIMARY KEY,
    value TEXT NOT NULL,
    data_type VARCHAR(20) NOT NULL DEFAULT 'string' CHECK (data_type IN ('string', 'int', 'boolean', 'json')),
    is_public BOOLEAN NOT NULL DEFAULT FALSE,
    description TEXT,
    updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);
```

#### `admin_audit_logs`
```sql
CREATE TABLE admin_audit_logs (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id UUID NOT NULL REFERENCES users(id) ON DELETE RESTRICT,
    action VARCHAR(100) NOT NULL,
    entity_name VARCHAR(100) NOT NULL,
    entity_id VARCHAR(100) NOT NULL,
    diff_payload JSONB,
    ip_address INET,
    user_agent TEXT,
    performed_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);
```

---

## 4. Indexing Strategy

### 4.1 Full-Text & Trigram Indexing (Search Engine)
```sql
-- PostgreSQL Trigram Extension
CREATE EXTENSION IF NOT EXISTS pg_trgm;

-- Fast prefix & fuzzy matching across Devanagari and Latin scripts
CREATE INDEX idx_lexical_headword_trgm ON lexical_entries USING gin (headword gin_trgm_ops);
CREATE INDEX idx_lexical_romanization_trgm ON lexical_entries USING gin (romanization gin_trgm_ops);

-- Language filtered exact lookups
CREATE INDEX idx_lexical_lang_headword ON lexical_entries (language_id, headword);
```

### 4.2 Advertisement Active Queue Indexing
```sql
-- Powers high-speed algorithmic candidate retrieval
CREATE INDEX idx_ads_active_delivery ON ad_schedules (
    placement_id,
    schedule_status,
    scheduled_start,
    scheduled_end,
    priority DESC
);

-- Fast execution lookups by schedule
CREATE INDEX idx_ad_exec_schedule ON ad_execution_records (schedule_id, execution_timestamp DESC);
```

### 4.3 Spaced Repetition (SRS) Indexing
```sql
-- Instant retrieval of daily cards due for review
CREATE INDEX idx_learning_due_cards ON learning_progress (user_id, next_review_date);
```
