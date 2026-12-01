#!/usr/bin/env python3
"""
Build the suburb landing pages in areas/ (one page per suburb) for
Adie's Electrical Solutions.

Run from the repo root:  python build_area_pages.py

Edit the AREAS list below to change wording or add a suburb, then rerun.
The pages reuse the styles from locations.html so they always match the site.
"""
import html
import json
import os
import re

SITE = "https://adieselectrical.co.za"
PHONE_DISPLAY = "084 785 3823"
PHONE_TEL = "+27847853823"
WA = "27847853823"
OUT_DIR = "areas"

# --------------------------------------------------------------------------
# Suburb content. "intro" and "jobs" are written per suburb so no two pages
# read the same. "nearby" are slugs of other pages to cross-link.
# --------------------------------------------------------------------------
AREAS = [
    {
        "slug": "kenwyn", "name": "Kenwyn", "region": "Southern Suburbs",
        "intro": "Kenwyn is where we're based, so if you're in the neighbourhood you're getting a local electrician in the truest sense. We're usually the quickest to reach you for a tripping DB board, a dead plug circuit or a geyser that won't heat.",
        "jobs": [
            "Fault finding when the earth leakage keeps tripping",
            "Replacing old DB boards in older family homes",
            "Geyser element, thermostat and timer replacements",
            "Single-phase COCs for house sales and rentals",
            "Extra plug points and outdoor lighting",
        ],
        "nearby": ["kenilworth", "claremont", "wynberg", "plumstead"],
    },
    {
        "slug": "kenilworth", "name": "Kenilworth", "region": "Southern Suburbs",
        "intro": "Kenilworth is right next door to our Kenwyn base, so call-outs here are quick. Many Kenilworth homes and flats near the racecourse and Kenilworth Centre still run on older wiring and DB boards that weren't built for today's appliances, inverters and EV chargers.",
        "jobs": [
            "DB board upgrades and adding earth leakage protection",
            "COCs for selling or renting out a house or flat",
            "Inverter and battery backup installs",
            "EV charger installations",
            "Tracing faults that trip the power at night",
        ],
        "nearby": ["kenwyn", "claremont", "wynberg", "rondebosch"],
    },
    {
        "slug": "claremont", "name": "Claremont", "region": "Southern Suburbs",
        "intro": "Claremont mixes busy shops and offices around Cavendish Square with apartments and older family homes up towards Upper Claremont. We do both: maintenance and fault work for small businesses, and home electrical work, a short drive from our Kenwyn base.",
        "jobs": [
            "Electrical work for shops, offices and medical rooms",
            "COCs for apartment and house sales",
            "Lighting upgrades to LED, inside and out",
            "Dedicated circuits for stoves, aircons and server cupboards",
            "Inverter backup so the office keeps running",
        ],
        "nearby": ["kenilworth", "rondebosch", "newlands", "kenwyn"],
    },
    {
        "slug": "wynberg", "name": "Wynberg", "region": "Southern Suburbs",
        "intro": "From the Victorian cottages around Chelsea Village to the shops along Main Road, Wynberg has some of the oldest wiring in the Southern Suburbs. A lot of our Wynberg work is bringing older installations up to standard so they pass a COC and handle modern loads safely.",
        "jobs": [
            "Rewiring and DB upgrades in older cottages and semis",
            "COC inspections and the repairs needed to pass",
            "Fault finding on circuits that trip in wet weather",
            "Shop and small business electrical work on Main Road",
            "Geyser repairs and timers",
        ],
        "nearby": ["plumstead", "kenwyn", "kenilworth", "constantia"],
    },
    {
        "slug": "plumstead", "name": "Plumstead", "region": "Southern Suburbs",
        "intro": "Plumstead is mostly family homes, many with additions built over the years. That often means circuits that were extended without a proper plan, so we see plenty of overloaded plugs, tripping breakers and DB boards that are full.",
        "jobs": [
            "Sorting out overloaded circuits after home extensions",
            "DB board replacements and extra circuits",
            "Single-phase COCs for house sales",
            "Pool pump, gate motor and garage wiring",
            "Solar and inverter installations",
        ],
        "nearby": ["wynberg", "diep-river", "kenwyn", "bergvliet"],
    },
    {
        "slug": "rondebosch", "name": "Rondebosch", "region": "Southern Suburbs",
        "intro": "Rondebosch has a lot of rental property near UCT, alongside older family homes. Landlords and agents use us for COCs between tenants, and homeowners call us for upgrades and faults in houses that are often decades old.",
        "jobs": [
            "COCs for landlords, agents and student rentals",
            "Fixing faults reported by tenants, quickly",
            "Prepaid meter and sub-meter wiring",
            "DB board upgrades in older homes",
            "Security lighting and extra plug points",
        ],
        "nearby": ["claremont", "newlands", "kenilworth", "kenwyn"],
    },
    {
        "slug": "newlands", "name": "Newlands", "region": "Southern Suburbs",
        "intro": "Newlands is leafy and gets more rain than most of Cape Town, and outdoor wiring, garden lights and pool equipment take strain in the wet months. Many homes here are older and larger, so DB upgrades and backup power are common jobs.",
        "jobs": [
            "Outdoor and garden lighting that trips when it rains",
            "Pool pump and borehole pump wiring",
            "DB board upgrades in larger older homes",
            "Inverter and battery backup systems",
            "COCs for property sales",
        ],
        "nearby": ["claremont", "rondebosch", "constantia", "kenilworth"],
    },
    {
        "slug": "constantia", "name": "Constantia", "region": "Southern Suburbs",
        "intro": "Constantia properties tend to be bigger, with long cable runs to cottages, gates and pool houses. That's where we spend most of our time here: gate motors, pumps, outbuildings, and solar and backup systems sized for a large home.",
        "jobs": [
            "Solar and hybrid inverter installations",
            "Gate motor, pool pump and borehole wiring",
            "Supplies to cottages, studios and outbuildings",
            "Fault finding on long underground cable runs",
            "EV charger installations",
        ],
        "nearby": ["tokai", "bergvliet", "wynberg", "newlands"],
    },
    {
        "slug": "tokai", "name": "Tokai", "region": "Southern Suburbs",
        "intro": "Tokai is mainly family homes, many with pools, gate motors and garden lighting. These are the circuits that give trouble first, especially after a storm or a power surge when the electricity comes back on.",
        "jobs": [
            "Surge protection for the DB board",
            "Pool pump, gate motor and garden lighting faults",
            "Solar and inverter installations",
            "Single-phase COCs for house sales",
            "Geyser repairs and timers",
        ],
        "nearby": ["bergvliet", "constantia", "diep-river", "retreat"],
    },
    {
        "slug": "bergvliet", "name": "Bergvliet", "region": "Southern Suburbs",
        "intro": "Bergvliet is quiet and suburban, and a lot of its homes are now 40 to 60 years old. Original wiring and DB boards of that age often lack proper earth leakage protection, which is one of the first things we check.",
        "jobs": [
            "Earth leakage and DB board upgrades",
            "COCs for selling an older home",
            "Rewiring individual rooms during renovations",
            "Inverter backup installations",
            "Outdoor plugs and lighting",
        ],
        "nearby": ["tokai", "diep-river", "plumstead", "constantia"],
    },
    {
        "slug": "diep-river", "name": "Diep River", "region": "Southern Suburbs",
        "intro": "Diep River sits between Plumstead and Bergvliet, with family homes and small businesses along Main Road. It's a short trip from our Kenwyn base, so same-day call-outs are usually possible.",
        "jobs": [
            "Fault finding and tripping breakers",
            "Electrical work for shops and workshops",
            "DB board replacements",
            "Single-phase COCs",
            "Extra circuits for workshops and garages",
        ],
        "nearby": ["plumstead", "bergvliet", "retreat", "wynberg"],
    },
    {
        "slug": "retreat", "name": "Retreat", "region": "Southern Suburbs",
        "intro": "We're close by in Kenwyn, so Retreat is quick for us to reach. Most calls here are for faults that need sorting the same day, like no power to part of the house or a breaker that won't reset, plus COCs and DB board upgrades.",
        "jobs": [
            "Emergency fault finding and repairs",
            "DB board replacements",
            "Single-phase COCs for sales and rentals",
            "Geyser element and thermostat replacements",
            "Prepaid meter wiring",
        ],
        "nearby": ["diep-river", "tokai", "plumstead", "kenwyn"],
    },
    {
        "slug": "table-view", "name": "Table View", "region": "West Coast",
        "intro": "Table View's sea air is hard on outdoor electrical fittings. Plugs, lights and gate motor wiring corrode faster near the coast, which causes trips and faults. We cover Table View and the rest of the Blouberg area for both repairs and new installations.",
        "jobs": [
            "Replacing corroded outdoor plugs, lights and isolators",
            "Fault finding when the earth leakage trips",
            "Solar and inverter installations",
            "Single-phase COCs for house sales",
            "EV charger installations",
        ],
        "nearby": [],
        "response": "far",
    },
    {
        "slug": "bellville", "name": "Bellville", "region": "Northern Suburbs",
        "intro": "Bellville mixes the busy business areas around Tyger Valley and the Bellville CBD with established family homes. We do maintenance and fault work for offices and shops, and home electrical work for Bellville households.",
        "jobs": [
            "Electrical maintenance for offices, shops and medical rooms",
            "DB board upgrades in established homes",
            "COCs for property sales and rentals",
            "Inverter and battery backup for homes and small businesses",
            "Tracing faults that keep tripping the power",
        ],
        "nearby": ["durbanville", "goodwood", "brackenfell", "kuils-river"],
        "response": "far",
    },
    {
        "slug": "durbanville", "name": "Durbanville", "region": "Northern Suburbs",
        "intro": "Durbanville has everything from older homes near the village to newer estates further out, and many bigger properties with pools, gate motors and garden lighting. Solar and backup power are some of the most common jobs we do here.",
        "jobs": [
            "Solar and hybrid inverter installations",
            "EV charger installations",
            "Pool pump, gate motor and garden lighting wiring",
            "Single-phase COCs for house sales",
            "DB board upgrades and surge protection",
        ],
        "nearby": ["bellville", "brackenfell", "kuils-river", "goodwood"],
        "response": "far",
    },
    {
        "slug": "brackenfell", "name": "Brackenfell", "region": "Northern Suburbs",
        "intro": "Brackenfell is mainly family homes, many extended over the years with extra rooms, flats and garages. Extensions like these often leave circuits overloaded or a DB board with no space left, which is where we come in.",
        "jobs": [
            "Sorting out overloaded circuits after extensions",
            "DB board replacements with room to grow",
            "Supplies to granny flats and garages",
            "Single-phase COCs",
            "Inverter and solar installations",
        ],
        "nearby": ["kuils-river", "durbanville", "bellville", "goodwood"],
        "response": "far",
    },
    {
        "slug": "goodwood", "name": "Goodwood", "region": "Northern Suburbs",
        "intro": "Goodwood is one of the older suburbs on this side of the city, with plenty of homes whose original wiring and DB boards are now many decades old. Bringing these up to standard, and passing a COC for a sale, is a lot of what we do here.",
        "jobs": [
            "COC inspections and the repairs needed to pass",
            "Rewiring and DB upgrades in older homes",
            "Adding earth leakage protection",
            "Fault finding and tripping breakers",
            "Extra plugs and dedicated appliance circuits",
        ],
        "nearby": ["bellville", "durbanville", "brackenfell", "kuils-river"],
        "response": "far",
    },
    {
        "slug": "kuils-river", "name": "Kuils River", "region": "Northern Suburbs",
        "intro": "Kuils River has a mix of established homes and newer developments. Whether it's an older house that needs a COC to sell or a newer home that needs backup power, we cover Kuils River for repairs and new installations.",
        "jobs": [
            "Single-phase COCs for sales and rentals",
            "Inverter and battery backup installations",
            "DB board upgrades",
            "Fault finding and repairs",
            "Outdoor lighting and gate motor wiring",
        ],
        "nearby": ["brackenfell", "bellville", "durbanville", "goodwood"],
        "response": "far",
    },
]

