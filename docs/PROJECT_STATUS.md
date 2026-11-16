# Natively – Project Status & Progress Tracker

> Current Version: `0.2.0-beta.0`  
> Last Updated: 2026-11-16  
> Current Phase: **Prompt 4 – Backend Foundation & PostgreSQL Database**  
> Status: **Backend Core & Database Active – 21/21 Tests Passing (100%)**

---

## 1. Executive Summary

The **Django REST Framework** backend service has been initialized in `backend/` with PostgreSQL 17 (`natively_db`). 

All modular Django apps (`core`, `users`, `dictionary`, `learning`, `advertisements`) have been configured with 38 database tables in Third Normal Form (3NF). The system features custom error handling with standardized JSON envelopes, versioned API routing (`/api/v1/`), CORS configuration, logging, healthcheck endpoint, public configuration endpoint, and the complete advertisement engine models with algorithmic queue manager.

21 automated tests have been executed and passed with 100% success.

---

## 2. Phase-by-Phase Progress

| Phase / Prompt | Description | Status | Authorized | Completed |
| :---: | :--- | :---: | :---: | :---: |
| **Prompt 0** | Project Initialization & Monorepo Governance | **Completed** | Yes | 2026-11-16 |
| **Prompt 1** | Product Analysis & Master Documentation Package | **Completed** | Yes | 2026-11-16 |
| **Prompt 2** | Technical Architecture & Database Design | **Completed** | Yes | 2026-11-16 |
| **Prompt 3** | UI/UX Design System & Screen Layout Blueprints | **Completed** | Yes | 2026-11-16 |
| **Prompt 4** | Backend Foundation & PostgreSQL Database | **Completed** | Yes | 2026-11-16 |
| **Phase 5** | Natively Web (React.js + Vite) | *Pending Approval* | No | - |
| **Phase 6** | Natively Admin (React.js + Vite) | *Pending* | No | - |
| **Phase 7** | Natively Mobile (React Native + Expo) | *Pending* | No | - |
| **Phase 8** | Spaced Repetition & Language-Learning Engine | *Pending* | No | - |

---

## 3. Prompt 4 Backend Deliverables

- [x] Initialized Django project in `backend/` (`config/` + `manage.py`).
- [x] Virtual environment created at `backend/venv/` with pinned `requirements.txt`.
- [x] Environment variable configuration: `backend/.env.example` tracked; `backend/.env` strictly gitignored.
- [x] PostgreSQL 17 database `natively_db` created with UTF-8 encoding and `pg_trgm` extension. Existing `eventsewa` database left 100% untouched.
- [x] Django apps created and modularized:
  - `apps.core`: TimeStampedModel, SystemSetting (`ADVERTISING_CONTACT_EMAIL`), AdminAuditLog, custom exception handler, health check, public config.
  - `apps.users`: Custom User model with email authentication and RBAC roles, UserProfile, UserAuthProvider, UserReport.
  - `apps.dictionary`: Language (Devanagari/Nepali + English), LexicalEntry, Meaning, Translation, ExampleSentence, AudioResource, Pronunciation, GrammarExplanation, LexicalRelation, SearchHistory, MissingWordLog.
  - `apps.learning`: VocabularyCollection (Study Decks), CollectionItem, LearningProgress (SM-2 SRS algorithm).
  - `apps.advertisements`: Advertiser, AdCampaign, AdPlacement, AdCreative (with `playback_duration_seconds`), AdSchedule (with algorithmic queue manager), AdExecutionRecord, AdAnalyticsDaily.
- [x] Database migrations generated and executed cleanly across all apps (38 tables in PostgreSQL).
- [x] Database seeder command executed (`seed_initial_data`): populated initial settings, languages, parts of speech, and ad placements.
- [x] Endpoints implemented and verified:
  - `GET /api/v1/health/` -> Verifies service and PostgreSQL database connectivity.
  - `GET /api/v1/config/public/` -> Returns `advertising_contact_email` dynamically (`example@gmail.com`).
- [x] Standard error envelope handler configured for 400, 404, 500 responses.
- [x] Automated test suite: 21 tests written and passing 100% (`python manage.py test`).

---

## 4. Verification & Testing Log

| Date | Target | Verification Method | Result | Notes |
| :--- | :--- | :--- | :--- | :--- |
| 2026-11-16 | PostgreSQL Service | Windows Service Query | Passed | Service `postgresql-x64-17` active on port 5432 |
| 2026-11-16 | Database Isolation | Database inspection | Passed | Created fresh `natively_db`; existing `eventsewa` preserved untouched |
| 2026-11-16 | Migrations Execution | `manage.py migrate` | Passed | Applied 38 tables with zero errors |
| 2026-11-16 | Automated Test Suite | `manage.py test` | Passed | 21/21 tests passed in 3.056s |
| 2026-11-16 | Live Endpoint Check | Django request factory | Passed | `HEALTH` returns DB healthy; `CONFIG` returns public settings |
