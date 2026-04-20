--- START OF FILE DESIGN.md ---

# Design System: ViaSurg
**Theme:** Precision Brutalism & Surgical Certainty
**Version:** 3.0 (Engineering & UI Specification)

## 1. Visual Theme & Atmosphere

ViaSurg's interface is architected like a piece of high-end medical hardware (e.g., an MRI machine or a titanium surgical stapler). It abandons the soft, friendly aesthetics of consumer SaaS in favor of **Precision Brutalism**. The design relies on extreme high-contrast structural blocks—alternating between pure "Titanium White" canvases and "Abyss Black" full-bleed sections. 

The aesthetic is characterized by massive, tightly-tracked typography (Inter) that feels heavy and industrial, combined with razor-sharp borders (0px-2px radius) and harsh, unblurred drop shadows. "Surgical Teal" acts as the singular, disciplined brand accent. The overall impression is one of absolute authority, unyielding precision, and zero marketing fluff.

**Key Characteristics:**
- Binary canvas: Absolute white (`#ffffff`) contrasting with Abyss Black (`#050505`).
- Inter font with extreme negative tracking on display sizes (up to -2.4px).
- Tabular numerals (`"tnum"`) enforced on all financial and technical data.
- Hard-edged geometry: `0px` or `2px` border-radius maximum.
- Brutalist "Hard Shadows" (solid color offsets without blur) for cards and primary buttons.
- Ultra-dense typography scaling: massive headers paired with microscopic, highly-tracked utility labels.

## 2. Color Palette & Roles

### Core Neutral Scale
- **Titanium White** (`#ffffff`): Page background, primary card surfaces.
- **Surface Gray** (`#f4f4f5`): Secondary backgrounds, hover state for white buttons.
- **Border Core** (`#e4e4e7`): Light borders, dividers on white backgrounds.
- **Slate Steel** (`#475569`): Secondary text, descriptions, inactive states.
- **Surgical Onyx** (`#090e17`): Primary text, headings, dark card backgrounds, hard shadow color.
- **Abyss Black** (`#050505`): Full-bleed "Monolith" section backgrounds. Purest black.

### Interactive & Brand
- **Surgical Teal** (`#007a8d`): Primary CTA backgrounds, active links, singular brand accent.
- **Teal Hover** (`#006373`): Hover state for primary CTAs.
- **Teal Deep** (`#004d59`): Pressed/Active state for CTAs.
- **Teal Muted** (`rgba(0,122,141,0.1)`): Subdued backgrounds for teal-tinted badges.

### Feedback & Utility
- **Clinical Green** (`#10b981`): Success states, ROI positive numbers, FDA/CE clearance badges.
- **Alert Crimson** (`#dc2626`): Destructive actions, out-of-stock warnings (use extremely sparingly).
- **Focus Ring** (`#007a8d`): 2px solid outline for keyboard accessibility focus states.

## 3. Typography Matrix

### Font Families
- **Primary / UI**: `Inter`, fallbacks: `-apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif`
- **Data / Monospace**: `JetBrains Mono`, fallbacks: `ui-monospace, SFMono-Regular, "Courier New", monospace`
- **Global OpenType**: `"tnum"` (Tabular Numerals) MUST be enabled for all numbers.

### Typographic Hierarchy

| Role | Font | Size (px/rem) | Weight | Line Height | Letter Spacing | Notes |
|------|------|---------------|--------|-------------|----------------|-------|
| Hero Display | Inter | 80px (5.00rem) | 700 (Bold) | 1.05 | -2.40px | Hero sections. Pure monolithic weight. |
| Title Large | Inter | 56px (3.50rem) | 600 (Semi) | 1.10 | -1.12px | Primary section headers. |
| Title Medium | Inter | 40px (2.50rem) | 600 (Semi) | 1.15 | -0.80px | Sub-sections, large cards. |
| Heading | Inter | 24px (1.50rem) | 600 (Semi) | 1.20 | -0.48px | Standard card titles. |
| Body Large | Inter | 18px (1.125rem)| 400 (Reg) | 1.60 | 0.00px | Intro paragraphs, manifestos. |
| Body Standard| Inter | 16px (1.00rem) | 400 (Reg) | 1.50 | 0.00px | Standard reading text. |
| Button Label | Inter | 16px (1.00rem) | 600 (Semi) | 1.00 | +0.16px | CTA labels. Must be punchy. |
| Data Highlight| JetBrains | 24px (1.50rem) | 500 (Med) | 1.20 | -0.50px | ROI calc numbers, massive specs. |
| Data Standard| JetBrains | 14px (0.875rem)| 500 (Med) | 1.40 | 0.00px | Tables, cross-reference specs. |
| Micro Badge | Inter | 11px (0.687rem)| 700 (Bold) | 1.10 | +1.20px | ALL CAPS. Material tags, certs. |
| Nano Label | Inter | 10px (0.625rem)| 600 (Semi) | 1.20 | +0.50px | ALL CAPS. Tiny UI hints. |

## 4. Component Stylings

### Buttons

**Primary Teal (The Scalpel)**
- Background: `#007a8d`
- Text: `#ffffff`
- Padding: 16px 32px (Massive, confident tap target)
- Radius: `0px` (Square) or `2px` (Micro-bevel)
- Border: None
- Font: Inter, 16px, Weight 600
- Hover: `#006373` + Transform `translateY(-2px)` + Hard Shadow (see depth)
- Active: `#004d59` + Transform `translateY(0px)` + Remove shadow

