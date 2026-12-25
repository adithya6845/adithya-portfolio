#!/usr/bin/env python3
"""Editorial pass applied to generated pages after the DOM hooks are in place.

Every entry targets an element by CSS selector plus an optional match index, so
the copy stays decoupled from the captured markup's exact byte layout. If a
selector or index stops matching, `apply_copy` raises and the build fails rather
than shipping a page with stale text.

Voice: concrete and specific, numbers where they exist, no filler. Facts come
from the live site (2026-12 capture) and Adithya's resume (2026-12).
"""

from __future__ import annotations

from bs4 import BeautifulSoup, Tag


def _t(sel: str, text: str, index: int = 0) -> dict:
    return {"sel": sel, "index": index, "text": text}


def _h(sel: str, html: str, index: int = 0) -> dict:
    return {"sel": sel, "index": index, "html": html}


# ---------------------------------------------------------------------------
# Project copy (shared between home cards and case-study pages)
# ---------------------------------------------------------------------------

PROJECTS: dict[str, dict[str, str]] = {
    "vyapaar-ai": {
        "tagline": "Agentic AI business assistant for Indian SMEs — voice, web, mobile and WhatsApp.",
        "problem": "A kirana owner runs the business from a notebook, a WhatsApp inbox and memory. Sales, udhaar, stock and supplier deals live in different places, a finance team is out of reach, and accounting software only records what already happened — it never picks up the phone and collects.",
        "built": "One assistant across three surfaces: a voice-enabled hardware box on the counter, a web and mobile app, and a WhatsApp number. Sales, stock, pricing, suppliers, expenses and collections sit in one place, and specialised agents turn that data into owner-approved actions — Meera calls overdue customers, Aarav negotiates with suppliers, Kavya answers questions about margins.",
        "card_result": "Pricing moves worth +8.3% profit, a growth scenario modelled at +₹4.18 Cr, ₹78.6L saved with suppliers and 92% of receivables recovered — on calls in Hindi, English, Kannada, Tamil and Hinglish.",
        "challenges": "Getting code-mixed Hinglish voice commands to trigger the right tool call, putting a confirmation step in front of anything that moves money — a call, a purchase order — and keeping forecasts and what-if scenarios fast enough to feel instant.",
        "outcome": "A live AI CFO that talks to owners, customers and suppliers in their own language — with the recovered receivables to show for it: 92% collected, ₹78.6L saved with suppliers and +8.3% profit from pricing.",
    },
    "ar-bites": {
        "tagline": "WebAR restaurant menu — a life-size 3D dish on your table, straight from a QR code.",
        "problem": "A printed menu can describe a dish, but it can't show how big the bowl is or how the food will look on the table in front of you. Diners guess, and restaurants have no answer to the only question that matters at the table: what will actually arrive? Nobody wants to install an app to find out.",
        "built": "Scan the QR on the table and the menu opens in the phone browser. Pick a dish and a life-size, interactive 3D model is placed on the real table, tracked to the camera — rotate it, zoom in, see the portion before you commit. Menu, AR view and cart stay in one flow, with nothing to install.",
        "card_result": "Live at ar-menu-9b95.vercel.app: 13+ AR dishes, a working cart and a 4.8 guest rating — running on ARCore and ARKit phones with zero installs.",
        "challenges": "Keeping a 3D experience light enough for mid-range phones: compressing GLB models, falling back to a plain 3D preview where WebXR isn't available, and keeping cart and customisation state in sync between the AR viewer and the 2D menu.",
        "outcome": "A live, install-free WebAR menu at ar-menu-9b95.vercel.app — 13+ dishes, a cart and a 4.8 guest rating, from a single QR scan at the table.",
    },
    "synthetic-sentinel": {
        "tagline": "AI surveillance mission control — cameras that watch your zones and answer threat queries in plain English.",
        "problem": "CCTV records everything and understands nothing. A guard still has to watch a wall of feeds to catch one person crossing a line at 2 a.m., and afterwards nobody can ask the footage what happened. A small office needs cameras that recognise people and vehicles, notice when someone lingers, and can be redirected by anyone on the team.",
        "built": "A mission-control dashboard for live cameras. YOLOv8 tracks people and vehicles on every frame, operators draw security zones straight onto the video, and intrusion and loitering alerts fire in real time. On top sits a Llama 3.3 intent engine: type “monitor vehicles only” or “ignore people after 10 pm” and the watch reconfigures itself.",
        "card_result": "One live view with detection boxes, zones and a threat log stored in SQLite — say “monitor vehicles only” and the watch reconfigures in under a second.",
        "challenges": "Keeping detection fast enough for a smooth live feed while streaming annotated frames to the browser, evaluating zone hits and dwell timers without dropping frames, and constraining the LLM to return valid monitoring config instead of free text.",
        "outcome": "A working AI camera operator: it watches, alerts, remembers every event in SQLite, and does what it is told in plain English.",
    },
    "meditwin": {
        "tagline": "AI digital twin that simulates patient health over time and flags drug-drug interactions.",
        "problem": "Heart disease and diabetes build quietly over years, and a ten-minute check-up rarely shows a patient how everyday habits shape the next decade. Clinicians have the numbers but no simple way to show what changing today would actually do — or whether a new prescription conflicts with what the patient already takes.",
        "built": "A patient digital twin that projects health metrics forward from today's vitals and lifestyle, checks every medication combination for drug-drug interactions, and turns both into a personalised treatment plan. Flask and PostgreSQL sit underneath; move the sliders for steps, salt, sleep or smoking and the risk curve redraws live.",
        "card_result": "",
        "challenges": "Making predictions feel instant while the sliders move, explaining a model's output in language a patient can act on, and structuring the Flask API so the models can be retrained without rewriting the front end.",
        "outcome": "A digital-twin dashboard that turns “what if I changed this?” into a visible risk curve, a flagged interaction list and a short, actionable plan.",
    },
    "predictive-traffic-density": {
        "tagline": "LSTM forecasting of live traffic congestion on a real-time Bengaluru map.",
        "problem": "Traffic data is recorded, but drivers see it too late. A map that shows congestion as it is now doesn't help anyone decide whether to leave — people need to know how bad the road will be 15 to 30 minutes from now.",
        "built": "An LSTM time-series model trained on historical road-sensor readings learns each road's daily and weekly rhythm. An async FastAPI backend serves next-30-minute forecasts, Firebase ingests the live sensor readings, and a React and Leaflet.js dashboard paints every segment green, amber or red before the jam forms.",
        "card_result": "",
        "challenges": "Handling noisy, missing sensor readings, keeping inference fast enough for a live map, and shaping sequences that capture both rush-hour spikes and quiet weekends.",
        "outcome": "A deployed dashboard at ptds-jade.vercel.app that shows not just where traffic is — but where it is about to be.",
    },
    "ar-healthcare-training": {
        "tagline": "AR first-aid and CPR training simulator — guided hand placement, depth and rhythm in 3D.",
        "problem": "Most people have never done a chest compression, and a classroom video doesn't prepare you for the moment. You learn CPR by doing the steps on something — with the guidance right where you are looking.",
        "built": "Point your phone at a mannequin and the app overlays a 3D heart, hand placement, compression depth and rhythm, walking you through all six steps. Built in Unity with Vuforia image-target tracking, models from Blender, and a C# state machine driving timers and feedback. Runs on ARCore and ARKit phones.",
        "card_result": "",
        "challenges": "Keeping AR tracking stable on a flat mannequin, keeping the 3D heart and hand models light enough for phones, and designing feedback that teaches correct rhythm without overwhelming a first-time learner.",
        "outcome": "A working AR training tool that lets anyone rehearse life-saving CPR, guided by 3D visuals, before they ever have to do it for real.",
    },
    "phishing-email-classifier": {
        "tagline": "An NLP security filter that judges an email by its wording and links, not just its sender.",
        "problem": "Phishing is still the easiest way into a company. The dangerous emails are the convincing ones — a slightly wrong domain, an urgent deadline, a familiar invoice — and busy people and keyword filters fall for them every day.",
        "built": "A screening layer that reads an email the way an analyst would: who really sent it, whether SPF, DKIM and DMARC pass, which links it pushes you to, and how it pressures you. Raw MIME is parsed into text and URL features, classified by a scikit-learn model trained on labelled phishing and legitimate email, and evaluated on a held-out split. Each verdict is explained from the feature weights behind it.",
        "card_result": "",
        "challenges": "Catching subtle social-engineering language without flagging real business email, keeping recall high on lookalike domains, and making the verdict explainable enough for a security team to act on quickly.",
        "outcome": "An explainable phishing filter that shows its work — verdict, confidence and exactly which red flags triggered it.",
    },
    "voice-authentication": {
        "tagline": "Passwordless sign-in that verifies who you are from the sound of your voice.",
        "problem": "Passwords get forgotten, reused and phished. Your voice is something you already carry everywhere — but using it as a key only works if the system can tell you apart from a recording of you.",
        "built": "Enrol your voice once and every later login is matched against your speaker profile. Audio is cleaned, converted into MFCCs and mel-spectrograms, and compared by cosine similarity; wrong speakers and replayed recordings are rejected, and every attempt is written to an audit log with its score and device.",
        "card_result": "",
        "challenges": "Keeping verification reliable across different microphones, background noise and natural variation in a person's voice, while still rejecting recordings that try to impersonate an enrolled user.",
        "outcome": "A working passwordless voice login with speaker verification, replay protection and a full audit trail.",
    },
    "employee-inventory": {
        "tagline": "Asset tracking that remembers who has which laptop, when it is due and what came back damaged.",
        "problem": "Laptops, monitors and phones disappear in companies not because they are stolen, but because nobody knows who has what. Assignments live in spreadsheets, returns are forgotten, and damage has no proof.",
        "built": "An internal asset operations platform that follows every device through its whole life — assigned, reassigned, returned, damaged, in repair. Every change is written as an event, so history is never overwritten; damage reports carry photo evidence, role-based access separates admins, managers and staff, and overdue returns are called out on one dashboard.",
        "card_result": "",
        "challenges": "Modelling an asset lifecycle that stays accurate across reassignment, returns and damage without overwriting history, and keeping the interface fast as the register grows.",
        "outcome": "A deployable asset-management platform — live on Vercel — where every device has an owner and an audit trail.",
    },
}


