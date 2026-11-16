# Natively – UI/UX Screen Specifications & Layout Blueprints

> Document Version: `1.0.0`  
> Platforms: Natively Web, Natively Admin, Natively Mobile  
> Status: **Awaiting User Review & Approval (Pre-Implementation Plan)**

---

## 1. Natively Web – Screen Layouts & Wireframes

### 1.1 Global Layout Shell
```text
+-----------------------------------------------------------------------------------------+
| [ NATIVELY ]        [ Dictionary ]   [ Translate ]   [ Learn ]     [ Theme ]  [ Sign In ]| (1px hairline)
+-----------------------------------------------------------------------------------------+
|                                                                                         |
|                                       MAIN CONTENT AREA                                 |
|                                                                                         |
+-----------------------------------------------------------------------------------------+
| (c) 2026 Natively   [ About ]   [ Editorial Guidelines ]   [ Advertise with Natively ]  | (1px hairline)
+-----------------------------------------------------------------------------------------+
```

### 1.2 Landing Page & Global Search
* **Hero Section**: Generous whitespace. Centered Nothing-inspired headline:
  ```text
  LANGUAGE, PRECISELY UNDERSTOOD.
  The multilingual dictionary engineered for clarity.
  ```
* **Search Component**:
  * Large minimal input with 1px border.
  * Placeholder: `"Search words in English, Devanagari (e.g. नमस्ते), or Romanized Nepali..."`
  * Action: Pure text button `[ Search ]`.
  * Instant dropdown rendering top 5 matches with script tags in `< 100ms`.
* **Trending & Word of the Day**: Two editorial split cards bounded by 1px rules displaying trending cultural terms and etymological origins.

### 1.3 Authentication (Registration & Login)
* **Design**: Centered, uncluttered editorial form (`max-w-md`).
* **Fields**: Email, Password (with toggle visibility), Full Name.
* **Actions**: `[ Sign In ]` / `[ Create Account ]` (Full-width, Deep Navy background, Warm Cream text).
* **Zero Social Icon Clutter**: Third-party providers listed cleanly with text: `[ Continue with Google ]`, `[ Continue with Apple ]`.

### 1.4 Dictionary Search & Results View
* **Two-Column Editorial Grid**:
  * **Left Column (Filters)**: Filter by Part of Speech (`[ All ]`, `[ Nouns ]`, `[ Verbs ]`, `[ Adjectives ]`), Language (`Nepali`, `English`).
  * **Right Column (Results Feed)**: Clean vertical list separated by hairline borders. Each item shows:
    * Headword in large bold type (e.g., **नमस्ते** / `namaste`)
    * IPA phonetic pronunciation (`/nʌˈmʌs.teɪ/`)
    * Part of speech pill (`INTERJECTION`)
    * Primary definition summary
    * Action: `[ View Full Entry ]`

### 1.5 Word Details & Grammar Details
* **Header**: Large headword (Devanagari displayed at `2.5rem` with `1.6em` line-height).
* **Pronunciation Bar**: IPA transcription, dialect indicator (`Kathmandu Standard`), and accessible audio playback button (`[ Play Audio ]`).
* **Senses / Meanings Section**:
  * Numbered contextual definitions.
  * Usage example sentences in parallel columns: Source script on the left, translated English on the right.
  * Synonyms and Antonyms listed as clean clickable text links: `[ नमस्कार ]`, `[ प्रणाम ]`.
* **Grammar Panel**: Declension tables, verb conjugations, and gender classifications rendered in a crisp 1px bordered grid.
* **Action Header**: Pure text buttons: `[ Save to Deck ]`, `[ Report Error ]`.

### 1.6 Translation Results View
* **Dual-Pane Interface**:
  * **Left Pane (Source)**: Language selector dropdown (`Nepali`), clean textarea, character count, script transliteration toggle.
  * **Right Pane (Target)**: Language selector dropdown (`English`), translated text output, quick action `[ Copy Translation ]`, `[ Add to Vocabulary Deck ]`.

### 1.7 Saved Words, Collections & Learning Dashboard
* **Saved Words Catalog**: Searchable, filterable list of bookmarked terms with review indicators.
* **Collections (Study Decks)**: Minimal card grid showing Deck Title, Card Count, Mastery Progress (e.g., `74% Memorized`), and action `[ Study Now ]`.
* **Daily Learning Dashboard**:
  * Metrics row: `Cards Due Today (18)` | `Study Streak (14 Days)` | `Retention Rate (88%)`.
  * Action: `[ Start Daily SRS Session ]`.

