# MTR — Track. Protect. Grow.

Web-first GPS/GSM livestock tracking platform. Initial market: Botswana; expansion: Southern Africa.

MTR integrates **existing commercial GPS/GSM trackers** (no proprietary hardware in the MVP) through a
hardware-independent adapter layer, with store-and-forward support so delayed telemetry is never shown as live.

The full product brief is in [`docs/prompt/MASTER_PROMPT.md`](docs/prompt/MASTER_PROMPT.md).

## Current status

| Phase | Description | Status |
|---|---|---|
| 1 | Product design and visual approval | **Approved** — Concept 3 (Herd Ledger), Palette C (Earth & Heritage) |
| 2 | Hardware discovery and feasibility | **Complete** — awaiting approval to buy test units |
| 3 | Hardware proof of concept | Not started |
| 4 | Backend and infrastructure | Not started |
| 5 | Web dashboard MVP | Not started |
| 6 | Marketing website | Not started |
| 7 | Pilot deployment | Not started |
| 8 | Commercial launch | Not started |
| 9 | Future expansion | Not started |

See [`docs/ROADMAP.md`](docs/ROADMAP.md), [`docs/phase-1-report.md`](docs/phase-1-report.md) and [`docs/phase-2-hardware-report.md`](docs/phase-2-hardware-report.md).

## Interactive prototype

Open `prototype/index.html` in a browser. It contains the web app (Herd Ledger design), the marketing website,
the Phase 2 hardware workspace (with a live Teltonika packet decoder) and the hardware identity concept.
All livestock data in it is simulated.

## Repository layout

```
prototype/       Interactive prototype: app, marketing site, Phase 2 workspace, hardware identity
services/
  ingest/        Teltonika Codec 8 adapter + TCP ingest server (Node 22.18+, `npm test`)
design/
  tokens/        Three candidate palettes as design tokens (JSON + CSS variables)
  concepts/      Three interactive, mobile-responsive UI concepts (open index.html in a browser)
docs/
  prompt/        Master product development prompt
  ROADMAP.md     Phase plan
  phase-1-report.md
```

Planned (not yet created — follows design approval and hardware discovery):

```
apps/web/        Next.js + TypeScript + Tailwind web application (PWA)
apps/site/       Marketing website
services/api/    NestJS REST + WebSocket API
db/              PostgreSQL + PostGIS migrations
```

## Viewing the design concepts

Open `design/concepts/index.html` in any browser. Use the palette switcher (A / B / C) and the concept tabs.
Resize the window, or use your browser's device toolbar, to see the mobile layouts.

**All data in the concepts is simulated sample data for design review only.**

## Rules

- Never commit secrets. Credentials and API keys live in environment variables (`.env` is git-ignored).
- Simulated telemetry and real devices are kept clearly separate.
- Delayed (store-and-forward) positions are never presented as live.
