# Natively – Phased Development Roadmap

This document outlines the sequential, phase-by-phase implementation plan for the **Natively** ecosystem. 

> [!IMPORTANT]
> In accordance with the **Global Development Rules**:
> 1. Work occurs **only** on the phase explicitly authorized by the user.
> 2. No progression to subsequent phases without verified completion and explicit user sign-off.
> 3. Every feature must be functionally verified and documented before sign-off.

---

## Roadmap Overview

```mermaid
flowchart TD
    P0["Phase 0: Project Initialization & Env Architecture"] --> P1["Phase 1: Monorepo Scaffolding & Git Init"]
    P1 --> P2["Phase 2: Django Backend Foundation & Health Check"]
    P2 --> P3["Phase 3: PostgreSQL Schema & Lexical Core Engine"]
    P3 --> P4["Phase 4: Authentication, User Profiles & Security"]
    P4 --> P5["Phase 5: Natively Web (React + Vite)"]
    P5 --> P6["Phase 6: Natively Admin Portal (React + Vite)"]
    P6 --> P7["Phase 7: Natively Mobile (React Native + Expo)"]
    P7 --> P8["Phase 8: Translation & Spaced-Repetition Learning"]
```

---

## Phase Breakdown

### Phase 0: Project Initialization & Environment Architecture (Current)
* **Goal**: Establish the repository governance, inspection, documentation, design constraints, and security strategies.
* **Deliverables**:
  * Workspace inspection report.
  * Root `README.md`.
  * `docs/PROJECT_STATUS.md`.
  * `docs/DECISIONS.md`.
  * `docs/DEVELOPMENT_ROADMAP.md`.
  * Multi-tier environment variable strategy.
  * Monorepo architecture proposal.
* **Verification**: Audit documentation integrity and file system state.
* **Sign-off Gate**: User explicit approval of proposed structure and governance.

---

### Phase 1: Monorepo Scaffolding & Git Governance
* **Goal**: Prepare the monorepo directory skeleton and configure Git version control.
* **Deliverables**:
  * Comprehensive `.gitignore` covering Python, Node.js, Expo, OS, and `.env` files.
  * Directory layout creation:
    * `apps/web/`
    * `apps/mobile/`
    * `apps/admin/`
    * `backend/`
    * `packages/shared/`
    * `docs/`
  * Git initialization (`git init`) and initial commit of documentation & configuration.
* **Verification**: `git status` verifies clean tree and verified `.gitignore` enforcement.
* **Sign-off Gate**: User review and authorization.

---

### Phase 2: Django Backend Foundation & Health Check
* **Goal**: Initialize an enterprise-grade Django REST Framework service with PostgreSQL configuration and environment isolation.
* **Deliverables**:
  * Python virtual environment (`backend/venv`).
  * Minimal, necessary dependencies (`Django`, `djangorestframework`, `django-cors-headers`, `psycopg2-binary`, `python-dotenv`).
  * Django project structure (`backend/core/` or `backend/config/`).
  * `backend/.env.example` and local `.env` loading via `python-dotenv`.
  * System healthcheck endpoint (`/api/v1/health/`) returning service status, timestamp, and database connectivity state.
  * Automated Django test case for the healthcheck endpoint.
* **Verification**: Running `python manage.py test` and verifying HTTP 200 from `/api/v1/health/`.
* **Sign-off Gate**: User review of backend structure and test results.

---

