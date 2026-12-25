#!/usr/bin/env python3
"""Build clean, static HTML documents from the Adithya Kumar portfolio capture.

The reference was rendered in Chromium and saved locally (/home/ubuntu/adithya-ref2;
shared header/menu/modal fragments still come from the first capture, /home/ubuntu/adithya-ref).
This script keeps the authored markup and compiled utility classes, removes
framework hydration artifacts, points images at local optimized assets, and adds
animation hooks consumed by src/main.js.

Copy polish lives in scripts/copy_overrides.py and is applied after each
document is serialized (with assertions, so a missed replacement fails the build).
"""

from __future__ import annotations

import copy
import re
import urllib.parse
from pathlib import Path

from bs4 import BeautifulSoup, Comment, Tag

from copy_overrides import HOME_COPY, PROJECT_COPY, apply_copy

REF = Path("/home/ubuntu/adithya-ref2")
REF_OLD = Path("/home/ubuntu/adithya-ref")
OUT = Path("/home/ubuntu/nandafolio")
SITE = ""  # No canonical host: the site is published on a platform URL.
PERSON = "Adithya Kumar"
LINKEDIN = "https://www.linkedin.com/in/adithya-kumar-616273346/"
EMAIL = "adithya6845@gmail.com"

# Order matters: it drives the home page card order, filter counts and the
# prev/next chain on case-study pages.
PROJECT_META = {
    "vyapaar-ai": {
        "title": "Vyapaar AI",
        "category": "Flagship",
        "date": "Voice AI",
        "blurb": "Agentic AI business assistant for Indian SMEs — voice, web, mobile and WhatsApp.",
    },
    "ar-bites": {
        "title": "AR Bites",
        "category": "Flagship",
        "date": "WebAR",
        "blurb": "WebAR restaurant menu that places a life-size 3D dish on the table from a QR code.",
    },
    "synthetic-sentinel": {
        "title": "Synthetic Sentinel",
        "category": "Flagship",
        "date": "Computer Vision",
        "blurb": "AI surveillance mission control — YOLOv8 cameras steered by plain-English commands.",
    },
    "ar-healthcare-training": {
        "title": "AR Healthcare Training",
        "category": "AR/VR",
        "date": "AR Training",
        "blurb": "Augmented reality first-aid and CPR training simulator with guided 3D steps.",
    },
    "anveshak": {
        "title": "Anveshak",
        "category": "Security",
        "date": "Crime Prediction",
        "blurb": "Hawkes-process cybercrime prediction console — forecasts ATM fraud hotspots and verifies suspect UPI payments.",
    },
}

# Projects that only exist in the reference capture as compact cards (no case
# study page there). The generator clones a compact card for each of these.
EXTRA_MORE_CARDS = {
    "anveshak": {
        "badge": "2026 · Security",
        "tags": ["React", "Leaflet", "Hawkes Process", "SSE"],
        "github": "https://github.com/adithya6845/Anveshak-SIH26184",
        "image": "/projects/anveshak-3d.webp",
        # Compact card cloned from this reference card.
        "template": "voice-authentication",
    },
}

SLUGS = list(PROJECT_META)
IMAGE_STEMS = set(SLUGS)
# The reference site's original filenames map onto our slugs.
IMAGE_ALIASES = {
    "phishing-classifier": "phishing-email-classifier",
    "voice-auth": "voice-authentication",
    "traffic-density": "predictive-traffic-density",
    "ar-healthcare": "ar-healthcare-training",
}

RESUME_VERSIONS = {
    "main": {
        "label": "AI · AR/VR · Software",
        "title": "Adithya_Kumar_Resume.pdf",
        "file": "/Adithya_Kumar_Resume.pdf",
    },
}

REMOVED_FILTERS = {"🔌 Full-stack", "🧠 AI & Vision"}  # no projects left in these categories

FILTERS = {
    "All Projects (9)": "all",  # reference label; text is rewritten to the live count below
    "★ Flagships (3)": "Flagship",
    "🕶️ AR/VR": "AR/VR",
    "🔐 Security": "Security",
}

AWARD_TABS = {
    "🏆 All (14)": "all",
    "🥇 First (5)": "first",
    "🥈 Second (6)": "second",
    "🥉 Third (2)": "third",
    "🌟 Finalist (1)": "finalist",
}

AWARD_PLACES = {"1st": "first", "2nd": "second", "3rd": "third", "TOP 5": "finalist"}

ICON_MENU = (
    '<svg data-menu-icon="open" aria-hidden="true" class="lucide lucide-menu w-5 h-5" '
    'xmlns="http://www.w3.org/2000/svg" width="24" height="24" viewBox="0 0 24 24" fill="none" '
    'stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">'
    '<path d="M4 5h16"></path><path d="M4 12h16"></path><path d="M4 19h16"></path></svg>'
)
ICON_X = (
    '<svg data-menu-icon="close" aria-hidden="true" class="lucide lucide-x w-5 h-5 hidden" '
    'xmlns="http://www.w3.org/2000/svg" width="24" height="24" viewBox="0 0 24 24" fill="none" '
    'stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">'
    '<path d="M18 6 6 18"></path><path d="m6 6 12 12"></path></svg>'
)


# ---------------------------------------------------------------------------
# Generic helpers
# ---------------------------------------------------------------------------


def has_cls(el: Tag | None, *names: str) -> bool:
    if not el or not isinstance(el, Tag):
        return False
    classes = set(el.get("class") or [])
    return all(name in classes for name in names)


def add_cls(el: Tag, *names: str) -> None:
    classes = list(el.get("class") or [])
    for name in names:
        if name and name not in classes:
            classes.append(name)
    el["class"] = classes


def remove_cls(el: Tag, *names: str) -> None:
    el["class"] = [c for c in (el.get("class") or []) if c not in names]
    if not el["class"]:
        del el["class"]


def find_all_cls(root: Tag, *names: str) -> list[Tag]:
    return [el for el in root.find_all(True) if has_cls(el, *names)]


def find_cls(root: Tag, *names: str) -> Tag | None:
    return next((el for el in root.find_all(True) if has_cls(el, *names)), None)


def fragment(html: str) -> list[Tag]:
    soup = BeautifulSoup(html, "html.parser")
    return list(soup.contents)


def text_of(el: Tag) -> str:
    return " ".join(el.get_text(" ", strip=True).split())


def remove_comments(root: Tag) -> None:
    for node in root.find_all(string=lambda s: isinstance(s, Comment)):
        node.extract()


RUNTIME_ATTRS = {
    "data-nimg",
    "data-reactroot",
    "data-precedence",
    "data-loc",
    "jsaction",
    "jscontroller",
    "data-ved",
}


def strip_runtime_attrs(root: Tag) -> None:
    for el in root.find_all(True):
        for attr in list(el.attrs):
            if attr.startswith("on") or attr in RUNTIME_ATTRS:
                del el[attr]


def parse_style(style: str) -> dict[str, str]:
    result: dict[str, str] = {}
    for part in (style or "").split(";"):
        if ":" in part:
            key, value = part.split(":", 1)
            result[key.strip()] = value.strip()
    return result


def reveal(
    el: Tag,
    *,
    y: float = 0,
    x: float = 0,
    rot: float = 0,
    rest: float = 0,
    scale: float = 1,
    delay: int = 0,
    dur: float = 0.72,
    fade: float = 0.55,
) -> None:
    el["data-reveal"] = ""
    style = (
        f"--rx:{x}px;--ry:{y}px;--rr:{rot}deg;--rs:{scale};"
        f"--rest-r:{rest}deg;--rdelay:{delay}ms;--rdur:{dur}s;--rd:{fade}s"
    )
    existing = el.get("style")
    # Preserve only clip paths; everything else is animation state.
    if existing and "clip-path" in existing:
        clip = parse_style(existing).get("clip-path")
        if clip:
            style += f";clip-path:{clip}"
    el["style"] = style


