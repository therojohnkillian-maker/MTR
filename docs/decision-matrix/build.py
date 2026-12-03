"""Build the MTR technology decision-matrix deck (HTML -> PDF).

Scores are 1-5 judgements from the cited research; weights sum to 100 per decision.
Weighted total = sum(weight * score) / 5  -> 0..100.
Run:  python3 build.py   (needs playwright + Chrome)
"""
import asyncio, json, html, pathlib

OUT = pathlib.Path(__file__).parent
E = html.escape

# ----------------------------------------------------------------------------- decisions
D = [
 {"key":"connectivity","title":"Connectivity: how positions get off the animal","q":"Which network should the first trackers use?",
  "criteria":[("Coverage in Botswana today",25),("Infrastructure MTR must build",15),("Off-the-shelf devices",15),("Battery life",15),("Data capacity & store-and-forward",10),("Running cost per device",10),("Time to pilot",10)],
  "options":[
   ("4G Cat 1 / Cat 1bis + 2G fallback",[4,5,5,3,5,3,5],"All three operators run 2G (900 MHz) and 4G (band 3). Trackers exist today (Teltonika TAT140, Digital Matter Oyster3 Global)."),
   ("LTE-M / NB-IoT",[1,5,4,5,4,4,1],"Best battery life, but no commercial LTE-M/NB-IoT network was found in Botswana."),
   ("Sigfox (0G)",[2,4,3,5,1,5,2],"Sigfox Botswana launched in 2020 covering Gaborone, Francistown, Maun and Kasane; rural reach unproven. 140 msgs/day, 12-byte payloads, uplinks not acknowledged."),
   ("Private LoRaWAN gateways",[3,1,3,5,3,4,3],"Coverage only where MTR installs gateways (up to ~13 km each); outdoor gateway ≈ US$380 + mast, solar, backhaul."),
   ("Satellite IoT (NB-NTN, Myriota, Astrocast)",[5,5,2,3,2,1,2],"Works anywhere; per-message pricing and few livestock-ready devices. NB-NTN via standard modules is arriving in Africa."),
   ("BLE ear tags + collar hub (Veld-1)",[2,3,2,4,2,4,1],"Custom hardware not yet built; hub backhaul depends on Sigfox or cellular."),
  ],"pick":0,
  "why":"Cellular Cat 1 + 2G is the only option that combines national coverage, no infrastructure to build and trackers you can buy this month."},
 {"key":"hardware","title":"Hardware strategy","q":"Build our own tracker or buy one?",
  "criteria":[("Time to pilot",25),("Upfront cost (design, tooling)",20),("Technical risk",20),("Unit cost at scale",15),("Differentiation & control",10),("Certification burden",10)],
  "options":[
   ("Buy proven GPS/GSM trackers + MTR collar housing",[5,5,5,3,2,5],"Matches the master brief: no proprietary electronics in the MVP."),
   ("White-label livestock collar from an OEM",[3,3,4,4,3,4],"Own branding, but minimum order quantities and supplier vetting."),
   ("Custom design (Veld-1 BLE tags + Sigfox hub)",[1,2,1,5,5,1],"Lowest unit cost eventually; firmware, enclosure, antenna and type approval all on MTR."),
  ],"pick":0,
  "why":"Buying proven trackers gets a pilot running in weeks with almost no technical risk. Revisit custom hardware once volumes justify it."},
 {"key":"integration","title":"Device integration","q":"How should tracker data reach MTR?",
  "criteria":[("Data ownership",25),("Control of acknowledgements (store-and-forward)",20),("Multi-brand flexibility",20),("Build effort",20),("Recurring cost",15)],
  "options":[
   ("Direct protocol adapters (e.g. Teltonika Codec 8 over TCP)",[5,5,3,3,5],"Already built and tested in services/ingest for the TAT140."),
   ("Self-hosted multi-protocol gateway (e.g. open-source Traccar)",[5,3,5,4,4],"Decodes many brands out of the box; adds a hop and its own data model."),
   ("Vendor cloud (e.g. Digital Matter Device Manager → webhook)",[2,2,2,5,2],"Fastest per brand, but a dependency and subscription for every vendor."),
  ],"pick":0,"tie":True,
  "why":"Near tie (84 vs 85). Start with the direct adapter: it's already built and tested for the TAT140 and gives full control of acknowledgements. Trial a self-hosted gateway such as Traccar in Phase 3 for the second brand, and switch if it handles store-and-forward correctly."},
 {"key":"database","title":"Database","q":"Where should locations, geofences and herd records live?",
  "criteria":[("Geospatial queries (geofences, distance)",25),("Time-series volume",20),("Tenant isolation & relational integrity",20),("Managed service in South African regions",15),("Cost & lock-in",10),("Ecosystem & skills",10)],
  "options":[
   ("PostgreSQL + PostGIS (TimescaleDB when volume grows)",[5,4,5,5,5,5],"One database for herds, devices and positions; row-level security for tenants."),
   ("MongoDB (geo indexes)",[3,3,3,4,3,4],"Flexible documents; weaker relational integrity and spatial functions."),
   ("Firebase / Firestore",[2,2,3,3,2,4],"Quick to start; limited geo queries and strong lock-in."),
   ("InfluxDB + separate SQL database",[1,5,3,3,3,3],"Great for time series; two systems and no polygon geofencing."),
  ],"pick":0,
  "why":"PostGIS handles geofence tests natively, and TimescaleDB can be added to the same database when telemetry volume grows."},
 {"key":"maps","title":"Maps","q":"Which map provider should the app use?",
  "criteria":[("Cost at scale",25),("Satellite imagery of rural Botswana",20),("Licensing & lock-in",15),("Offline / caching",15),("Developer features",15),("Privacy (no user tracking)",10)],
  "options":[
   ("MapLibre GL + OSM tiles (MapTiler / Stadia)",[5,3,5,4,4,5],"Open-source renderer; commercial plans from about US$20–25/month."),
   ("Mapbox",[3,4,3,5,5,3],"50,000 free map loads/month, then about US$5 per 1,000."),
   ("Google Maps",[2,5,2,2,4,3],"10,000 free loads/month, then about US$7 per 1,000; best imagery."),
  ],"pick":0,
  "why":"Start with MapLibre so the provider can be switched without rewriting the map. Check imagery quality at the pilot farm before committing."},
 {"key":"hosting","title":"Hosting and data residency","q":"Where should MTR's servers and data live?",
  "criteria":[("Compliance with Botswana Data Protection Act 2024",25),("Managed services (database, scaling)",20),("Reliability",15),("Operations effort",15),("Cost",15),("Latency to Botswana",10)],
  "options":[
   ("Hybrid: South African cloud region + backup copy in a Botswana data centre",[5,5,5,4,3,4],"Managed PostgreSQL in Johannesburg/Cape Town; replicated copy at BoFiNet, BTC or Orange in Gaborone."),
   ("South African public cloud only (GCP, Azure, AWS)",[2,5,5,5,4,4],"Simplest, but a transfer abroad requires a complete copy to stay in Botswana."),
   ("Botswana data centre only",[5,2,3,2,3,5],"Fully local; few managed services, more to run ourselves."),
  ],"pick":0,
  "why":"The hybrid set-up gives managed cloud services and keeps a complete copy of the data in Botswana, as the 2024 Act requires for transfers abroad. Confirm with a lawyer."},
 {"key":"app","title":"App platform","q":"Web app, native apps, or both?",
  "criteria":[("Time to market",25),("Reach (any phone or computer)",20),("Build and maintenance cost",20),("Offline & background capability",15),("Push alerts",10),("Speed of updates",10)],
  "options":[
   ("Responsive web app / PWA (Next.js)",[5,5,5,2,3,5],"One codebase; alerts also go out by SMS/WhatsApp, which covers the push gap."),
   ("Cross-platform native (React Native / Flutter)",[3,4,3,4,5,3],"Good later step reusing the same API."),
   ("Separate native Android + iOS apps",[1,4,1,5,5,2],"Highest cost; only when native features are needed."),
  ],"pick":0,
  "why":"A web app reaches every farmer's phone fastest. The API is built so native apps can be added later."},
]