def _project_page_copy(slug: str) -> list[dict]:
    p = PROJECTS[slug]
    return [
        _t("article h1 + p", p["tagline"]),
        _t("article section:nth-of-type(1) p", p["problem"]),
        _t("article section:nth-of-type(2) p", p["built"]),
        _t("article section:nth-of-type(5) p", p["challenges"]),
        _t("article section:nth-of-type(6) p", p["outcome"]),
    ]


PROJECT_COPY: dict[str, list[dict]] = {slug: _project_page_copy(slug) for slug in PROJECTS}


# ---------------------------------------------------------------------------
# Home page copy
# ---------------------------------------------------------------------------

HOME_COPY: list[dict] = [
    # Hero
    _t(
        "section p.text-stone-700",
        "I'm a CSE (AI & ML) undergraduate at AMC Engineering College, Bengaluru, graduating in 2028, and a Web Development Intern at Vayu Aarambh Innovations (remote) in 2026. I build AI and AR/VR products people can open and use — Vyapaar AI, AR Bites, Synthetic Sentinel, MediTwin and TrafficIQ. A 13× hackathon winner this season, five of them first places.",
    ),
    # Projects section
    _t(
        "#projects .section-heading p",
        "Nine builds, each one answering a problem I could point at: a voice-first assistant for small shops, a life-size dish on your table, cameras steered in plain English, a patient digital twin, a 30-minute traffic forecast for Bengaluru and an AR CPR trainer. Every screen in these images is the real product.",
    ),
    # About section
    _t(
        "#about .section-heading p",
        "CSE (AI & ML) undergraduate in Bengaluru. I build AI you can point at — a dish on the table, a camera guarding a zone, a forecast before the jam.",
    ),
    _t(
        ".about-note p",
        "I'm a CSE (AI & ML) undergraduate at AMC Engineering College, Bengaluru, graduating in 2028. I started with models, then realised the model is never the product. The product is the dish a diner places on the table, the camera a guard can question, the curve a patient reads and understands.",
        index=0,
    ),
    _t(
        ".about-note p",
        "In 2026 I worked as a Web Development Intern at Vayu Aarambh Innovations (remote), shipping production features with a full-time team: React front ends, Node.js APIs, database design and third-party integrations, from UI down to schema.",
        index=1,
    ),
    _t(
        ".about-note p",
        "I build AI and AR/VR systems end to end: AR Bites puts life-size dishes on restaurant tables, Synthetic Sentinel turns YOLOv8 into surveillance you can steer in plain English, Vyapaar AI gives small shops a voice-first business assistant, MediTwin simulates patient health and flags drug interactions, and TrafficIQ forecasts Bengaluru's congestion 30 minutes out. A phishing classifier, a voice login and an AR CPR trainer round out the set.",
        index=2,
    ),
    _t(
        ".about-note p",
        "I take these builds to hackathons and came home with thirteen wins in one season — five first places, including Tech Avishkar 3.0 and Build Bengaluru 2.0, plus a Top 5 finish at the Databricks Campus Hackathon. I'm looking for internships where I can keep building AI and AR/VR products.",
        index=3,
    ),
    _t(
        ".timeline-card p",
        "Specialising in AI & ML with a focus on computer vision, AR/VR and applied full-stack engineering.",
        index=0,
    ),
    _t(
        ".timeline-card p",
        "Five first places, six seconds and two thirds in one season, including Tech Avishkar 3.0 and Build Bengaluru 2.0 — plus a Databricks Top 5.",
        index=1,
    ),
    _t(
        ".timeline-card p",
        "Remote, Jan–May 2026. Shipped production features across the stack: React front ends, Node.js APIs, database design and third-party integrations.",
        index=2,
    ),
    _t(
        ".timeline-card p",
        "Vyapaar AI, AR Bites, Synthetic Sentinel, MediTwin and TrafficIQ — products taken from idea to working demo.",
        index=3,
    ),
    # Experience section
    _t(
        "#experience .section-heading p",
        "One internship, thirteen hackathon wins and a degree in progress — the receipts behind the projects above.",
    ),
    _t(
        "#experience-list .experience-card li span:last-child",
        "Built and shipped complete full-stack web features on schedule in an agile, Git-based team workflow.",
        index=0,
    ),
    _t(
        "#experience-list .experience-card li span:last-child",
        "Developed reusable, responsive front-end components wired to backend APIs, and deployed features to production.",
        index=1,
    ),
    _t(
        "#experience-list .experience-card li span:last-child",
        "Won across agentic AI, healthcare, AR and security tracks: five first places, six second places, two third places and a Top 5 at the Databricks Campus Hackathon.",
        index=2,
    ),
    _t(
        "#experience-list .experience-card li span:last-child",
        "First place at Build Bengaluru 2.0 (₹25,000) and Virtuovation 2.0 (₹20,000). Finalist at the Databricks Campus Hackathon (BMSCE).",
        index=3,
    ),
    _t(
        "#experience-list .experience-card li span:last-child",
        "Third-year student specialising in artificial intelligence and machine learning, focused on computer vision, AR/VR and full-stack engineering.",
        index=4,
    ),
    _t(
        "#experience-list .experience-card li span:last-child",
        "First prize at GenBLAZE 2026, hosted at AMC Engineering College.",
        index=5,
    ),
    _t(
        "#experience-list .experience-card li span:last-child",
        "Science stream, with active membership in the coding club and science club — the first place code stopped being homework.",
        index=6,
    ),
    # Process section
    _t(
        "#how-i-work .section-heading p",
        "How the work actually gets made — build the ugliest working version, measure the model, wire the stack, then put it in front of judges and users.",
    ),
    _t(
        "#how-i-work .process-card p",
        "Every project starts as a working demo, not a slide: a 3D dish on a table, a camera watching a drawn zone. Get the core experience into real hands fast, then polish what people actually notice.",
        index=1,
    ),
    _t(
        "#how-i-work .process-card p",
        "Supervised pipelines with metrics that mean something — precision, recall and the failure cases that never show up in a demo. A model earns its place only after it survives messy real input.",
        index=3,
    ),
    _t(
        "#how-i-work .process-card p",
        "React on the front, FastAPI, Flask or Node.js behind it, REST endpoints in between and MongoDB, MySQL or SQLite underneath. The client stays clean; the state stays honest.",
        index=5,
    ),
    _t(
        "#how-i-work .process-card p",
        "Hackathons are the fastest feedback loop I know: thirteen wins in one season, and judges telling me in four minutes what a month of guessing wouldn't.",
        index=7,
    ),
    # Skills section
    _t(
        "#skills .section-heading p",
        "No percentage bars and no logo wall. Every tool below is tied to a project you can open, with the build it shipped in.",
    ),
    _t(".skill-card p", "Detection, NLP and biometrics, evaluated with real metrics", index=0),
    _t(".skill-card p", "Browser-based AR and 3D with nothing to install", index=1),
    _t(".skill-card p", "From interface to API to database schema", index=2),
    _t(".skill-card p", "The languages and tools that get a build online", index=3),
    # Contact section
    _t(
        ".contact-card p",
        "I'm looking for software, AI and AR/VR internships in Bengaluru, and entry-level engineering roles after I graduate in 2028. Email is the fastest way to reach me — or find me on LinkedIn.",
    ),
    # Contact URL: break at the slash instead of mid-word ("adithya-ku / mar").
    {
        "sel": '.contact-card a[href*="linkedin.com/in"]',
        "index": 0,
        "remove_class": ["break-all", "sm:text-base"],
        "add_class": ["break-words"],
    },
    # Footer
    _t(
        "footer p",
        "© 2026 Adithya Kumar. Hand-crafted in Bengaluru with Vite, Motion & Tailwind CSS.",
    ),
]


