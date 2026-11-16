# Natively – UI/UX Design System Specification

> Document Version: `1.0.0`  
> Visual Direction: Minimalist Industrial Aesthetic inspired by **Nothing Technology** (`https://np.nothing.tech/`)  
> Color Palette: Coolors 5-Color System (`#780000`, `#C1121F`, `#FDF0D5`, `#003049`, `#669BBC`)  
> Status: **Awaiting User Review & Approval (Pre-Implementation Plan)**

---

## 1. Design Philosophy & Aesthetic Core

Natively combines the engineering precision of an industrial technology product with the clarity of a high-end typographical editorial. 

### Core Tenets:
1. **Generous Whitespace & Breathing Room**: Content sections are separated by deliberate negative space rather than heavy container boxes.
2. **Hairline Rules (1px Borders)**: Visual separation is achieved strictly through crisp 1px borders (`#669BBC` / `#003049` at low opacity), completely eliminating generic template drop-shadows and loud gradient cards.
3. **Typography-First Hierarchy**: High-contrast typographic scale conveys structure. Geometric sans-serif is paired with subtle monospaced/dot-accented metadata and high-fidelity Devanagari script rendering.
4. **Strictly Text-First Buttons**: **No leading decorative icons beside button labels.** Desktop and mobile action triggers rely on clean, readable text labels (e.g. `[ Search ]`, `[ Translate ]`, `[ Save to Deck ]`).
5. **Restrained Color Discipline**: Color is applied with high intentionality. Primary Red (`#C1121F`) and Dark Burgundy (`#780000`) serve exclusively as deliberate focal points, alerts, and active indicators.

---

## 2. Color System & Semantic Tokens

### 2.1 The Five-Color Palette

| Token Name | Hex Code | RGB | Semantic Role | Contrast on Cream (`#FDF0D5`) | Contrast on Navy (`#003049`) |
| :--- | :--- | :--- | :--- | :---: | :---: |
| **Warm Cream** | `#FDF0D5` | `253, 240, 213` | Primary Light Background, Surface, Inset Panels | — | 13.8:1 (AAA) |
| **Deep Navy** | `#003049` | `0, 48, 73` | Primary Dark Background, Dominant Typography (Light Mode) | 13.8:1 (AAA) | — |
| **Muted Blue** | `#669BBC` | `102, 155, 188` | Hairline Rules, Secondary Metadata, Inactive Borders | 3.2:1 (UI Components) | 4.3:1 (AA Large) |
| **Primary Red** | `#C1121F` | `193, 18, 31` | High-Impact Focal Accent, Active State, Critical Highlights | 4.8:1 (AA Normal) | 2.9:1 (Decorative/Border) |
| **Dark Burgundy** | `#780000` | `120, 0, 0` | Pressed States, Editorial Section Headers, High-Contrast Accents | 7.9:1 (AAA) | 1.8:1 (Accent on Light) |

### 2.2 Semantic Theme Tokens

#### Light Editorial Theme (Default Consumer Web/Mobile)
* `bg-canvas`: `#FDF0D5` (Warm Cream)
* `bg-surface`: `#FFFFFF` (Pure White, with 1px hairline border `#669BBC` at 30% opacity)
* `text-primary`: `#003049` (Deep Navy)
* `text-secondary`: `#4D6D80` (Deep Navy with 60% opacity)
* `text-muted`: `#669BBC` (Muted Blue)
* `accent-primary`: `#C1121F` (Primary Red)
* `accent-editorial`: `#780000` (Dark Burgundy)
* `border-hairline`: `rgba(0, 48, 73, 0.15)` (Deep Navy 15% opacity)
* `border-active`: `#C1121F` (Primary Red)

#### Dark Industrial Theme (Admin Console & User Dark Mode)
* `bg-canvas`: `#003049` (Deep Navy)
* `bg-surface`: `#002438` (Deepened Navy Surface)
* `text-primary`: `#FDF0D5` (Warm Cream)
* `text-secondary`: `rgba(253, 240, 213, 0.7)` (Warm Cream 70% opacity)
* `text-muted`: `#669BBC` (Muted Blue)
* `accent-primary`: `#C1121F` (Primary Red)
* `border-hairline`: `rgba(102, 155, 188, 0.25)` (Muted Blue 25% opacity)
* `border-active`: `#FDF0D5` (Warm Cream)

