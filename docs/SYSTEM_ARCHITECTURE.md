# Natively – System Architecture Specification

---

## 1. High-Level Architecture Overview

Natively utilizes a decoupled, modern multi-client architecture powered by a centralized Python + Django REST Framework API, PostgreSQL relational database, and Redis cache.

```mermaid
graph TD
    subgraph Clients ["Client Applications"]
        Web["Natively Web<br/>(React.js + Vite)"]
        Mobile["Natively Mobile<br/>(React Native + Expo)"]
        Admin["Natively Admin<br/>(React.js + Vite)"]
    end

    subgraph Shared ["Shared Assets"]
        Tokens["packages/shared/tokens<br/>(5-Color Palette, Typography, Rules)"]
    end

    subgraph Gateway ["Reverse Proxy & Ingress"]
        Nginx["Nginx / Cloud Ingress<br/>(SSL/TLS, Rate Limiting, CORS)"]
    end

    subgraph BackendCluster ["Backend Service (Python + DRF)"]
        API["Django REST Framework Core"]
        AuthApp["Auth & Profiles App"]
        DictApp["Lexicon & Search App"]
        LearnApp["SRS & Decks App"]
        AdApp["Advertisement Engine App"]
        ConfigApp["System Config App"]
    end

    subgraph Persistence ["Data & Storage Layer"]
        PG[("PostgreSQL 15+<br/>(Relational Data, Trigram GIN)")]
        RedisDB[("Redis Cache<br/>(Lookup Caching, Celery Tasks)")]
        Media["Object Storage (S3 / CDN)<br/>(Audio Pronunciations, Ad Creatives)"]
    end

    Web -.-> Tokens
    Mobile -.-> Tokens
    Admin -.-> Tokens

    Web -->|HTTPS / REST API| Nginx
    Mobile -->|HTTPS / REST API| Nginx
    Admin -->|HTTPS / REST API| Nginx

    Nginx --> API
    API --> AuthApp
    API --> DictApp
    API --> LearnApp
    API --> AdApp
    API --> ConfigApp

    API --> PG
    API --> RedisDB
    API --> Media
```

---

## 2. Component Specifications

### 2.1 Client Applications
1. **Natively Web (`apps/web`)**:
   * **Framework**: React.js 18+ with Vite and TypeScript.
   * **Styling**: Tailwind CSS configured with Natively’s design tokens (Warm Cream `#FDF0D5`, Deep Navy `#003049`, Primary Red `#C1121F`, Dark Burgundy `#780000`, Muted Blue `#669BBC`).
   * **State Management**: TanStack Query (React Query) for server state and caching; Zustand for lightweight local UI preferences.
   * **Design Constraints**: Nothing-inspired minimal layout, 1px hairline rules, zero decorative button icons.

2. **Natively Mobile (`apps/mobile`)**:
   * **Framework**: React Native with Expo (Managed Workflow) and TypeScript.
   * **Navigation**: Expo Router / React Navigation with text-first labels.
   * **Font Stacks**: Pre-bundled Google Fonts (*Noto Sans Devanagari* for Nepali Unicode, *Inter* or *Space Grotesk* for Latin scripts).

3. **Natively Admin (`apps/admin`)**:
   * **Framework**: React.js with Vite and TypeScript.
   * **Focus**: High-efficiency data tables, bulk moderation controls, real-time advertisement execution tables with sorting/filtering, and system configuration.

### 2.2 Shared Package (`packages/shared`)
* **Purpose**: Single source of truth for design tokens, TypeScript types, and API contracts.
* **Contents**:
  * Color constants: `DARK_BURGUNDY`, `PRIMARY_RED`, `WARM_CREAM`, `DEEP_NAVY`, `MUTED_BLUE`.
  * Typography standards: Font sizes, font families, line-height rules for Devanagari.
  * Shared API DTOs: `WordResponse`, `DefinitionResponse`, `AdvertisementResponse`, `PublicConfigResponse`.

### 2.3 Django REST Framework Backend (`backend/`)
* **Architecture**: Modular Django apps (`apps.core`, `apps.users`, `apps.dictionary`, `apps.learning`, `apps.advertisements`, `apps.configuration`).
* **ORM & Query Optimization**: Pre-fetching related definitions, examples, and pronunciations (`prefetch_related`, `select_related`) to prevent N+1 query overhead.
* **Serialization**: DRF Serializers with strict validation and sanitization.

### 2.4 Persistence & Cache Architecture
* **PostgreSQL**:
  * UTF-8 character encoding with ICU collations for proper Nepali alphabetical sorting.
  * Trigram extension (`pg_trgm`) enabled for fuzzy and prefix searching.
* **Redis**:
  * Cache-aside architecture for high-frequency queries (e.g., word-of-the-day, top 1000 searched terms, public configuration).
  * Rate-limiting counters.