### 1.8 User Profile & Settings
* **Profile**: Display user information, active language pairs, and study goal selector (`15 min/day`, `30 min/day`).
* **Settings**: Display mode toggle (`Light Editorial` / `Dark Industrial`), audio playback speed selector (`0.75x`, `1.0x`, `1.25x`), and account deletion with 30-day grace period.

### 1.9 "Advertise with Natively" Section
* **Location**: Footer across all pages and dedicated `/advertise` informational view.
* **Component**: Pure text link/button labeled `[ Advertise with Natively ]`.
* **Behavior**: Clicking invokes the native email application prefilled with:
  * `To`: `<Configured_Advertising_Email>` (fetched dynamically from `/api/v1/config/public/`)
  * `Subject`: `Advertising Request – Natively`
* **Informational Page**: Minimalist layout detailing platform audience, monthly active lookups, placement options (`Search Top Banner`, `Dictionary Footer`, `Mobile Interstitial`), and editorial advertising guidelines.

---

## 2. Natively Admin – Screen Layouts & Operations Workstation

### 2.1 Global Layout Shell
```text
+-----------------------------------------------------------------------------------------+
| [ NATIVELY ADMIN ]                       Status: ONLINE (v1.0)        [ Administrator ] |
+-----------------+-----------------------------------------------------------------------+
| [ Dashboard ]   |                                                                       |
| [ Lexicon ]     |                          OPERATIONS VIEWPORT                          |
| [ Missing Words]|                                                                       |
| [ Ads Engine ]  |                                                                       |
| [ Analytics ]   |                                                                       |
| [ Config ]      |                                                                       |
+-----------------+-----------------------------------------------------------------------+
```

### 2.2 Custom Admin Login
* Dedicated authentication gateway (`/admin/login`).
* High-security multi-factor authentication (MFA) input.
* Dark Industrial aesthetic with zero third-party public trackers.

### 2.3 Admin Dashboard Overview
* Real-time metrics grid:
  * `Total Lexical Entries`: `142,580`
  * `Daily Search Queries`: `84,210`
  * `Active Running Ads`: `4 / 6 Placements`
  * `Pending Community Reports`: `12`

### 2.4 Advertisement Execution Queue & Scheduling Workstation
> [!IMPORTANT]
> **Chosen Layout**: **Hybrid High-Density Data Table with Slide-Over Inspection Drawer**.  
> This layout was selected because it allows administrators to rapidly monitor, sort, and filter 50+ scheduled campaigns without losing context, while enabling instant 1-click inspection of creative previews, flight dates, and execution logs in a slide-over panel.

#### Wireframe Blueprint:
```text
[ Search Ads by Name or Sponsor... ]   [ Filter Status: ALL v ]  [ Placement: ALL v ]  [ + New Schedule ]
+------------------------------------------------------------------------------------------------------+
| STATUS     | ADVERTISEMENT NAME       | SPONSOR / CAMPAIGN    | PLACEMENT     | DURATION | SCHEDULED  | PRI | ACTIONS      |
+------------+--------------------------+-----------------------+---------------+----------+------------+-----+--------------+
| [RUNNING]  | Kathmandu Lit Fest 2026  | Himalayan Publishing  | search_top    | 15s      | Nov 20-30  | 8   | [Pause] [View]|
| [SCHEDULED]| Tech Summit Banner       | Code Himalaya         | dict_footer   | 10s      | Dec 01-15  | 6   | [Edit]  [View]|
| [PAUSED]   | Winter Language Tour     | Eco Trek Nepal        | mobile_banner | 20s      | Nov 10-25  | 4   | [Resume][View]|
| [COMPLETED]| Autumn Book Expo         | Sajha Prakashan       | search_top    | 15s      | Nov 01-15  | 7   | [Archive]     |
| [EXPIRED]  | Dashain Festival Offer   | Nepal Telecom         | mobile_inter  | 30s      | Oct 15-30  | 9   | [View Stats]  |
+------------------------------------------------------------------------------------------------------+
Showing 5 of 28 schedules.                                              [ Previous ]  [ Page 1 ]  [ Next ]
```

