# Natively – Testing & Deployment Specification

---

## 1. Testing Strategy & Quality Assurance

In accordance with the **Global Development Rules**, no feature is marked complete simply because its UI exists. Functional behavior must be verified with automated and manual test suites.

### 1.1 Testing Pyramid
```mermaid
flowchart TD
    E2E["End-to-End Tests (Cypress / Playwright)<br/>Critical User Flows: Search, Mailto, Admin Ad Scheduler"]
    Integration["Integration Tests (Django REST API Tests)<br/>Database Transactions, Cache Invalidation, Auth Tokens"]
    Unit["Unit Tests (Pytest / Jest)<br/>Model Logic, SM-2 Math, Unicode Normalization, Design Token Conformance"]
    
    Unit --> Integration --> E2E
```

### 1.2 Automated Backend Test Suites
* **Dictionary Engine**:
  * Exact and prefix search accuracy in both Devanagari and Latin romanization.
  * Unicode NFC normalization and diacritic retention.
  * Zero-result search logging into `missing_word_logs`.
* **Advertisement Engine**:
  * Verification that `GET /api/v1/config/public/` returns `advertising_contact_email` dynamically without hardcoded values.
  * Correct status transitions: `pending` -> `scheduled` -> `running` -> `completed` / `expired`.
  * Multi-field sorting and status filtering in the admin ad execution list.
  * Priority evaluation when multiple running ads compete for the same placement.
* **Learning Engine (SRS)**:
  * Accuracy of the SuperMemo SM-2 interval calculations under review grades 0 through 5.
  * Card due date progression and streak counter logic.

### 1.3 Frontend & Design System Testing
* **Button & Icon Rule Enforcement**:
  * Unit tests asserting that button components do not render leading decorative icon elements.
  * Verification of text-first button labels across all screen sizes.
* **Accessibility Testing**:
  * Automated `axe-core` accessibility audits in CI to verify WCAG 2.1 AA color contrast and focus visibility.
* **Devanagari Rendering Verification**:
  * Visual regression tests ensuring line-height clearance prevents clipping of Nepali vowel matras (e.g. `ी`, `े`) and conjunct ligatures.

---

## 2. Deployment Architecture & Infrastructure

### 2.1 Production Topology
```mermaid
graph LR
    DNS["DNS / Cloudflare"] --> Ingress["Nginx Reverse Proxy / SSL Termination"]
    
    subgraph FrontendHosting ["Frontend Deployments"]
        Ingress --> WebStatic["Natively Web (Vite Build / CDN)"]
        Ingress --> AdminStatic["Natively Admin (Vite Build / CDN)"]
    end
    
    subgraph BackendHosting ["Backend Application Cluster"]
        Ingress --> Gunicorn["Gunicorn WSGI Application Server"]
        Gunicorn --> Django["Django REST Framework API"]
    end
    
    subgraph DataCluster ["Managed Persistence"]
        Django --> PostgreSQL[("PostgreSQL 15+ Database")]
        Django --> RedisServer[("Redis Cache & Task Broker")]
    end
```

### 2.2 Containerization & Local Development
* **Docker Compose (`docker-compose.yml`)**:
  * `backend`: Python 3.11 + Django REST Framework running via Gunicorn / Django dev server.
  * `db`: PostgreSQL 15 with `pg_trgm` extension.
  * `redis`: Redis 7 alpine for lookup caching.
  * `web`: React + Vite dev server.
  * `admin`: React + Vite dev server.

### 2.3 Mobile Deployment (Expo EAS)
* **iOS & Android**: Managed builds executed through Expo Application Services (`eas build`).
* **Environment Injection**: `EXPO_PUBLIC_API_BASE_URL` injected at build time; zero private keys bundled.

### 2.4 CI/CD Pipeline Gates
1. **Lint & Format**: Flake8 / Black (Python), ESLint / Prettier (TypeScript).
2. **Secret Scan**: Automated detection of accidental credential commits (e.g. `gitleaks` / `trufflehog`).
3. **Automated Tests**: Unit and integration test suites must pass 100% before merge.
4. **Build Verification**: Vite production builds and Expo dry-run builds must compile cleanly without errors.