---

## 3. Typography System & Script Pairing

### 3.1 Font Pairing
* **Latin Script**: *Space Grotesk* (Headings & Technical accents) paired with *Inter* (Body & Microcopy).
* **Nepali Unicode (Devanagari)**: *Noto Sans Devanagari* paired with *Mukta*.
* **Monospaced Metadata / Technical Indicators**: *JetBrains Mono* or *Space Mono*.

### 3.2 Typographic Hierarchy & Scale

| Style Level | Size (rem / px) | Weight | Line Height | Letter Spacing | Target Usage |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **Display Hero** | `3.00rem` (48px) | 700 Bold | 1.15 | `-0.03em` | Landing page headline, Word Details primary headword |
| **Heading 1** | `2.25rem` (36px) | 600 SemiBold | 1.25 | `-0.02em` | Section headers, Dashboard primary titles |
| **Heading 2** | `1.75rem` (28px) | 600 SemiBold | 1.30 | `-0.01em` | Card titles, Modal headers, Admin section headers |
| **Heading 3** | `1.25rem` (20px) | 500 Medium | 1.40 | `0.00em` | Sub-sections, Parts of Speech headers |
| **Body Large** | `1.125rem` (18px)| 400 Regular | 1.55 | `0.00em` | Dictionary definitions, Reading paragraphs |
| **Body Base** | `1.00rem` (16px) | 400 Regular | 1.50 | `0.00em` | Standard interface copy, Form fields |
| **Body Small** | `0.875rem` (14px)| 400 Regular | 1.45 | `+0.01em` | Secondary table data, Meta descriptions |
| **Micro Monospace**| `0.75rem` (12px)| 500 Medium | 1.40 | `+0.05em` | Timestamps, Status pills, IPA transcriptions |

> [!IMPORTANT]
> **Devanagari Vertical Clearance**: To prevent clipping of upper vowel signs (e.g., `ी`, `े`) and lower conjunct halants (e.g., `ु`, `्`), all containers holding Nepali text enforce a minimum line-height of `1.55em` and top/bottom padding of at least `0.25rem`.

---

## 4. Spacing, Grid & Layout Rules

* **Base Grid**: 8px geometric grid unit (`4px`, `8px`, `12px`, `16px`, `24px`, `32px`, `48px`, `64px`, `96px`).
* **Container Widths**:
  * Reading / Dictionary Detail: `max-w-3xl` (768px) – optimal typographic measure for definitions.
  * Standard Web Container: `max-w-6xl` (1152px).
  * Admin Data Table View: `max-w-7xl` (1280px) or fluid with minimum `1024px`.
* **Hairline Rule System**:
  * Dividers and outlines are strictly `1px solid`.
  * Corners utilize a subtle, modern radius: `rounded-none` (razor sharp for technical panels) or `rounded-sm` (2px - 4px maximum). Heavy pill/bubble radius is strictly prohibited.

---

## 5. Component Style Specifications

### 5.1 Button Styles
> [!CRITICAL]
> **Rule**: Do not place icons before button labels. Buttons primarily use text labels.

#### Button Variants:
1. **Primary Action**:
   * Text label only: e.g. `[ Search ]`, `[ Translate ]`, `[ Save Entry ]`.
   * Styling: Solid Deep Navy background (`#003049`), Warm Cream text (`#FDF0D5`), 1px border. Hover: Dark Burgundy (`#780000`). Focus: 2px offset ring in Primary Red (`#C1121F`).
2. **Secondary / Outline Action**:
   * Text label only: e.g. `[ Cancel ]`, `[ Export CSV ]`, `[ Edit ]`.
   * Styling: Transparent background, 1px border in Deep Navy (`#003049`), Deep Navy text. Hover: Background `#003049` with 5% opacity.
3. **Accent Action (Critical)**:
   * Text label: e.g. `[ Delete Schedule ]`, `[ Reject Submission ]`.
   * Styling: Solid Primary Red (`#C1121F`), Warm Cream text. Hover: Dark Burgundy (`#780000`).
4. **Text / Ghost Action**:
   * Text label: e.g. `[ Learn More ]`, `[ View Full History ]`.
   * Styling: Transparent, underlined with 1px border on hover, Deep Navy text.
5. **Pure Functional Icon Utility**:
   * Only permitted for dedicated functional non-text utilities (e.g. audio pronunciation speaker toggle).
   * Must include an accessible `aria-label="Play pronunciation"`. Never accompanied by a decorative icon before text.

