# Requirements

## Goal

Recreate Nanda Gopal D's portfolio at the reference URL as a complete, responsive website with the same visual design, content, motion, and interactions.

## Pages and routes

- `/` — single-page portfolio with hero, selected work, about, timeline, experience, process, skills, and contact.
- `/projects/lumora` — Lumora case study.
- `/projects/sentinal-sre` — Sentinal-SRE case study.
- `/projects/orchestrix` — Orchestrix case study.
- `/projects/vision-transformer` — Vision Transformer case study.
- `/manus-routes.json` — machine-readable list of the routes above.

## Functional requirements

- Match the reference's scrapbook/neo-brutalist visual system: cream dotted paper, heavy black borders, offset shadows, yellow highlighter accents, handwritten notes, tape strips, and tilted cards.
- Preserve all reference copy, links, project data, timeline items, experience entries, skill groups, and contact details.
- Hero: staggered word entrance, animated underline, rotating scramble-typewriter role, pulsing availability badge, portrait card, and four draggable elastic sticker badges that float and spring back when released.
- Navigation: fixed navbar with scroll-aware active pill, resume button, mobile menu, and smooth anchor scrolling.
- Projects: category filters (All, Flagships, Agentic & Backend, Deep Learning), clickable cards, hover preview on desktop, and links to all case studies.
- Case studies: full content, previous/next project navigation, back link, external links, and responsive layout.
- Resume viewer: SDE/Backend and AI/ML versions, inline PDF preview, open in new tab, download, backdrop close, Escape close, and body scroll lock.
- Motion: scroll progress bar, scroll reveals with stagger, hover lifts, tag wobble, marquee bands, timeline icon pops, timeline progress line, animated counters, and back-to-top button.
- Extras: live Mysuru (IST) clock, copy-email feedback, custom desktop cursor, project preview card, and page transition feedback.
- Responsive across small phones (320px+), tablets, laptops, and wide desktops. No horizontal page overflow at any supported width.
- Respect reduced-motion preferences.
- Ship as a static build with no server or database dependency.
