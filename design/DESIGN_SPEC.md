# Hartwell Family Office — Deck Design Specification

**Direction A — "Greenwich"** · Quiet private-bank aesthetic: warm-ivory ground, deep-navy
accent, serif headlines, hairline gold rules. Understated and timeless.

This document defines the visual system precisely enough that the deck can be regenerated
from data (see `deck-data.json` + `GENERATION_GUIDE.md`). Design size is **1920 × 1080**
(16:9). Built on the `deck-stage.js` web component — see notes at the end.

---

## 1. Design tokens

All tokens live as CSS custom properties in `:root`. Change one value to re-scale or
re-tone the whole deck.

### Color
| Token | Value | Use |
|---|---|---|
| `--bg` | `#f6f2ea` | Slide background (warm ivory) |
| `--ink` | `#20242b` | Primary text |
| `--navy` | `#2c3e63` | Accent: emphasis, bars, primary chart segment, closing bg |
| `--navy-soft` | `#47598a` | Secondary chart segment |
| `--gold` | `#b08d57` | Eyebrows, hairline rules, hero-number unit, chart accent |
| `--muted` | `#6f6f68` | Secondary / caption text, labels |
| `--rule` | `rgba(32,36,43,0.18)` | Hairline dividers |

**Chart ramp** (allocation donut + legend), navy → gold, in order:
`#2c3e63 · #47598a · #6c7fa6 · #9aa8c4 · #c4ccda · #b08d57 · #d8c39a`

**Closing slide** inverts: background `--navy`, text `#f3efe6`, eyebrow `#d8c39a`,
body `#cdd2df`, footer `#aab2c6`.

### Type
Three families, loaded from Google Fonts:
- **Cormorant Garamond** (500) — all headlines, hero numbers, big stat values. High-contrast serif.
- **Public Sans** (300–600) — body copy, legend names, notes.
- **IBM Plex Mono** (400–500) — eyebrows, labels, page numbers, axis ticks. Always UPPERCASE with wide tracking.

| Token | Size | Role |
|---|---|---|
| `--type-eyebrow` | 26px | Mono kicker above each title |
| `--type-title` | 80px | Slide headline (Cormorant) |
| `--type-subtitle` | 44px | — |
| `--type-body` | 34px | Body / lead paragraphs |
| `--type-small` | 27px | Notes, descriptions |
| `--type-micro` | 24px | Labels, page numbers (**floor: never below 24px**) |

Notable fixed sizes: cover H1 `152px`; hero number `320px`; stat value `100px`
(`sm` variant `64px`); performance figure `168px`; risk/decision serif `46–56px`;
donut center `84px`.

### Spacing
| Token | Value |
|---|---|
| `--pad-x` | 130px (left/right frame) |
| `--pad-top` | 104px |
| `--pad-bottom` | 90px |
| `--gap-title` | 22px (eyebrow → title) |

Hairline rules are `1px` at `--rule`; the gold emphasis rule is `2px × 90px`.

---

## 2. Slide grammar (applies to every content slide)

```
[ eyebrow ]      ← IBM Plex Mono, gold, uppercase, 0.32em tracking = the chapter/topic
[ title ]        ← Cormorant 80px = a calm, factual descriptive line (NOT a punchline)
[ content ]      ← chart / stats / list
[ foot ]         ← absolutely positioned: office name (left) · "NN / 12" (right)
```

- One headline + at most a short supporting line or two. **Light on text.**
- Titles are calm and factual ("Nearly half is available within days"), never dramatic
  reframes or "it's not X, it's Y" constructions.
- Generous breathing room, often in the lower third, is intentional — do not center-fill.
- No accent-border cards, no takeaway boxes, no emoji, no hand-drawn art.

---

## 3. Slide catalog (12)

