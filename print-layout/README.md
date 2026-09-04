# Abbondanza Print Layout

This folder contains the Phase 1 visual system for the Abbondanza family cookbook.

## Files

- `index.html` — review mockup showing:
  - cover concept
  - table of contents concept
  - sample two-page recipe spread
- `recipe-template.html` — more production-oriented reusable recipe spread template
- `style.css` — shared visual system and print styles
- `abbondanza-qr.png` — QR code asset pointing to `https://abbondanza.app`

## Design System

### Palette
- Cream / parchment base
- Warm terracotta accents
- Olive green secondary accents
- Muted gold lines / ornament
- Deep brown ink text

### Fonts
- Display: `Cormorant Garamond`
- Body: `Source Serif 4`
- Labels / folios: `Inter`

## Print Direction

The CSS includes print-first page sizing and spread structure for future HTML→PDF generation.

### Planned population model
Each recipe spread can be populated with:
- original title
- English title
- scan image path
- Italian transcription
- English ingredients
- English method
- folio/page numbers

## QR Placement
Use `abbondanza-qr.png` on an intro page near a short note inviting readers to continue the family archive at `abbondanza.app`.
