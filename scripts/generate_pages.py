#!/usr/bin/env python3
"""Build clean, static HTML documents from the reference portfolio capture.

The reference was rendered in Chromium and saved locally. This script keeps the
authored markup and compiled utility classes, removes framework hydration
artifacts, points images at local optimized assets, and adds animation hooks
consumed by src/main.js.
"""

from __future__ import annotations

import copy
import re
import urllib.parse
from pathlib import Path

from bs4 import BeautifulSoup, Comment, Tag

REF = Path("/home/ubuntu/ref")
OUT = Path("/home/ubuntu/nandafolio")
SITE = "https://portfolio-lyart-mu-liko7gekqn.vercel.app"

PROJECT_META = {
    "lumora": {
        "title": "Lumora",
        "category": "Flagship",
        "date": "Deployed",
        "image": "lumora",
        "color": "tomato",
    },
    "sentinal-sre": {
        "title": "Sentinal-SRE",
        "category": "Flagship",
        "date": "Agentic AI",
        "image": "Sentinal-sre",
        "color": "yellow",
    },
    "orchestrix": {
        "title": "Orchestrix",
        "category": "Agentic & Backend",
        "date": "Backend",
        "image": "orchestrix",
        "color": "green",
    },
    "vision-transformer": {
        "title": "Vision Transformer",
        "category": "Deep Learning",
        "date": "Paper replication",
        "image": "vision-transformer",
        "color": "blue",
    },
}

SLUGS = list(PROJECT_META)

RESUME_VERSIONS = {
    "sde": {
        "label": "SDE / Backend",
        "title": "Nanda_Gopal_D_SDE_Resume.pdf",
        "file": "/Nanda_Gopal_D_SDE_Resume.pdf",
    },
    "aiml": {
        "label": "AI / ML",
        "title": "Nanda_Gopal_D_AIML_Resume.pdf",
        "file": "/Nanda_Gopal_D_AIML_Resume.pdf",
    },
}

FILTERS = {
    "All Projects (4)": "all",
    "★ Flagships (2)": "Flagship",
    "🤖 Agentic & Backend": "Agentic & Backend",
    "🧠 Deep Learning": "Deep Learning",
}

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


def strip_runtime_attrs(root: Tag) -> None:
    for el in root.find_all(True):
        for attr in list(el.attrs):
            if attr.startswith("on") or attr in {
                "data-nimg",
                "data-reactroot",
                "data-precedence",
                "jsaction",
                "jscontroller",
                "data-ved",
            }:
                del el[attr]


def parse_style(style: str) -> dict[str, str]:
    result: dict[str, str] = {}
    for part in (style or "").split(";"):
        if ":" in part:
            key, value = part.split(":", 1)
            result[key.strip()] = value.strip()
    return result


def rotation_from_style(style: str) -> float | None:
    match = re.search(r"rotate\((-?[\d.]+)deg\)", style or "")
    return float(match.group(1)) if match else None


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
    style = img.get("style") or ""
    img.attrs.pop("style", None)
    for attr in ("srcset", "data-nimg"):
        img.attrs.pop(attr, None)

    if "profile" in original:
        img["src"] = "/assets/images/profile-640.jpeg"
        img["srcset"] = (
            "/assets/images/profile-640.jpeg 640w, /assets/images/profile.jpeg 1122w"
        )
        img["width"] = "1122"
        img["height"] = "1402"
    else:
        stem = Path(original).stem
        if stem not in {m["image"] for m in PROJECT_META.values()}:
            stem = "lumora"
        img["src"] = f"/assets/images/{stem}-1600.webp"
        img["srcset"] = (
            f"/assets/images/{stem}-800.webp 800w, /assets/images/{stem}-1600.webp 1600w"
        )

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