# ---------------------------------------------------------------------------
# Images
# ---------------------------------------------------------------------------


def local_image_from_src(src: str) -> str:
    """Return the original public path from a Next image URL or raw path."""
    if not src:
        return ""
    if "url=" in src:
        query = urllib.parse.urlparse(src).query
        return urllib.parse.parse_qs(query).get("url", [""])[0]
    return src


def optimize_img(img: Tag, *, eager: bool = False, sizes: str | None = None) -> None:
    original = local_image_from_src(img.get("src", ""))
    img.attrs.pop("style", None)
    for attr in ("srcset", "data-nimg"):
        img.attrs.pop(attr, None)

    if "profile" in original:
        img["src"] = "/assets/images/profile-640.jpeg"
        img["srcset"] = (
            "/assets/images/profile-640.jpeg 640w, /assets/images/profile.jpeg 920w"
        )
        img["width"] = "920"
        img["height"] = "920"
        if sizes:
            img["sizes"] = sizes
    else:
        stem = Path(original).stem
        if stem.endswith("-3d"):
            stem = stem[: -len("-3d")]
        stem = IMAGE_ALIASES.get(stem, stem)
        if stem not in IMAGE_STEMS:
            raise RuntimeError(f"Unknown project image: {original}")
        img["src"] = f"/assets/images/{stem}-1600.webp"
        img["srcset"] = (
            f"/assets/images/{stem}-800.webp 800w, /assets/images/{stem}-1600.webp 1600w"
        )
        img["width"] = "1600"
        img["height"] = "1000"
        if sizes:
            img["sizes"] = sizes

    if eager:
        img["loading"] = "eager"
        img["fetchpriority"] = "high"
    else:
        img["loading"] = "lazy"
    img["decoding"] = "async"
    add_cls(img, "absolute", "inset-0", "w-full", "h-full", "object-cover", "object-top")


# ---------------------------------------------------------------------------
# Shared header / footer / modal
# ---------------------------------------------------------------------------


def build_header(home_soup: BeautifulSoup) -> Tag:
    header = copy.copy(home_soup.find("header"))
    header = BeautifulSoup(str(header), "html.parser").find("header")
    remove_comments(header)
    strip_runtime_attrs(header)
    for el in header.find_all(True):
        el.attrs.pop("style", None)
    header["id"] = "site-header"

    nav = header.find("nav")
    nav["id"] = "site-nav"
    nav["data-hero"] = "nav"

    nav_links = find_cls(nav, "hidden", "md:flex")
    if nav_links is None:
        raise RuntimeError("Desktop nav links not found")
    nav_links["id"] = "nav-links"
    add_cls(nav_links, "relative")
    for anchor in nav_links.find_all("a", href=True):
        href = anchor.get("href", "")
        section = href.split("#", 1)[1] if "#" in href else ""
        add_cls(anchor, "nav-link")
        if section:
            anchor["data-nav-section"] = section
    pill = find_cls(nav_links, "absolute", "inset-0")
    if pill is None:
        raise RuntimeError("Nav pill not found")
    pill.extract()
    pill.attrs.pop("style", None)
    pill["id"] = "nav-pill"
    add_cls(pill, "nav-pill")
    nav_links.append(pill)

    # Resume button (the only button with "Resume" text).
    for button in header.find_all("button"):
        if "Resume" in text_of(button):
            button["data-open-resume"] = ""
            button["id"] = "resume-open-header"
            break

    # Mobile menu toggle.
    toggle = header.find("button", attrs={"aria-label": "Toggle navigation menu"})
    if toggle is None:
        raise RuntimeError("Mobile menu toggle not found")
    toggle["id"] = "menu-toggle"
    toggle["aria-controls"] = "mobile-menu"
    toggle["aria-expanded"] = "false"
    toggle.clear()
    for child in fragment(ICON_MENU + ICON_X):
        toggle.append(child)

    # Mobile directory from the captured open state.
    menu_source = BeautifulSoup((REF_OLD / "mobilemenu.fragment.html").read_text(), "html.parser")
    panel = next(el for el in menu_source.find_all("div") if has_cls(el, "md:hidden", "mt-2"))
    remove_comments(panel)
    strip_runtime_attrs(panel)
    for el in panel.find_all(True):
        el.attrs.pop("style", None)
    panel["id"] = "mobile-menu"
    panel["hidden"] = ""
    panel["aria-hidden"] = "true"
    for anchor in panel.find_all("a", href=True):
        anchor["data-menu-link"] = ""
    header.append(panel)

    return header


def build_footer(home_soup: BeautifulSoup) -> Tag:
    footer = copy.copy(home_soup.find("footer"))
    footer = BeautifulSoup(str(footer), "html.parser").find("footer")
    remove_comments(footer)
    strip_runtime_attrs(footer)
    for el in footer.find_all(True):
        el.attrs.pop("style", None)
    return footer


def build_resume_modal() -> Tag:
    soup = BeautifulSoup((REF_OLD / "modal.fragment.html").read_text(), "html.parser")
    modal = next(el for el in soup.find_all("div") if has_cls(el, "fixed", "inset-0"))
    remove_comments(modal)
    strip_runtime_attrs(modal)
    modal["id"] = "resume-modal"
    modal["hidden"] = ""
    for el in modal.find_all(True):
        if (el.get("style") or "").strip():
            el.attrs.pop("style", None)

    children = modal.find_all(recursive=False)
    backdrop = children[0]
    panel = children[1]
    backdrop["id"] = "resume-backdrop"
    panel["id"] = "resume-panel"
    panel["role"] = "dialog"
    panel["aria-modal"] = "true"
    panel["aria-labelledby"] = "resume-title"

    title = panel.find("h2")
    title["id"] = "resume-title"
    title_text = title.parent
    title_text["id"] = "resume-title-text"
    title_block = title_text.parent
    if title_block is None:
        raise RuntimeError("Modal title block not found")
    title_block["id"] = "resume-title-block"
    subtitle = title.find_next_sibling("p")
    if subtitle:
        add_cls(subtitle, "resume-subtitle")

    header = title_block.parent
    if header is None:
        raise RuntimeError("Modal header not found")
    header["id"] = "resume-header"
    actions = title_block.find_next_sibling()
    if actions is None:
        raise RuntimeError("Modal actions not found")
    add_cls(actions, "resume-actions")

    top_links = panel.find_all("a", href=True, limit=2)
    for link in top_links:
        if link.get("target") == "_blank":
            link["id"] = "resume-open"
            # The reference hides "Open Full PDF" below the sm breakpoint.
            for cls in ("hidden", "sm:inline-flex"):
                add_cls(link, cls)
        elif link.has_attr("download"):
            link["id"] = "resume-download"

    close = panel.find("button", attrs={"aria-label": "Close modal"})
    if close is None:
        raise RuntimeError("Modal close button not found")
    close["id"] = "resume-close"

    tabs = [b for b in panel.find_all("button") if text_of(b) in {v["label"] for v in RESUME_VERSIONS.values()}]
    if len(tabs) != 1:
        raise RuntimeError(f"Expected one resume version pill, found {len(tabs)}")
    tabs[0]["data-resume-tab"] = "main"

    obj = panel.find("object")
    if obj is None:
        raise RuntimeError("Modal object not found")
    obj["id"] = "resume-object"
    fallback_title = obj.find("h3")
    if fallback_title:
        add_cls(fallback_title, "resume-fallback-title")
    fallback_links = obj.find_all("a", href=True)
    if fallback_links:
        add_cls(fallback_links[0], "resume-fallback-open")
        if len(fallback_links) > 1:
            add_cls(fallback_links[1], "resume-fallback-download")

    return modal


