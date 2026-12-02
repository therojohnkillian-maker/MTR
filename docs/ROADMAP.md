# MTR roadmap

Work proceeds phase by phase. Each phase ends with a report covering completed work, test results,
outstanding work, technical risks, cost implications, decisions requiring approval, and the next milestone.

1. **Product design and visual approval** — three palettes, three responsive concepts (dashboard, live map,
   animal management, alerts, animal profile), desktop dashboard, tracking map, marketing site and hardware
   identity mockups. *Gate: design direction approved.*
2. **Hardware discovery and feasibility** — compare at least three commercial GPS/GSM livestock trackers
   (GNSS, GSM bands vs Botswana networks, battery, offline storage, protocol, API, cost). Obtain protocol docs.
   *Gate: preferred device chosen.*
3. **Hardware proof of concept** — small pilot batch; test GPS fix, identification, GSM transmission, server
   config, decoding, battery reporting, offline recording, reconnection, historical upload, duplicate detection —
   including periods without coverage. *Gate: integration passes in real conditions.*
4. **Backend and infrastructure** — PostgreSQL/PostGIS, auth, farm/livestock/device APIs, adapters, ingestion,
   location processing, alert and geofence engines. Simulated telemetry kept separate from real devices.
5. **Web dashboard MVP** — all features wired to the real backend.
6. **Marketing website.**
7. **Pilot deployment** on an operational farm.
8. **Commercial launch** after acceptance testing.
9. **Future expansion** — native apps, more manufacturers, alternative connectivity, own hardware if justified.

## Location states (applies from Phase 4 onward)

| State | Meaning |
|---|---|
| LIVE | Telemetry received within the configurable freshness threshold, and the GPS timestamp is recent |
| DELAYED | Historical (store-and-forward) record uploaded after a connectivity gap |
| STALE | No recent communication beyond the threshold |
| UNKNOWN | No valid location available |
