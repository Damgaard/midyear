# Hartwell Family Office — Mid-Year Review · Handoff Package

A complete, regenerable family-office overview deck. **Data is separate from design**, so the
presentation can be rebuilt automatically each period with Claude.

## What's here
```
Handoff/
├─ Hartwell Mid-Year Review (standalone).html   ← final deck, self-contained (send / archive this)
├─ deck-data.json                               ← the data contract (edit this each period)
├─ DESIGN_SPEC.md                               ← the visual system (tokens, type, layouts, chart math)
├─ GENERATION_GUIDE.md                          ← how to regenerate with Claude (+ ready-to-paste prompt)
└─ reference/
   ├─ Hartwell Mid-Year Review.html             ← canonical source deck (pairs with deck-stage.js)
   └─ deck-stage.js                             ← slide-shell component (unchanged between runs)
```

## Quick starts
- **View / present now:** open `Hartwell Mid-Year Review (standalone).html`. ←/→ to navigate,
  `R` to reset, browser Print → Save as PDF for a clean one-page-per-slide PDF.
- **Edit the source:** open `reference/Hartwell Mid-Year Review.html` (keep `deck-stage.js` beside it).
- **Regenerate for a new period:** update `deck-data.json`, then follow `GENERATION_GUIDE.md`.

All figures in this package are illustrative / mock.