### 5.2 Form Styles
* **Input Fields**:
  * Background: Surface tone (transparent or subtle tint).
  * Border: 1px hairline rule (`#669BBC` at 40% opacity).
  * Text: 16px font size (avoids iOS Safari auto-zoom).
  * Focus State: Border transitions to 1px Primary Red (`#C1121F`) or Deep Navy with a crisp high-contrast focus indicator.
* **Labels**:
  * Rendered in 12px uppercase monospaced/geometric text above the input (e.g. `HEADWORD (DEVANAGARI)`).
* **Helper / Error Text**:
  * Rendered directly beneath the input in 12px text. Error messages display in high-contrast Primary Red (`#C1121F`) with explicit descriptive text, never color alone.

### 5.3 Cards & Content Containers
* **No Drop Shadows**: Cards do not use fuzzy box-shadows.
* **Structure**: Flat background surface bounded by a crisp 1px hairline border (`border border-neutral-300 dark:border-neutral-700`).
* **Padding**: Generous internal breathing room (`p-6` or `p-8`).

### 5.4 Navigation
* **Desktop (Web & Admin)**:
  * Minimalist horizontal top bar (Web) or sleek collapsible sidebar (Admin).
  * Navigation links are pure text labels with generous horizontal spacing: `[ Dictionary ]  [ Translate ]  [ Learn ]  [ About ]`.
  * Active link indicated by a 1px solid bottom hairline rule in Primary Red (`#C1121F`), not a bulky background pill.
* **Mobile (Phones)**:
  * Bottom navigation or clean text-based drawer.
  * Links prioritize clear text labels (`[ Search ]`, `[ Decks ]`, `[ Profile ]`).
  * No ambiguous icon-only navigation without text labels.

### 5.5 Dialogs & Modals
* **Backdrop**: Subtle dark dimming (`rgba(0, 48, 73, 0.6)`) with backdrop blur (`backdrop-blur-sm`).
* **Modal Panel**: Centered, bounded by 1px hairline border, maximum width `max-w-lg`.
* **Actions**: Text buttons aligned to bottom right: `[ Cancel ]` (Outline) and `[ Confirm ]` (Primary).

### 5.6 Notifications & Status Badges
* **Status Badges (Pills)**:
  * Compact rectangular badges with 2px radius and 1px border.
  * Status text is always explicit:
    * `RUNNING`: 1px border `#669BBC`, text `#003049`, background `rgba(102, 155, 188, 0.15)`
    * `SCHEDULED`: 1px border `#003049`, text `#003049`
    * `COMPLETED`: 1px border `#4D6D80`, text `#4D6D80`
    * `PAUSED`: 1px border `#C1121F`, text `#C1121F`
    * `EXPIRED`: 1px border `#780000`, text `#780000`

### 5.7 Loading & Skeleton States
* **Aesthetic**: Inspired by Nothing’s geometric/dot-matrix aesthetic.
* **Loading Bar**: A razor-thin 2px hairline progress indicator animating smoothly along the top edge of the viewport.
* **Skeleton Blocks**: Subtle tone-shifting geometric rectangular boxes with 0px corner radius, matching the exact line height of the incoming text.

### 5.8 Error States
* **Zero Generic Alerts**: Errors are presented with clear typographical structure:
  * High-contrast headline: `LOOKUP UNRESOLVED` or `SUBMISSION REJECTED`
  * Actionable remediation paragraph: `"We could not locate this term. Check your spelling or submit it for lexicographical review."`
  * Action buttons: `[ Try Again ]`, `[ Submit Word ]`.

---

## 6. Responsive Breakpoints

| Breakpoint | Minimum Width | Target Devices | Layout Behavior |
| :--- | :--- | :--- | :--- |
| **`sm` (Mobile Phone)** | `360px` | iOS / Android smartphones | Single column, text-first navigation, full-width inputs |
| **`md` (Compact / Tablet)**| `768px` | Tablets, foldable displays | 2-column grids, sidebar drawer accessible |
| **`lg` (Desktop)** | `1024px`| Laptops, desktop monitors | Full multi-pane dictionary view, admin data tables |
| **`xl` (Wide Display)** | `1280px`| High-resolution monitors | Generous negative space, max-w content centering |
