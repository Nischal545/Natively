# Natively – Technical Architecture Specification

> Document Version: `2.0.0`  
> Ecosystem: React + Vite (Web/Admin), React Native + Expo (Mobile), Django REST Framework, PostgreSQL, Redis  
> Status: **Awaiting User Review & Approval**

---

## 1. Architectural Philosophy & Layered Separation

Natively adopts a clean, layered architecture separating user interface presentation, API orchestration, business domain logic, and persistent storage.

```mermaid
graph TD
    subgraph ClientLayer ["Client Applications (Presentation Layer)"]
        Web["Natively Web (React + Vite)"]
        Mobile["Natively Mobile (React Native + Expo)"]
        Admin["Natively Admin (React + Vite)"]
    end

    subgraph CachingLayer ["Multi-Tier Cache Layer"]
        ClientCache["TanStack Query (Memory LRU)"]
        RedisCache[("Redis Cache Cluster (Cache-Aside)")]
        CDNCache["Cloudflare / Edge CDN (Static Assets)"]
    end

    subgraph APILayer ["Django REST Framework (Service Layer)"]
        Router["DRF URL Router & Ingress Gate"]
        Throttling["Redis-Backed Throttler & CORS Guard"]
        AuthService["JWT Authentication & RBAC Service"]
        DictService["Lexical Engine & Trigram Search Service"]
        AdService["Algorithmic Ad Queue & Flight Service"]
        ConfigService["System Configuration Service"]
    end

    subgraph DataLayer ["PostgreSQL 15+ (Relational Persistence Layer)"]
        MasterDB[("Master Relational Database (3NF)")]
        TrigramExt["pg_trgm Full-Text Index Engine"]
    end

    Web --> ClientCache
    Mobile --> ClientCache
    Admin --> ClientCache

    ClientCache --> Router
    Router --> Throttling
    Throttling --> AuthService

    AuthService --> DictService
    AuthService --> AdService
    AuthService --> ConfigService

    DictService <--> RedisCache
    AdService <--> RedisCache
    ConfigService <--> RedisCache

    DictService --> MasterDB
    AdService --> MasterDB
    ConfigService --> MasterDB
    MasterDB --- TrigramExt
```

---

## 2. Language-Pair Representation & Disambiguation

### 2.1 The Polysemy Problem
In bilingual and multilingual dictionaries, attempting to link translations at the headword level creates severe semantic errors. For example:
* The English headword **"spring"** has three completely unrelated meanings:
  1. *Water source*: Nepali **मुहान** or **कुवा**
  2. *Season*: Nepali **वसन्त**
  3. *Coiled elastic metal*: Nepali **कमानी**
* The Nepali headword **"साल" (saal)** has multiple senses:
  1. *Calendar Year* (Noun) -> English **"year"**
  2. *Shorea robusta timber tree* (Noun) -> English **"Sal tree"**
  3. *Afterbirth placenta* (Noun) -> English **"afterbirth"**

### 2.2 Natively's Relational Solution
Natively anchors translations strictly to discrete **Word Senses (`meanings`)**, not the headword:
```text
LexicalEntry: "spring" (Language: en)
  ├── Meaning 1 (Noun, POS: Noun, Register: general)
  │     ├── Definition: "A natural flow of water emerging from the ground."
  │     └── Translation -> Target: "ne" | Text: "मुहान" | Script: Devanagari
  ├── Meaning 2 (Noun, POS: Noun, Register: general)
  │     ├── Definition: "The season between winter and summer."
  │     └── Translation -> Target: "ne" | Text: "वसन्त" | Script: Devanagari
  └── Meaning 3 (Noun, POS: Noun, Register: technical)
        ├── Definition: "An elastic coiled wire that returns to its shape."
        └── Translation -> Target: "ne" | Text: "कमानी" | Script: Devanagari
```

#### Technical Advantages:
* **Zero Translation Ambiguity**: Learners receive the exact translation corresponding to the context they are reading.
* **Bi-Directional Query Inversion**: When a user queries *मुहान*, the engine traverses `Translation -> Meaning -> LexicalEntry ("spring")`, yielding high-precision bilingual lookup.

---

## 3. Duplicate Detection & Disambiguation Strategy

To ensure lexicographical integrity across automated ingestion pipelines and user contributions, Natively enforces a three-stage duplicate mitigation protocol:

```mermaid
flowchart TD
    RawInput["Incoming Word Submission"] --> Normalization["1. Unicode NFC Normalization<br/>unicodedata.normalize('NFC', text)"]
    Normalization --> ExactCheck{"2. Exact Match in DB?<br/>UNIQUE(language_id, headword)"}
    
    ExactCheck -->|"Match Exists"| CheckSenses["Inspect Senses & Parts of Speech"]
    CheckSenses --> SenseDuplicate{"Does this Meaning already exist?"}
    SenseDuplicate -->|"Yes"| RejectDuplicate["Reject / Return Existing Entry ID"]
    SenseDuplicate -->|"No (New Sense/POS)"| AppendSense["Append New Meaning to Existing LexicalEntry"]
    
    ExactCheck -->|"No Match"| FuzzyScan["3. Trigram Fuzzy Scan (pg_trgm)"]
    FuzzyScan --> SimilarityCheck{"Similarity Score > 0.85?<br/>(Typo or Dialect Variant?)"}
    SimilarityCheck -->|"Yes"| FlagModeration["Stage in Moderation Queue with Variant Alert"]
    SimilarityCheck -->|"No"| CreateNew["Create New LexicalEntry"]
```

1. **Unicode NFC Normalization**:
   Before comparison, all Devanagari text is normalized to Unicode Normalization Form C (`NFC`). This standardizes precomposed characters vs. decomposed vowel signs, preventing byte-level divergence on visually identical glyphs.
2. **Database Constraint**:
   `CONSTRAINT uq_language_headword UNIQUE (language_id, headword)` prevents duplicate root headwords in the same language.
3. **Fuzzy Trigram Disambiguation**:
   ```sql
   SELECT id, headword, similarity(headword, :query) AS score
   FROM lexical_entries
   WHERE language_id = :language_id AND similarity(headword, :query) > 0.85
   ORDER BY score DESC;
   ```
   Prevents accidental typos (e.g. submitting `नमस्तेे` with an extra vowel diacritic mark).

---

## 4. Algorithmic Advertisement Queue Generation

> [!IMPORTANT]
> The advertisement queue is **algorithmically generated from relational campaign and schedule parameters**—it is **never maintained as an unrelated, manually edited list**.

### 4.1 Queue Generation Architecture

```mermaid
flowchart TD
    ClientReq["Client Requests Ad Slot<br/>GET /api/v1/ads/active/?placement=web_search_top"] --> QueryCandidate["Query Active Schedules from DB / Redis"]
    
    subgraph EvaluationEngine ["Real-Time Schedule Filter & Priority Resolver"]
        QueryCandidate --> FilterStatus["Filter: schedule_status = 'scheduled'<br/>AND campaign.is_paused = FALSE"]
        FilterStatus --> FilterDates["Filter: scheduled_start <= NOW() < scheduled_end"]
        FilterDates --> FilterDayparting["Filter: current_time BETWEEN daily_start AND daily_end"]
        FilterDayparting --> OrderPriority["Order By priority DESC (10 to 1)"]
    end
    
    OrderPriority --> CandidateCheck{"Candidates Found?"}
    CandidateCheck -->|"Multiple Top Priority"| WeightedPick["Weighted Random / Round-Robin Resolver"]
    CandidateCheck -->|"Single Top Priority"| SelectCandidate["Select Highest Priority Ad"]
    CandidateCheck -->|"No Active Ad"| Fallback["Return Null / Inactive Slot"]
    
    WeightedPick --> LogExecution["Create ad_execution_records<br/>status='served'"]
    SelectCandidate --> LogExecution
    LogExecution --> DispatchClient["Serve Creative + playback_duration_seconds to Client"]
    
    DispatchClient --> ClientReport["Client Reports Playback Event"]
    ClientReport --> UpdateStatus["Update ad_execution_records:<br/>'completed_playback' OR 'user_dismissed' OR 'failed'"]
```

