# Natively – API Requirements & Contract Specifications

---

## 1. REST Standards & Envelope Conventions

All Natively endpoints conform to RESTful design principles and use versioning (`/api/v1/`).

### 1.1 Success Response Envelope
```json
{
  "success": true,
  "data": {},
  "meta": {
    "page": 1,
    "page_size": 20,
    "total_count": 142
  },
  "error": null
}
```

### 1.2 Error Response Envelope
```json
{
  "success": false,
  "data": null,
  "error": {
    "code": "VALIDATION_ERROR",
    "message": "The submitted payload contains invalid fields.",
    "details": [
      {
        "field": "scheduled_end",
        "issue": "scheduled_end must be after scheduled_start."
      }
    ]
  }
}
```

---

## 2. Public Configuration Endpoints

### 2.1 Get Public Configuration
* **Endpoint**: `GET /api/v1/config/public/`
* **Authentication**: None (Public)
* **Rate Limit**: 120 req/min
* **Response**:
```json
{
  "success": true,
  "data": {
    "app_name": "Natively",
    "advertising_contact_email": "example@gmail.com",
    "default_source_language": "ne",
    "default_target_language": "en",
    "supported_languages": [
      {
        "code": "ne",
        "name": "Nepali",
        "native_name": "नेपाली",
        "script_direction": "ltr"
      },
      {
        "code": "en",
        "name": "English",
        "native_name": "English",
        "script_direction": "ltr"
      }
    ],
    "features": {
      "audio_pronunciation": true,
      "spaced_repetition": true,
      "translation": true
    }
  },
  "error": null
}
```

---

## 3. Dictionary & Lexical Endpoints

### 3.1 Lexical Search & Autocomplete
* **Endpoint**: `GET /api/v1/dictionary/search/`
* **Query Parameters**:
  * `q` (string, required): Search term (Devanagari, Latin romanization, or English)
  * `lang` (string, optional): Target language code (`ne`, `en`)
  * `limit` (integer, optional, default: 10)
* **Response**:
```json
{
  "success": true,
  "data": [
    {
      "id": "e4b3e8c2-3f1a-4c22-97b5-22a3d0e91024",
      "headword": "नमस्ते",
      "romanization": "namaste",
      "phonetics_ipa": "/nʌˈmʌs.teɪ/",
      "language_code": "ne",
      "primary_definition": "A customary greeting or farewell in Nepali culture.",
      "part_of_speech": "interjection"
    }
  ],
  "error": null
}
```

### 3.2 Get Word Details
* **Endpoint**: `GET /api/v1/dictionary/words/{id}/`
* **Response**: Full lexical entry including audio URLs, all definitions, registers, and parallel example sentences.

---

## 4. Advertisement Endpoints

### 4.1 Get Active Advertisement (Client View)
* **Endpoint**: `GET /api/v1/ads/active/`
* **Query Parameters**:
  * `placement` (string, required, e.g. `search_top`, `dict_footer`, `mobile_banner`)
* **Response**:
```json
{
  "success": true,
  "data": {
    "id": "7a9f1b40-9b34-4b95-a134-8c01d9f45612",
    "placement": "search_top",
    "creative_url": "https://assets.natively.com/ads/creatives/campaign1.png",
    "creative_type": "image",
    "target_url": "https://advertiser.example.com",
    "playback_duration_seconds": 15
  },
  "error": null
}
```

### 4.2 Admin Advertisement Execution & Scheduling Table
* **Endpoint**: `GET /api/v1/admin/ads/`
* **Authentication**: Bearer JWT (Staff / Admin role required)
* **Query Parameters**:
  * `status` (string, optional: `pending`, `scheduled`, `running`, `completed`, `paused`, `expired`)
  * `placement` (string, optional)
  * `sort_by` (string, optional: `priority`, `scheduled_start`, `playback_duration_seconds`)
  * `order` (`asc` / `desc`)
* **Response**:
```json
{
  "success": true,
  "data": [
    {
      "id": "7a9f1b40-9b34-4b95-a134-8c01d9f45612",
      "name": "Kathmandu Book Fair Q4",
      "advertiser_name": "Himalayan Publishing House",
      "campaign_name": "Autumn Lit Fest 2026",
      "placement": "search_top",
      "creative_url": "https://assets.natively.com/ads/creatives/campaign1.png",
      "creative_type": "image",
      "playback_duration_seconds": 15,
      "scheduled_start": "2026-11-20T00:00:00Z",
      "scheduled_end": "2026-11-30T23:59:59Z",
      "priority": 8,
      "status": "scheduled",
      "notes": "Premium sponsor banner. Run every 3rd search view.",
      "impressions_count": 0,
      "clicks_count": 0,
      "created_at": "2026-11-16T10:00:00Z"
    }
  ],
  "error": null
}
```

### 4.3 Create / Update Advertisement (Admin)
* **Endpoint**: `POST /api/v1/admin/ads/` or `PATCH /api/v1/admin/ads/{id}/`
* **Payload**:
```json
{
  "name": "Kathmandu Book Fair Q4",
  "advertiser_name": "Himalayan Publishing House",
  "campaign_name": "Autumn Lit Fest 2026",
  "placement": "search_top",
  "creative_url": "https://assets.natively.com/ads/creatives/campaign1.png",
  "creative_type": "image",
  "playback_duration_seconds": 15,
  "scheduled_start": "2026-11-20T00:00:00Z",
  "scheduled_end": "2026-11-30T23:59:59Z",
  "priority": 8,
  "status": "scheduled",
  "notes": "Approved by marketing team."
}
```

---

## 5. System Configuration Endpoints (Admin)

### 5.1 Update Global System Settings
* **Endpoint**: `PATCH /api/v1/admin/config/`
* **Authentication**: Bearer JWT (Superuser only)
* **Payload**:
```json
{
  "advertising_contact_email": "ads@natively.com"
}
```
* **Response**: Confirms update and clears the cached public configuration.