def overlay_markup() -> str:
    return """
<div id="custom-cursor" class="custom-cursor fixed top-0 left-0 z-[70] items-center justify-center font-bold text-xs" aria-hidden="true">
  <div id="cursor-dot" class="rounded-full border-2 border-[#18181b] shadow-[3px_3px_0px_#18181b] flex items-center justify-center text-center overflow-hidden select-none">
    <span id="cursor-label" class="text-[#18181b] font-black text-[12px] tracking-tight leading-none select-none"></span>
  </div>
</div>

<div id="project-preview" class="fixed left-0 top-0 z-50 hidden md:block w-52 p-2.5 bg-white border-2 border-[#18181b] rounded-xl shadow-[8px_8px_0px_#18181b] pointer-events-none opacity-0" aria-hidden="true">
  <div class="absolute -top-2.5 left-1/2 -translate-x-1/2 w-16 h-4 bg-[#fef08a] border border-[#18181b]/30 -rotate-2 z-10"></div>
  <div class="relative aspect-[16/10] w-full rounded-lg overflow-hidden border border-[#18181b]/20 bg-stone-100 mb-1.5">
    <img id="preview-image" alt="" class="absolute inset-0 w-full h-full object-cover object-top" loading="lazy" decoding="async" width="1600" height="1000">
  </div>
  <div id="preview-title" class="text-xs font-display font-black text-[#18181b] truncate"></div>
  <div id="preview-meta" class="text-[10px] font-mono font-bold text-[#ef4444] uppercase tracking-wider"></div>
</div>

<button id="back-to-top" type="button" hidden class="fixed bottom-6 right-6 z-40 p-3 bg-[#fde047] text-[#18181b] border-2 border-[#18181b] rounded-2xl shadow-[4px_4px_0px_#18181b] hover:bg-[#ef4444] hover:text-white hover:-translate-y-1 active:translate-x-0.5 active:translate-y-0.5 active:shadow-none transition-all cursor-pointer" aria-label="Scroll to top" title="Back to top">
  <svg aria-hidden="true" class="lucide lucide-arrow-up w-5 h-5" xmlns="http://www.w3.org/2000/svg" width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round"><path d="m5 12 7-7 7 7"></path><path d="M12 19V5"></path></svg>
</button>

<div id="page-transition" class="page-transition" aria-hidden="true">
  <div class="bg-white border-2 border-[#18181b] rounded-2xl p-6 shadow-[6px_6px_0px_#18181b] flex items-center gap-3 rotate-1">
    <span class="w-5 h-5 rounded-md bg-[#fde047] border-2 border-[#18181b] animate-spin"></span>
    <span class="font-display font-black text-sm text-[#18181b]">Flipping the page...</span>
  </div>
</div>
"""


def document(
    *,
    title: str,
    description: str,
    path: str,
    header: Tag,
    main: Tag,
    footer: Tag,
    modal: Tag,
    extra_class: str = "",
    og_image: str = "/assets/images/profile.jpeg",
) -> str:
    canonical_tag = f'\n  <link rel="canonical" href="{SITE}{path}">' if SITE else ""
    return f"""<!doctype html>
<html lang="en" class="bricolage_grotesque_1b97ba4b-module__NjNj1a__variable plus_jakarta_sans_6cbc0d5f-module__dx4leq__variable caveat_bb0912cd-module__pHsbua__variable fira_code_adb9fa0c-module__Bkfmkq__variable">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
  <title>{title}</title>
  <meta name="description" content="{description}">
  <meta name="theme-color" content="#faf7ee">
  <meta name="color-scheme" content="light">
  <meta name="robots" content="index, follow">{canonical_tag}
  <link rel="icon" type="image/svg+xml" href="/favicon.svg">
  <link rel="icon" type="image/png" sizes="32x32" href="/icon.png">
  <link rel="apple-touch-icon" href="/apple-icon.png">
  <meta property="og:type" content="website">
  <meta property="og:title" content="{title}">
  <meta property="og:description" content="{description}">
  <meta property="og:image" content="{og_image}">
  <meta name="twitter:card" content="summary_large_image">
  <meta name="twitter:title" content="{title}">
  <meta name="twitter:description" content="{description}">
  <meta name="twitter:image" content="{og_image}">
  <link rel="preload" as="image" href="/assets/images/profile-640.jpeg" imagesrcset="/assets/images/profile-640.jpeg 640w, /assets/images/profile.jpeg 920w" imagesizes="(max-width: 1024px) 288px, 352px" type="image/jpeg">
  <script>document.documentElement.classList.add('js');</script>
  <script type="module" src="/src/main.js"></script>
</head>
<body class="bg-[#faf7ee] text-[#18181b] min-h-screen flex flex-col antialiased selection:bg-[#fde047] selection:text-[#18181b] {extra_class}">
  <a class="sr-only focus:not-sr-only focus:fixed focus:top-4 focus:left-4 focus:z-50 focus:px-4 focus:py-2 focus:bg-[#fde047] focus:text-[#18181b] focus:border-2 focus:border-[#18181b] focus:rounded-xl focus:shadow-[3px_3px_0px_#18181b] focus:font-bold" href="#projects">Skip to main work</a>
  <div id="scroll-progress" class="fixed top-0 left-0 right-0 h-2 z-50 pointer-events-none bg-stone-200/50">
    <div id="scroll-progress-bar" class="h-full bg-[#fde047] origin-left border-b-2 border-r-2 border-[#18181b] relative" style="transform:scaleX(0)">
      <div class="absolute right-0 top-1/2 -translate-y-1/2 w-2 h-3 bg-[#ef4444] border-l border-[#18181b]"></div>
    </div>
  </div>
  {header}
  {main}
  {footer}
  {modal}
  {overlay_markup()}
</body>
</html>
"""


# ---------------------------------------------------------------------------
# Home page
# ---------------------------------------------------------------------------


