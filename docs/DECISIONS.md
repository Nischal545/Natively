# Natively – Architectural Decision Records (ADRs)

This document records the foundational architectural, technological, design, and governance decisions made for **Natively**.

---

## Index of Decisions

* [ADR-0001: Monorepo Architecture & Directory Structure](#adr-0001-monorepo-architecture--directory-structure)
* [ADR-0002: Core Technology Stack Selection](#adr-0002-core-technology-stack-selection)
* [ADR-0003: Visual Identity & Nothing-Inspired Design Philosophy](#adr-0003-visual-identity--nothing-inspired-design-philosophy)
* [ADR-0004: Action Component & Iconography Constraints](#adr-0004-action-component--iconography-constraints)
* [ADR-0005: Multi-Tier Environment Variable & Secret Isolation](#adr-0005-multi-tier-environment-variable--secret-isolation)
* [ADR-0006: Git Branching & Version Control Workflow](#adr-0006-git-branching--version-control-workflow)
* [ADR-0007: Multilingual Typography & Nepali Unicode Support](#adr-0007-multilingual-typography--nepali-unicode-support)
* [ADR-0008: Dynamic Advertising Contact Gateway & Safe Public Config](#adr-0008-dynamic-advertising-contact-gateway--safe-public-config)
* [ADR-0009: Separation of Playback Duration and Campaign Scheduling Period](#adr-0009-separation-of-playback-duration-and-campaign-scheduling-period)
* [ADR-0010: Unicode NFC Normalization & Lexical Multi-Sense Disambiguation](#adr-0010-unicode-nfc-normalization--lexical-multi-sense-disambiguation)
* [ADR-0011: Meaning-Level Language-Pair Relational Mapping](#adr-0011-meaning-level-language-pair-relational-mapping)
* [ADR-0012: Algorithmic Dynamic Ad Candidate Queue Generation](#adr-0012-algorithmic-dynamic-ad-candidate-queue-generation)
* [ADR-0013: Relational Unification of User Roles and Lexical Relations](#adr-0013-relational-unification-of-user-roles-and-lexical-relations)
* [ADR-0014: Nothing-Inspired Hairline Border Architecture & Text-First Action Design](#adr-0014-nothing-inspired-hairline-border-architecture--text-first-action-design)
* [ADR-0015: Administrative Advertisement Queue UX (Hybrid Density Table with Slide-Over Drawer)](#adr-0015-administrative-advertisement-queue-ux-hybrid-density-table-with-slide-over-drawer)

---

### ADR-0001: Monorepo Architecture & Directory Structure

* **Status**: Proposed / Pending User Sign-Off
* **Date**: 2026-11-16

#### Context
Natively encompasses three client applications (`web`, `mobile`, `admin`), a centralized Django backend, and shared design tokens and documentation. We need a clean repository structure that avoids coupling between backend and frontend while preventing code duplication.

#### Decision
Adopt a structured monorepo layout:
* `apps/web`: React.js + Vite client.
* `apps/mobile`: React Native + Expo mobile application.
* `apps/admin`: React.js + Vite administrative portal.
* `backend/`: Django REST Framework core API service.
* `packages/shared/`: Shared TypeScript design tokens, API response schemas, and constants.
* `docs/`: Comprehensive project documentation and decision logs.

#### Consequences
* Clean separation of concerns between client platforms and backend service.
* Shared tokens in `packages/shared` ensure the 5-color palette, typography rules, and API definitions remain single-source-of-truth across `web`, `admin`, and `mobile`.
* Independent build and test pipelines can execute within each app without affecting unrelated applications.

---

### ADR-0002: Core Technology Stack Selection

* **Status**: Approved
* **Date**: 2026-11-16

#### Context
Natively requires an ecosystem capable of handling rich linguistic relations, complex dictionary lookups, high-traffic web browsing, mobile native interactions, and heavy administrative curation.

#### Decision
* **Backend**: Python + Django REST Framework (DRF) with PostgreSQL.
* **Web Client**: React.js bundled with Vite for near-instant build times and lean footprint.
* **Mobile Client**: React Native with Expo for cross-platform iOS/Android deployment.
* **Admin Portal**: React.js with Vite for an isolated, secure administrative workstation.
* **Caching & Brokerage**: Redis for query caching and linguistic lookup acceleration when required.

#### Consequences
* Django ORM provides built-in protections against SQL injection, mature data migrations, and strong relational modeling for lexical entries.
* React ecosystem allows high component reuse patterns and consistent state management across Web and Admin.
* Expo simplifies mobile development, device testing, and cross-platform native builds.

---

### ADR-0003: Visual Identity & Nothing-Inspired Design Philosophy

* **Status**: Approved
* **Date**: 2026-11-16

#### Context
The user specified a visual identity inspired by the industrial, minimalist aesthetic of **Nothing Technology** (`https://np.nothing.tech/`), integrated with a dedicated five-color palette from Coolors.

#### Decision
* **Palette**:
  * Dark Burgundy (`#780000`)
  * Primary Red (`#C1121F`)
  * Warm Cream (`#FDF0D5`)
  * Deep Navy (`#003049`)
  * Muted Blue (`#669BBC`)
* **Styling Principles**:
  * Clean, product-focused layouts with generous whitespace.
  * Strong geometric typography paired with subtle monospaced/dot-accented metadata elements.
  * Razor-thin hairline borders (1px) in place of heavy drop shadows or flashy gradient templates.
  * High-contrast editorial presentation.

#### Consequences
* Establishes a bespoke, professional tech aesthetic distinct from generic dashboard/app templates.
* Restrained use of color ensures high visual impact whenever Primary Red or Dark Burgundy are introduced.

---

### ADR-0004: Action Component & Iconography Constraints

* **Status**: Approved
* **Date**: 2026-11-16

#### Context
Standard UI templates frequently overuse decorative icons inside buttons, adding cognitive clutter and reducing accessibility.

#### Decision
* **Button Labels**: Strictly text-first button labels across all platforms.
* **Prohibition**: **Never place icons before button labels.**
* **Desktop**: Pure text buttons with clear focus and hover borders.
* **Mobile & Compact**: Prioritize understandable text-based navigation. Do not replace meaningful actions with ambiguous icon-only buttons.
* **Icon Usage**: Reserved solely for dedicated functional utilities (e.g. audio playback toggles) and must include accessible screen-reader labels.

#### Consequences
* Dramatically cleaner UI alignment.
* Eliminates ambiguity for language learners and multi-script users.
* Improves accessibility and keyboard navigability.

---

### ADR-0005: Multi-Tier Environment Variable & Secret Isolation

* **Status**: Approved
* **Date**: 2026-11-16

#### Context
A monorepo combining public client code with a backend service risks credential leakage if environment variables are not strictly segregated.

#### Decision
* Each application directory holds its own independent `.env` file (e.g. `backend/.env`, `apps/web/.env`).
* Root `.gitignore` strictly excludes all `.env`, `.env.*`, and `.env.local` files, with explicit tracking only for `.env.example`.
* **Zero Private Secrets in Clients**: Frontends may only access variables explicitly prefixed (`VITE_` or `EXPO_PUBLIC_`). Database passwords, JWT secret keys, and external private API keys are restricted strictly to `backend/.env`.
* No placeholder credentials may be treated as live integrations.

#### Consequences
* Eliminates accidental commitment of sensitive keys.
* Clear developer onboarding via documented `.env.example` templates.

---

### ADR-0006: Git Branching & Version Control Workflow

* **Status**: Approved
* **Date**: 2026-11-16

#### Context
Structured, phased execution requires clear change traceability and rollback capability.

#### Decision
* Use a phased branch workflow:
  * `main`: Production-ready, verified state.
  * `develop`: Integration branch for approved phases.
  * `feature/phase-<number>-<description>`: Dedicated branch for each authorized phase.
* **Conventional Commits**: All commit messages must follow `<type>(<scope>): <subject>` (e.g. `feat(backend): add healthcheck endpoint`, `docs(core): update roadmap`).

#### Consequences
* Clear Git history corresponding directly to approved roadmap phases.
* Facilitates automated changelog generation and auditability.

---

### ADR-0007: Multilingual Typography & Nepali Unicode Support

* **Status**: Approved
* **Date**: 2026-11-16

#### Context
Natively is a multilingual dictionary supporting complex non-Latin scripts, notably Nepali Unicode (Devanagari). Misconfigured fonts or CSS line-heights cause clipping of vowel matras, halants, and conjuncts.

#### Decision
* All frontends will configure dedicated font pairings:
  * Latin: Modern geometric sans-serif (e.g., Inter, Space Grotesk).
  * Devanagari: High-legibility Unicode font (e.g., Noto Sans Devanagari, Mukta).
* Line-height standards in typography components must allocate adequate vertical clearance (minimum 1.5 - 1.6em) for Devanagari diacritical marks.
* Text rendering must support UTF-8 normalization across all layers (DB, ORM, APIs, UI).

#### Consequences
* High-fidelity, unclipped rendering of complex Nepali words, meanings, and transliterations.
* Seamless readability across both desktop and mobile screens.

---

### ADR-0008: Dynamic Advertising Contact Gateway & Safe Public Config

* **Status**: Approved
* **Date**: 2026-11-16

#### Context
Natively must allow prospective advertisers to contact the platform via email. The contact email address must be changeable by administrators without modifying frontend source code or requiring client redeployments.

#### Decision
* Store `ADVERTISING_CONTACT_EMAIL` in the database (`system_settings` table) with an initial placeholder value of `example@gmail.com`.
* Expose the email through a safe, unauthenticated endpoint `GET /api/v1/config/public/`.
* On Web and Mobile, the `"Advertise with Natively"` link retrieves the configured email and triggers the client's email application with prefilled subject `"Advertising Request – Natively"`.
* Strict prohibition against hardcoding email strings in frontend components.

#### Consequences
* Admins can update the inquiry address instantly from Natively Admin.
* Zero client rebuilds or deployments required to rotate marketing addresses.

---

### ADR-0009: Separation of Playback Duration and Campaign Scheduling Period

* **Status**: Approved
* **Date**: 2026-11-16

#### Context
In advertising platforms, confusion often arises between the display time of an individual creative impression versus the overall calendar dates during which the campaign is authorized to run.

#### Decision
* Enforce explicit, separate data schema fields:
  * `playback_duration_seconds`: Integer specifying how many seconds a single creative renders/plays (e.g., 15s).
  * `scheduled_start` & `scheduled_end`: ISO 8601 datetimes defining the active campaign flight window.
* The Admin Execution List renders both distinctly, with automatic status transitions (`pending`, `scheduled`, `running`, `completed`, `paused`, `expired`).

#### Consequences
* Prevents scheduling errors and guarantees accurate client creative rotation.
* Full clarity for advertisers and platform administrators.

---

### ADR-0010: Unicode NFC Normalization & Lexical Multi-Sense Disambiguation

* **Status**: Approved
* **Date**: 2026-11-16

#### Context
Devanagari text can be represented with differing Unicode byte sequences (e.g. decomposed vs. precomposed glyphs), leading to failed search lookups. Furthermore, words with multiple distinct meanings (homonyms) risk data collision if conflated into a single text definition field.

#### Decision
* Ingestion pipelines and API inputs must enforce Unicode Normalization Form C (`NFC`).
* Schema separates `LexicalEntry` (headword, romanization) from `Definition` (senses, parts of speech, registers) in a 1-to-many relationship.

#### Consequences
* Deterministic, reliable search matching across all devices and keyboards.
* Scalable linguistic representation matching professional lexicographical standards.

---

### ADR-0011: Meaning-Level Language-Pair Relational Mapping

* **Status**: Approved
* **Date**: 2026-11-16

#### Context
Directly translating headword-to-headword creates polysemy translation collisions (e.g., English "spring" or Nepali "साल").

#### Decision
* Map translations strictly to discrete `meanings` (senses) linked to target `languages` via `translations(source_meaning_id, target_language_id, translated_text)`.

#### Consequences
* Complete semantic precision and disambiguation across multilingual lookups.
* Seamless bidirectional query inversion.

---

### ADR-0012: Algorithmic Dynamic Ad Candidate Queue Generation

* **Status**: Approved
* **Date**: 2026-11-16

#### Context
Monetization requires serving the right advertisement creative at the right placement without maintaining an unrelated, fragile, manually edited queue list.

#### Decision
* Generate the advertisement delivery queue algorithmically via database/Redis queries evaluating active schedules (`schedule_status = 'scheduled'`), active campaign status (`is_paused = FALSE`), valid flight windows (`scheduled_start <= NOW() < scheduled_end`), dayparting, and priority rankings (`priority DESC`).
* Delivery and playback telemetry recorded into `ad_execution_records`.

#### Consequences
* Zero risk of serving expired or paused advertisements.
* Complete operational auditability for advertisers and administrators.

---

### ADR-0013: Relational Unification of User Roles and Lexical Relations

* **Status**: Approved
* **Date**: 2026-11-16

#### Context
Creating separate tables for administrative users, or separate tables for synonyms, antonyms, and derived words leads to schema bloat, duplicated logic, and brittle queries.

#### Decision
* Unify all platform actors into a single normalized `users` table governed by a `role` enum (`learner`, `contributor`, `moderator`, `admin`, `superuser`), tracked via `admin_audit_logs`.
* Unify lexical relationships into a single normalized `lexical_relations` table with a `relation_type` enum (`synonym`, `antonym`, `hypernym`, `hyponym`, `derived`).

#### Consequences
* Minimal, elegant schema without redundant tables.
* Clean referential integrity and standard authorization checks.

---

### ADR-0014: Nothing-Inspired Hairline Border Architecture & Text-First Action Design

* **Status**: Approved
* **Date**: 2026-11-16

#### Context
Generic modern templates rely on heavy drop-shadows, rounded bubble cards, and decorative icons beside button labels, causing visual noise and poor accessibility.

#### Decision
* Adopt Nothing Technology's industrial aesthetic: generous whitespace, razor-thin 1px hairline rules, high typographic scale, and restrained color.
* Strictly enforce pure text button labels (`[ Search ]`, `[ Translate ]`, `[ Save Entry ]`). No leading decorative icons beside button text.
* Reserve icons exclusively for functional non-text utilities (e.g. audio playback) with accessible screen-reader labels.

#### Consequences
* Establishes a bespoke, high-end technical identity.
* Eliminates visual clutter and drastically improves readability across complex multilingual scripts.

---

### ADR-0015: Administrative Advertisement Queue UX (Hybrid Density Table with Slide-Over Drawer)

* **Status**: Approved
* **Date**: 2026-11-16

#### Context
Administrators need to oversee active, scheduled, paused, and completed advertisements quickly. Simple list cards do not scale for comparison, while pure full-page detail views cause loss of table context.

#### Decision
* Implement a **Hybrid High-Density Data Table with Slide-Over Inspection Drawer**.
* The table renders all essential flight columns (Status, Name, Sponsor, Placement, Duration in seconds, Scheduled Start/End, Priority, Actions).
* Clicking an item slides out an inspection drawer showing the creative preview, delivery telemetry, flight windows, and direct pause/reschedule controls.
* Quick-filter pills at the top allow 1-click status filtering.

#### Consequences
* Optimal usability, high operational density, and instant context preservation for administrators.