def build_header(home_soup: BeautifulSoup, *, is_home: bool) -> Tag:
    header = copy.copy(home_soup.find("header"))
    header = BeautifulSoup(str(header), "html.parser").find("header")
    remove_comments(header)
    strip_runtime_attrs(header)
    header["id"] = "site-header"

    nav = header.find("nav")
    nav.attrs.pop("style", None)
    nav["id"] = "site-nav"
    nav["data-hero"] = "nav"

    nav_links = find_cls(nav, "hidden", "md:flex")
    if nav_links:
        nav_links["id"] = "nav-links"
        add_cls(nav_links, "relative")
        for anchor in nav_links.find_all("a", href=True):
            href = anchor.get("href", "")
            section = href.split("#", 1)[1] if "#" in href else ""
            add_cls(anchor, "nav-link")
            if section:
                anchor["data-nav-section"] = section
        pill = find_cls(nav_links, "absolute", "inset-0")
        if pill:
            pill.extract()
            pill.attrs.pop("style", None)
            pill["id"] = "nav-pill"
            add_cls(pill, "nav-pill")
            nav_links.append(pill)
        else:
            pill = BeautifulSoup(
                '<div id="nav-pill" class="nav-pill absolute inset-0 bg-[#fde047] '
                'border-2 border-[#18181b] rounded-lg shadow-[2px_2px_0px_#18181b] '
                'z-0 pointer-events-none"></div>',
                "html.parser",
            )
            nav_links.append(pill)

    # Resume button (the only button with "Resume" text).
    for button in header.find_all("button"):
        if "Resume" in text_of(button):
            button["data-open-resume"] = ""
            button["id"] = "resume-open-header"
            break

    # Mobile menu toggle.
    toggle = header.find("button", attrs={"aria-label": "Toggle navigation menu"})
    if toggle:
        toggle["id"] = "menu-toggle"
        toggle["aria-controls"] = "mobile-menu"
        toggle["aria-expanded"] = "false"
        toggle.clear()
        for child in fragment(ICON_MENU + ICON_X):
            toggle.append(child)

    # Mobile directory from the captured open state.
    menu_source = BeautifulSoup((REF / "mobile-menu.html").read_text(), "html.parser")
    panel = next(
        el
        for el in menu_source.find_all("div")
        if has_cls(el, "md:hidden", "mt-2")
    )
    panel.attrs.pop("style", None)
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
    soup = BeautifulSoup((REF / "resume-modal.html").read_text(), "html.parser")
    modal = soup.find("div", class_="fixed")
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
    if title_text:
        title_text["id"] = "resume-title-text"
    title_block = title_text.parent if title_text else None
    if title_block:
        title_block["id"] = "resume-title-block"
    subtitle = title.find_next_sibling("p")
    if subtitle:
        add_cls(subtitle, "resume-subtitle")

    header = title_block.parent if title_block else None
    if header:
        header["id"] = "resume-header"
    actions = title_block.find_next_sibling() if title_block else None
    if actions:
        add_cls(actions, "resume-actions")

    top_links = panel.find_all("a", href=True, limit=2)
    for link in top_links:
        if link.get("target") == "_blank":
            link["id"] = "resume-open"
            # The reference hides "Open Full PDF" below the sm breakpoint.
            for cls in ("hidden", "sm:inline-flex"):
                if cls not in link.get("class", []):
                    add_cls(link, cls)
        elif link.has_attr("download"):
            link["id"] = "resume-download"

    close = panel.find("button", attrs={"aria-label": "Close modal"})
    if close:
        close["id"] = "resume-close"

    tabs = [b for b in panel.find_all("button") if text_of(b) in {"SDE / Backend", "AI / ML"}]
    for button in tabs:
        button["data-resume-tab"] = "sde" if "SDE" in text_of(button) else "aiml"

    obj = panel.find("object")
    if obj:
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
    <img id="preview-image" alt="" class="absolute inset-0 w-full h-full object-cover object-top" loading="lazy" decoding="async" width="1600" height="900">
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
) -> str:
    canonical = f"{SITE}{path}"
    return f"""<!doctype html>
<html lang="en" class="bricolage_grotesque_1b97ba4b-module__NjNj1a__variable plus_jakarta_sans_6cbc0d5f-module__dx4leq__variable caveat_bb0912cd-module__pHsbua__variable fira_code_adb9fa0c-module__Bkfmkq__variable">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
  <title>{title}</title>
  <meta name="description" content="{description}">
  <meta name="theme-color" content="#faf7ee">
  <meta name="color-scheme" content="light">
  <meta name="robots" content="index, follow">
  <link rel="canonical" href="{canonical}">
  <link rel="icon" type="image/png" sizes="32x32" href="/icon.png">
  <link rel="apple-touch-icon" href="/apple-icon.png">
  <meta property="og:type" content="website">
  <meta property="og:title" content="{title}">
  <meta property="og:description" content="{description}">
  <meta property="og:url" content="{canonical}">
  <meta property="og:image" content="/assets/images/profile.jpeg">
  <meta name="twitter:card" content="summary_large_image">
  <meta name="twitter:title" content="{title}">
  <meta name="twitter:description" content="{description}">
  <link rel="preload" as="image" href="/assets/images/profile-640.jpeg" imagesrcset="/assets/images/profile-640.jpeg 640w, /assets/images/profile.jpeg 1122w" imagesizes="(max-width: 1024px) 288px, 352px" type="image/jpeg">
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
        (el for el in hero.find_all("div") if text_of(el).startswith("Open to paid internships") and "inline-flex" in (el.get("class") or [])),
        None,
    )
    if badge:
        badge["data-hero"] = "badge"
        badge.attrs.pop("style", None)

    note_candidates = [el for el in hero.find_all("div") if "hey there!" in text_of(el)]
    note = min(note_candidates, key=lambda el: len(text_of(el)), default=None)
    if note:
        note["data-hero"] = "note"
        note.attrs.pop("style", None)
        svg = note.find("svg")
        if svg:
            path = svg.find("path")
            if path:
                add_cls(path, "hero-arrow-path")

    h1 = hero.find("h1")
    words = [s for s in h1.find_all("span", recursive=False)]
    for index, word in enumerate(words):
        word["data-hero"] = "word"
        word["data-index"] = str(index)
        word["style"] = f"--enter-rot:{'-6' if index % 2 == 0 else '6'}deg"
    underline = h1.find("svg")
    if underline:
        path = underline.find("path")
        if path:
            add_cls(path, "hero-underline-path")

    role_row = find_cls(hero, "flex", "items-center", "gap-2", "text-base")
    if role_row:
        role_row["data-hero"] = "role"
        role_row.attrs.pop("style", None)
        typed = find_cls(role_row, "font-mono", "font-bold", "tracking-tight")
        if typed:
            typed.clear()
            typed.append(BeautifulSoup('<span class="type-text"></span>', "html.parser").span)
            typed.append(BeautifulSoup('<span class="type-cursor" aria-hidden="true">_</span>', "html.parser").span)

    para = hero.find("p", class_="text-stone-700")
    if para:
        para["data-hero"] = "para"
        para.attrs.pop("style", None)

    actions = find_cls(hero, "flex", "flex-wrap", "items-center", "gap-3", "pt-2")
    if actions:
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
    if portrait:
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


def prepare_home_main(soup: BeautifulSoup) -> Tag:
    main = soup.find("main")
    root = find_cls(main, "flex", "flex-col", "gap-0", "w-full")
    if root is None:
        raise RuntimeError("Home content root not found")
    remove_comments(root)
    strip_runtime_attrs(root)

    sections = root.find_all("section", recursive=False)
    hero, projects, about, experience, process, skills, contact = sections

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
    if flagship_list:
        flagship_list["id"] = "flagship-list"
        for index, article in enumerate(flagship_list.find_all("article", recursive=False)):
            slug = article.get("data-slug")
            meta = PROJECT_META.get(slug, {})
            rotation = -1.5 if index % 2 == 0 else 1.5
            reveal(article, y=50, rot=rotation, rest=rotation, delay=index * 100, dur=0.9, fade=0.6)
            add_cls(article, "project-flagship")
            article["data-category"] = meta.get("category", "")
            article["data-project-card"] = slug or ""

    more_heading = next((h for h in projects.find_all("h3") if text_of(h) == "More Projects"), None)
    if more_heading:
        more_wrapper = more_heading.parent.parent
        more_wrapper["id"] = "more-projects-wrapper"
        grid = more_wrapper.find("div", class_="grid")
        if grid:
            grid["id"] = "more-projects-grid"
            for index, article in enumerate(grid.find_all("article", recursive=False)):
                slug = article.get("data-slug")
                meta = PROJECT_META.get(slug, {})
                rotation = -1.0 if index % 2 == 0 else 1.0
                reveal(article, y=40, rot=rotation, rest=rotation, delay=index * 80, dur=0.85, fade=0.55)
                add_cls(article, "project-compact")
                article["data-category"] = meta.get("category", "")
                article["data-project-card"] = slug or ""
        count_span = next((s for s in more_heading.parent.find_all("span") if text_of(s).endswith("projects")), None)
        if count_span:
            count_span["id"] = "more-projects-count"

    filter_row = find_cls(projects, "flex", "flex-wrap", "gap-2", "mt-6")
    if filter_row:
        for button in filter_row.find_all("button"):
            label = text_of(button)
            if label in FILTERS:
                button["data-filter"] = FILTERS[label]
        add_cls(filter_row, "filter-row")

    # --- About -------------------------------------------------------------
    about_grid = next((c for c in about.find_all("div", recursive=False) if has_cls(c, "grid")), None)
    if about_grid:
        left = find_cls(about_grid, "lg:col-span-7")
        if left:
            reveal(left, y=45, rot=-1.5, rest=-0.5, dur=0.85, fade=0.55)
            add_cls(left, "about-note")
        right = find_cls(about_grid, "lg:col-span-5")
        if right:
            photo = right.find("div", recursive=False)
            if photo:
                reveal(photo, y=0, rot=4, rest=1, scale=0.88, delay=120, dur=0.85, fade=0.5)
                add_cls(photo, "about-photo")
            status = photo.find_next_sibling("div") if photo else None
            if status:
                reveal(status, y=35, rot=-2, rest=-1, delay=200, dur=0.85, fade=0.55)
                add_cls(status, "about-status")

        # Counters inside the note card.
        counter_targets = {"2027": "2027", "0": "2"}
        for span in left.find_all("span"):
            if has_cls(span, "block", "font-display", "font-black"):
                txt = text_of(span)
                if txt == "2027":
                    inner = span.find("span")
                    if inner:
                        inner["data-counter"] = "2027"
                elif txt in ("0 Internships", "2 Internships"):
                    inner = span.find("span")
                    if inner:
                        inner["data-counter"] = "2"
                        inner.string = "0"

    timeline_wrapper = next(
        (c for c in about.find_all("div", recursive=False) if has_cls(c, "mt-14")),
        None,
    )
    if timeline_wrapper:
        reveal(timeline_wrapper, y=40, dur=0.8, fade=0.6)
        scroller = find_cls(timeline_wrapper, "overflow-x-auto")
        if scroller:
            add_cls(scroller, "timeline-scroller")
            for index, card in enumerate(scroller.find_all("div", recursive=False)):
                rotation = -1.0 if index % 2 == 0 else 1.0
                rest = -0.5 if index % 2 == 0 else 0.5
                reveal(card, x=30, rot=rotation, rest=rest, delay=index * 100, dur=0.8, fade=0.55)
                add_cls(card, "timeline-card")

    # --- Experience --------------------------------------------------------
    exp_list = find_cls(experience, "relative", "pl-6", "space-y-12")
    if exp_list:
        exp_list["id"] = "experience-list"
        line_svg = exp_list.find("svg", class_="w-2")
        if line_svg:
            add_cls(line_svg, "timeline-line-svg")
            path = line_svg.find("path")
            if path:
                path.attrs.pop("style", None)
                # The reference ends with a solid line (Framer Motion's
                # pathLength reaches 1); reveal it here with a clip-path.
                path.attrs.pop("pathlength", None)
                path.attrs.pop("stroke-dasharray", None)
                path.attrs.pop("stroke-dashoffset", None)
        for index, group in enumerate(exp_list.find_all("div", class_="relative", recursive=False)):
            if not has_cls(group, "group"):
                continue
            icon = find_cls(group, "absolute", "-left-[35px]")
            if icon:
                reveal(icon, y=0, rot=-40, rest=0, scale=0.0, delay=index * 200, dur=0.65, fade=0.35)
                add_cls(icon, "timeline-icon")
            card = next(
                (c for c in group.find_all("div", recursive=False) if has_cls(c, "bg-white", "border-2")),
                None,
            )
            if card:
                rotation = -1.0 if index % 2 == 0 else 1.0
                rest = -0.5 if index % 2 == 0 else 0.5
                reveal(card, x=40, rot=rotation, rest=rest, delay=100 + index * 150, dur=0.85, fade=0.6)
                add_cls(card, "experience-card")

    # --- Process -----------------------------------------------------------
    process_grid = find_cls(process, "grid", "grid-cols-1", "md:grid-cols-2", "lg:grid-cols-4")
    if process_grid:
        for index, card in enumerate(process_grid.find_all("div", recursive=False)):
            rotation = -2.0 if index % 2 == 0 else 2.0
            rest = -1.0 if index % 2 == 0 else 1.0
            reveal(card, y=40, rot=rotation, rest=rest, delay=index * 100, dur=0.85, fade=0.55)
            add_cls(card, "process-card")

    # --- Skills ------------------------------------------------------------
    skills_grid = find_cls(skills, "grid", "grid-cols-1", "md:grid-cols-2", "gap-6")
    # There are two grids: marquee container and card grid. Pick the one with 4 cards.
    candidates = find_all_cls(skills, "grid", "grid-cols-1", "md:grid-cols-2", "gap-6")
    skills_grid = max(candidates, key=lambda g: len(g.find_all("div", recursive=False)), default=None)
    if skills_grid:
        for index, card in enumerate(skills_grid.find_all("div", recursive=False)):
            rotation = -0.8 if index % 2 == 0 else 0.8
            reveal(card, y=40, rot=rotation, rest=rotation, delay=index * 100, dur=0.85, fade=0.55)
            add_cls(card, "skill-card")

    # --- Contact -----------------------------------------------------------
    contact_wrap = next((c for c in contact.find_all("div", recursive=False) if has_cls(c, "max-w-4xl")), None)
    if contact_wrap:
        card = next((c for c in contact_wrap.find_all("div", recursive=False)), None)
        if card:
            reveal(card, y=50, rot=1.5, rest=0.5, scale=0.94, dur=0.9, fade=0.6)
            add_cls(card, "contact-card")
            for button in card.find_all("button"):
                if "Copy Email" in text_of(button):
                    button["id"] = "copy-email"

    # The live Mysuru clock is the span immediately after "Mysuru Local Time:".
    clock_label = main.find(string=lambda t: t and "Mysuru Local Time:" in t)
    if clock_label:
        clock = clock_label.parent.find_next_sibling("span")
        if clock:
            add_cls(clock, "js-ist-clock")
            clock.string = "--:--:-- --"

    # The reference streamed the page inside two framework wrappers that carry
    # leftover inline opacity styles. The wrappers are harmless structurally,
    # but their stale animation state must go.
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
        optimize_img(img, eager=True)

    for el in main.find_all(True):
        if el.name == "img":
            continue
        style = el.get("style") or ""
        if "linear-gradient(to right" in style:
            add_cls(el, "hl-sweep")
        el.attrs.pop("style", None)

    outer = next((c for c in main.find_all("div", recursive=False)), None)
    if outer:
        reveal(outer, y=16, dur=0.65, fade=0.5)
        inner = next((c for c in outer.find_all("div", recursive=False)), None)
        if inner:
            reveal(inner, y=12, delay=60, dur=0.65, fade=0.5)
            article = inner.find("article")
            if article:
                reveal(article, y=28, delay=110, dur=0.8, fade=0.55)
                body = find_cls(article, "space-y-8")
                if body:
                    for index, section in enumerate(body.find_all("section", recursive=False)):
                        reveal(section, y=22, delay=index * 70, dur=0.7, fade=0.5)
    return main


# ---------------------------------------------------------------------------
# Build
# ---------------------------------------------------------------------------


def build() -> None:
    home = BeautifulSoup((REF / "desktop-rendered.html").read_text(), "html.parser")
    header = build_header(home, is_home=True)
    footer = build_footer(home)
    modal = build_resume_modal()
    home_main = prepare_home_main(home)
    home_main["id"] = "main-content"

    home_html = document(
        title="Nanda Gopal D · Backend & AI Engineer · Portfolio",
        description=(
            "Portfolio of Nanda Gopal D, a CSE (AI & ML) undergraduate and SDE Intern building "
            "intelligent AI systems, RAG platforms, agentic workflows and reliable backends."
        ),
        path="/",
        header=header,
        main=home_main,
        footer=footer,
        modal=modal,
    )
    (OUT / "index.html").write_text(home_html)

    for slug, meta in PROJECT_META.items():
        page = BeautifulSoup((REF / f"desktop-project-{slug}.html").read_text(), "html.parser")
        page_header = build_header(home, is_home=False)
        page_footer = build_footer(home)
        page_modal = build_resume_modal()
        page_main = prepare_project_main(page, slug)
        page_main["id"] = "main-content"
        # Keep the project page's own title suffix convention.
        title = f"{meta['title']} · Case Study | Nanda Gopal D"
        description = (
            f"{meta['title']} case study by Nanda Gopal D: problem, technical approach, "
            "architecture, key features and outcome."
        )
        html = document(
            title=title,
            description=description,
            path=f"/projects/{slug}",
            header=page_header,
            main=page_main,
            footer=page_footer,
            modal=page_modal,
            extra_class="project-page",
        )
        target = OUT / "projects" / slug / "index.html"
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(html)
        print("wrote", target.relative_to(OUT), len(html))

    print("wrote index.html", len(home_html))


if __name__ == "__main__":
    build()