def prepare_hero(hero: Tag) -> None:
    badge = next(
        (
            el
            for el in hero.find_all("div")
            if text_of(el).startswith("Open to internships") and "inline-flex" in (el.get("class") or [])
        ),
        None,
    )
    if badge is None:
        raise RuntimeError("Hero badge not found")
    badge["data-hero"] = "badge"
    badge.attrs.pop("style", None)

    note_candidates = [el for el in hero.find_all("div") if "hey there!" in text_of(el)]
    note = min(note_candidates, key=lambda el: len(text_of(el)), default=None)
    if note is None:
        raise RuntimeError("Hero note not found")
    note["data-hero"] = "note"
    note.attrs.pop("style", None)
    svg = note.find("svg")
    if svg and svg.find("path"):
        add_cls(svg.find("path"), "hero-arrow-path")

    h1 = hero.find("h1")
    if h1 is None:
        raise RuntimeError("Hero heading not found")
    words = [s for s in h1.find_all("span", recursive=False)]
    if len(words) < 8:
        raise RuntimeError(f"Hero heading spans unexpected: {len(words)}")
    for index, word in enumerate(words):
        word["data-hero"] = "word"
        word["data-index"] = str(index)
        word["style"] = f"--enter-rot:{'-6' if index % 2 == 0 else '6'}deg"
    underline = h1.find("svg")
    if underline and underline.find("path"):
        add_cls(underline.find("path"), "hero-underline-path")

    role_row = find_cls(hero, "flex", "items-center", "gap-2", "text-base")
    if role_row is None:
        raise RuntimeError("Hero role row not found")
    role_row["data-hero"] = "role"
    role_row.attrs.pop("style", None)
    typed = find_cls(role_row, "font-mono", "font-bold", "tracking-tight")
    if typed is None:
        raise RuntimeError("Hero typed span not found")
    typed.clear()
    typed.append(BeautifulSoup('<span class="type-text"></span>', "html.parser").span)
    typed.append(BeautifulSoup('<span class="type-cursor" aria-hidden="true">_</span>', "html.parser").span)

    para = hero.find("p", class_="text-stone-700")
    if para is None:
        raise RuntimeError("Hero paragraph not found")
    para["data-hero"] = "para"
    para.attrs.pop("style", None)

    actions = find_cls(hero, "flex", "flex-wrap", "items-center", "gap-3", "pt-2")
    if actions is None:
        raise RuntimeError("Hero actions not found")
    actions["data-hero"] = "actions"
    actions.attrs.pop("style", None)
    for button in actions.find_all("button"):
        if "Resume" in text_of(button):
            button["data-open-resume"] = ""
            button["id"] = "resume-open-hero"

    hint_candidates = [el for el in hero.find_all("div") if "hint: badges" in text_of(el)]
    hint = min(hint_candidates, key=lambda el: len(text_of(el)), default=None)
    if hint:
        hint["data-hero"] = "hint"
        hint.attrs.pop("style", None)

    portrait = find_cls(hero, "w-full", "h-full", "p-3", "bg-white")
    if portrait is None:
        raise RuntimeError("Hero portrait card not found")
    portrait["data-hero"] = "portrait"
    add_cls(portrait, "hero-portrait-card")
    portrait.attrs.pop("style", None)

    hover_note = next((el for el in hero.find_all("div") if text_of(el).startswith("hover me")), None)
    if hover_note:
        hover_note["data-hero"] = "hover-note"
        hover_note.attrs.pop("style", None)

    sparkle = find_cls(hero, "absolute", "-bottom-5", "-right-5")
    if sparkle:
        add_cls(sparkle, "hero-sparkle")
        sparkle.attrs.pop("style", None)

    # Stickers: anchor > float wrapper > badge.
    sticker_specs = [
        (-4, 4, 3.8, 0.2, -8, -20),
        (4, -4, 4.2, 0.4, 8, -20),
        (-3, 3, 4.6, 0.6, -4, 20),
        (3, -3, 4.0, 0.8, 6, 20),
    ]
    stickers = [
        el
        for el in hero.find_all("div", recursive=True)
        if has_cls(el, "cursor-grab") and any("top" in c or "bottom" in c for c in (el.get("class") or []))
    ]
    # Keep only the absolute anchors, not their children.
    stickers = [el for el in stickers if has_cls(el, "absolute") and not has_cls(el, "relative")]
    if len(stickers) < 4:
        raise RuntimeError(f"Expected 4 hero stickers, found {len(stickers)}")
    for index, anchor in enumerate(stickers[:4]):
        a, b, dur, delay, hover_rot, enter_y = sticker_specs[index]
        anchor.attrs.pop("style", None)
        anchor["data-sticker"] = str(index)
        add_cls(anchor, "sticker-anchor")
        badge = next((c for c in anchor.find_all(recursive=False) if isinstance(c, Tag)), None)
        if badge is None:
            continue
        badge.extract()
        add_cls(badge, "sticker-body")
        badge["style"] = f"--hover-rot:{hover_rot}deg;--enter-y:{enter_y}px"
        float_div = BeautifulSoup(
            f'<div class="sticker-float" style="--float-a:{a}px;--float-b:{b}px;--float-dur:{dur}s;--float-delay:{delay}s"></div>',
            "html.parser",
        ).div
        float_div.append(badge)
        anchor.append(float_div)

    # The live sticker still says "Engineer Intern"; the role is now Web Development Intern.
    for node in hero.find_all(string=lambda t: t and t.strip() == "Engineer Intern"):
        node.replace_with("Web Dev Intern")


# Skill tags in the reference capture are annotated with the project they were
# used in. Projects that left the portfolio are re-pointed at live ones here:
# {skill card index: {tag index: (tool label, "↳ project" note)}}.
SKILL_TAG_FIXES = {
    0: {  # AI / ML & Computer Vision
        2: ("scikit-learn", "↳ Anveshak risk model"),
        3: ("NLP & feature engineering", "↳ Anveshak SMS analyser"),
        5: ("Hawkes process forecasting", "↳ Anveshak"),
        6: ("ML risk models", "↳ Anveshak"),
    },
    2: {  # Full-stack Engineering
        1: ("Node.js & Express", "↳ Vayu Aarambh"),
        2: ("FastAPI & Flask", "↳ Synthetic Sentinel & Vyapaar AI"),
        4: ("Tailwind CSS & Vite", "↳ AR Bites & Anveshak"),
    },
    3: {  # Languages, Data & Tooling
        3: ("MongoDB & MySQL", "↳ Backend builds"),
    },
}


def rewrite_skill_tags(skills: Tag) -> None:
    cards = skills.find_all(class_="skill-card")
    for card_index, fixes in SKILL_TAG_FIXES.items():
        if card_index >= len(cards):
            raise RuntimeError(f"skill card {card_index} missing")
        tags = cards[card_index].find_all("div", class_="group/tag")
        for tag_index, (label, note) in fixes.items():
            if tag_index >= len(tags):
                raise RuntimeError(f"skill card {card_index} tag {tag_index} missing")
            spans = tags[tag_index].find_all("span")
            if len(spans) < 2:
                raise RuntimeError(f"skill card {card_index} tag {tag_index} has no note span")
            spans[0].string = label
            spans[1].string = note


def rewrite_compact_card(card: Tag, slug: str, cfg: dict) -> None:
    """Rewrite a cloned compact card so it presents `slug`."""
    meta = PROJECT_META[slug]
    card["data-slug"] = slug
    card["data-category"] = meta["category"]
    card["data-project-card"] = slug

    badge = find_cls(card, "top-2", "left-2")
    if badge is None:
        raise RuntimeError(f"{slug}: compact card badge not found")
    badge.string = cfg["badge"]

    img = card.find("img")
    if img is None:
        raise RuntimeError(f"{slug}: compact card image not found")
    img["alt"] = meta["title"]
    img["src"] = cfg["image"]
    img.attrs.pop("srcset", None)

    heading = card.find("h4")
    title_link = heading.find("a") if heading else None
    if title_link is None:
        raise RuntimeError(f"{slug}: compact card title link not found")
    title_link["href"] = f"/projects/{slug}"
    title_link.string = meta["title"]

    tags_row = find_cls(card, "gap-1", "mb-4")
    if tags_row is None:
        raise RuntimeError(f"{slug}: compact card tag row not found")
    tag_spans = tags_row.find_all("span")
    if not tag_spans:
        raise RuntimeError(f"{slug}: compact card has no tag to clone")
    tag_template = BeautifulSoup(str(tag_spans[0]), "html.parser").find("span")
    for span in tag_spans:
        span.decompose()
    for tag in cfg["tags"]:
        clone = BeautifulSoup(str(tag_template), "html.parser").find("span")
        clone.string = tag
        tags_row.append(clone)

    view_link = next((a for a in card.find_all("a", href=True) if "View Case Study" in text_of(a)), None)
    if view_link is None:
        raise RuntimeError(f"{slug}: compact card view link not found")
    view_link["href"] = f"/projects/{slug}"

    code_link = next((a for a in card.find_all("a", href=True) if a.get("target") == "_blank"), None)
    if code_link is None:
        raise RuntimeError(f"{slug}: compact card code link not found")
    code_link["href"] = cfg["github"]