def total(weights, scores): return round(sum(w*s for w,s in zip(weights, scores))/5, 1)
for d in D:
    w=[c[1] for c in d["criteria"]]; assert sum(w)==100, d["key"]
    d["totals"]=[total(w,o[1]) for o in d["options"]]
    gap=max(d["totals"])-d["totals"][d["pick"]]
    assert gap==0 or (d.get("tie") and gap<=2), (d["key"], d["totals"])

# Sensitivity on connectivity: alternative weight sets (same criterion order)
SENS = [("Base weights",[25,15,15,15,10,10,10]),
        ("Coverage first",[40,10,10,10,10,10,10]),
        ("Battery & running cost first",[15,10,10,25,5,25,10]),
        ("Lowest infrastructure",[20,30,15,10,10,5,10]),
        ("Equal weights",[100/7]*7)]
conn=D[0]
sens_rows=[]
for name,w in SENS:
    t=[round(sum(a*b for a,b in zip(w,o[1]))/5,1) for o in conn["options"]]
    order=sorted(range(len(t)),key=lambda i:-t[i])
    sens_rows.append((name,t,order))

# ----------------------------------------------------------------------------- html
CSS = """
@page{size:1280px 720px;margin:0}
*{box-sizing:border-box}
body{margin:0;font:17px/1.45 'Segoe UI',system-ui,-apple-system,Roboto,sans-serif;color:#2B1D14;background:#fff}
.s{width:1280px;height:720px;position:relative;overflow:hidden;page-break-after:always;background:#FAF5EC;padding:52px 64px 44px}
h1,h2,h3{font-family:Georgia,'Iowan Old Style',serif;margin:0;line-height:1.12}
h2{font-size:36px;margin-bottom:6px;max-width:1080px}
.q{font-size:19px;color:#6B5A4B;margin-bottom:20px}
.foot{position:absolute;left:64px;right:64px;bottom:18px;font-size:11.5px;color:#8A7766;display:flex;justify-content:space-between;gap:24px}
.brand{font-weight:800;letter-spacing:.08em;color:#9A4426}
table{border-collapse:collapse;width:100%}
.mx th{font-size:12.5px;font-weight:600;color:#6B5A4B;text-align:center;padding:6px 6px;border-bottom:2px solid #E8DCC8;vertical-align:bottom;line-height:1.2}
.mx th.opt{text-align:left;width:300px}
.mx th .w{display:block;color:#9A4426;font-weight:700;margin-top:3px}
.mx td{padding:7px 6px;border-bottom:1px solid #E8DCC8;text-align:center;font-variant-numeric:tabular-nums;font-size:16px}
.mx td.opt{text-align:left;font-weight:600;font-size:15px;line-height:1.25}
.mx td.opt small{display:block;font-weight:400;color:#6B5A4B;font-size:12px;margin-top:2px}
.mx td.sc span{display:inline-block;width:34px;height:28px;line-height:28px;border-radius:6px;font-weight:700}
.mx td.tot{font-weight:800;font-size:19px;text-align:right;padding-right:10px;width:140px}
.mx tr.pick td{background:#F1E6D3}
.mx tr.pick td.opt::before{content:"✓ ";color:#3F6B4F}
.barw{display:inline-block;width:70px;height:8px;background:#E8DCC8;border-radius:4px;margin-left:8px;vertical-align:middle;overflow:hidden}
.barw i{display:block;height:100%;background:#9A4426}
tr.pick .barw i{background:#3F6B4F}
.why{margin-top:16px;background:#3F6B4F;color:#fff;border-radius:10px;padding:13px 18px;font-size:16.5px}
.why b{font-family:Georgia,serif}
.cards{display:grid;gap:16px}
.card{background:#FFFDF8;border:1px solid #E8DCC8;border-radius:12px;padding:16px 18px}
.card h3{font-size:19px;margin-bottom:6px}
.card p{margin:0;font-size:15px;color:#4A3A2E}
.k{font-size:12px;letter-spacing:.06em;text-transform:uppercase;color:#9A4426;font-weight:700;margin-bottom:6px}
.stack td{padding:9px 10px;border-bottom:1px solid #E8DCC8;font-size:15.5px;vertical-align:top}
.stack th{font-size:12.5px;color:#6B5A4B;text-align:left;padding:6px 10px;border-bottom:2px solid #E8DCC8}
.stack td:first-child{font-weight:700;white-space:nowrap;color:#9A4426}
.stack td.c{font-weight:700}
.stack .sc{font-weight:800;text-align:right;white-space:nowrap}
ul{margin:6px 0 0;padding-left:20px}li{margin:3px 0}
.title{background:#9A4426;color:#fff;padding:0}
.title .in{padding:70px 80px;height:100%;display:flex;flex-direction:column;justify-content:space-between}
.title h1{font-size:60px;max-width:900px}
.lane{display:grid;grid-template-columns:repeat(3,1fr);gap:16px}
.lane .card{border-top:6px solid #9A4426}
.lane .card:nth-child(2){border-top-color:#C08A2C}.lane .card:nth-child(3){border-top-color:#3F6B4F}
.compact .q{margin-bottom:10px}
.compact .mx td{padding:3px 6px}
.compact .mx td.opt{font-size:14px}
.compact .mx td.opt small{font-size:11px;line-height:1.2}
.compact .mx td.sc span{height:24px;line-height:24px}
.compact .why{margin-top:10px;padding:10px 16px;font-size:15px}
.src{font-size:12.5px;columns:2;column-gap:36px}.src p{margin:0 0 5px;break-inside:avoid}
"""

