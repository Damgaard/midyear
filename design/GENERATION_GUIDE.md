# Generation Guide — Rebuilding the Deck with Claude

This package lets the Hartwell Mid-Year Review be **regenerated automatically** each period.
The principle: **data is separate from design.** Update `deck-data.json` with the period's
figures, hand Claude this guide + the design spec + the reference deck, and Claude emits a
fresh, on-brand HTML deck.

## Files in this package
| File | Role |
|---|---|
| `deck-data.json` | The data contract — every figure and string that drives the slides. **This is what you change each period.** |
| `DESIGN_SPEC.md` | The full visual system: tokens, type, layouts, chart math. |
| `reference/Hartwell Mid-Year Review.html` | The canonical, working deck. The output should match this structure exactly. |
| `reference/deck-stage.js` | The slide-shell web component (unchanged between runs). |
| `Hartwell Mid-Year Review (standalone).html` | A self-contained copy for sending/archiving (no external files needed). |

## How regeneration works
1. Edit `deck-data.json` for the new period (new totals, allocation, risks, dates, etc.).
2. Run the prompt below with the three inputs attached.
3. Claude returns one HTML file. Drop it next to `deck-stage.js` and open it.
4. (Optional) Bundle it into a standalone file and/or export to PDF.

---

## The prompt (paste this to Claude, attach the three files)

> You are regenerating a family-office presentation. You are given:
> 1. `DESIGN_SPEC.md` — the exact visual system (tokens, type scale, slide layouts, chart math).
> 2. `deck-data.json` — the data for this reporting period.
> 3. `Hartwell Mid-Year Review.html` — the canonical reference deck. It pairs with `deck-stage.js`.
>
> **Task:** produce a single HTML deck, structurally identical to the reference, with all
> content taken from `deck-data.json`. Do not redesign — reproduce the system faithfully.
>
> **Rules — follow exactly:**
> - Keep the `<deck-stage width="1920" height="1080">` shell and the 12 `<section class="slide" data-label="…">` children. Load `deck-stage.js` with a plain `<script src>`. Do not set position/width/height on any `<section>`.
> - Reuse the reference's `:root` tokens and CSS classes verbatim. All font sizes come from `--type-*`; nothing below 24px.
> - Write **static HTML** — every text node in its own leaf element, every repeated row written out in full (do not loop or template at runtime). No React, no per-element entrance animations (content must be visible in print/PDF/reduced-motion).
> - Map each slide to its `deck-data.json` key per the catalog in `DESIGN_SPEC.md` §3.
> - Recompute every chart from the data using the formulas in `DESIGN_SPEC.md` §4:
>   - **Donut:** cumulative `deg = cumulativePct × 3.6`; emit the `conic-gradient` stops in class order; legend mirrors the same order/colors.
>   - **Area chart:** `x(i)=i/(n−1)×1100`, `y(v)=40+(1−(v−min)/(max−min))×260`; build the area + line paths, place value labels above points (first `start`, last `end`+navy, middles centered) and year labels at `y=344`.
>   - **Target bars:** `fill%=current/barScaleMax×100`, `tick%=target/barScaleMax×100`, `delta=current−target` shown as `+n`/`−n`.
>   - **Liquidity bar:** segment `width:<pct>%` in tier order.
>   - **Risk dots:** first `severity` dots solid, remainder at 0.22 opacity.
> - Page numbers in every `.foot` run `NN / 12`; the office name and confidentiality strings come from `deck-data.json.office`.
> - Titles stay calm and factual (the values in the data are already written this way). Keep the deck light on text.
> - Bold spans inside narrative strings (`<b>…</b>` in the data) should render as `<strong class="nv">` (navy emphasis).
>
> **Output:** the complete HTML file only. Then list any data fields that were missing or
> looked inconsistent (e.g. allocation not summing to 100, a value outside the chart axis range).

---

## Validation checklist (run after each regeneration)
- [ ] All 12 slides present, in order, each with eyebrow + title + footer `NN / 12`.
- [ ] `allocation` percentages sum to 100; donut segments visually match the legend.
- [ ] Every `growth.series` value sits inside `growth.yAxis [min, max]` (else widen the axis).
- [ ] Liquidity tiers sum to 100; segment widths look right.
- [ ] No text below 24px; no overflow/clipping at 1920×1080.
- [ ] Content is visible with JavaScript disabled / in print preview (no blank slides).
- [ ] Cover and closing are the only full-bleed slides; closing is navy.

## Notes for whoever automates this
- The data contract is intentionally flat and string-friendly so an upstream system (or an
  LLM summarizing the quarter's books) can populate it directly.
- To change the whole deck's tone/scale, edit the `:root` tokens once (see `DESIGN_SPEC.md` §1)
  — e.g. swap `--navy` for a different house color, or bump `--type-title`.
- Keep `deck-stage.js` byte-for-byte between runs; it is not part of the generated output.