def rewrite_project_nav(main: Tag, slug: str) -> None:
    """Point the case-study prev/next footer at the live project order."""
    order = list(PROJECT_META)
    if slug not in order or len(order) < 2:
        return
    index = order.index(slug)
    prev_slug = order[index - 1]
    next_slug = order[(index + 1) % len(order)]
    article = main.find("article")
    footer = next((d for d in article.find_all("div") if has_cls(d, "mt-12", "grid")), None) if article else None
    if footer is None:
        raise RuntimeError(f"{slug}: project nav footer not found")
    links = footer.find_all("a", href=True)
    if len(links) != 2:
        raise RuntimeError(f"{slug}: expected 2 project nav links, found {len(links)}")
    for link, target in zip(links, (prev_slug, next_slug)):
        link["href"] = f"/projects/{target}"
        label = next((s for s in link.find_all("span") if "font-display" in (s.get("class") or [])), None)
        if label is None:
            raise RuntimeError(f"{slug}: project nav label not found")
        label.string = PROJECT_META[target]["title"]


# The Anveshak case study is built from the compact-project capture (same
# layout as AR Healthcare Training); everything project-specific is rewritten
# here and the tagline/problem/approach/challenges/outcome come from
# PROJECT_COPY like every other page.
ANVESHAK_PAGE = {
    "badge": "Security",
    "date": "2026 · SIH build",
    "title": "Anveshak",
    "role": "Frontend & Risk Modelling",
    "timeline": "SIH 2026",
    "status": "Working prototype",
    "github": "https://github.com/adithya6845/Anveshak-SIH26184",
    "github_label": "adithya6845 · Anveshak",
    "tags": ["React", "Vite", "Tailwind CSS", "Leaflet", "SSE"],
    "image": "/projects/anveshak-3d.webp",
    "topbar": "CASE STUDY // SECURITY",
    "architecture": (
        "React 18 and Vite on the front, Tailwind for the console styling and Leaflet for the map. "
        "A thin API layer talks to the backend over REST and Server-Sent Events for the live feed, "
        "with routes for SMS analysis, QR verification, case tracing and ATM lookup. The Hawkes "
        "scoring lives in one shared module, so the map, the dashboard and the engine room all rank "
        "terminals the same way. When the backend isn't reachable the console falls back to bundled "
        "seed data and an offline simulation, so the demo never goes dark."
    ),
    "features": [
        "Live crime map with a risk score on every ATM terminal",
        "Hawkes-process forecast for now, +2h, +6h and +24h",
        "SMS scam detector with verdict, risk score and matched rules",
        "UPI QR verification with in-browser camera scanning",
        "Case tracing, suspect and money-trail views, PDF dossier export",
    ],
}


def rewrite_anveshak_page(page: BeautifulSoup) -> None:
    cfg = ANVESHAK_PAGE
    main = page.find("main")
    if main is None:
        raise RuntimeError("anveshak: main not found")

    topbar = next((s for s in main.find_all("span") if text_of(s).startswith("CASE STUDY")), None)
    if topbar is None:
        raise RuntimeError("anveshak: topbar label not found")
    topbar.string = cfg["topbar"]

    article = main.find("article")
    header = next((d for d in article.find_all("div", recursive=False) if has_cls(d, "border-b-2", "pb-8")), None)
    if header is None:
        raise RuntimeError("anveshak: article header not found")

    badge = find_cls(header, "rubber-stamp")
    if badge is None:
        raise RuntimeError("anveshak: category badge not found")
    badge.string = cfg["badge"]

    date_span = next((s for s in header.find_all("span") if text_of(s).startswith("2025")), None)
    if date_span is None:
        raise RuntimeError("anveshak: date badge not found")
    date_span.string = cfg["date"]

    h1 = header.find("h1")
    if h1 is None:
        raise RuntimeError("anveshak: h1 not found")
    h1.string = cfg["title"]

    meta_grid = find_cls(header, "grid", "grid-cols-2")
    if meta_grid is None:
        raise RuntimeError("anveshak: meta grid not found")
    values = {"Role": cfg["role"], "Timeline": cfg["timeline"], "Status": cfg["status"]}
    seen = 0
    for cell in meta_grid.find_all("div", recursive=False):
        spans = cell.find_all("span")
        if len(spans) < 2:
            continue
        label = text_of(spans[0])
        if label in values:
            spans[1].string = values[label]
            seen += 1
    if seen != len(values):
        raise RuntimeError(f"anveshak: meta grid fields rewritten {seen}/{len(values)}")

    github = header.find("a", href=True)
    if github is None:
        raise RuntimeError("anveshak: github link not found")
    github["href"] = cfg["github"]
    github_label = github.find("span")
    if github_label is None:
        raise RuntimeError("anveshak: github label not found")
    github_label.string = cfg["github_label"]

    tags_row = find_cls(header, "gap-1.5", "flex-wrap")
    if tags_row is None:
        raise RuntimeError("anveshak: tag row not found")
    tag_spans = tags_row.find_all("span")
    if not tag_spans:
        raise RuntimeError("anveshak: no tag to clone")
    tag_template = BeautifulSoup(str(tag_spans[0]), "html.parser").find("span")
    for span in tag_spans:
        span.decompose()
    for tag in cfg["tags"]:
        clone = BeautifulSoup(str(tag_template), "html.parser").find("span")
        clone.string = tag
        tags_row.append(clone)

    img = article.find("img")
    if img is None:
        raise RuntimeError("anveshak: hero image not found")
    img["src"] = cfg["image"]
    img["alt"] = cfg["title"]

    body = find_cls(article, "space-y-8")
    sections = body.find_all("section", recursive=False)
    if len(sections) < 6:
        raise RuntimeError(f"anveshak: expected 6 sections, found {len(sections)}")
    architecture = sections[2].find("p")
    if architecture is None:
        raise RuntimeError("anveshak: architecture paragraph not found")
    architecture.string = cfg["architecture"]

    items = sections[3].find_all("li")
    if not items:
        raise RuntimeError("anveshak: feature list not found")
    li_template = BeautifulSoup(str(items[0]), "html.parser").find("li")
    for li in items:
        li.decompose()
    ul = sections[3].find("ul")
    for feature in cfg["features"]:
        clone = BeautifulSoup(str(li_template), "html.parser").find("li")
        clone.find("span").string = feature
        ul.append(clone)

    tech = next((d for d in body.find_all("div", recursive=False) if has_cls(d, "pt-4")), None)
    if tech is None:
        raise RuntimeError("anveshak: technologies-used block not found")
    tech_row = find_cls(tech, "flex", "flex-wrap", "gap-1.5")
    if tech_row is None:
        raise RuntimeError("anveshak: technologies-used row not found")
    tech_spans = tech_row.find_all("span")
    if not tech_spans:
        raise RuntimeError("anveshak: no technology tag to clone")
    tech_template = BeautifulSoup(str(tech_spans[0]), "html.parser").find("span")
    for span in tech_spans:
        span.decompose()
    for tag in cfg["tags"]:
        clone = BeautifulSoup(str(tech_template), "html.parser").find("span")
        clone.string = tag
        tech_row.append(clone)


