# Natively – Gap Analysis & MVP Release Scope

---

## 1. Identification of Implicit & Missing Requirements

During the product and architectural analysis, eight critical implicit requirements and architectural gaps were identified that must be formally defined:

### Gap 1: Automated Advertisement Status Transitions
* **The Gap**: An advertisement has scheduled start and end timestamps. Relying solely on a periodic background cron job could result in delayed activation or over-running campaigns.
* **Architectural Solution**: **Hybrid Real-Time Query Evaluation + Background Reconciliation**.
  * The public ad query (`GET /api/v1/ads/active/`) dynamically evaluates `scheduled_start <= NOW() < scheduled_end` on the fly, guaranteeing exact second-level flight compliance.
  * A lightweight Celery/Django background task periodically runs every 5 minutes to update persisted database status strings (`scheduled` -> `running` -> `completed` / `expired`) for accurate rendering in the Admin Execution List.
* **Scope Recommendation**: **Must be included in First Release (MVP)** to prevent serving expired ads.

---

### Gap 2: Ad Impression / Click Deduplication
* **The Gap**: Naive impression/click logging allows scrapers or malicious users to artificially inflate advertiser metrics.
* **Architectural Solution**: Session-based throttling. A unique user/session is credited with a maximum of 1 impression per creative per 30 minutes, and rapid consecutive clicks (< 2 seconds) are deduplicated.
* **Scope Recommendation**: **Must be included in First Release (MVP)** to maintain advertiser trust.

---

### Gap 3: Public Config Cache Invalidation
* **The Gap**: When an administrator updates the advertising contact email via Natively Admin from `example@gmail.com` to a corporate address, cached responses could cause clients to dispatch emails to the old address.
* **Architectural Solution**: The `PATCH /api/v1/admin/config/` endpoint immediately flushes the Redis key for public config and emits an ETag update. Client frontends utilize TanStack Query with a 5-minute `staleTime`, ensuring near-instant updates.
* **Scope Recommendation**: **Must be included in First Release (MVP)**.

---

### Gap 4: Phonetic Transliteration Engine (Typing Nepali in Latin Characters)
* **The Gap**: Many users do not possess a native Devanagari keyboard installed on their desktop or phone and type phonetically (e.g., typing `dhanyabad` to mean `धन्यवाद`).
* **Architectural Solution**: A client-side deterministic transliteration mapper paired with backend trigram indexing across both Devanagari and Latin romanizations.
* **Scope Recommendation**: **Must be included in First Release (MVP)** for search accessibility.

---

### Gap 5: Lexical Homonyms & Multi-Sense Disambiguation
* **The Gap**: Single words often possess distinct, unrelated meanings across different parts of speech (e.g. Nepali *साल* meaning "calendar year" vs. "Sal tree timber").
* **Architectural Solution**: A strict 1-to-many relationship between `LexicalEntry` and `Definition` / `Sense` records with explicit part-of-speech and contextual register tags.
* **Scope Recommendation**: **Must be included in First Release (MVP)** to ensure dictionary rigor.

---

### Gap 6: Pronunciation Audio Provenance (TTS vs. Native Audio)
* **The Gap**: Synthetic Text-to-Speech (TTS) engines for Nepali frequently produce robotic inflection and distorted conjuncts.
* **Architectural Solution**: Use recorded native-speaker audio clips (MP3/AAC) stored in object storage (S3/CDN) linked by URL in the database.
* **Scope Recommendation**: **Must be included in First Release (MVP)** for core words. Full automated fallback TTS deferred to V2.

---

### Gap 7: Mobile Offline Storage Architecture
* **The Gap**: Learners in transit or remote regions require offline dictionary lookups. However, downloading the entire 100,000-word database on first launch would bloat app size (> 100MB) and consume excessive cellular data.
* **Architectural Solution**: Tiered offline storage:
  * **V1 (MVP)**: Local SQLite / AsyncStorage cache storing the user's personal vocabulary decks and the last 100 searched terms.
  * **V2**: Optional full offline dictionary download pack.
* **Scope Recommendation**: **Tiered Cache in MVP; full offline dictionary pack in V2**.

---

### Gap 8: Automated Self-Service Advertiser Checkout
* **The Gap**: Should advertisers be able to pay with a credit card and upload ads without speaking to an admin?
* **Analysis**: Fully automated programmatic ad billing requires complex KYC, automated content moderation (preventing illicit ad creatives), payment gateway integration (Stripe/Esewa), and automated refund handling.
* **Scope Recommendation**: **Deferred to V2**. The direct email inquiry workflow (`"Advertise with Natively"` -> `example@gmail.com`) with administrative scheduling provides total quality control, zero payment overhead, and direct relationship building for the first release.

---

## 2. Release Scope Breakdown (V1 vs. V2)

| Feature Module | First Release (V1 / MVP) | Future Release (V2 / V3) |
| :--- | :--- | :--- |
| **Dictionary Core** | Multilingual Search (Devanagari, Romanized, English), IPA, Parts of Speech, Examples, Audio Playback | Community audio recording submissions, crowd-sourced voting |
| **Typography** | Strict Nothing-inspired minimal UI, 5-color palette, Devanagari font rendering, no leading icons on buttons | Dark/Light custom contrast themes, custom dyslexia fonts |
| **Advertising Gateway** | Configurable contact email (`example@gmail.com`), mailto trigger, public config API | Automated self-service checkout, automated Stripe/Esewa billing |
| **Ad Execution Engine** | Admin scheduling table, 6 status states, playback duration vs campaign period, sorting/filtering, priority weights | Real-time CTR optimization algorithms, geo-targeted ad fencing |
| **Learning & SRS** | Custom decks, SM-2 flashcard study session, daily review queues, retention metrics | AI-generated quiz dialogues, voice pronunciation scoring |
| **Analytics** | Zero-result missing word logs, search volume, ad impressions/clicks | Real-time user heatmaps, predictive search trends |
| **Mobile App** | Cross-platform Expo app, text-first navigation, recent search caching | Full offline dictionary download pack (100MB+) |
| **Dictionary Pipeline** | Batch CSV/JSON ingestion, Unicode NFC normalization, duplicate detection, moderation queue | Automated optical character recognition (OCR) dictionary scan |
