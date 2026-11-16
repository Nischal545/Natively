# Natively

> A modern multilingual dictionary, translation, and language-learning ecosystem.

---

## 1. Overview

**Natively** is a high-performance, multidisciplinary language platform designed for seamless multilingual exploration, contextual dictionary lookups, translation workflows, and spaced-repetition language acquisition. It provides native support for complex scripts—including Nepali Unicode (Devanagari)—alongside global languages.

The platform is structured as a unified monorepo comprising three specialized frontends, a shared enterprise-grade REST backend, and a centralized design and documentation foundation.

---

## 2. Technology Stack

| Component | Technology | Rationale |
| :--- | :--- | :--- |
| **Web** | React.js + Vite | Ultra-fast HMR, lean bundle sizes, modern modular component architecture |
| **Mobile** | React Native + Expo | Cross-platform (iOS/Android) mobile native performance with managed workflow |
| **Admin** | React.js + Vite | Dedicated editorial portal for dictionary curation, moderation, and analytics |
| **Backend** | Python + Django REST Framework | Robust ORM, built-in security, mature ecosystem for linguistic data processing |
| **Database** | PostgreSQL | Enterprise relational integrity, JSONB support, and full-text search capabilities |
| **Caching** | Redis (as needed) | High-throughput query caching and background task broker |
| **Version Control** | Git | Trunk-based / phased feature branch workflow |

---

## 3. Brand Identity & Design Language

Natively follows an industrial, minimalist visual direction inspired by **Nothing Technology** (`https://np.nothing.tech/`), paired with a curated five-color palette.

### 3.1 Color Palette

* **Dark Burgundy** (`#780000`): Deep accents, active states, editorial subheadings.
* **Primary Red** (`#C1121F`): High-impact highlights, critical markers, primary focus accents.
* **Warm Cream** (`#FDF0D5`): Soft surface contrast, paper-feel editorial backgrounds.
* **Deep Navy** (`#003049`): Primary dark backgrounds, dominant high-contrast text.
* **Muted Blue** (`#669BBC`): Hairline borders, secondary metadata, subtle dividers.

### 3.2 Design & Component Principles

* **Minimalist & Editorial**: Generous whitespace, razor-thin 1px hairline rules, disciplined typography, and uncluttered content sections.
* **Text-First Actions (Strict)**: **No leading icons on button labels.** Buttons strictly utilize clear text (e.g. `[ Search ]`, `[ Translate ]`).
* **Restrained Iconography**: Icons are never used as decorative additions. Non-phone navigation retains text-first priority; icons are reserved exclusively for dedicated functional utilities (e.g., audio playback) with accessible labels.
* **Accessibility & Typography**: Full WCAG contrast compliance, clear focus indicators, robust keyboard navigation, and first-class Nepali Unicode (Devanagari) rendering.

---

## 4. Repository Architecture

```text
NativelyApp/
├── apps/
│   ├── web/                    # Natively Web (React.js + Vite)
│   ├── mobile/                 # Natively Mobile (React Native + Expo)
│   └── admin/                  # Natively Admin Portal (React.js + Vite)
├── backend/                    # Django REST Framework core API service
├── packages/
│   └── shared/                 # Shared design tokens, types, and constants
├── docs/                       # Architecture, decisions, status, and roadmaps
│   ├── PROJECT_STATUS.md       # Real-time task progress and verification logs
│   ├── DECISIONS.md            # Architecture Decision Records (ADRs)
│   └── DEVELOPMENT_ROADMAP.md  # Phase-by-phase authorized implementation roadmap
├── .gitignore                  # Monorepo-wide ignore rules
└── README.md                   # Project overview and developer onboarding
```

---

## 5. Security & Environment Strategy

* **Zero Hardcoded Secrets**: No credentials, secret keys, or private tokens are committed to source control.
* **Isolated Environment Files**: Each application maintains an isolated `.env` configuration generated from tracked `.env.example` templates.
* **Frontend Credential Protection**: Frontends (`web`, `mobile`, `admin`) strictly consume public client variables (prefixed with `VITE_` or `EXPO_PUBLIC_`). Private database passwords and service keys remain exclusively within the backend environment.

---

## 6. Development Rules & Phase Protocol

Development on Natively proceeds strictly under verified phased execution:
1. Work occurs only on the explicitly authorized phase.
2. Every feature undergoes functional verification before sign-off.
3. Every completed phase updates [PROJECT_STATUS.md](file:///docs/PROJECT_STATUS.md) and requires explicit approval before moving forward.
