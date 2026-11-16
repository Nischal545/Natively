# Natively – Advertisement System Specification

---

## 1. System Vision & Architecture

The Natively Advertisement System provides a clean, controlled monetization mechanism that respects the platform's minimalist Nothing-inspired visual language while giving advertisers high-visibility placement.

The system is architected around two primary pillars:
1. **Public Inquiries & Dynamic Contact Gateway**: Zero hardcoding; fully dynamic contact dispatch.
2. **Administrative Scheduling & Execution Engine**: Granular control over placements, campaign flight windows, playback durations, and priority queues.

---

## 2. Public Inquiries & Configurable Contact Gateway

### 2.1 Configurable Application Setting
* **Setting Key**: `ADVERTISING_CONTACT_EMAIL`
* **Default Initial Placeholder**: `example@gmail.com`
* **Security & Immutability**:
  * Stored in the `system_settings` table in PostgreSQL.
  * Never hardcoded into frontend client files (`apps/web`, `apps/mobile`, `apps/admin`).
  * Editable exclusively by authorized administrators via Natively Admin.

### 2.2 Public Configuration Endpoint
The backend exposes this setting safely via `GET /api/v1/config/public/`:
```json
{
  "success": true,
  "data": {
    "app_name": "Natively",
    "advertising_contact_email": "example@gmail.com"
  },
  "error": null
}
```

### 2.3 User-Facing Integration ("Advertise with Natively")
* **Placement**: Located in the main footer of Natively Web, the navigation drawer/settings menu of Natively Mobile, and the public portal.
* **Component Label**: `"Advertise with Natively"` (Strictly pure text, adhering to design rules: no leading icons).
* **Click/Tap Action**:
  1. The client fetches `advertising_contact_email` from the cached public configuration (fallback: dynamic query to `/api/v1/config/public/`).
  2. Constructs the standardized mailto URI:
     ```text
     mailto:{advertising_contact_email}?subject=Advertising%20Request%20%E2%80%93%20Natively
     ```
  3. Triggers the user's default OS/device email application (e.g., Apple Mail, Gmail, Outlook) with the recipient and prefilled subject ready for message composition.

---

## 3. End-to-End Advertiser-to-Admin Workflow

| Step | Actor | Action | System Response |
| :---: | :--- | :--- | :--- |
| **1** | Prospective Advertiser | Clicks `"Advertise with Natively"` on Web or Mobile | Client invokes OS email application targeting the dynamic contact email with prefilled subject `"Advertising Request – Natively"`. |
| **2** | Advertiser | Submits campaign proposal, target audience, budget, and desired timeframe via email | Email arrives at the administrator's configured inbox. |
| **3** | Administrator | Reviews proposal, agrees on rates, and collects creative assets (banner images, copy, target URLs) | Off-platform negotiation completes. |
| **4** | Administrator | Navigates to Natively Admin -> `Advertisement Engine` -> `[ Schedule New Advertisement ]` | Form validates creative assets, campaign flight dates, priority, and playback duration. |
| **5** | System | Saves record to PostgreSQL with status `scheduled` | Ad enters the execution queue. |
| **6** | Scheduler Engine | Evaluates current timestamp against `scheduled_start` | When `NOW() >= scheduled_start`, status transitions to `running`. |
| **7** | Client Apps | Request active advertisement for placement (`GET /api/v1/ads/active/?placement=...`) | Backend returns highest priority running creative. |
| **8** | Scheduler Engine | Evaluates current timestamp against `scheduled_end` | When `NOW() >= scheduled_end`, status automatically transitions to `completed` or `expired`. |

---

## 4. Administrative Execution & Scheduling Engine

### 4.1 Playback Duration vs. Campaign Scheduling Period
> [!IMPORTANT]
> The system strictly differentiates between two fundamentally distinct temporal properties:
> * **Playback Duration (Seconds)**: The duration for which a single advertisement impression is displayed or played to a user before rotating or allowing dismissal (e.g., a `15`-second banner rotation or interstitial video playback).
> * **Campaign Scheduling Period (Flight Window)**: The calendar date and time range across which the entire advertising campaign is active on the platform (e.g., from `2026-11-20 00:00:00` to `2026-11-30 23:59:59`).

### 4.2 Data Fields in Execution List

| Column Name | Type | Description |
| :--- | :--- | :--- |
| **Advertisement Name** | String | Internal descriptive name (e.g., "Kathmandu Book Fair Banner") |
| **Advertiser / Campaign** | String | Name of the paying sponsor and marketing campaign |
| **Placement** | Enum | Display slot: `search_top`, `dict_footer`, `sidebar_editorial`, `mobile_banner` |
| **Creative Asset** | URL / Preview | Thumbnail preview and link to the hosted creative asset |
| **Playback Duration** | Integer | Display duration in **seconds** (e.g., 10s, 15s, 30s) |
| **Scheduled Start** | ISO Datetime | Start date/time of campaign flight |
| **Scheduled End** | ISO Datetime | End date/time of campaign flight |
| **Priority** | Integer (1-10) | Scheduling weight; higher priority takes precedence during overlapping windows |
| **Current Status** | Enum | Lifecycle state: `pending`, `scheduled`, `running`, `completed`, `paused`, `expired` |
| **Relevant Notes** | Text | Internal administrative context, client contract IDs, or special terms |

### 4.3 Lifecycle Status Definitions
* **`pending`**: Ad drafted by admin; awaiting asset confirmation or final approval.
* **`scheduled`**: Approved and configured; awaiting `scheduled_start` date/time.
* **`running`**: Currently active and serving impressions to users (`scheduled_start <= NOW < scheduled_end`).
* **`completed`**: Campaign successfully finished its full flight duration.
* **`paused`**: Manually suspended by admin (e.g. pending advertiser payment or revision).
* **`expired`**: Campaign window passed without completing full flight or terminated due to date expiration.

### 4.4 Sorting and Filtering Capabilities
The Admin list supports:
* **Filtering**: By Status (`running`, `scheduled`, etc.), Placement, Advertiser, and Date Range.
* **Sorting**: By Priority (descending), Scheduled Start (ascending/descending), Playback Duration (seconds), or Name.
* **Bulk Actions**: Quick Pause, Resume, or Status Override.