def prepare_home_main(soup: BeautifulSoup) -> Tag:
    main = soup.find("main")
    root = next(
        d for d in main.find_all("div") if all(x in (d.get("class") or []) for x in ("flex", "flex-col", "gap-0", "w-full"))
    )
    remove_comments(root)
    strip_runtime_attrs(root)

    sections = root.find_all("section", recursive=False)
    if len(sections) != 8:
        raise RuntimeError(f"Expected 8 home sections, found {len(sections)}")
    hero, projects, about, experience, awards, process, skills, contact = sections

    # Projects that exist only in our content (no reference card) get a cloned
    # compact card before the pruning pass below.
    for extra_slug, cfg in EXTRA_MORE_CARDS.items():
        if extra_slug not in PROJECT_META:
            continue
        if any(a.get("data-slug") == extra_slug for a in projects.find_all("article", attrs={"data-slug": True})):
            continue
        template = next(
            (a for a in projects.find_all("article", attrs={"data-slug": cfg["template"]})),
            None,
        )
        if template is None:
            raise RuntimeError(f"Compact card template not found: {cfg['template']}")
        card = BeautifulSoup(str(template), "html.parser").find("article")
        rewrite_compact_card(card, extra_slug, cfg)
        template.parent.append(card)

    # Projects that are no longer part of the portfolio are dropped before any
    # image work, so their cards and images never reach the output.
    for article in projects.find_all("article", attrs={"data-slug": True}):
        if article.get("data-slug") not in PROJECT_META:
            article.decompose()

    # Images before style cleanup.
    for index, img in enumerate(root.find_all("img")):
        optimize_img(img, eager=(index == 0))

    # Strip all inline animation state, preserving clip paths and gradients.
    for el in root.find_all(True):
        style = el.get("style") or ""
        if "linear-gradient(to right" in style:
            add_cls(el, "hl-sweep")
            el.attrs.pop("style", None)
        elif "clip-path" in style:
            keep = parse_style(style).get("clip-path")
            el["style"] = f"clip-path:{keep}" if keep else ""
            if not el["style"]:
                del el["style"]
        elif el.name == "img":
            continue
        else:
            el.attrs.pop("style", None)

    prepare_hero(hero)
    for img in hero.find_all("img"):
        img["sizes"] = "(max-width: 1024px) 288px, 352px"
    for img in about.find_all("img"):
        img["sizes"] = "(min-width: 1024px) 420px, 90vw"

    # --- Shared section headers -------------------------------------------
    for section in sections[1:]:
        header = next(
            (c for c in section.find_all("div", recursive=False) if has_cls(c, "flex", "flex-col", "items-start")),
            None,
        )
        if header:
            reveal(header, y=30, dur=0.65, fade=0.5)
            add_cls(header, "section-heading")

    # --- Projects ----------------------------------------------------------
    flagship_list = find_cls(projects, "space-y-10", "mb-14")
    if flagship_list is None:
        raise RuntimeError("Flagship list not found")
    flagship_list["id"] = "flagship-list"
    for index, article in enumerate(flagship_list.find_all("article", recursive=False)):
        slug = article.get("data-slug")
        meta = PROJECT_META.get(slug)
        if meta is None:
            raise RuntimeError(f"Unknown flagship slug: {slug}")
        rotation = -1.5 if index % 2 == 0 else 1.5
        reveal(article, y=50, rot=rotation, rest=rotation, delay=index * 100, dur=0.9, fade=0.6)
        add_cls(article, "project-flagship")
        article["data-category"] = meta["category"]
        article["data-project-card"] = slug
        for img in article.find_all("img"):
            img["sizes"] = "(min-width: 1280px) 1152px, 100vw"

    more_heading = next((h for h in projects.find_all("h3") if text_of(h) == "More Projects"), None)
    if more_heading is None:
        raise RuntimeError("More Projects heading not found")
    # h3 > heading row (h3 + rule + count) > wrapper div (heading + grid).
    heading_row = more_heading.parent
    more_wrapper = heading_row.parent
    more_wrapper["id"] = "more-projects-wrapper"
    # No width cap on the More Projects block: the cards fill the same column as
    # the rest of the page (~605px each at 1440) and keep the stock gap-6 gutter.
    grid = more_wrapper.find("div", class_="grid")
    if grid is None:
        raise RuntimeError("More Projects grid not found")
    grid["id"] = "more-projects-grid"
    more_index = 0
    for article in grid.find_all("article", recursive=False):
        slug = article.get("data-slug")
        meta = PROJECT_META.get(slug)
        if meta is None:
            # Projects cut from the portfolio are not rendered at all.
            article.decompose()
            continue
        index = more_index
        more_index += 1
        rotation = -1.0 if index % 2 == 0 else 1.0
        reveal(article, y=40, rot=rotation, rest=rotation, delay=index * 80, dur=0.85, fade=0.55)
        add_cls(article, "project-compact")
        article["data-category"] = meta["category"]
        article["data-project-card"] = slug
        for img in article.find_all("img"):
            img["sizes"] = "(min-width: 768px) 600px, 100vw"
    count_span = next((s for s in heading_row.find_all("span") if text_of(s).endswith("projects")), None)
    if count_span:
        count_span["id"] = "more-projects-count"
        shown_more = sum(1 for a in grid.find_all("article", recursive=False) if a.get("data-slug") in PROJECT_META)
        count_span.string = f"{shown_more} {'project' if shown_more == 1 else 'projects'}"

    filter_row = find_cls(projects, "flex", "flex-wrap", "gap-2", "mt-6")
    if filter_row is None:
        raise RuntimeError("Project filter row not found")
    seen_filters = set()
    for button in filter_row.find_all("button"):
        label = text_of(button)
        if label in FILTERS:
            button["data-filter"] = FILTERS[label]
            seen_filters.add(FILTERS[label])
            if FILTERS[label] == "all":
                button.string = f"All Projects ({len(PROJECT_META)})"
        elif label in REMOVED_FILTERS:
            button.decompose()
        else:
            raise RuntimeError(f"Unmapped project filter: {label!r}")
    if seen_filters != set(FILTERS.values()):
        raise RuntimeError(f"Project filters mismatch: {sorted(seen_filters)}")
    add_cls(filter_row, "filter-row")

    # --- About -------------------------------------------------------------
    about_grid = next((c for c in about.find_all("div", recursive=False) if has_cls(c, "grid")), None)
    if about_grid is None:
        raise RuntimeError("About grid not found")
    left = find_cls(about_grid, "lg:col-span-7")
    right = find_cls(about_grid, "lg:col-span-5")
    if left is None or right is None:
        raise RuntimeError("About columns not found")
    reveal(left, y=45, rot=-1.5, rest=-0.5, dur=0.85, fade=0.55)
    add_cls(left, "about-note")
    photo = right.find("div", recursive=False)
    if photo is None:
        raise RuntimeError("About photo not found")
    reveal(photo, y=0, rot=4, rest=1, scale=0.88, delay=120, dur=0.85, fade=0.5)
    add_cls(photo, "about-photo")
    status = photo.find_next_sibling("div")
    if status is None:
        raise RuntimeError("About status card not found")
    reveal(status, y=35, rot=-2, rest=-1, delay=200, dur=0.85, fade=0.55)
    add_cls(status, "about-status")

    # Counters inside the note card: graduation year (2028) and hackathon wins (14).
    # The live capture arrives settled, so the final digits are read from the
    # inner span, recorded as the target and reset to 0 for the count-up.
    set_counters = 0
    for span in left.find_all("span"):
        if not has_cls(span, "block", "font-display", "font-black"):
            continue
        inner = span.find("span")
        if inner is None:
            continue
        digits = re.sub(r"[^0-9]", "", text_of(inner))
        if not digits:
            continue
        if "Wins" in text_of(span):
            # 13 podium wins; the 14th award is a Top-5 finalist, not a win.
            digits = "13"
        inner["data-counter"] = digits
        inner.string = "0"
        set_counters += 1
    if set_counters != 2:
        raise RuntimeError(f"Expected 2 about counters, hooked {set_counters}")

    # The roadmap timeline under the About note is no longer shown.
    timeline_wrapper = next((c for c in about.find_all("div", recursive=False) if has_cls(c, "mt-14")), None)
    if timeline_wrapper is None:
        raise RuntimeError("About timeline wrapper not found")
    timeline_wrapper.decompose()

    # --- Experience --------------------------------------------------------
    exp_list = find_cls(experience, "relative", "pl-6", "space-y-12")
    if exp_list is None:
        raise RuntimeError("Experience list not found")
    exp_list["id"] = "experience-list"
    line_svg = exp_list.find("svg", class_="w-2")
    if line_svg is not None:
        add_cls(line_svg, "timeline-line-svg")
        path = line_svg.find("path")
        if path is not None:
            path.attrs.pop("style", None)
            # The reference ends with a solid line; reveal it with a clip-path.
            path.attrs.pop("pathlength", None)
            path.attrs.pop("stroke-dasharray", None)
            path.attrs.pop("stroke-dashoffset", None)
    exp_groups = [g for g in exp_list.find_all("div", class_="relative", recursive=False) if has_cls(g, "group")]
    if len(exp_groups) != 4:
        raise RuntimeError(f"Expected 4 experience entries, found {len(exp_groups)}")
    for index, group in enumerate(exp_groups):
        icon = find_cls(group, "absolute", "-left-[35px]")
        if icon is not None:
            reveal(icon, y=0, rot=-40, rest=0, scale=0.0, delay=index * 200, dur=0.65, fade=0.35)
            add_cls(icon, "timeline-icon")
        card = next((c for c in group.find_all("div", recursive=False) if has_cls(c, "bg-white", "border-2")), None)
        if card is not None:
            rotation = -1.0 if index % 2 == 0 else 1.0
            rest = -0.5 if index % 2 == 0 else 0.5
            reveal(card, x=40, rot=rotation, rest=rest, delay=100 + index * 150, dur=0.85, fade=0.6)
            add_cls(card, "experience-card")

    # --- Awards ------------------------------------------------------------
    stat_grid = next(
        (c for c in awards.find_all("div", recursive=False) if has_cls(c, "grid", "grid-cols-2", "md:grid-cols-5")),
        None,
    )
    if stat_grid is None:
        raise RuntimeError("Awards stat grid not found")
    # The total prize-money tile is not shown; drop it and let the four
    # remaining stats fill the row.
    prize_tile = next(
        (w for w in stat_grid.find_all("div", recursive=False) if "Prize money" in text_of(w)),
        None,
    )
    if prize_tile is None:
        raise RuntimeError("Awards prize-money tile not found")
    prize_tile.decompose()
    stat_grid["class"] = [
        "lg:grid-cols-4" if c == "md:grid-cols-5" else c for c in (stat_grid.get("class") or [])
    ]
    stat_targets = ["13", "5", "6", "2"]
    stat_wrappers = stat_grid.find_all("div", recursive=False)
    if len(stat_wrappers) != 4:
        raise RuntimeError(f"Expected 4 award stats, found {len(stat_wrappers)}")
    for index, wrapper in enumerate(stat_wrappers):
        reveal(wrapper, y=35, rot=-2.0 if index % 2 == 0 else 2.0, rest=-0.8 if index % 2 == 0 else 0.8, delay=index * 80, dur=0.8, fade=0.55)
        add_cls(wrapper, "award-stat")
        if index < 4:
            number = next(
                (s for s in wrapper.find_all("span") if has_cls(s, "font-display", "font-black") and text_of(s) == stat_targets[index]),
                None,
            )
            if number is None:
                raise RuntimeError(f"Award stat counter {index} not found")
            inner = number.find("span")
            if inner is not None:
                inner["data-counter"] = stat_targets[index]
                inner.string = "0"
            else:
                number["data-counter"] = stat_targets[index]
                number.string = "0"

    podium = next((c for c in awards.find_all("div", recursive=False) if has_cls(c, "mb-16")), None)
    if podium is not None:
        reveal(podium, y=40, dur=0.8, fade=0.55)
        add_cls(podium, "podium-block")
        # Third podium spot: Code Spark 2026 (2nd place, Rs 20,000) replaces the
        # Hacktoberfest "Best Use of Gemma 4" entry.
        podium_grid = podium.find("div", class_="grid")
        podium_items = podium_grid.find_all("div", recursive=False) if podium_grid else []
        if len(podium_items) != 3:
            raise RuntimeError(f"Expected 3 podium entries, found {len(podium_items)}")
        third = podium_items[2]
        third_spans = [sp for sp in third.find_all("span") if text_of(sp)]
        if len(third_spans) < 3 or text_of(third_spans[1]) != "Best Use of Gemma 4":
            raise RuntimeError("Podium third entry is not the expected Gemma win")
        third_spans[0].string = "2nd PLACE"
        third_spans[1].string = "Code Spark 2026"
        third_spans[2].string = "₹20,000"
        for el in third.find_all("div"):
            classes = el.get("class") or []
            if "bg-[#fdba74]" in classes:
                el["class"] = ["bg-[#e2e8f0]" if c == "bg-[#fdba74]" else c for c in classes]

    award_tabs = next(
        (c for c in awards.find_all("div", recursive=False) if has_cls(c, "flex", "flex-wrap", "items-center", "gap-2", "mb-6")),
        None,
    )
    if award_tabs is None:
        raise RuntimeError("Award tabs not found")
    award_tabs["id"] = "award-tabs"
    seen_tabs = set()
    for button in award_tabs.find_all("button"):
        label = text_of(button)
        if label not in AWARD_TABS:
            raise RuntimeError(f"Unmapped award tab: {label!r}")
        button["data-award-tab"] = AWARD_TABS[label]
        seen_tabs.add(AWARD_TABS[label])
    if seen_tabs != set(AWARD_TABS.values()):
        raise RuntimeError(f"Award tabs mismatch: {sorted(seen_tabs)}")

    awards_grid = next(
        (c for c in awards.find_all("div", recursive=False) if has_cls(c, "grid", "grid-cols-1", "sm:grid-cols-2", "lg:grid-cols-3")),
        None,
    )
    if awards_grid is None:
        raise RuntimeError("Awards grid not found")
    awards_grid["id"] = "awards-grid"
    # Cards hug their content (no stretched empty space) and use larger type so
    # the award name and college read as the focus of each card.
    add_cls(awards_grid, "items-start")
    for card in awards_grid.find_all("article", recursive=False):
        title = card.find("h4")
        if title is not None:
            title["class"] = ["text-lg" if c == "text-base" else c for c in (title.get("class") or [])]
        for para in card.find_all("p"):
            classes = para.get("class") or []
            if "text-[11px]" in classes:
                para["class"] = [
                    "text-xs" if c == "text-[11px]" else ("items-start" if c == "items-center" else c)
                    for c in classes
                ]
        for span in card.find_all("span"):
            if "truncate" in (span.get("class") or []):
                span["class"] = ["whitespace-normal" if c == "truncate" else c for c in span["class"]]
        icon = next((d for d in card.find_all("div") if has_cls(d, "w-11", "h-11")), None)
        if icon is not None:
            icon["class"] = [{"w-11": "w-12", "h-11": "h-12"}.get(c, c) for c in (icon.get("class") or [])]
    # Prize money is shown on the three podium trophies only; the award cards
    # carry the place and event without rupee badges, and footer rows that are
    # left empty are dropped.
    for span in awards_grid.find_all("span"):
        if "₹" in text_of(span):
            span.decompose()
    for row in awards_grid.find_all("div"):
        classes = row.get("class") or []
        if "border-t-2" in classes and "border-dashed" in classes and not text_of(row).strip():
            row.decompose()
    award_cards = awards_grid.find_all("article", recursive=False)
    if len(award_cards) != 14:
        raise RuntimeError(f"Expected 14 award cards, found {len(award_cards)}")
    place_counts = {"first": 0, "second": 0, "third": 0, "finalist": 0}
    for index, card in enumerate(award_cards):
        place_span = next((s for s in card.find_all("span") if text_of(s) in AWARD_PLACES), None)
        if place_span is None:
            raise RuntimeError(f"Award card {index} has no place label")
        place = AWARD_PLACES[text_of(place_span)]
        card["data-award-place"] = place
        place_counts[place] += 1
        rotation = -0.8 if index % 3 == 0 else (0.8 if index % 3 == 1 else 0.0)
        reveal(card, y=36, rot=rotation, rest=rotation, delay=(index % 3) * 70, dur=0.8, fade=0.55)
        add_cls(card, "award-card")
    if place_counts != {"first": 5, "second": 6, "third": 2, "finalist": 1}:
        raise RuntimeError(f"Award place counts unexpected: {place_counts}")

    # --- Process -----------------------------------------------------------
    process_grid = find_cls(process, "grid", "grid-cols-1", "md:grid-cols-2", "lg:grid-cols-4")
    if process_grid is None:
        raise RuntimeError("Process grid not found")
    for index, card in enumerate(process_grid.find_all("div", recursive=False)):
        rotation = -2.0 if index % 2 == 0 else 2.0
        rest = -1.0 if index % 2 == 0 else 1.0
        reveal(card, y=40, rot=rotation, rest=rest, delay=index * 100, dur=0.85, fade=0.55)
        add_cls(card, "process-card")

    # --- Skills ------------------------------------------------------------
    skill_candidates = find_all_cls(skills, "grid", "grid-cols-1", "md:grid-cols-2", "gap-6")
    skills_grid = max(skill_candidates, key=lambda g: len(g.find_all("div", recursive=False)), default=None)
    if skills_grid is None or len(skills_grid.find_all("div", recursive=False)) != 4:
        raise RuntimeError("Skills grid not found")
    for index, card in enumerate(skills_grid.find_all("div", recursive=False)):
        rotation = -0.8 if index % 2 == 0 else 0.8
        reveal(card, y=40, rot=rotation, rest=rotation, delay=index * 100, dur=0.85, fade=0.55)
        add_cls(card, "skill-card")
    rewrite_skill_tags(skills)

    # --- Contact -----------------------------------------------------------
    contact_wrap = next((c for c in contact.find_all("div", recursive=False) if has_cls(c, "max-w-4xl")), None)
    if contact_wrap is None:
        raise RuntimeError("Contact wrapper not found")
    card = next((c for c in contact_wrap.find_all("div", recursive=False)), None)
    if card is None:
        raise RuntimeError("Contact card not found")
    reveal(card, y=50, rot=1.5, rest=0.5, scale=0.94, dur=0.9, fade=0.6)
    add_cls(card, "contact-card")
    for button in card.find_all("button"):
        if "Copy" in text_of(button):
            button["id"] = "copy-email"
            button["data-copy-value"] = EMAIL
    if card.find("button", id="copy-email") is None:
        raise RuntimeError("Copy Email button not found")

    # The live Bengaluru clock is the span immediately after "Local Time:".
    clock_label = main.find(string=lambda t: t and "Local Time:" in t)
    if clock_label is None:
        raise RuntimeError("Clock label not found")
    clock = clock_label.parent.find_next_sibling("span")
    if clock is None:
        raise RuntimeError("Clock value span not found")
    add_cls(clock, "js-ist-clock")
    clock.string = "--:--:-- --"

    # 13 podium wins: the "14x" headings become "13x".
    for node in root.find_all(string=lambda t: t and t.strip() in ("14× Hackathon Wins", "14× Hackathon Winner")):
        node.replace_with(node.replace("14×", "13×"))

    # The reference streamed the page inside framework wrappers that carry
    # leftover inline opacity styles. Those stale animation states must go.
    for el in main.find_all(True):
        if not el.has_attr("data-reveal") and not el.has_attr("data-hero"):
            style = el.get("style") or ""
            if "opacity" in style or style.startswith("transform"):
                el.attrs.pop("style", None)

    return main


