#!/usr/bin/env python3
"""Editorial pass applied to generated pages after the DOM hooks are in place.

Every entry targets an element by CSS selector plus an optional match index, so
the copy stays decoupled from the captured markup's exact byte layout. If a
selector or index stops matching, `apply_copy` raises and the build fails rather
than shipping a page with stale text.

Voice: first person, concrete, numbers where they exist, no filler. Facts come
from the reference site and Adithya's resume (2026-12).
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
        "tagline": "Voice-first AI CFO for Indian SMEs — three AI agents that collect payments, negotiate with suppliers and answer the owner.",
        "problem": "Small shops in India run on udhaar, WhatsApp reminders and a notebook. A CA is expensive, and accounting software only records what has already happened. Nobody phones the customer who owes money, or pushes back on a supplier's price.",
        "built": "An owner dashboard with a Business Health Score, Pricing Advisor, What-If Growth Simulator and Supplier Intelligence — plus three voice agents that actually dial out: Kavya answers questions about the business, Meera chases overdue udhaar, and Aarav negotiates with suppliers.",
        "card_result": "A live AI CFO: +8.3% profit from pricing moves, a growth scenario at +₹4.18Cr, ₹78.6L in supplier savings and 92% of receivables recovered — speakable in Hindi, Hinglish, English, Kannada or Tamil.",
        "challenges": "Getting code-mixed Hinglish voice commands to trigger the right action, keeping money-moving steps safe (nothing is sent without confirmation), and computing forecasts fast enough that what-if scenarios feel instant.",
        "outcome": "A live AI CFO that talks to owners, customers and suppliers — and brings real money back in: 92% of receivables recovered, ₹78.6L in supplier savings and pricing moves worth +8.3% profit.",
    },
    "ar-bites": {
        "tagline": "WebAR restaurant menu — a life-size 3D dish on your table, straight from a QR code.",
        "problem": "A paper menu can't show how big the biryani is or how a dish will actually look. Diners guess, and restaurants have no way to answer the only question that matters at the table: what will arrive in front of me?",
        "built": "Scan one QR code and the menu opens in the phone browser. Pick a dish and a life-size, interactive 3D model lands on the table, tracked to the camera. Menu, AR view and cart live in one flow — no app install, no detour.",
        "card_result": "Live at ar-menu-9b95.vercel.app: 13+ AR dishes, a cart and a 4.8 guest rating, running on ARCore and ARKit with zero app install.",
        "challenges": "Keeping the 3D experience light on phones: compressing GLB models, degrading gracefully on devices without WebXR, and keeping cart state in sync between the AR viewer and the 2D menu.",
        "outcome": "A live, install-free WebAR menu — ar-menu-9b95.vercel.app — with 13+ AR dishes, a cart and a 4.8 guest rating, running on ARCore and ARKit.",
    },
    "synthetic-sentinel": {
        "tagline": "AI surveillance mission control — cameras that watch your zones and answer threat queries in plain English.",
        "problem": "CCTV records everything and understands nothing. A guard still has to stare at a wall of feeds to catch one person crossing a line at 2 a.m. — and once it is over, nobody can ask the footage what happened.",
        "built": "A mission-control dashboard on top of YOLOv8 person and vehicle detection. Draw a restricted zone in the browser and the camera watches it; a Llama 3.3 intent engine turns a sentence like “monitor vehicles only” into a new watch configuration.",
        "card_result": "One unified threat log for intrusions, suspicious stays and detections, stored in SQLite — say “monitor vehicles only” and the system reconfigures itself.",
        "challenges": "Running detection fast enough for a live feed while streaming to the browser, and turning fuzzy natural-language requests into deterministic, reliable monitoring rules.",
        "outcome": "A live mission-control dashboard that detects intrusions and loitering, keeps one unified threat log in SQLite, and can be steered with plain-language commands.",
    },
    "meditwin": {
        "tagline": "A patient digital twin that simulates cardiovascular and diabetes risk from everyday lifestyle inputs.",
        "problem": "Heart disease and diabetes develop quietly over years. Clinicians can name the risk factors, but it is hard to show a patient how today's habits turn into tomorrow's numbers.",
        "built": "A patient digital twin that lets clinicians run “what if” lifestyle simulations and watch predicted cardiovascular and diabetes risk update as they move the sliders, served by a documented FastAPI ML backend.",
        "card_result": "",
        "challenges": "Making predictions respond instantly while sliders move, and designing the API so new patient data can retrain models without breaking the front end.",
        "outcome": "A working digital-twin dashboard that turns lifestyle changes into a visible, real-time risk curve.",
    },
    "phishing-email-classifier": {
        "tagline": "An NLP security filter that judges an email by its wording and links, not just its sender.",
        "problem": "Phishing emails get past people and keyword filters every day. A mail gateway needs a second pair of eyes before anyone clicks a link.",
        "built": "A machine-learning filter that reads an email's text and URLs and flags it as phishing or legitimate — picking up on tone, structure and link patterns rather than obvious keywords.",
        "card_result": "",
        "challenges": "Balancing recall against false positives so legitimate business email is not quarantined, while still catching subtle social-engineering language.",
        "outcome": "A reusable phishing classifier that can be dropped into a mail-screening workflow.",
    },
    "voice-authentication": {
        "tagline": "Passwordless sign-in that verifies who you are from the sound of your voice.",
        "problem": "Passwords are forgotten, reused and phished. Your voice is something you already carry — it should be able to prove who you are.",
        "built": "Authentication that verifies identity from a speaker's voice instead of a password, matching voice features against an enrolled speaker profile and returning an accept or reject decision.",
        "card_result": "",
        "challenges": "Keeping verification reliable across background noise and different microphones, while rejecting recordings that try to impersonate an enrolled user.",
        "outcome": "A working passwordless voice-auth prototype with speaker verification at its core.",
    },
    "employee-inventory": {
        "tagline": "Full-stack asset tracking — who has which laptop, phone or dock, and where it went.",
        "problem": "IT teams lose laptops because assignments, returns and damage have no single source of truth.",
        "built": "An internal operations platform that tracks company assets end to end — assignments, returns and damage evidence with photos.",
        "card_result": "",
        "challenges": "Modelling an asset lifecycle that stays accurate across reassignment and damage events without losing history.",
        "outcome": "A deployable asset-management platform with accountability built in.",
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
        "I'm a CSE (AI & ML) undergraduate at AMC Engineering College, Bengaluru, graduating in 2028. I interned at Vayu Aarambh Innovations in 2026, and I build AI and AR/VR products people can open and use — Vyapaar AI, AR Bites, Synthetic Sentinel and MediTwin. Twelve hackathon podiums in one season.",
    ),
    # Projects section
    _t(
        "#projects .section-heading p",
        "Seven builds, each answering a problem I could point at: a voice-first CFO for small shops, a life-size dish on your table, cameras you can question in plain English, a heart-risk twin and two security filters. Every screenshot comes from the working product.",
    ),
    # About section
    _t(
        "#about .section-heading p",
        "CSE (AI & ML) undergraduate in Bengaluru. I build AI you can point at — a dish on the table, a camera guarding a zone, a dashboard that answers back.",
    ),
    _t(
        ".about-note p",
        "I'm a CSE (AI & ML) undergraduate at AMC Engineering College, Bengaluru, graduating in 2028. I started out training models, then realised the model is never the product. The product is the dish a diner places on their table, the camera a guard can question, the twin a doctor reads at a glance.",
        index=0,
    ),
    _t(
        ".about-note p",
        "In 2026 I interned as an Engineer Intern at Vayu Aarambh Innovations, shipping production features with a full-time team: React front ends, Node.js APIs, database design and third-party integrations, from UI down to schema.",
        index=1,
    ),
    _t(
        ".about-note p",
        "I build AI and AR/VR systems end to end. AR Bites puts life-size dishes on restaurant tables, Synthetic Sentinel turns YOLOv8 into surveillance you can command in plain language, Vyapaar AI is a voice-first CFO for small shops, and MediTwin simulates heart and diabetes risk. A phishing classifier and a voice-authentication build round out the security side.",
        index=2,
    ),
    _t(
        ".about-note p",
        "Along the way I took these builds to hackathons and came home with twelve podiums in one season — four first places, including Build Bengaluru 2.0. I'm looking for internships where I can keep building AI and AR/VR products.",
        index=3,
    ),
    _t(
        ".timeline-card p",
        "Specialising in AI & ML with a focus on computer vision, AR/VR and applied full-stack engineering.",
        index=0,
    ),
    _t(
        ".timeline-card p",
        "Four first places, six seconds and two thirds, including Build Bengaluru 2.0 and Virtuovation 2.0. ₹1,17,500 in prizes.",
        index=1,
    ),
    _t(
        ".timeline-card p",
        "Shipped production features across the stack: React front ends, Node.js APIs, database design and third-party integrations.",
        index=2,
    ),
    _t(
        ".timeline-card p",
        "Vyapaar AI, AR Bites, Synthetic Sentinel and MediTwin — four products taken from idea to working demo.",
        index=3,
    ),
    # Experience section
    _t(
        "#experience .section-heading p",
        "One internship, twelve podiums and a degree in progress — the receipts behind the projects above.",
    ),
    _t(
        "#experience-list .experience-card li span:last-child",
        "Built and shipped production features with a full-time team: React front ends, Node.js APIs, database design and third-party integrations.",
        index=0,
    ),
    _t(
        "#experience-list .experience-card li span:last-child",
        "Owned work from UI to schema — picking up tickets, debugging them and following them through to deployment.",
        index=1,
    ),
    _t(
        "#experience-list .experience-card li span:last-child",
        "Won across agentic AI, healthcare, AR and security tracks: four first places, six second places and two third places.",
        index=2,
    ),
    _t(
        "#experience-list .experience-card li span:last-child",
        "First place at Build Bengaluru 2.0 (₹25,000) and Virtuovation 2.0 (₹20,000); ₹1,17,500 in total cash prizes.",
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
        "Hackathons are the fastest feedback loop I know: twelve podiums in one season, and judges telling me in four minutes what a month of guessing wouldn't.",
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
        "I'm looking for software, AI and AR/VR internships in Bengaluru, and entry-level engineering roles after I graduate in 2028. LinkedIn is the fastest way to reach me — I reply there first.",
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
