# Requirements

## Goal

Recreate Adithya Kumar's portfolio (reference: https://adithya-bzvs4tvi.manus.space) as a complete, responsive static website with the same visual design, motion, and interactions, using Adithya's own content, freshly generated project artwork, and an edited copy pass.

## Pages and routes

- `/` — single-page portfolio: hero, selected work (3 flagships + 6 more projects), about with timeline, experience, awards, process, skills, and contact.
- `/projects/vyapaar-ai` — Vyapaar AI case study.
- `/projects/ar-bites` — AR Bites case study.
- `/projects/synthetic-sentinel` — Synthetic Sentinel case study.
- `/projects/meditwin` — Digital Twin & AI Drug Analysis case study.
- `/projects/predictive-traffic-density` — Predictive Traffic Density case study.
- `/projects/ar-healthcare-training` — AR Healthcare Training case study.
- `/projects/phishing-email-classifier` — Phishing Email Classifier case study.
- `/projects/voice-authentication` — Voice-Based Secure Authentication case study.
- `/projects/employee-inventory` — Employee Inventory Management case study.
- `/manus-routes.json` — machine-readable list of the routes above.

## Functional requirements

- Match the reference's scrapbook/neo-brutalist visual system: cream dotted paper, heavy black borders, offset shadows, yellow highlighter accents, handwritten notes, tape strips, and tilted cards.
- Carry Adithya Kumar's real details: B.E. CSE (AI & ML) at AMC Engineering College (2024–2028), Web Development Intern at Vayu Aarambh Innovations (remote, Jan–May 2026), 14 hackathon wins in the 2026 season (5 firsts, 6 seconds, 2 thirds, 1 Top-5 finalist; ₹1,17,500), contact email adithya6845@gmail.com, links to GitHub (adithya6845) and LinkedIn.
- Hero: staggered word entrance, animated underline, rotating scramble-typewriter role, pulsing availability badge, portrait card with the real photo, and four draggable elastic sticker badges.
- Navigation: fixed navbar with scroll-aware active pill (Work, About, Experience, Awards, Skills, Contact), resume button, mobile directory menu, and smooth anchor scrolling.
- Projects: category filters (All 9, Flagships 3, AI & Vision, AR/VR, Full-stack, Security), clickable cards, desktop hover preview, and links to all nine case studies. Each project card carries an original 3D product-mockup render of its interface.
- Project imagery: each card and case study uses a purpose-generated product visual (1600×1000 and 800×500 WebP) stored under `public/assets/images/`.
- Awards: animated stat counters (13 / 5 / 6 / 2 / ₹1,17,500), podium graphic, and filter tabs (All, First, Second, Third, Finalist) over 14 award cards.
- Case studies: full content, previous/next project navigation, back link, external links, and responsive layout.
- Resume viewer: single "AI · AR/VR · Software" version, inline PDF preview of `Adithya_Kumar_Resume.pdf`, open in new tab (desktop), download, backdrop close, Escape close, and body scroll lock.
- Motion: scroll progress bar, scroll reveals with stagger, hover lifts, tag wobble, marquee bands, timeline icon pops, timeline progress line, animated counters, and back-to-top button.
- Extras: live Bengaluru (IST) clock, copy-profile-link feedback, custom desktop cursor, project preview card, and page transition feedback.
- Copy: an editorial pass over the reference text (hero, section intros, about note, experience bullets, process, skills, contact, project taglines and problem/built/result/outcome sections), applied through `scripts/copy_overrides.py` so it survives regeneration.
- Responsive across small phones (320px+), tablets, laptops, and wide desktops with no horizontal page overflow at any supported width.
- Respect reduced-motion preferences.
- Ship as a static build with no server or database dependency.
