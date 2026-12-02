# Phase 2 report: hardware discovery and feasibility

*2 December 2026 · Status: complete, awaiting approval to buy test units*

## Recommendation

Buy **3 × Teltonika TAT140 (EU variant, TAT140-QJIB0)** and **3 × Digital Matter Oyster3 Global** for the Phase 3
proof of concept. Both support 4G on band 3 and 2G on 900/1800 MHz, the bands Botswana's three operators run.
Both also store positions while out of coverage.

- **TAT140 is the primary candidate.** Its data protocol (Codec 8 over TCP) is publicly documented, so it talks
  directly to MTR servers with no vendor platform in between (Method A). We have already written and tested a
  decoder for it.
- **Oyster3 Global is the alternate.** It has a better battery story (3 × AA lithium, user-replaceable). The
  easiest integration path goes through Digital Matter's Device Manager (Method B), and the direct protocol
  documents are only available under NDA.

Do not commit to a large order until both pass all 10 Phase 3 tests at the pilot farm.

## Botswana network compatibility

| | Mascom | Orange | BTC (beMobile) |
|---|---|---|---|
| 2G GSM | 900 MHz (B8) | 900 MHz (B8) | 900 + 1800 MHz |
| 3G UMTS | 2100 MHz (B1) | 2100 MHz (B1) | 2100 MHz (B1) |
| 4G LTE | 1800 MHz (B3) | 1800 MHz (B3) | 1800 MHz (B3) |
| LTE-M / NB-IoT | — | — | — |

- No commercial LTE-M or NB-IoT launch in Botswana turned up in this research. Trackers built only for those
  technologies (many modern low-power trackers) are therefore **not suitable**.
- 4G has spread from towns into some rural areas (BTC upgraded 2G sites in the North West and Okavango to 4G),
  but 2G still covers more of the countryside. A tracker needs **4G band 3 with a 2G fallback**.
- Coverage at the pilot farm has to be measured on site with SIMs from all three operators.

## Comparison of shortlisted devices

| | Teltonika TAT140 (QJIB0) | Digital Matter Oyster3 Global | Lansitec NTN Livestock Tag (Cat-1) |
|---|---|---|---|
| Tier | **Preferred** | **Preferred (alternate)** | Watch list |
| Cellular | LTE Cat 1 + 2G | LTE Cat 1bis + quad-band 2G | LTE Cat 1 (no 2G listed) |
| LTE bands | B1/B3/B5/B7/B8/B20/B28 | B1/B2/B3/B4/B5/B7/B12/B20/B28/B38/B40/B41/B66 | Europe/Africa: B1/B3/B5/B7/B8/B20 |
| 2G bands | B2/B3/B5/B8 | Quad-band | Not listed |
| Botswana fit | Yes | Yes | Partial (no 2G fallback) |
| GNSS | GPS, GLONASS, Galileo, BeiDou | GPS, GLONASS, Galileo, BeiDou (u-blox M10) | GPS, BDS, GLONASS, QZSS |
| Battery | Li-SOCl₂ 7.2 V 2200 mAh, swappable | 3 × AA lithium, user-replaceable | Li-ion + 0.34 W solar (capacity stated inconsistently) |
| Battery life (vendor) | Up to 3–4 yrs at 1 report/day | ~8 yrs daily, ~1.5 yrs hourly | "100 GPS reports" without solar |
| Waterproofing | IP68 | IP68, IK07 | IP66 |
| Weight | Not checked | 170 g | 32 g |
| Offline storage | 128 MB flash, ~220,000 records | >29 days of 30-second logging | Not stated |
| Protocol | Codec 8 / 8E, TCP or UDP (public) | Proprietary TCP (NDA) or JSON via connectors | MQTT, HTTP(S), TCP, UDP (payload docs not public) |
| Integration | Method A, direct | Method B via Device Manager (or A under NDA) | Method A, once docs are obtained |
| Price | ≈ US$78 / £64 ex VAT (EU retailers) | Not published, quote needed | Not published |
| Livestock fit | Asset tracker, needs a collar housing | Asset tracker, vendor sells livestock solutions | Purpose-built livestock tag |
| Key risk | One Teltonika page labels the TAT14x line end-of-life; confirm availability | Vendor platform dependency and unknown subscription | No offline storage confirmed; small battery |

### Ruled out

- **LTE-M / NB-IoT trackers** (Digital Matter Oyster3 and Yabby3, and similar). There's no network for them in
  Botswana. The Teltonika TAT141 has a GSM fallback, but the TAT140 fits better.
- **Digitanimal collars.** They connect over NB-IoT, LTE-M, Sigfox, LoRa or satellite, with no confirmed path
  on Botswana networks. Their satellite variant is worth revisiting for areas with no coverage at all.
- **Digital Matter Oyster3 2G.** End of life.
- **Unbranded solar 4G collars.** Some list suitable bands, but their protocols and offline storage could not
  be verified.

