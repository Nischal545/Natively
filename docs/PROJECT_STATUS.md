# Natively – Project Status & Progress Tracker

> Current Version: `0.3.0-beta.0`  
> Last Updated: 2026-11-18  
> Current Phase: **Prompt 5 – Authentication & User Management**  
> Status: **Consumer & Administrative Authentication Active – 30/30 Tests Passing (100%)**

---

## 1. Executive Summary

Full-stack authentication and user management have been implemented across consumer and administrative domains:

* **Consumer Authentication**: Email registration, token-based email verification, email & password login, Google OAuth verification, password recovery with expiring tokens, JWT session tokens (SimpleJWT with 15-minute access and 7-day rotating refresh), logout, profile management, native and secondary language selection, password updates, and 30-day grace period soft deletion.
* **Administrative Authentication**: Independent, dedicated administrative authentication flow (`/api/v1/auth/admin/login/`) enforcing server-side `is_staff` and role verification (`admin`, `superuser`, `moderator`). Standard learners are strictly barred (403 Forbidden). Login audit logs track every attempt.
* **Zero Public Admin Registration**: Administrator accounts can only be created via the protected Django management command (`create_admin_user`) or an existing authorized administrator.
* **Credentials Architecture**: Google Client ID/Secret and Email SMTP credentials are fully externalized to environment variables (`backend/.env.example`).

All 30 automated tests execute and pass with 100% success.

---

## 2. Phase-by-Phase Progress

| Phase / Prompt | Description | Status | Authorized | Completed |
| :---: | :--- | :---: | :---: | :---: |
| **Prompt 0** | Project Initialization & Monorepo Governance | **Completed** | Yes | 2026-11-16 |
| **Prompt 1** | Product Analysis & Master Documentation Package | **Completed** | Yes | 2026-11-16 |
| **Prompt 2** | Technical Architecture & Database Design | **Completed** | Yes | 2026-11-16 |
| **Prompt 3** | UI/UX Design System & Screen Layout Blueprints | **Completed** | Yes | 2026-11-16 |
| **Prompt 4** | Backend Foundation & PostgreSQL Database | **Completed** | Yes | 2026-11-16 |
| **Prompt 5** | Authentication & User Management | **Completed** | Yes | 2026-11-18 |
| **Phase 6** | Natively Web (React.js + Vite) | *Pending Approval* | No | - |
| **Phase 7** | Natively Admin (React.js + Vite) | *Pending* | No | - |
| **Phase 8** | Natively Mobile (React Native + Expo) | *Pending* | No | - |
| **Phase 9** | Spaced Repetition & Language-Learning Engine | *Pending* | No | - |

---

## 3. Prompt 5 Authentication Deliverables

- [x] **SimpleJWT Token System**: Configured 15-minute access token and 7-day rotating refresh token lifecycle.
- [x] **Email Registration & Verification**: `POST /api/v1/auth/register/` and `POST /api/v1/auth/verify-email/` with expiring tokens.
- [x] **Consumer Login & Audit**: `POST /api/v1/auth/login/` with `LoginAuditLog` recording IP, user-agent, and status.
- [x] **Google OAuth 2.0**: `POST /api/v1/auth/google/` with token verification and `UserAuthProvider` linking.
- [x] **Password Recovery**: `POST /api/v1/auth/password-reset-request/` and `POST /api/v1/auth/password-reset-confirm/`.
- [x] **Profile & Language Preferences**:
  - `GET /api/v1/auth/profile/` and `PATCH /api/v1/auth/profile/`.
  - `POST /api/v1/auth/languages/` and `DELETE /api/v1/auth/languages/{id}/`.
- [x] **Account Deletion**: `POST /api/v1/auth/delete-account/` executing soft-delete with 30-day grace period.
- [x] **Dedicated Administrative Authentication**:
  - `POST /api/v1/auth/admin/login/` requiring `is_staff=True` and `role in ('admin', 'superuser', 'moderator')`.
  - Standard learner accounts strictly receive `403 FORBIDDEN_ADMIN_ACCESS` with audit logging of unauthorized attempts.
- [x] **Independent Permission Classes**: `IsAdminUser`, `IsModeratorOrAdmin`, `IsActiveLearner`.
- [x] **Admin Account Management**:
  - `GET /api/v1/admin/users/` (listing & filtering).
  - `GET /api/v1/admin/users/{id}/` and `PATCH /api/v1/admin/users/{id}/` (suspend/reinstate and promote/demote roles with audit logs).
  - `GET /api/v1/admin/audit-logs/` (inspecting login and admin audit trails).
- [x] **Protected Management Command**: `python manage.py create_admin_user` with secure password input and no hardcoded credentials.
- [x] **Credentials Documentation**: [backend/.env.example](file:///c:/Users/Acer1/Desktop/Programming/NativelyApp/backend/.env.example) updated with Google OAuth and Email SMTP variables.
- [x] **Automated Tests**: 30 tests covering all consumer and administrative authentication workflows passing 100%.

---

## 4. Verification & Testing Log

| Date | Target | Verification Method | Result | Notes |
| :--- | :--- | :--- | :--- | :--- |
| 2026-11-18 | Registration & Verification | Django APIClient test | Passed | Generates token; marks verified on confirmation |
| 2026-11-18 | Dedicated Admin Login | Django APIClient test | Passed | Admin succeeds; standard learner blocked with 403 |
| 2026-11-18 | Google OAuth Endpoint | Mock token test | Passed | Verifies token, creates verified user, links provider |
| 2026-11-18 | Password Reset Flow | Full lifecycle test | Passed | Token issued; confirms reset; old password invalid |
| 2026-11-18 | Admin Authorization | Permission guard test | Passed | Unauthorized learner blocked from admin user list |
| 2026-11-18 | User Suspension & Promotion | Admin detail test | Passed | Admin successfully toggles active status & promotes role |
| 2026-11-18 | Full Automated Suite | `manage.py test` | Passed | 30/30 tests passed in 16.7s |