#### Detailed Features:
1. **Quick Status Filter Pills**: Clickable filter bar at top: `[ All (28) ]` `[ Running (4) ]` `[ Scheduled (8) ]` `[ Paused (2) ]` `[ Completed (12) ]` `[ Expired (2) ]`.
2. **Search Bar**: Instant keyword search matching advertisement name, advertiser name, or placement.
3. **Sort Controls**: Clickable column headers: Priority (descending), Scheduled Start, Playback Duration (seconds).
4. **Slide-Over Inspection Drawer**:
   * Clicking `[ View ]` opens a right-hand drawer (450px wide) displaying:
     * High-resolution Creative Asset Preview.
     * Click destination URL.
     * Playback duration (`15s`) vs. Full campaign flight window (`2026-11-20` to `2026-11-30`).
     * Performance telemetry: Impressions served, click-through rate (CTR), playback completions, failure logs.
     * Direct controls: `[ Pause Campaign ]`, `[ Reschedule Flight ]`, `[ Edit Priority ]`.

### 2.5 Advertising Contact Email Configuration
* **View**: `Application Configuration` -> `Advertising Gateway`.
* **Form**:
  * Input: `Configured Advertising Email` (Default: `example@gmail.com`).
  * Field: `Email Subject Line` (Default: `Advertising Request – Natively`).
  * Action: `[ Save Configuration ]`.
* **Audit Trail**: Displays last modified timestamp, modified by user ID, and past email history.

### 2.6 Dictionary Automation & Ingestion Monitoring
* Real-time view of batch ingestion workers.
* Displays queue size, Unicode normalization success rate (99.8%), automated transliteration logs, and flagged duplicate review queue.

---

## 3. Natively Mobile – Screen Layouts & Phone Interactions

### 3.1 Mobile UX Guidelines
* **Text-Based Controls**: Phone navigation bars prioritize clear text labels (`[ Search ]`, `[ Decks ]`, `[ Profile ]`).
* **One-Thumb Ergonomics**: Primary action buttons and search triggers positioned within the lower two-thirds of the screen.
* **No Icon-Only Ambiguity**: Important interactive elements feature clear, localized text labels.

### 3.2 Mobile Screen Blueprints

#### M-01: Onboarding
* Clean horizontal paging view.
* Slide 1: *"Precise Multilingual Dictionary. Authentic Nepali & Global Lexicon."*
* Slide 2: *"Spaced Repetition. Learn vocabulary that stays with you."*
* Actions: `[ Skip ]` (Top right text), `[ Get Started ]` (Full-width bottom text button).

#### M-02: Mobile Home & Search
* Top: Clean wordmark `"NATIVELY"`.
* Center: Large minimal search input with native Devanagari / Latin keyboard trigger.
* Below Search: Horizontal scroll of text pills: `[ Trending Words ]`, `[ Word of the Day ]`, `[ Recent Lookups ]`.
* Bottom Navigation: 3 clean text links: `[ Search ]` | `[ Study Decks ]` | `[ Profile ]`.

#### M-03: Mobile Word Details
* Header: Headword in bold Devanagari script (`32px` font size with generous vertical padding to prevent matra clipping).
* Pronunciation row: IPA transcription and text button `[ Listen ]`.
* Definitions: Clean numbered list with expandable example sentences.
* Floating Bottom Action Bar: Fixed at screen bottom: `[ Save to Study Deck ]` (Full width, Deep Navy background, Warm Cream text).

#### M-04: Mobile Learning & Flashcard Review
* Clean card interface taking up 70% of viewport.
* Card Front: Target word in Devanagari + audio trigger `[ Listen ]`.
* Action: Large button `[ Reveal Meaning ]`.
* Card Back: Reveals definition, part of speech, and parallel example sentence.
* Recall Grade Selector: 4 text buttons arranged in a 2x2 grid:
  `[ 1: Blackout ]`  `[ 2: Difficult ]`  
  `[ 3: Good ]`      `[ 4: Easy ]`

#### M-05: Mobile Profile & Settings
* Display active learning streaks.
* Link to `"Advertise with Natively"`: Tapping directly dispatches native iOS/Android Mail app with configured email and prefilled subject.