| # | Label | Layout | Data key |
|---|---|---|---|
| 01 | Cover | Centered. Top/bottom mono bars, gold eyebrow, 152px serif title, italic subtitle. | `report` |
| 02 | At a Glance | 4-column stat row, hairline dividers between cells. | `glance` |
| 03 | Total Family Wealth | Hero: 320px serif number, 2px gold rule, one supporting line. | `totalWealth` |
| 04 | Growth Over Time | Full-width area+line chart, value labels on points, year axis, caption. | `growth` |
| 05 | How the Wealth Is Invested | Donut (conic-gradient) + legend list, two columns. | `allocation` |
| 06 | Allocation vs. Targets | 7 rows: name · bar w/ target tick · value · delta. Key above. | `allocationVsTarget` |
| 07 | Liquidity & Access | Full-width stacked bar (3 segments) + 3 explanatory columns. | `liquidity` |
| 08 | Performance vs. Expectations | 2 columns (planned vs actual, 168px figures) + objective line below a rule. | `performance` |
| 09 | The Biggest Risks | 4 ruled rows: rank · name+desc · level + severity dots. | `risks` |
| 10 | Worth Knowing This Period | 3 columns, each w/ navy top-rule, number, heading, detail. | `updates` |
| 11 | Decisions Ahead | 3 ruled rows: timing tag · what + sub. | `decisions` |
| 12 | Stewardship | Navy ground, gold eyebrow, 104px serif headline, line, contact footer. | `closing` |

Parallelism rules: every content slide shares the eyebrow+title header in the same
position; ruled-list slides (06, 09, 11) share the same row rhythm; the cover (01) and
closing (12) are the only full-bleed / inverted slides.

---

## 4. Chart math (so charts can be recomputed from data)

### Donut (slide 05) — pure CSS `conic-gradient`
Walk the classes in order, accumulating percentages. Each segment spans
`startDeg → endDeg` where `deg = cumulativePct × 3.6`:
```
conic-gradient(
  #2c3e63 0deg 122.4deg,      /* 34% */
  #47598a 122.4deg 187.2deg,  /* +18% */
  #6c7fa6 187.2deg 244.8deg,  /* +16% */
  #9aa8c4 244.8deg 295.2deg,  /* +14% */
  #c4ccda 295.2deg 324deg,    /* +8%  */
  #b08d57 324deg 345.6deg,    /* +6%  */
  #d8c39a 345.6deg 360deg     /* +4%  */
)
```
Center hole is a `--bg` circle inset 130px (on a 480px donut).

### Area / line chart (slide 04) — inline SVG, `viewBox="0 0 1100 400"`
For `n` points with values, axis `[min, max]`, plot box top `40` / baseline `300`
(height `260`):
```
x(i) = i / (n - 1) * 1100
y(v) = 40 + (1 - (v - min) / (max - min)) * 260
```
- Area path: the line, then `L1100,300 L0,300 Z`, fill `rgba(44,62,99,0.10)`.
- Line: stroke `#2c3e63`, width `3.5`, round joins. Last point dot `r=9`, others `r=6`.
- Value labels: `font-size 24+`, above each point; first `text-anchor=start`, last `=end`
  (and navy), middles centered. Year labels at `y=344`, `font-size 26`.

### Target bars (slide 06)
Track is 100% of a flex column; `barScaleMax` (=40) is the % that fills it.
```
fillWidth%  = current / barScaleMax * 100
tickLeft%   = target  / barScaleMax * 100
delta       = current - target           (render "+n" / "−n")
```
Fill `--navy`, target tick `2px` `--gold`, track `rgba(44,62,99,0.10)`.

### Liquidity bar (slide 07)
Three flex segments, `width: <pct>%`, colors from each tier. Labels reversed-out white.

### Risk severity dots (slide 09)
Three dots; the first `severity` dots get `opacity:1`, the rest `opacity:0.22`.

---

## 5. deck-stage.js notes
- Each slide is a direct child `<section class="slide" data-label="…">` of
  `<deck-stage width="1920" height="1080">`. **Never** set position/size on a section —
  the component absolutely-positions and scales every slide and letterboxes to the viewport.
- Keyboard nav (←/→, Home/End, R to reset), tap nav, slide-count overlay, thumbnail rail,
  and clean print-to-PDF (one page per slide) are all handled by the component.
- **No per-element entrance animations.** Content is statically visible by design so that
  print, PDF export, reduced-motion, and any paused timeline never leave a slide blank.
  (The component provides the slide-to-slide transition.)
- Slide bodies are **static HTML** — this is what lets a user click a heading and retype it
  directly. Keep each piece of text in its own leaf element; write repeated rows out in full
  rather than looping.