**Secondary Brutalist (The Hardware)**
- Background: `#ffffff`
- Text: `#090e17`
- Padding: 16px 32px
- Radius: `0px`
- Border: `2px solid #090e17`
- Font: Inter, 16px, Weight 600
- Hover: `#f4f4f5` background
- Focus: `2px solid #007a8d` outline offset by 2px

**Micro Action**
- Background: Transparent
- Text: `#007a8d`
- Padding: 8px 16px
- Radius: `0px`
- Border: `1px solid #e4e4e7`
- Font: Inter, 14px, Weight 500
- Hover: `rgba(0,122,141,0.05)` background + `1px solid #007a8d` border

### Cards & Containers
- Surface Background: `#ffffff`
- Border: `2px solid #090e17` (High contrast, industrial)
- Radius: `0px`
- Inner Padding: 32px (Generous internal whitespace)
- Interactive Hover: Translate `X:-4px, Y:-4px` + Hard Drop Shadow

### Inputs & Forms (Cross-Reference Engine)
- Background: `#f4f4f5`
- Border: `1px solid #e4e4e7`
- Radius: `0px`
- Text: `#090e17`, JetBrains Mono 14px (for SKU inputs)
- Height: 48px
- Focus: Background `#ffffff`, Border `2px solid #007a8d`, `outline: none`

## 5. Depth & Elevation (The Physics System)

Unlike SaaS applications that use soft, blurred shadows to mimic floating paper, ViaSurg uses **solid color offsets** to mimic heavy, stamped metal blocks.

| Level | CSS Treatment | Use Case |
|-------|---------------|----------|
| **Level 0 (Flat)** | `box-shadow: none;` | Standard text, inline elements. |
| **Level 1 (Hard Drop)**| `box-shadow: 6px 6px 0px 0px #090e17;` | Primary buttons on hover, standard feature cards. Creates a brutalist 3D block effect. |
| **Level 2 (Deep Block)**| `box-shadow: 12px 12px 0px 0px #090e17;` | Highlighted pricing tiers, active modal containers. |
| **Level 3 (Dark Lift)**| `box-shadow: 0px 25px 50px -12px rgba(0,0,0,0.5);` | Used strictly for floating UI like the Sticky Header or Toast notifications over white backgrounds. |

## 6. Layout & Spacing Principles

### Spacing System
- Base Unit: `8px`
- Scale: `4px, 8px, 12px, 16px, 24px, 32px, 48px, 64px, 96px, 128px, 192px`
- **Rule of Tension**: Use extremely tight spacing (4-8px) within component clusters (e.g., a label and its data), but use massive spacing (96-192px) between major page sections to create cinematic pauses.

### Grid & Canvas
- Max Content Width: `1280px`
- Section Padding: `128px` top/bottom for desktop, `64px` for mobile.
- Section Rhythm: Alternate strictly between full-bleed `#ffffff` (The Light/Specs) and full-bleed `#050505` (The Abyss/Sales Pitch). Never mix or use gray section backgrounds.

### Breakpoints & Responsive Behavior
| Name | Width | Behavior |
|------|-------|----------|
| Mobile | `< 768px` | 1-col grid. Hero Display drops to 48px. Hard shadows reduce offset (e.g., 6px -> 4px). |
| Tablet | `768px - 1024px` | 2-col grids. Hero Display at 56px. |
| Desktop | `1024px - 1280px` | Full 3-col feature grids. Hero Display maxes out at 80px. |
| Ultrawide | `> 1280px` | Content strictly centered at 1280px. Backgrounds continue full-bleed. |

## 7. Do's and Don'ts

### DO
- **DO** use `Inter` with extreme negative letter-spacing (`tracking-tighter`) for headings above 40px to create density.
- **DO** enforce `JetBrains Mono` and `tabular-nums` for any SKU, dimension (e.g., 5mm, 12mm), or dollar amount.
- **DO** use exact `0px` border-radius. Sharp corners signify precision tooling.
- **DO** use the Hard Drop Shadow (`6px 6px 0px #090e17`) for interactive hover states.
- **DO** use pure `#050505` for dark sections and ensure all text inside is pure `#ffffff`.

### DON'T
- **DON'T** use soft, blurred drop shadows (e.g., `rgba(0,0,0,0.1) 0 4px 12px`) on cards. It destroys the hardware aesthetic.
- **DON'T** use thin font weights (`100`, `200`, `300`). Minimum weight is `400` for body, `600` for headings.
- **DON'T** use multiple accent colors. Only Surgical Teal (`#007a8d`) is allowed for interaction.
- **DON'T** center-align paragraphs longer than 2 lines. Left-align for clinical precision.
- **DON'T** use gray backgrounds (`#f4f4f5`) for entire page sections. Gray is only for inputs or specific card backgrounds.

## 8. AI Agent Prompt Guide

### Quick Hex Reference
- Bg White: `#ffffff`
- Bg Abyss: `#050505`
- Text Dark (Onyx): `#090e17`
- Text Light (Steel): `#475569`
- Brand Teal: `#007a8d`
- Teal Hover: `#006373`

*DOCUMENT END. SPECIFICATIONS ARE STRICT AND NON-NEGOTIABLE.*