### Scoring (judgement from published specifications, not test results)

| Criterion | Weight | TAT140 | Oyster3 Global | Lansitec |
|---|---|---|---|---|
| Botswana network fit | 3 | 5 | 5 | 3 |
| Offline storage & sync | 3 | 5 | 4 | 1 |
| Integration / documentation | 2 | 5 | 4 | 3 |
| Battery | 2 | 3 | 5 | 2 |
| Livestock fit | 1 | 2 | 3 | 5 |
| Cost transparency | 1 | 5 | 3 | 3 |
| **Total (of 60)** | | **53** | **51** | **30** |

## Integration approach

- **Method A, direct (TAT140).** The tracker sends records to the MTR ingest server over TCP. The server
  acknowledges each batch only after storing it. Unacknowledged records stay in the tracker's flash and are
  re-sent, which is what makes store-and-forward reliable.
- **Method B, vendor cloud (Oyster3 Global).** The tracker reports to Digital Matter Device Manager, which
  forwards JSON over HTTPS (or MQTT, or raw TCP) to MTR. It's quicker to start and firmware is managed for us,
  but it adds a vendor dependency and an unknown subscription cost.
- Both adapters produce the same **MTR standard telemetry** record (`services/ingest/src/telemetry.ts`).
  Missing values (battery, signal, GPS accuracy) stay `null` and are never estimated.

### Built and tested in this phase

`services/ingest` contains a working Teltonika adapter:

- Codec 8 decoder with CRC-16 checking, the IMEI handshake and record acknowledgement
- Conversion to MTR standard telemetry (no GNSS fix → null location; GSM level 0–5 → 0–100)
- TCP ingest server: accepts only registered IMEIs, stores records chronologically before acknowledging,
  skips duplicates, and marks simulated devices from the registry
- 9 automated tests, all passing (`npm test`), including Teltonika's two published sample packets and a
  simulated 3-hour coverage gap uploaded as a batch

**This has only been tested against published samples and simulated packets, not real hardware.** Real-device
verification is Phase 3.

## Outstanding work

- Confirm TAT140 availability and lead time with a Southern African Teltonika distributor
- Request an Oyster3 Global quote and the Device Manager pricing; ask for the NDA integration documents
- Ask Lansitec for payload documentation and confirmation of offline storage
- Source collar housings and straps for both trackers
- Buy IoT or standard data SIMs from Mascom, Orange and BTC

## Technical risks

- **Battery life at livestock reporting rates.** Vendor figures assume one report a day. Reporting every
  15–30 minutes could cut life to months. Phase 3 must measure actual drain and set the freshness threshold
  to match the chosen interval.
- **GNSS on a moving neck.** Asset trackers aren't designed for collars; antenna orientation matters, so the
  housing needs a counterweight.
- **2G sunset.** Botswana still runs 2G, but operators elsewhere are switching it off. Cat 1 / Cat 1bis
  primary connectivity mitigates this.
- **Product lifecycle.** Confirm the TAT140 is not near end of sale before standardising on it.

## Cost implications (Phase 3 estimate)

| Item | Estimate |
|---|---|
| 3 × Teltonika TAT140 | ≈ US$234 (before shipping, duties, VAT) |
| 3 × Digital Matter Oyster3 Global | Quote needed |
| Collar housings and straps | To source |
| SIMs on three networks, 3 months | Local cost |
| Small cloud server for ingest, 3 months | To price |

## Decisions requiring approval

1. Buy 3 TAT140 and 3 Oyster3 Global test units
2. Accept a possible Device Manager subscription for the Oyster3 Global during testing
3. Choose the pilot farm, so coverage can be measured before the trackers arrive

## Next milestone

**Phase 3: hardware proof of concept.** Run the 10-point test plan (GPS fix, identification, GSM transmission,
server configuration, decoding, battery reporting, offline recording, reconnection, historical upload,
duplicate detection) at the pilot farm, including deliberate periods without coverage.

## Sources

- Botswana bands: Kimovil frequency checker (Botswana); Wikipedia, List of LTE networks in Africa; PowerTec
  operator profiles (Mascom, Orange Botswana, BTC); BTC network expansion news (btc.bw, ITWeb Africa)
- Teltonika TAT140: teltonika-gps.com product page and datasheet; Teltonika wiki (TAT140 general description);
  wifi-stock.co.uk / wifi-stock.com retailer pricing
- Teltonika Codec 8: wiki.teltonika-gps.com/view/Codec; Teltonika "Help with Server" FAQ
- Digital Matter Oyster3 Global: digitalmatter.com/devices/oyster3-global; Digital Matter support articles on
  integration strategy, the HTTP connector and Direct to 3rd Party Server; Oyster3 2G end-of-life notice
- Lansitec NTN Livestock Tracking Tag: lansitec.com product page
- Digitanimal: Deutsche Telekom IoT blog; Astrocast partner page