COMMON_SERVICES = [
    ("Fault finding", "Tripping breakers, dead plugs, burning smells. We trace the cause and fix it properly."),
    ("DB board upgrades", "Old boards replaced with modern breakers and earth leakage protection."),
    ("Certificates of Compliance", "Single-phase COCs for sales and rentals, done and signed off by us."),
    ("Solar & backup power", "Inverters, batteries and solar panels, installed and certified."),
    ("EV chargers", "Home EV charger installs on a dedicated, protected circuit."),
    ("New circuits & lighting", "Plugs, lights, stoves, geysers and outdoor wiring."),
]


def page_style():
    with open("locations.html", encoding="utf-8") as f:
        src = f.read()
    m = re.search(r"<style>(.*?)</style>", src, re.S)
    base = m.group(1) if m else ""
    extra = """
  .area-hero{padding:80px 24px 56px;text-align:center;}
  .area-hero h1{font-size:clamp(2rem,5vw,3.2rem);line-height:1.1;margin:10px 0 18px;}
  .area-hero h1 em{font-style:normal;color:var(--amber);}
  .area-hero p.lead{color:var(--cream-dim);max-width:62ch;margin:0 auto 28px;font-size:1.08rem;}
  .crumbs{font-size:.82rem;color:var(--cream-dim);margin-bottom:18px;}
  .crumbs a{color:var(--copper-light);}
  .area-body{padding:56px 24px;}
  .area-grid{display:grid;grid-template-columns:1.3fr 1fr;gap:32px;align-items:start;}
  @media (max-width:860px){.area-grid{grid-template-columns:1fr;}}
  .area-card{background:var(--charcoal);border:1px solid var(--line);border-radius:4px;padding:28px;}
  .area-card h2{font-size:1.25rem;margin-bottom:14px;}
  .area-card p{color:var(--cream-dim);margin-bottom:14px;}
  .tick-list li{color:var(--cream-dim);padding-left:26px;position:relative;margin-bottom:10px;}
  .tick-list li::before{content:"\\2713";position:absolute;left:0;color:var(--amber);font-weight:700;}
  .rate-row{display:flex;justify-content:space-between;gap:12px;border-bottom:1px solid var(--line);padding:10px 0;color:var(--cream-dim);}
  .rate-row b{color:var(--cream);font-family:'Oswald',sans-serif;font-weight:500;}
  .svc-grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(220px,1fr));gap:16px;margin-top:8px;}
  .svc{background:var(--charcoal);border:1px solid var(--line);border-radius:4px;padding:20px;}
  .svc h3{font-size:.95rem;margin-bottom:8px;color:var(--cream);}
  .svc p{color:var(--cream-dim);font-size:.92rem;}
  .faq-item{border-bottom:1px solid var(--line);padding:16px 0;}
  .faq-item h3{font-size:1rem;text-transform:none;letter-spacing:0;margin-bottom:8px;}
  .faq-item p{color:var(--cream-dim);}
  .nearby{display:flex;flex-wrap:wrap;gap:10px;margin-top:10px;}
  .nearby a{border:1px solid var(--line);padding:8px 14px;border-radius:2px;color:var(--cream);font-size:.9rem;}
  .nearby a:hover{border-color:var(--copper-light);color:var(--copper-light);}
  .section-title{font-size:1.4rem;margin-bottom:18px;}
"""
    return base + extra


