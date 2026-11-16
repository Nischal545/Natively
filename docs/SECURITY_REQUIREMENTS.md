# Natively – Security & Data Protection Requirements

---

## 1. Environment & Credential Hygiene

### 1.1 Zero Secret Exposure in Client Code
* Client bundles (`apps/web`, `apps/mobile`, `apps/admin`) must never contain private keys, database passwords, JWT signing secrets, or third-party service tokens.
* Build tools (Vite and Expo) are configured to bundle only variables explicitly marked as public (`VITE_*` and `EXPO_PUBLIC_*`).
* Build audits will be executed in CI/CD pipelines to scan compiled bundles for accidental secret patterns before deployment.

### 1.2 Environment File Isolation
* All `.env` and `.env.local` files are strictly excluded from source control via `.gitignore`.
* Every application directory provides a version-controlled `.env.example` file with documented variable descriptions and dummy values.
* Production secrets are injected exclusively via secure deployment environment managers (e.g., Docker secrets, Kubernetes secrets, or cloud key vaults).

---

## 2. Authentication & Authorization Security

### 2.1 JWT Token Architecture
* **Access Tokens**: Short-lived (15 minutes), signed with asymmetric RSA-256 or HMAC-SHA256, carrying user ID, role, and permissions.
* **Refresh Tokens**: Long-lived (7 days), stored in secure `HTTP-Only`, `SameSite=Strict`, `Secure` cookies for web clients, or encrypted device storage (Keychain/Keystore) for mobile clients.
* **Token Rotation**: Every refresh request issues a new refresh token and invalidates the previous one to mitigate token theft risks.
* **Revocation List**: Blacklisted refresh tokens are stored in Redis until expiry.

### 2.2 Role-Based Access Control (RBAC)
* Route guards and DRF permissions (`IsAuthenticated`, `IsAdminUser`, `IsModerator`) strictly enforce authorization at the controller layer.
* Never rely on frontend client-side route guards alone; all security logic is enforced authoritatively on the Django backend.

---

## 3. Network & Transport Security

### 3.1 HTTPS / TLS
* All client-server traffic must be encrypted with TLS 1.3 (minimum TLS 1.2).
* Strict-Transport-Security (HSTS) headers enforced with a `max-age` of at least 1 year.

### 3.2 Cross-Origin Resource Sharing (CORS)
* Backend `django-cors-headers` will only whitelist authorized origins:
  * Local development: `http://localhost:5173` (Web), `http://localhost:5174` (Admin), `exp://*` (Mobile Expo).
  * Production: Whitelisted production domains only (e.g. `https://natively.com`, `https://admin.natively.com`).
  * Wildcard `CORS_ALLOW_ALL_ORIGINS = True` is strictly forbidden.

### 3.3 Rate Limiting & Throttling
* Configured using DRF Throttling backed by Redis:
  * Public Anonymous Search: `60 requests / minute` per IP.
  * Public Config Endpoint: `120 requests / minute` per IP.
  * Authenticated User Requests: `300 requests / minute`.
  * Admin / Staff Endpoints: `600 requests / minute`.

---

## 4. Input Validation & Data Sanitization

### 4.1 SQL Injection Prevention
* 100% of database interactions must use the Django ORM or parameterized SQL queries.
* Raw unparameterized SQL strings (`cursor.execute(f"...")`) are strictly forbidden.

### 4.2 Cross-Site Scripting (XSS) Prevention
* All user-submitted text (e.g., example sentences, notes, feedback) must be sanitized and HTML-encoded before database storage and rendering.
* Content Security Policy (CSP) headers enabled on Natively Web and Admin to prevent script injection.

### 4.3 Audit Logging
* All administrative modifications—specifically updating the advertising contact email, publishing advertisements, or deleting lexical records—must be recorded in an immutable audit log storing `user_id`, `action`, `timestamp`, `ip_address`, and `changes_diff`.