def heat(s):
    return {1:("#F3D6CF","#7E2A20"),2:("#F5E2CC","#7A4A16"),3:("#F2EAD6","#5E4A2A"),4:("#DCE8D5","#2F5A2F"),5:("#C6DDBE","#1F4A22")}[s]

def matrix_slide(d, n):
    crit=d["criteria"]; mx=max(d["totals"])
    order=sorted(range(len(d["options"])),key=lambda i:-d["totals"][i])
    head="".join(f'<th>{E(c)}<span class="w">{w}%</span></th>' for c,w in crit)
    rows=""
    for i in order:
        name,sc,note=d["options"][i]
        cells="".join(f'<td class="sc"><span style="background:{heat(s)[0]};color:{heat(s)[1]}">{s}</span></td>' for s in sc)
        t=d["totals"][i]
        rows+=f'<tr class="{"pick" if i==d["pick"] else ""}"><td class="opt">{E(name)}<small>{E(note)}</small></td>{cells}<td class="tot">{t:.0f}<span class="barw"><i style="width:{t}%"></i></span></td></tr>'
    small = len(d["options"])>4
    return f'''<section class="s{' compact' if small else ''}"><div class="k">Decision {n} of 7</div><h2>{E(d["title"])}</h2><div class="q">{E(d["q"])} Scores 1 (poor) to 5 (best); weighted total out of 100.</div>
    <table class="mx"><thead><tr><th class="opt">Option</th>{head}<th style="text-align:right">Weighted<br>total</th></tr></thead><tbody>{rows}</tbody></table>
    <div class="why"><b>Start with: {E(d["options"][d["pick"]][0])}.</b> {E(d["why"])}</div>
    <div class="foot"><span><span class="brand">MTR</span> · Technology decision matrix · Dec 2026</span><span>{n+4}</span></div></section>'''

