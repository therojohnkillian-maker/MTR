# Phase 1 report — Product design and visual approval

*Status: approved 2 December 2026 — Concept 3 (Herd Ledger) with Palette C (Earth & Heritage). The marketing website mockup and hardware identity concept are in `prototype/index.html`.*

## Completed work

**Three colour palettes** — `design/tokens/palettes.json` (source) and `design/tokens/palettes.css` (CSS variables).

| Role | A · Agricultural Premium | B · Modern Technology | C · Earth & Heritage |
|---|---|---|---|
| Primary | `#1F4D3A` pasture green | `#0F766E` signal teal | `#9A4426` Kalahari terracotta |
| Secondary | `#A9823A` harvest brass | `#0F172A` slate navy | `#C08A2C` ochre |
| Accent | `#D9692B` copper | `#6D4AFF` violet | `#3F6B4F` acacia green |
| Background | `#F5F3EC` | `#F1F5F9` | `#FAF5EC` |
| Surface | `#FFFFFF` | `#FFFFFF` | `#FFFDF8` |
| Text / secondary text | `#17221D` / `#55615A` | `#0F172A` / `#475569` | `#2B1D14` / `#6B5A4B` |
| Success | `#2E7D4F` | `#15803D` | `#4A7A3A` |
| Warning | `#9A6516` | `#B45309` | `#9A6516` |
| Error | `#B3261E` | `#DC2626` | `#A12A2A` |

All text and status colours meet WCAG AA (≥ 4.5:1) on their background and surface. The original warning amber
(`#B7791F`, 3.6:1) failed and was darkened.

**Three mobile-responsive interface concepts** — `design/concepts/index.html` (open in a browser). Every
concept works in every palette and shows all five required screens: Dashboard, Live tracking map, Animal
management, Alerts and Individual animal profile.

| Concept | Idea | Best for |
|---|---|---|
| 1 · Field Console | Sidebar on desktop, bottom tab bar on mobile, card-based dashboard | Familiar, easy to learn; small and large farms |
| 2 · Map First | The map is the home screen; floating panels on desktop, bottom sheet on mobile | Farmers who mostly ask "where are my animals?" |
| 3 · Herd Ledger | Top navigation, dense tables and herd summaries, editorial serif headings | Commercial operations managing many herds |

Product rules built into all three concepts:
- Four explicit location states (LIVE, DELAYED, STALE, UNKNOWN), each with its own visual treatment (filled,
  hollow, dashed, absent), so colour is never the only signal.
- DELAYED positions carry a banner saying the fix time, the server receipt time, and that the position is not live.
- Fields a device does not supply show "n/a" and are never filled with invented values.
- The marker-cluster pattern, geofence overlays (two polygons and one circle), a movement trail, a satellite/street
  toggle, herd filters and search.
- Every screen is labelled as simulated data.

Screenshots: `design/screenshots/`.

## Testing results

- All 30 combinations (3 concepts × 5 screens × desktop/mobile) were rendered in headless Chrome with no
  JavaScript errors.
- Interactions checked: opening an animal profile from the register, acknowledging an alert, switching palette.
- Responsive layouts use CSS container queries, so they switch at 720 px wide in a real browser and in the
  in-page mobile preview.

## Outstanding Phase 1 work (after a direction is chosen)

- Marketing website mockup (homepage hero and key sections)
- Hardware identity concept (collar label, packaging, device naming)
- Final logo (the current map-pin mark is a placeholder)

## Technical risks

- **The map is illustrative.** It is drawn in SVG; the map provider (Mapbox, Google Maps or OpenStreetMap-based)
  will be chosen in Phase 4 on pricing, licensing, offline tiles and rural Botswana imagery.
- **Conflicting hardware direction.** This brief says to integrate existing GPS/GSM trackers in Botswana. The
  Veld-1 pilot plan (27 Nov 2026) describes custom nRF52 BLE tags plus Sigfox collar hubs. The software design
  works for either, but the team needs to settle which hardware path is current before Phase 2.

## Cost implications

None yet. The concepts use no paid services.

## Decisions requiring approval

1. Palette: A, B or C (or a mix, such as layout from one and colour from another)
2. Interface concept: 1, 2 or 3 (or a hybrid, such as Concept 1's shell with Concept 2's map screen)
3. Hardware path: commercial GPS/GSM trackers (this brief) or the Veld-1 custom BLE + Sigfox design

## Next milestone

Finish the outstanding Phase 1 mockups in the approved direction, then start **Phase 2: hardware discovery** —
compare at least three commercial GPS/GSM livestock trackers against Botswana network bands (Mascom,
Orange Botswana, BTC), offline storage and protocol documentation.