# ---------------------------------------------------------------------------
# Case-study pages
# ---------------------------------------------------------------------------


def prepare_project_main(soup: BeautifulSoup, slug: str) -> Tag:
    main = soup.find("main")
    remove_comments(main)
    strip_runtime_attrs(main)

    for img in main.find_all("img"):
        optimize_img(img, eager=True, sizes="(min-width: 1024px) 896px, 100vw")

    for el in main.find_all(True):
        if el.name == "img":
            continue
        style = el.get("style") or ""
        if "linear-gradient(to right" in style:
            add_cls(el, "hl-sweep")
        el.attrs.pop("style", None)

    outer = next((c for c in main.find_all("div", recursive=False)), None)
    if outer is None:
        raise RuntimeError(f"{slug}: project outer wrapper not found")
    reveal(outer, y=16, dur=0.65, fade=0.5)
    inner = next((c for c in outer.find_all("div", recursive=False)), None)
    if inner is None:
        raise RuntimeError(f"{slug}: project inner wrapper not found")
    reveal(inner, y=12, delay=60, dur=0.65, fade=0.5)
    article = inner.find("article")
    if article is None:
        raise RuntimeError(f"{slug}: project article not found")
    reveal(article, y=28, delay=110, dur=0.8, fade=0.55)
    body = find_cls(article, "space-y-8")
    if body is None:
        raise RuntimeError(f"{slug}: project body not found")
    for index, section in enumerate(body.find_all("section", recursive=False)):
        reveal(section, y=22, delay=index * 70, dur=0.7, fade=0.5)
    return main