slides=[]
slides.append('''<section class="s title"><div class="in"><div style="font-weight:800;letter-spacing:.1em;font-size:20px">MTR · TRACK. PROTECT. GROW.</div>
<div><h1>Which technologies should MTR start with?</h1><p style="font-size:24px;max-width:860px;opacity:.92;margin-top:18px">A weighted decision matrix across seven technology choices for a livestock-tracking pilot in Botswana.</p></div>
<div style="display:flex;justify-content:space-between;font-size:16px;opacity:.85"><span>Prepared for the MTR team · 3 December 2026</span><span>Scores are judgements from published sources, not field results</span></div></div></section>''')

def runner(d):
    i=max((j for j in range(len(d["options"])) if j!=d["pick"]),key=lambda j:d["totals"][j]); return d["options"][i][0], d["totals"][i]
rec_rows="".join(f'<tr><td>{E(d["title"].split(":")[0])}</td><td class="c">{E(d["options"][d["pick"]][0])}</td><td class="sc">{d["totals"][d["pick"]]:.0f}</td><td>{E(runner(d)[0])} <span style="color:#8A7766">({runner(d)[1]:.0f}{", near tie" if d.get("tie") else ""})</span></td></tr>' for d in D)
slides.append(f'''<section class="s"><div class="k">The answer</div><h2>Start with proven cellular trackers, open data paths and a Botswana-compliant cloud</h2><div class="q">Recommended starting stack, with the runner-up in each decision.</div>
<table class="stack"><thead><tr><th>Decision</th><th>Start with</th><th style="text-align:right">Score</th><th>Runner-up</th></tr></thead><tbody>{rec_rows}</tbody></table>
<div class="foot"><span><span class="brand">MTR</span> · Technology decision matrix · Dec 2026</span><span>2</span></div></section>''')

