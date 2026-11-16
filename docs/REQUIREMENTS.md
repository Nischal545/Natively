# Natively – Functional & Non-Functional Requirements

---

## 1. Functional Requirements

### 1.1 Dictionary & Lexical Engine
* **FR-DICT-01: Instant Multilingual Search**: The system must provide real-time prefix, exact-match, and substring search across headwords, romanized transliterations, and native scripts (specifically Nepali Devanagari).
* **FR-DICT-02: Script-Agnostic Querying**: Users must be able to search Nepali words using either native Devanagari script (e.g., `नमस्ते`) or standard English romanization (e.g., `namaste`).
* **FR-DICT-03: Rich Lexical Entry Anatomy**:
  * Headword, ISO language code, script metadata.
  * Phonetic transcription (IPA) and romanized phonetic pronunciation.
  * Audio pronunciation playback reference (with audio stream URL, speaker gender/dialect, and playback speed options).
  * Categorized Parts of Speech (Noun, Verb, Adjective, Adverb, Idiom, etc.).
  * Multiple contextual definitions/senses with register tags (formal, colloquial, literary, archaic).
  * Usage example sentences with parallel translations in target languages.
  * Lexical relations (Synonyms, Antonyms, Related Terms, Etymological roots).
* **FR-DICT-04: Audio Pronunciation**: Each word entry must support high-fidelity audio playback. The control must adhere to design rules (pure icon audio trigger with accessible `aria-label`, no decorative leading button icon).
* **FR-DICT-05: Missing Word Logging**: If a query yields zero results, the system must log the searched term and timestamp into an analytics queue for editorial review and ingestion.

### 1.2 Translation Module
* **FR-TRANS-01: Text Translation**: Enable bidirectional text translation between supported language pairs (e.g., Nepali <-> English).
* **FR-TRANS-02: Transliteration Engine**: Real-time phonetic transliteration input for Devanagari (typing `nepal` renders `नेपाल` in the input field).
* **FR-TRANS-03: Save Translation to Deck**: Allow authenticated users to instantly save a translated term or sentence directly into a personal vocabulary deck.

### 1.3 Spaced Repetition (SRS) & Learning System
* **FR-LEARN-01: Vocabulary Decks**: Users can create, edit, organize, and categorize custom vocabulary study lists.
* **FR-LEARN-02: Spaced Repetition Algorithm**: Implementation of the SuperMemo SM-2 spaced repetition algorithm (calculating review intervals, repetition counts, and ease factors based on user recall grade 0–5).
* **FR-LEARN-03: Study Sessions**: Flashcard interface presenting target script, phonetics, example sentence, and progressive reveal of definitions and translations.
* **FR-LEARN-04: Retention Analytics**: Real-time tracking of retention rate, cards due today, study streak counters, and mastery levels.

### 1.4 User Accounts & Personalization
* **FR-AUTH-01: Secure Authentication**: Email + password registration, login, password reset, and JWT session handling.
* **FR-AUTH-02: User Profile Settings**: Configuration of native language, target learning languages, daily study goals, and display preferences (dark/light editorial theme).
* **FR-AUTH-03: History & Bookmarks**: Persistent storage of recent search history and bookmarked lexical entries across web and mobile.

### 1.5 System Configuration & Advertising Gateway
* **FR-CONF-01: Public Configuration Endpoint**: The backend must expose a public, unauthenticated configuration endpoint (`GET /api/v1/config/public/`) providing non-sensitive global settings.
* **FR-CONF-02: Configurable Advertising Email**:
  * Default placeholder: `example@gmail.com`.
  * The email address must be stored in database-backed application settings and editable via the Admin Portal without modifying frontend code.
* **FR-CONF-03: User-Facing Advertising Trigger**:
  * Web and Mobile clients must feature a dedicated link labeled `"Advertise with Natively"`.
  * Triggering this action dynamically pulls the configured advertising email and opens the client’s native email client with:
    * `To`: `<Configured_Advertising_Email>`
    * `Subject`: `Advertising Request – Natively`
* **FR-CONF-04: Admin Advertisement Execution & Scheduling**:
  * Dedicated administrative list displaying all scheduled advertisements.
  * Mandatory fields: Name, Advertiser/Campaign, Placement, Creative Asset, Playback Duration (seconds), Scheduled Start, Scheduled End, Priority, Status, and Notes.
  * Real-time lifecycle status: `pending`, `scheduled`, `running`, `completed`, `paused`, `expired`.
  * Full sorting and multi-criteria filtering.

---

## 2. Non-Functional Requirements

### 2.1 Performance & Latency
* **NFR-PERF-01: Lookup Response Time**: Autocomplete search endpoint must return results within `< 100ms` at 95th percentile under standard load.
* **NFR-PERF-02: Web Core Vitals**: Natively Web must achieve a Largest Contentful Paint (LCP) `< 1.5s`, First Input Delay (FID) `< 80ms`, and Cumulative Layout Shift (CLS) `< 0.05`.
* **NFR-PERF-03: Mobile App Launch**: Natively Mobile must initialize and reach interactive state within `< 1.8s` on mid-range Android and iOS devices.

### 2.2 Security & Data Protection
* **NFR-SEC-01: Zero Credential Exposure**: Client applications (`web`, `mobile`, `admin`) must never contain private API keys, database credentials, or signing secrets.
* **NFR-SEC-02: Token Security**: Short-lived JWT Access Tokens (15-minute expiry) paired with secure, HTTP-only Refresh Tokens (7-day expiry with rotation).
* **NFR-SEC-03: Injection Prevention**: 100% parameterization of database queries via Django ORM; strict sanitization of user-submitted text against XSS.
* **NFR-SEC-04: Rate Limiting**: Tiered API rate limiting (e.g., 60 requests/minute for anonymous lookup endpoints; 300 requests/minute for authenticated users).

### 2.3 Visual Design & Accessibility (WCAG 2.1 AA)
* **NFR-A11Y-01: Color Contrast**: All text and interactive boundaries must meet or exceed WCAG 2.1 AA standards (minimum 4.5:1 for normal text, 3:1 for large text and UI components).
* **NFR-A11Y-02: Focus & Keyboard Navigation**: 100% of interactive elements on Web and Admin must be navigable via keyboard with a high-contrast focus ring.
* **NFR-A11Y-03: Non-Color State Communication**: Status changes (success, error, warning, ad statuses) must always be reinforced with explicit text labels, not color alone.
* **NFR-A11Y-04: Button Icon Rule**: Buttons must strictly utilize text labels. **No leading decorative icons beside button text.**
* **NFR-A11Y-05: Nepali Unicode Rendering**: Line heights for Devanagari containers must maintain a minimum `1.5em` to prevent truncation of top vowel matras (e.g. `ी`, `े`) and lower halants/subscripts (e.g. `ु`, `्`).

### 2.4 Scalability & Reliability
* **NFR-SCAL-01: Database Indexing**: Trigram indexes (`pg_trgm`) and GIN indexes on headwords and transliterations to guarantee linear search scaling as lexical entries exceed 500,000+.
* **NFR-SCAL-02: Caching Layer**: Redis caching for trending words, static configurations, and frequent dictionary lookups (Cache-Aside pattern with 1-hour TTL).
* **NFR-SCAL-03: Availability**: Backend target uptime of 99.9% excluding planned maintenance windows.
