# Adithya Kumar · Portfolio

Personal portfolio for **Adithya Kumar**, a CSE (AI & ML) undergraduate in Bengaluru. This repository contains a static Vite site with a neo-brutalist visual system, a home page, and five project case-study pages covering AI, AR/VR, security, and web experiences.

## Features

- Multi-page portfolio with home, projects, about, experience, awards, process, skills, and contact sections.
- Five case studies: Vyapaar AI, AR Bites, Synthetic Sentinel, AR Healthcare Training, and Anveshak.
- Scroll reveals, hero word/typewriter effects, draggable stickers, project filters, awards tabs, counters, timeline interactions, page transitions, and a back-to-top control.
- Resume viewer, copy-email action, and an IST clock in the shared interaction layer.
- Responsive project imagery and a self-hosted font bundle; no runtime third-party font requests.

## Tech stack

- Vite 8 multi-page build
- Vanilla JavaScript (ES modules)
- CSS with the checked-in compiled utility styles and custom motion layer
- [Lenis](https://github.com/darkroomengineering/lenis) for smooth scrolling
- [Motion](https://motion.dev/) for animation helpers
- Python 3 scripts for generating the checked-in HTML pages

## Pages

| Route | Description |
| --- | --- |
| `/` | Home page with portfolio sections and navigation |
| `/projects/vyapaar-ai` | Agentic AI business assistant case study |
| `/projects/ar-bites` | WebAR restaurant menu case study |
| `/projects/synthetic-sentinel` | AI surveillance mission-control case study |
| `/projects/ar-healthcare-training` | Unity/Vuforia CPR-training case study |
| `/projects/anveshak` | Cybercrime prediction-console case study |

Vite rewrites clean project URLs to the corresponding `projects/<slug>/index.html` files during development and preview.

## Setup and usage

Requirements: Node.js with npm. Python 3 is only needed if you regenerate page content.

```bash
npm install
npm run dev       # development server at http://localhost:3000
npm run build     # production output in dist/
npm run preview   # preview the production build at http://localhost:3000
```

The built site is static and can be deployed to a static host such as GitHub Pages, Netlify, Vercel, or Cloudflare Pages.

## Project structure

```text
index.html                         Home page (generated and checked in)
projects/<slug>/index.html         Five generated case-study pages
src/main.js                        Shared interaction layer
src/styles.css                     Design system and motion styles
public/assets/images/              Project renders and portrait images
public/assets/fonts/               Self-hosted font subsets
public/Adithya_Kumar_Resume.pdf    Downloadable resume
public/manus-routes.json           Route metadata
scripts/generate_pages.py          HTML page generator
scripts/copy_overrides.py          Editorial copy overrides
vite.config.js                     MPA inputs and clean-URL middleware
architecture.md                    Implementation notes
requirements.md                    Feature checklist
```

## Images

The repository includes project renders and profile images under `public/assets/images/`. For example:

![Vyapaar AI project render](public/assets/images/vyapaar-ai-800.webp)

## Editing and generation

Copy and project metadata live in `scripts/copy_overrides.py` and `scripts/generate_pages.py`. The generated HTML is committed, so normal visitors and builds do not need the generator. Running `python3 scripts/generate_pages.py` requires the reference captures expected by that script; editing the checked-in HTML directly is also supported, followed by `npm run build`.

## Status and limitations

This is a polished static portfolio presentation, not the source implementation of the showcased AI, AR/VR, or security products. The case studies and interactions are represented by checked-in HTML, CSS, JavaScript, and imagery; those underlying product backends and model pipelines are not included in this repository. The site has been validated with `npm run build`.

## Credits

Designed and built for Adithya Kumar. Fonts are licensed under the SIL Open Font License; icons are from Lucide.