slides.append('''<section class="s"><div class="k">The ground we're building on</div><h2>Four facts about Botswana shape every choice</h2><div class="q">Collected from operator, regulator, government and industry sources (see the last slide).</div>
<div class="cards" style="grid-template-columns:1fr 1fr">
<div class="card"><h3>Networks: 2G and 4G, no LTE-M</h3><p>Mascom, Orange and BTC run 2G on 900 MHz (BTC also 1800) and 4G on band 3 (1800 MHz). No commercial LTE-M or NB-IoT network was found. No 2G switch-off date is published for Botswana. Sigfox Botswana has covered the main towns since 2020.</p></div>
<div class="card"><h3>Data law: keep a copy at home</h3><p>The Data Protection Act 2024 took effect in January 2025. It limits transfers abroad, and when data leaves the country a complete, secure and accessible copy must stay in Botswana. Breaches must be reported within 72 hours.</p></div>
<div class="card"><h3>BAITS already identifies every animal</h3><p>Cattle must carry official ear tags, including an electronic (RFID) tag, under the national traceability system. Combo tags cost BWP 20. MTR should store the BAITS tag number with each animal so records line up.</p></div>
<div class="card"><h3>Cloud is next door</h3><p>Google Cloud, Azure and Oracle have regions in Johannesburg, and AWS has one in Cape Town. Gaborone has Tier III data centres run by BoFiNet (Digital Delta) and Orange, plus BTC's Sentlhaga facility.</p></div>
</div><div class="foot"><span><span class="brand">MTR</span> · Technology decision matrix · Dec 2026</span><span>3</span></div></section>''')

slides.append('''<section class="s"><div class="k">Method</div><h2>How the options were scored</h2><div class="q">The same method for all seven decisions, so they can be compared and re-run.</div>
<div class="cards" style="grid-template-columns:repeat(3,1fr)">
<div class="card"><h3>1 · Criteria and weights</h3><p>Each decision has 5–7 criteria that matter for a Botswana pilot. Weights add up to 100%, with the most weight on what could stop the pilot: coverage, time and risk.</p></div>
<div class="card"><h3>2 · Scores from evidence</h3><p>Each option gets 1 (poor) to 5 (best) per criterion, based on published specifications, prices and coverage. They are judgements, not test results, and Phase 3 field tests should replace them.</p></div>
<div class="card"><h3>3 · Weighted total</h3><p>Total = Σ(weight × score) ÷ 5, giving 0–100. For connectivity, the decision that's hardest to reverse, we also re-ran the scores with four other sets of weights.</p></div>
</div>
<div class="card" style="margin-top:16px"><h3>The seven decisions</h3><p>Connectivity · Hardware strategy · Device integration · Database · Maps · Hosting and data residency · App platform</p></div>
<div class="foot"><span><span class="brand">MTR</span> · Technology decision matrix · Dec 2026</span><span>4</span></div></section>''')