### 4.2 SQL Algorithm for Active Ad Candidate Retrieval
```sql
SELECT 
    s.id AS schedule_id,
    s.priority,
    c.id AS creative_id,
    c.asset_url,
    c.asset_type,
    c.playback_duration_seconds, -- Exact display time (e.g. 15s)
    c.click_destination_url,
    c.alt_text
FROM ad_schedules s
JOIN ad_campaigns camp ON s.campaign_id = camp.id
JOIN ad_creatives c ON s.creative_id = c.id
JOIN ad_placements p ON s.placement_id = p.id
WHERE s.placement_id = :placement_id
  AND s.schedule_status = 'scheduled'
  AND camp.is_paused = FALSE
  AND s.scheduled_start <= NOW()
  AND s.scheduled_end > NOW()
  AND (
      s.daily_start_time IS NULL 
      OR CURRENT_TIME BETWEEN s.daily_start_time AND s.daily_end_time
  )
ORDER BY s.priority DESC, s.created_at ASC
LIMIT 5;
```

### 4.3 Handling Failures, Missed Schedules & Rescheduling
* **Failed Impressions**: If client network drops or the creative fails to render, the client dispatches a telemetry payload (`POST /api/v1/ads/telemetry/`) recording `execution_status = 'failed'` with `failure_reason = 'asset_load_timeout'`.
* **Missed Schedules**: If a scheduled ad flight passes without receiving minimum contract impressions (due to platform maintenance or priority starvation), a nightly reconciliation job flags the schedule as `missed_schedule` and alerts the administrator in Natively Admin for 1-click rescheduling.
* **Pausing & Rescheduling**: Pausing a campaign (`is_paused = TRUE`) instantly removes all its schedules from the candidate pool without deleting scheduling records.

---

## 5. Multi-Tier Caching Architecture

| Tier | Technology | Target Data | TTL | Invalidation Strategy |
| :--- | :--- | :--- | :--- | :--- |
| **Tier 1: Client State** | TanStack Query / Zustand | Public app config, recent word details, active search query | 5 - 15 mins | Invalidate on explicit user mutate or window focus refresh |
| **Tier 2: Application Cache** | Redis Cluster | Top 1,000 search queries, public config endpoint, active ad candidate pool | 1 hour | **Cache-Aside Pattern**: Flushed immediately via Django signals when admin updates settings or dictionary entries |
| **Tier 3: Edge CDN** | Cloudflare / Nginx | Audio pronunciation MP3 files, compiled Vite JS/CSS bundles, ad images/videos | 30 days | Immutable hashed filenames (`asset-[hash].js`) |

### Cache Invalidation Logic (Public Config & Contact Email)
When an administrator modifies `ADVERTISING_CONTACT_EMAIL` in Natively Admin:
1. `PATCH /api/v1/admin/config/` updates PostgreSQL.
2. A post-save signal executes `redis_client.delete("cache:public_config")`.
3. The next call to `GET /api/v1/config/public/` misses cache, queries PostgreSQL, populates Redis, and returns the updated email in `< 5ms`.

---

## 6. Data Retention & Archival Policies

| Entity | Retention Period | Archival & Purge Policy | Rationale |
| :--- | :--- | :--- | :--- |
| **Search History (Anonymous)** | 30 Days | Hard purged via automated weekly cron | Anonymized query logs; zero user tracking value |
| **Search History (Authenticated)** | 180 Days | Pruned to 100 most recent searches per user | Preserves user search convenience while bounding storage |
| **Ad Execution Records** | 60 Days | Aggregated into `ad_analytics_daily` table, then raw impression rows purged | Bounded database size; daily aggregates provide full historical reporting |
| **Audit Logs (`admin_audit_logs`)** | 2 Years | Cold storage in partitioned tables (compressed JSON) | Regulatory compliance, security tracing, and operational audits |
| **Soft-Deleted User Accounts** | 30 Days | 30-day recovery window; hard-deleted and PII-anonymized on day 31 | GDPR / privacy compliance |

---

## 7. API Architecture Specification

### 7.1 Layered Service Pattern
To avoid "fat models" or "fat views", backend code adheres to the Service-Repository pattern:
```text
HTTP Request
  └── Django URL Router
        └── DRF ViewSet (Input validation, status codes, response envelope)
              └── Application Service Layer (Business logic, SM-2 math, Ad queue generator)
                    └── QuerySet / Model Manager (Database query optimization, prefetch)
                          └── PostgreSQL Database
```

### 7.2 Standard API Endpoint Conventions
* All endpoints prefixed with `/api/v1/`.
* Success responses wrapped in standardized `{ success: true, data: ..., meta: ..., error: null }`.
* Failures wrapped in `{ success: false, data: null, error: { code, message, details } }`.
* Full CORS isolation restricting origins strictly to authorized Web, Admin, and Expo schemes.