# ---------------------------------------------------------------------------
# Home cards (flagships + compact cards) built from PROJECTS
# ---------------------------------------------------------------------------

for _slug, _p in PROJECTS.items():
    _card = f'article[data-slug="{_slug}"]'
    HOME_COPY.append(_t(f"{_card} p.text-stone-600", _p["tagline"]))
    if _p["card_result"]:
        HOME_COPY.append(_t(f"{_card} p.text-stone-700", _p["problem"], index=0))
        HOME_COPY.append(_t(f"{_card} p.text-stone-700", _p["built"], index=1))
        HOME_COPY.append(_t(f"{_card} p.text-stone-700", _p["card_result"], index=2))


# ---------------------------------------------------------------------------
# Apply
# ---------------------------------------------------------------------------


def apply_copy(root: Tag, overrides: list[dict], *, page: str) -> None:
    for item in overrides:
        sel = item["sel"]
        index = item.get("index", 0)
        matches = root.select(sel)
        if index >= len(matches):
            raise RuntimeError(
                f"[{page}] copy override selector matched {len(matches)} elements, "
                f"index {index} missing: {sel!r}"
            )
        el = matches[index]
        for name in item.get("remove_class", []):
            el["class"] = [c for c in (el.get("class") or []) if c != name]
        for name in item.get("add_class", []):
            classes = list(el.get("class") or [])
            if name not in classes:
                classes.append(name)
            el["class"] = classes
        if "text" not in item and "html" not in item:
            continue
        el.clear()
        if "html" in item:
            for node in BeautifulSoup(item["html"], "html.parser").contents:
                el.append(node)
        else:
            el.string = item["text"]