for i,d in enumerate(D):
    slides.append(matrix_slide(d,i+1))
    if d["key"]=="connectivity":
        names=[o[0] for o in conn["options"]]
        short=["Cat 1 + 2G","LTE-M / NB-IoT","Sigfox","LoRaWAN","Satellite","BLE + hub"]
        hdr="".join(f"<th>{s}</th>" for s in short)
        body=""
        for name,t,order in sens_rows:
            top=max(t)
            cells="".join(f'<td class="sc"><span style="background:{"#C6DDBE" if v==top else "#F2EAD6"};width:52px">{v:.0f}</span></td>' for v in t)
            body+=f'<tr><td class="opt">{E(name)}</td>{cells}<td class="opt" style="font-size:14px">{short[order[0]]}, then {short[order[1]]}</td></tr>'
        slides.append(f'''<section class="s"><div class="k">Decision 1 · stress test</div><h2>Cellular stays on top however the criteria are weighted</h2><div class="q">Connectivity totals re-calculated with four other sets of weights.</div>
        <table class="mx"><thead><tr><th class="opt">Weighting</th>{hdr}<th class="opt">Ranking</th></tr></thead><tbody>{body}</tbody></table>
        <div class="cards" style="grid-template-columns:1fr 1fr;margin-top:16px">
        <div class="card"><h3>What would change the answer</h3><p>Satellite only takes the lead if coverage outweighs everything else and the farm has no cellular signal at all. LoRaWAN only becomes competitive on a single large ranch where gateways pay for themselves.</p></div>
        <div class="card"><h3>Weight sets used</h3><p style="font-size:13.5px">Coverage first: 40% coverage, 10% each other. Battery & cost first: 25% battery, 25% running cost. Lowest infrastructure: 30% infrastructure, 20% coverage. Equal: 14.3% each.</p></div></div>
        <div class="foot"><span><span class="brand">MTR</span> · Technology decision matrix · Dec 2026</span><span>6</span></div></section>''')

# fix page numbers for matrix slides after inserting sensitivity
html_slides=[]
for idx,s in enumerate(slides, start=1):
    import re
    s=re.sub(r'<span>(\d+)</span></div></section>$', f'<span>{idx}</span></div></section>', s.strip())
    html_slides.append(s)
slides=html_slides

slides.append(f'''<section class="s"><div class="k">Roadmap</div><h2>Start simple, then add networks where farms need them</h2><div class="q">The first choices don't lock MTR in: adapters, MapLibre and PostGIS all leave room to grow.</div>
<div class="lane">
<div class="card"><div class="k">Now → pilot (Q1–Q2 2027)</div><h3>Cellular trackers</h3><ul><li>TAT140 + Oyster3 Global on Cat 1 / 2G</li><li>Direct Codec 8 adapter (built)</li><li>PostGIS on a managed South African region, with a Botswana backup copy</li><li>MapLibre web app</li><li>Store BAITS tag numbers</li></ul></div>
<div class="card"><div class="k">Scale (after a successful pilot)</div><h3>More brands, more data</h3><ul><li>Add TimescaleDB when telemetry passes a few million rows</li><li>Multi-protocol gateway if 3+ tracker brands</li><li>LoRaWAN for large ranches with poor signal</li><li>SMS/WhatsApp alerts at scale</li></ul></div>
<div class="card"><div class="k">Extend (when justified)</div><h3>Beyond cellular</h3><ul><li>NB-NTN satellite fallback once modules and pricing reach Botswana</li><li>Native app if offline or background features are needed</li><li>Own hardware (Veld-1) when volumes make unit cost matter</li></ul></div>
</div><div class="foot"><span><span class="brand">MTR</span> · Technology decision matrix · Dec 2026</span><span>{len(slides)+1}</span></div></section>''')

slides.append(f'''<section class="s"><div class="k">Risks</div><h2>What could undermine these choices, and how to check early</h2><div class="q">Each risk has a test in Phase 3 or a step before launch.</div>
<table class="stack"><thead><tr><th>Risk</th><th>Why it matters</th><th>Check</th></tr></thead><tbody>
<tr><td>Rural coverage gaps</td><td>Cellular scores assume 2G or 4G reaches the camps</td><td>Measure all three operators at the pilot farm before buying trackers</td></tr>
<tr><td>Battery life at real report rates</td><td>Vendor figures assume one report a day</td><td>Log battery drain at 15, 30 and 60-minute intervals in Phase 3</td></tr>
<tr><td>2G switch-off</td><td>No date is published for Botswana, but operators elsewhere are retiring 2G</td><td>Prefer Cat 1 / Cat 1bis trackers that use 4G first</td></tr>
<tr><td>Reading of the data law</td><td>The copy-in-Botswana rule drives the hosting choice</td><td>Get legal advice; register with the Information and Data Protection Commission</td></tr>
<tr><td>Imagery quality</td><td>Satellite tiles of remote farms vary by provider</td><td>Compare MapTiler, Mapbox and Google imagery of the pilot farm</td></tr>
<tr><td>Tracker availability</td><td>One Teltonika page lists the TAT14x as end-of-life</td><td>Confirm stock with a regional distributor; keep the Oyster3 Global as backup</td></tr>
</tbody></table><div class="foot"><span><span class="brand">MTR</span> · Technology decision matrix · Dec 2026</span><span>{len(slides)+1}</span></div></section>''')