def wa_svg():
    with open("locations.html", encoding="utf-8") as f:
        src = f.read()
    m = re.search(r'<a class="wa-float".*?(<svg.*?</svg>)', src, re.S)
    return m.group(1) if m else ""


def header_html():
    links = [
        ("../index.html#services", "Services"), ("../coc.html", "COC"), ("../solar.html", "Solar"),
        ("../pricing.html", "Pricing"), ("../locations.html", "Areas"), ("../blog/index.html", "Blog"),
    ]
    items = "\n".join(f'      <li><a class="nav-link" href="{h}">{t}</a></li>' for h, t in links)
    return f"""<header>
  <nav class="nav">
    <a class="brand" href="../index.html">
      <svg viewBox="0 0 64 64" xmlns="http://www.w3.org/2000/svg" aria-hidden="true">
        <defs><linearGradient id="logoGrad" x1="0" y1="0" x2="1" y2="1"><stop offset="0%" stop-color="#F2A93B"/><stop offset="100%" stop-color="#B87333"/></linearGradient></defs>
        <circle cx="32" cy="32" r="31" fill="#201D1A" stroke="url(#logoGrad)" stroke-width="2"/>
        <path d="M35 12 L20 34 H29 L26 52 L45 26 H35 Z" fill="url(#logoGrad)"/>
      </svg>
      <span class="logo-word">ADIE'S <span>ELECTRICAL</span></span>
    </a>
    <button class="nav-toggle" id="navToggle" aria-label="Toggle menu">&#9776;</button>
    <ul class="nav-links" id="navLinks">
{items}
      <li><a class="nav-cta" href="tel:{PHONE_TEL}">Call {PHONE_DISPLAY}</a></li>
    </ul>
  </nav>
</header>"""