### Phase 3: PostgreSQL Schema & Multilingual Lexical Core Engine
* **Goal**: Model the foundational linguistic data structures supporting multilingual dictionary lookups, Nepali Unicode, definitions, parts of speech, and pronunciations.
* **Deliverables**:
  * Django app: `backend/apps/dictionary/` (or `lexicon`).
  * Models:
    * `Language` (ISO 639 codes, native script names, directionality).
    * `Word` / `LexicalEntry` (text, language, phonetics/IPA, romanization/transliteration).
    * `PartOfSpeech` (noun, verb, adjective, etc.).
    * `Sense` / `Definition` (contextual meanings, formality, register).
    * `ExampleSentence` (source sentence, translated target sentence, script support).
    * `AudioPronunciation` (audio URL reference, speaker gender/dialect).
  * PostgreSQL indexes (trigram/B-Tree for fast prefix and full-text searches).
  * DRF Serializers, FilterSets, and ViewSets for lexical search and retrieval.
  * Unit tests validating schema integrity, Unicode persistence, and API queries.
* **Verification**: Automated test suite covering dictionary CRUD, Nepali character lookups, and serialization.
* **Sign-off Gate**: User review of schema and API response samples.

---

### Phase 4: Authentication, User Profiles & Security
* **Goal**: Secure user management, token-based authentication, and role-based access control.
* **Deliverables**:
  * Custom User model (`backend/apps/users/`) with email-based authentication.
  * Profile model storing native language, target learning languages, and user preferences.
  * JWT (JSON Web Token) authentication endpoints (login, refresh, logout, profile).
  * Role permissions: `Admin`, `Curator/Editor`, `Learner`.
  * Rate limiting and CORS configurations.
  * Automated security and auth test suite.
* **Verification**: Testing token issuance, refresh, and role-based route guards.
* **Sign-off Gate**: User sign-off.

---

### Phase 5: Natively Web (React.js + Vite)
* **Goal**: Launch the consumer web application featuring Nothing-inspired minimalist design, responsive search, and dictionary view.
* **Deliverables**:
  * Scaffolding `apps/web` with React + Vite + TypeScript.
  * Design tokens integration (Coolors 5-color palette, typography rules, hairline borders).
  * Pure text button components (strictly no leading icons).
  * Dictionary search bar with live auto-suggestions.
  * Word details page with definitions, examples, Nepali script rendering, and phonetics.
  * Dark/Light editorial theme support.
* **Verification**: Functional search testing, responsive layout checks, and accessibility audit.
* **Sign-off Gate**: User review and sign-off.

---

### Phase 6: Natively Admin Portal (React.js + Vite)
* **Goal**: Provide dictionary curators and administrators with an editorial management console.
* **Deliverables**:
  * Scaffolding `apps/admin` with React + Vite + TypeScript.
  * Secure admin login with role guards.
  * Lexical entry curation tables (Create, Read, Update, Delete words, definitions, examples).
  * Nepali Unicode input support and transliteration helpers.
  * Moderation queue for user-submitted terms.
* **Verification**: Verifying end-to-end dictionary entry creation and database reflection.
* **Sign-off Gate**: User sign-off.

---

### Phase 7: Natively Mobile (React Native + Expo)
* **Goal**: Cross-platform iOS and Android mobile app delivering native dictionary lookups and offline capability.
* **Deliverables**:
  * Scaffolding `apps/mobile` with Expo + React Native + TypeScript.
  * Native navigation adhering to mobile text-first rules (no replacing actions with ambiguous icons).
  * Mobile search UI, swipeable pronunciation cards, and localized keyboard handling.
  * Local caching for offline dictionary lookups.
* **Verification**: Device/simulator testing, touch target sizing, and performance profiling.
* **Sign-off Gate**: User sign-off.

---

### Phase 8: Translation & Spaced-Repetition Learning Engine
* **Goal**: Advanced learning tools, personalized vocabulary decks, and spaced repetition (SRS).
* **Deliverables**:
  * Translation engine integration (sentence/phrase translation).
  * Flashcards & Spaced Repetition System (SRS algorithm e.g. SM-2) backend and client interfaces.
  * Progress analytics, study streaks, and quiz modules.
* **Verification**: Testing SRS interval calculations, quiz accuracy, and deck sync across devices.
* **Sign-off Gate**: Final ecosystem evaluation and deployment preparation.