SOURCES=[
"Botswana bands: Kimovil frequency checker (Botswana); PowerTec operator profiles; Wikipedia, List of LTE networks in Africa.",
"No 2G sunset date for Botswana: Orange Business 2G/3G shutdown planning (Sept 2024); GSMA, Sunsetting networks in Africa.",
"Sigfox Botswana: partners.sigfox.com/companies/sigfox-botswana; Sigfox coverage page; Sigfox build guide (140 messages/day).",
"Sigfox limits on animals: Movement Ecology (2023), multi-species Sigfox study.",
"LoRaWAN range and ranch use: RFID Journal / Chipsafer case study; RAKwireless Namibia (Sigmotec) story.",
"LoRaWAN gateway price: RAKwireless store, WisGate Edge Pro RAK7289V2.",
"Satellite IoT: Astrocast–Digitanimal partnership; Myriota AssetHawk launch (Feb 2026); Vodafone IoT–Skylo NB-NTN (Jan & Nov 2026); ABI Research.",
"Trackers: teltonika-gps.com TAT140; Teltonika wiki; digitalmatter.com Oyster3 Global and livestock solutions.",
"Data Protection Act 2024: Mondaq Africa data protection guide; MISA; DLA Piper Data Protection Laws of the World; Michalsons.",
"BAITS: gov.bw BAITS user application and sale of animal ear tags; BAITS farmer guidelines; Your Botswana (Sept 2026).",
"Cloud regions: Google Cloud blog (Johannesburg region, Jan 2024); DatacenterDynamics; Azure updates (PostgreSQL in South Africa).",
"Botswana data centres: BoFiNet Digital Delta (DatacenterMap, TechAfrica News); BTC Sentlhaga; Orange Botswana (DCD).",
"Map pricing: Woosmap 2026 Mapbox comparison; StoreRocket map provider comparison (Oct 2026); Stadia Maps; G2 (MapTiler plans).",
"PostGIS + TimescaleDB: Timescale/TigerData docs; OneUptime (Jan 2026).",
]
slides.append(f'''<section class="s"><div class="k">Sources</div><h2>Where the evidence comes from</h2><div class="q">Accessed 2–3 December 2026. Scores are MTR's judgements based on these sources.</div>
<div class="src">{"".join(f"<p>{E(s)}</p>" for s in SOURCES)}</div>
<div class="foot"><span><span class="brand">MTR</span> · Technology decision matrix · Dec 2026</span><span>{len(slides)+1}</span></div></section>''')

doc=f'<!DOCTYPE html><html lang="en"><head><meta charset="utf-8"><title>MTR technology decision matrix</title><style>{CSS}</style></head><body>{"".join(slides)}</body></html>'
(OUT/"deck.html").write_text(doc, encoding="utf-8")
(OUT/"scores.json").write_text(json.dumps({d["key"]:{"criteria":d["criteria"],"options":[{"name":o[0],"scores":o[1],"total":t} for o,t in zip(d["options"],d["totals"])]} for d in D}|{"connectivity_sensitivity":[{"weights":n,"totals":t} for n,t,_ in sens_rows]},indent=2))

async def pdf():
    from playwright.async_api import async_playwright
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path="/usr/bin/google-chrome")
        pg=await b.new_page()
        await pg.goto((OUT/"deck.html").resolve().as_uri())
        await pg.pdf(path=str(OUT/"MTR-technology-decision-matrix.pdf"), width="1280px", height="720px", print_background=True, prefer_css_page_size=True)
        await b.close()
asyncio.run(pdf())
print("slides:",len(slides))
for d in D: print(d["key"], d["totals"])
for n,t,o in sens_rows: print("sens",n,t)