# ---------------------------------------------------------------------------
# Build
# ---------------------------------------------------------------------------


HOME_TITLE = "Adithya Kumar · AI & AR/VR Engineer · Portfolio"
HOME_DESCRIPTION = (
    "Portfolio of Adithya Kumar, a B.E. CSE (AI & ML) undergraduate in Bengaluru building "
    "AI, AR/VR and full-stack products — from a voice-first AI CFO for Indian SMEs to WebAR menus."
)


def build() -> None:
    home = BeautifulSoup((REF / "home.rendered.html").read_text(), "html.parser")
    home_main = prepare_home_main(home)
    home_main["id"] = "main-content"
    # Copy runs on the whole home document (main + footer) before the shared
    # header/footer/modal are cloned for other pages.
    apply_copy(home, HOME_COPY, page="home")
    header = build_header(home)
    footer = build_footer(home)
    modal = build_resume_modal()
    home_html = document(
        title=HOME_TITLE,
        description=HOME_DESCRIPTION,
        path="/",
        header=header,
        main=home_main,
        footer=footer,
        modal=modal,
    )
    (OUT / "index.html").write_text(home_html)
    print("wrote index.html", len(home_html))

    for slug, meta in PROJECT_META.items():
        if slug == "anveshak":
            # No reference capture of its own: reuse the compact case-study
            # layout and rewrite every project-specific field.
            page = BeautifulSoup((REF / "pages" / "ar-healthcare-training.html").read_text(), "html.parser")
            rewrite_anveshak_page(page)
        else:
            page = BeautifulSoup((REF / "pages" / f"{slug}.html").read_text(), "html.parser")
        page_header = build_header(home)
        page_footer = build_footer(home)
        page_modal = build_resume_modal()
        page_main = prepare_project_main(page, slug)
        rewrite_project_nav(page_main, slug)
        page_main["id"] = "main-content"
        title = f"{meta['title']} · Case Study | {PERSON}"
        description = f"{meta['title']} case study by {PERSON}: {meta['blurb']}"
        apply_copy(page_main, PROJECT_COPY.get(slug, []), page=slug)
        html = document(
            title=title,
            description=description,
            path=f"/projects/{slug}",
            header=page_header,
            main=page_main,
            footer=page_footer,
            modal=page_modal,
            extra_class="project-page",
            og_image=f"/assets/images/{slug}-1600.webp",
        )
        target = OUT / "projects" / slug / "index.html"
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(html)
        print("wrote", target.relative_to(OUT), len(html))


if __name__ == "__main__":
    build()
