# Natively – User Roles, Permissions & User Stories

---

## 1. User Roles & Personas

### 1.1 Personas
1. **P1: Casual Visitor (Anonymous)**: Looks up words or quick translations without logging in; requires instant search and pristine typography.
2. **P2: Active Language Learner (Registered)**: Studies Nepali or English; saves vocabulary words, runs daily flashcard sessions, and tracks retention progress.
3. **P3: Lexicographer / Contributor**: Submits regional idioms, verified example sentences, and transliterations.
4. **P4: Content Moderator**: Reviews community submissions, logs missing words, and curates dictionary definitions.
5. **P5: Prospective Advertiser**: Business or individual seeking brand placement across Natively Web and Mobile.
6. **P6: Platform Administrator**: Manages system configuration, advertising schedules, user permissions, and deployment health.

---

## 2. Role-Based Access Control (RBAC) Matrix

| Feature / Resource | Anonymous | Registered Learner | Content Moderator | System Administrator |
| :--- | :---: | :---: | :---: | :---: |
| **Search & View Words** | Read | Read | Read | Read |
| **Listen to Audio Pronunciations** | Read | Read | Read | Read |
| **Bidirectional Text Translation** | Read | Read | Read | Read |
| **Save Words to Personal Decks** | Denied | Full Access (Own) | Full Access (Own) | Full Access (All) |
| **Spaced Repetition Review (SRS)** | Denied | Full Access (Own) | Full Access (Own) | Full Access (All) |
| **Submit New Word / Correction** | Denied | Create (Pending) | Create / Edit | Create / Edit / Delete |
| **Approve Lexical Submissions** | Denied | Denied | Approve / Reject | Full Access |
| **View "Advertise with Natively" Link** | Read | Read | Read | Read |
| **Access Public Config Endpoint** | Read | Read | Read | Read |
| **Edit Advertising Contact Email** | Denied | Denied | Denied | Full Access |
| **Manage Ad Scheduling & Execution** | Denied | Denied | Denied | Full Access |
| **System Settings & User Management** | Denied | Denied | Denied | Full Access |

---

## 3. User Stories & Acceptance Criteria

### US-01: Instant Multilingual Dictionary Lookup
* **As a** language learner or casual visitor,  
* **I want to** search for a word in English, Nepali Unicode, or Romanized Nepali,  
* **So that** I can immediately understand its definition, part of speech, and usage.

#### Acceptance Criteria
* **Given** the search bar on Web or Mobile,
* **When** I type `"namaste"` or `"नमस्ते"`,
* **Then** suggestions appear in `< 100ms` without page reload.
* **When** I select an entry,
* **Then** the details page displays the Devanagari script cleanly (untruncated diacritics), IPA phonetics, parts of speech, and parallel example sentences.

---

### US-02: Audio Pronunciation Playback
* **As a** learner studying spoken Nepali,  
* **I want to** listen to the authentic pronunciation of a word,  
* **So that** I learn accurate tonal inflection and accent.

#### Acceptance Criteria
* **Given** a word details page with an audio reference,
* **When** I click the dedicated audio action,
* **Then** the audio plays back clearly.
* **Then** the button adheres to design rules: it has an accessible label (`aria-label="Play pronunciation"`), with no unnecessary decorative leading icon before text labels.

---

### US-03: Vocabulary Deck & Spaced Repetition (SRS)
* **As a** registered learner,  
* **I want to** save dictionary entries to a personalized study deck and review them with spaced repetition,  
* **So that** I can commit vocabulary to long-term memory efficiently.

#### Acceptance Criteria
* **Given** an authenticated user viewing a word entry,
* **When** I click `[ Save to Deck ]`,
* **Then** the word is added to my active study list.
* **When** I begin a study session,
* **Then** cards are presented based on the SM-2 algorithm schedule.
* **When** I grade my recall (0 to 5),
* **Then** the backend recalculates my next review interval and updates my retention stats.

---

### US-04: Prospective Advertiser Inquiry
* **As a** prospective advertiser or business owner,  
* **I want to** easily find how to advertise on Natively,  
* **So that** I can submit an advertising inquiry directly to the platform team.

#### Acceptance Criteria
* **Given** any user browsing Natively Web or Mobile,
* **When** I view the footer, navigation drawer, or designated advertising link labeled `"Advertise with Natively"`,
* **And** I click/tap the link,
* **Then** the application triggers my local email client (e.g. Mail, Outlook, Gmail app),
* **Then** the `To:` field is prefilled with the currently configured advertising email address (e.g. `example@gmail.com`),
* **Then** the `Subject:` field is prefilled with `"Advertising Request – Natively"`.
* **Then** the email address is retrieved from the backend public config endpoint rather than hardcoded in the frontend.

---

### US-05: Administrator Advertising Configuration
* **As a** platform administrator,  
* **I want to** update the advertising contact email via Natively Admin,  
* **So that** inquiries route to our corporate email without redeploying frontend code.

#### Acceptance Criteria
* **Given** an authenticated administrator in Natively Admin,
* **When** I navigate to `System Settings` -> `Advertising Gateway`,
* **Then** I see the current contact email (e.g., `example@gmail.com`).
* **When** I update the address to `advertising@natively.com` and click `[ Save Settings ]`,
* **Then** the database updates immediately,
* **And** subsequent requests to `GET /api/v1/config/public/` return the new email address.

---

### US-06: Administrator Advertisement Scheduling & Execution List
* **As a** platform administrator,  
* **I want to** manage an execution list of running and scheduled advertisements,  
* **So that** I can track campaign periods, playback durations, placements, and priorities.

#### Acceptance Criteria
* **Given** an administrator in Natively Admin,
* **When** I open the `Advertisement Schedule` dashboard,
* **Then** I see an execution table containing:
  * Advertisement Name
  * Advertiser / Campaign Name
  * Placement (e.g., Search Banner, Sidebar Editorial, Mobile Interstitial)
  * Creative Asset (preview/URL)
  * Playback Duration (in seconds)
  * Scheduled Start (datetime)
  * Scheduled End (datetime)
  * Priority (Integer 1-10)
  * Status (`pending`, `scheduled`, `running`, `completed`, `paused`, `expired`)
  * Relevant Notes
* **Then** I can filter by status, placement, or date range.
* **Then** I can sort by priority, start date, or playback duration.
* **Then** the system strictly enforces the distinction between Playback Duration (length of single creative display in seconds) and Scheduled Campaign Period (start date to end date).