def build_page(a, by_slug):
    name = html.escape(a["name"])
    url = f"{SITE}/{OUT_DIR}/{a['slug']}.html"
    title = f"Electrician in {a['name']}, Cape Town | Adie's Electrical"
    desc = (f"Licensed electrician in {a['name']}: fault finding, DB board upgrades, COCs, "
            f"solar and EV chargers. No call-out fee if we do the work. Call {PHONE_DISPLAY}.")
    wa_text = f"Hi Adie, I need an electrician in {a['name']}"
    wa_link = f"https://wa.me/{WA}?text=" + re.sub(r" ", "%20", wa_text)

    faqs = [
        (f"Do you charge a call-out fee in {a['name']}?",
         f"No call-out fee if we do the work. Our weekday rate is R710 an hour, R899 after hours and on Saturdays, and R1,215 on Sundays and public holidays."),
        (f"Can you issue a COC for my {a['name']} property?",
         "Yes. Single-phase COCs are done and signed off by us as a registered electrical contractor (WC 04400) with a registered single-phase tester (ETSP 05047), from R1,500. Three-phase COCs are arranged through a registered partner."),
        (f"How quickly can you get to {a['name']}?",
         (f"We cover {a['name']} from our Kenwyn base, usually the same day or the next day depending on the job. "
          f"WhatsApp or call {PHONE_DISPLAY} and we'll give you a time.")
         if a.get("response") == "far" else
         f"We're based in Kenwyn and offer same-day response on most call-outs. WhatsApp or call {PHONE_DISPLAY} and we'll give you a time."),
    ]

    jobs = "\n".join(f"          <li>{html.escape(j)}</li>" for j in a["jobs"])
    svcs = "\n".join(
        f'      <div class="svc"><h3>{html.escape(t)}</h3><p>{html.escape(d)}</p></div>' for t, d in COMMON_SERVICES)
    faq_html = "\n".join(
        f'      <div class="faq-item"><h3>{html.escape(q)}</h3><p>{html.escape(ans)}</p></div>' for q, ans in faqs)
    nearby = "\n".join(
        f'      <a href="{s}.html">Electrician in {html.escape(by_slug[s]["name"])}</a>'
        for s in a["nearby"] if s in by_slug)

    schema = {
        "@context": "https://schema.org",
        "@graph": [
            {
                "@type": "Electrician",
                "@id": f"{SITE}/#business",
                "name": "Adie's Electrical Solutions",
                "url": f"{SITE}/",
                "telephone": PHONE_TEL,
                "email": "info@adieselectrical.co.za",
                "image": f"{SITE}/images/work-4.jpg",
                "priceRange": "R710-R1215 per hour",
                "address": {"@type": "PostalAddress", "streetAddress": "22 Holderness Rd",
                            "addressLocality": "Kenwyn, Cape Town", "postalCode": "7779",
                            "addressRegion": "Western Cape", "addressCountry": "ZA"},
                "areaServed": {"@type": "Place", "name": f"{a['name']}, Cape Town"},
            },
            {
                "@type": "BreadcrumbList",
                "itemListElement": [
                    {"@type": "ListItem", "position": 1, "name": "Home", "item": f"{SITE}/"},
                    {"@type": "ListItem", "position": 2, "name": "Areas", "item": f"{SITE}/locations.html"},
                    {"@type": "ListItem", "position": 3, "name": a["name"], "item": url},
                ],
            },
            {
                "@type": "FAQPage",
                "mainEntity": [{"@type": "Question", "name": q,
                                "acceptedAnswer": {"@type": "Answer", "text": ans}} for q, ans in faqs],
            },
        ],
    }

    return f"""<!DOCTYPE html>
<html lang="en-za">
<head>
<!-- Google tag (gtag.js) -->
<script async src="https://www.googletagmanager.com/gtag/js?id=G-Z69GM551P2"></script>
<script>
  window.dataLayer = window.dataLayer || [];
  function gtag(){{dataLayer.push(arguments);}}
  gtag('js', new Date());
  gtag('config', 'G-Z69GM551P2');
  gtag('config', 'AW-18566313234');
</script>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<link rel="canonical" href="{url}">
<title>{html.escape(title)}</title>
<meta name="description" content="{html.escape(desc)}">
<meta property="og:title" content="{html.escape(title)}">
<meta property="og:description" content="{html.escape(desc)}">
<meta property="og:url" content="{url}">
<meta property="og:type" content="website">
<meta property="og:image" content="{SITE}/images/work-4.jpg">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Oswald:wght@400;500;600;700&family=Karla:wght@400;500;600;700&display=swap" rel="stylesheet">
<script type="application/ld+json">
{json.dumps(schema, indent=1, ensure_ascii=False)}
</script>
<style>{page_style()}</style>
</head>
<body>

{header_html()}

<section class="area-hero">
  <div class="wrap">
    <div class="crumbs"><a href="../index.html">Home</a> &rsaquo; <a href="../locations.html">Areas</a> &rsaquo; {name}</div>
    <div class="eyebrow" style="justify-content:center;">{html.escape(a['region'])} &middot; Cape Town</div>
    <h1>Electrician in <em>{name}</em></h1>
    <p class="lead">{html.escape(a['intro'])}</p>
    <div class="hero-ctas" style="justify-content:center;">
      <a class="btn btn-primary" href="tel:{PHONE_TEL}">Call {PHONE_DISPLAY}</a>
      <a class="btn btn-ghost" href="{wa_link}" target="_blank" rel="noopener">WhatsApp Us</a>
    </div>
  </div>
</section>

<section class="area-body">
  <div class="wrap area-grid">
    <div class="area-card">
      <h2>What we do most in {name}</h2>
      <ul class="tick-list">
{jobs}
      </ul>
      <p style="margin-top:18px;">Licensed electrician and registered electrical contractor (WC 04400). Every job is tested before we leave, and you'll get a COC where the work needs one.</p>
    </div>
    <div class="area-card">
      <h2>Rates</h2>
      <div class="rate-row"><span>Weekdays</span><b>R710/hr</b></div>
      <div class="rate-row"><span>After hours &amp; Saturdays</span><b>R899/hr</b></div>
      <div class="rate-row"><span>Sundays &amp; public holidays</span><b>R1,215/hr</b></div>
      <div class="rate-row"><span>Single-phase COC</span><b>from R1,500</b></div>
      <p style="margin-top:14px;">No call-out fee if we do the work. <a href="../pricing.html" style="color:var(--copper-light);">Full pricing</a></p>
    </div>
  </div>
</section>

<section class="area-body" style="padding-top:0;">
  <div class="wrap">
    <h2 class="section-title">Electrical services in {name}</h2>
    <div class="svc-grid">
{svcs}
    </div>
  </div>
</section>

<section class="area-body" style="padding-top:0;">
  <div class="wrap">
    <h2 class="section-title">{name} electrician FAQs</h2>
{faq_html}
  </div>
</section>

<section class="area-body" style="padding-top:0;">
  <div class="wrap">
    <h2 class="section-title">Nearby areas we cover</h2>
    <div class="nearby">
{nearby}
      <a href="../locations.html">All areas</a>
    </div>
  </div>
</section>

<section class="booking">
  <div class="wrap" style="grid-template-columns:1fr;text-align:center;">
    <div>
      <div class="eyebrow" style="justify-content:center;">{name}</div>
      <h2>Need an electrician in {name}?</h2>
      <p style="color:var(--cream-dim);margin:14px auto 30px;max-width:56ch;">Call or WhatsApp for the fastest response. After-hours calls are taken until 22:00 every day.</p>
      <div class="hero-ctas" style="justify-content:center;">
        <a class="btn btn-primary" href="tel:{PHONE_TEL}">Call {PHONE_DISPLAY}</a>
        <a class="btn btn-ghost" href="{wa_link}" target="_blank" rel="noopener">WhatsApp Us</a>
      </div>
    </div>
  </div>
</section>

<footer>
  <div class="footer-wrap">
    <p>&copy; <span id="year"></span> Adie's Electrical Solutions, Cape Town.</p>
    <p>{PHONE_DISPLAY} &middot; info@adieselectrical.co.za</p>
    <p><a href="../privacy-policy.html">Privacy Policy</a></p>
  </div>
</footer>

<a class="wa-float" href="{wa_link}" target="_blank" rel="noopener" aria-label="Chat on WhatsApp">
  {wa_svg()}
</a>

<script>
  document.getElementById('year').textContent = new Date().getFullYear();
  var t=document.getElementById('navToggle'), l=document.getElementById('navLinks');
  if(t&&l){{ t.addEventListener('click',function(){{l.classList.toggle('open');}}); }}
</script>
<script>
/* Google Ads conversion tracking: call + WhatsApp clicks */
(function(){{
  var AW='AW-18566313234';
  var CALL=AW+'/ID49CIarl7kdEJLqjZVF', WA=AW+'/L5ouCImrl7kdEJLqjZVF';
  document.addEventListener('click',function(e){{
    var a=e.target&&e.target.closest?e.target.closest('a[href]'):null; if(!a||typeof gtag!=='function') return;
    var h=(a.getAttribute('href')||'').toLowerCase();
    if(h.indexOf('tel:')===0){{ gtag('event','conversion',{{'send_to':CALL,'transport_type':'beacon'}}); }}
    else if(/wa\\.me|api\\.whatsapp\\.com|whatsapp:\\/\\//.test(h)){{ gtag('event','conversion',{{'send_to':WA,'transport_type':'beacon'}}); }}
  }},true);
}})();
</script>
</body>
</html>
"""


def main():
    os.makedirs(OUT_DIR, exist_ok=True)
    by_slug = {a["slug"]: a for a in AREAS}
    for a in AREAS:
        path = os.path.join(OUT_DIR, f"{a['slug']}.html")
        with open(path, "w", encoding="utf-8") as f:
            f.write(build_page(a, by_slug))
        print("wrote", path)


if __name__ == "__main__":
    main()
