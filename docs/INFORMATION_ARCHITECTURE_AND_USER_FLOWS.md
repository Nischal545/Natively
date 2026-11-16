# Natively – Information Architecture & User Flows

---

## 1. Information Architecture (IA)

### 1.1 Natively Web & Mobile Hierarchy
```text
Natively (Consumer Experience)
├── Top Navigation / Header
│   ├── Brand Wordmark ("Natively")
│   ├── Search Bar (Global Auto-Complete, Script Switcher)
│   ├── Language Selector (Nepali, English, etc.)
│   ├── Navigation Links [ Dictionary ] [ Translate ] [ Learn ]
│   └── User Menu [ Profile / Login / Register ]
├── Main Content Views
│   ├── Home / Discovery View (Trending terms, word of the day, recent lookups)
│   ├── Search Results View (Filtered by part of speech, exact match)
│   ├── Lexical Details View (Devanagari, IPA, audio, definitions, examples, synonyms)
│   ├── Translation View (Dual-pane translation, romanized input)
│   └── Learning Dashboard (Study decks, daily SRS queue, flashcard session)
└── Footer & Auxiliary Navigation
    ├── [ About Natively ]
    ├── [ Editorial Guidelines ]
    ├── [ Advertise with Natively ] (Dynamic mailto dispatch)
    └── [ Terms & Privacy ]
```

### 1.2 Natively Admin Hierarchy
```text
Natively Admin (Editorial & Operations Portal)
├── Dashboard Overview (System metrics, active users, search volume)
├── Lexicon Management
│   ├── Master Dictionary Catalog (Search, filter, bulk export)
│   ├── Entry Editor (Headword, transliterations, definitions, audio assets)
│   └── Moderation Queue (Community submissions, edit proposals)
├── Missing Words & Ingestion Pipeline
│   ├── Unresolved Search Query Log (Frequency sorted)
│   └── Automated Ingestion Batch Importer (CSV/JSON/API sources)
├── Advertising Engine
│   ├── Advertisement Execution & Scheduling Table (Real-time status management)
│   ├── Campaign Creator / Editor (Creative assets, durations, date ranges)
│   └── Advertising Gateway Configuration (Public contact email management)
└── System Configuration
    ├── Global Platform Settings
    └── User & Role Management
```

---

## 2. End-to-End User Flow Diagrams

### 2.1 Lexical Search & Discovery Flow
```mermaid
flowchart TD
    Start(["User Lands on Natively"]) --> InputQuery["Types Search Query in Search Bar"]
    InputQuery --> ScriptCheck{"Is Input Latin or Devanagari?"}
    
    ScriptCheck -->|"Devanagari (e.g. नमस्ते)"| QueryDB["Query Headwords (Devanagari B-Tree)"]
    ScriptCheck -->|"Latin (e.g. namaste)"| QueryTranslit["Query Trigram Index (Headwords + Transliterations)"]
    
    QueryDB --> CheckResults{"Results Found?"}
    QueryTranslit --> CheckResults
    
    CheckResults -->|"Yes"| DisplaySuggestions["Display Instant Suggestions (< 100ms)"]
    DisplaySuggestions --> SelectEntry["User Selects Desired Word"]
    SelectEntry --> RenderDetails["Render Full Lexical Details View<br/>(Devanagari, Audio, IPA, Definitions, Examples)"]
    
    CheckResults -->|"No"| LogMissing["Log Search Query to Missing Words Queue"]
    LogMissing --> RenderZeroState["Display Clean Zero-State & Suggest Alternate Spelling"]
```

---

### 2.2 Advertiser Inquiry & Email Dispatch Flow
```mermaid
flowchart TD
    User["Prospective Advertiser Browsing Natively"] --> LocateLink["Locates 'Advertise with Natively' Link"]
    LocateLink --> ClickTrigger["Clicks / Taps 'Advertise with Natively'"]
    ClickTrigger --> FetchConfig{"Is Public Config Cached?"}
    
    FetchConfig -->|"Yes"| GetEmail["Retrieve Configured Advertising Email"]
    FetchConfig -->|"No"| APICall["GET /api/v1/config/public/"]
    APICall --> CacheEmail["Cache Email Locally"]
    CacheEmail --> GetEmail
    
    GetEmail --> ConstructMailto["Build Mailto Link:<br/>mailto:example@gmail.com?subject=Advertising%20Request%20%E2%80%93%20Natively"]
    ConstructMailto --> LaunchClient["Dispatch OS Native Email Application"]
    LaunchClient --> UserComposes["Advertiser Sends Proposal Email"]
```

---

### 2.3 End-to-End Advertiser-to-Admin Workflow
```mermaid
sequenceDiagram
    autonumber
    actor Advertiser as Prospective Advertiser
    actor UserClient as Natively Client (Web/Mobile)
    actor Admin as Platform Admin (Natively Admin)
    participant API as Django REST Backend
    participant DB as PostgreSQL Database

    Advertiser->>UserClient: Clicks "Advertise with Natively"
    UserClient->>API: GET /api/v1/config/public/
    API-->>UserClient: Returns advertising_contact_email ("example@gmail.com")
    UserClient->>Advertiser: Launches Mail Client (Prefilled Subject: "Advertising Request – Natively")
    Advertiser->>Admin: Sends Campaign Proposal Email
    Admin->>Advertiser: Negotiates Placement, Rates & Receives Creatives
    Admin->>API: POST /api/v1/admin/ads/ (Name, Campaign, Placement, Creative, Playback Sec, Schedule, Priority)
    API->>DB: Stores Ad with status="scheduled"
    Note over API,DB: Background Scheduler / Query Filter activates ad when scheduled_start <= NOW < scheduled_end
    API->>UserClient: Serves Active Ad at designated placement
    UserClient->>Advertiser: Tracks Impressions & Directs Leads
    Note over API,DB: Status transitions to "completed" or "expired" when NOW >= scheduled_end
```

---

### 2.4 Spaced Repetition (SRS) Flashcard Flow
```mermaid
flowchart TD
    StudyStart(["User Starts Daily SRS Session"]) --> GetDueCards["Fetch Cards Due for Review (Backend SM-2 Query)"]
    GetDueCards --> PresentFront["Present Card Front (Word & Script, Audio Option)"]
    PresentFront --> UserRecalls["User Recalls Meaning & Clicks [ Show Answer ]"]
    PresentFront -.-> AudioPlay["User Clicks Audio Button (Listens to Pronunciation)"]
    UserRecalls --> PresentBack["Present Card Back (Definitions, Parts of Speech, Examples)"]
    PresentBack --> UserGrade["User Selects Recall Grade (0 to 5)"]
    UserGrade --> CalcSM2["Backend Recalculates Interval, Repetitions, and Ease Factor"]
    CalcSM2 --> MoreCards{"More Cards Due Today?"}
    MoreCards -->|"Yes"| PresentFront
    MoreCards -->|"No"| SessionComplete["Display Session Summary, Streak & Retention Stats"]
```
