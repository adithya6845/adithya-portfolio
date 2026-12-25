# Architecture

## Stack

- **Vite 8** multi-page static build. Each route is a real HTML document, so links work without client-side routing.
- **Vanilla ES modules** for behavior.
- **Motion One (`motion`)** for spring-based load animations, scroll progress smoothing, counters, and elastic sticker returns.
- **Lenis** for inertial smooth scrolling, disabled for reduced-motion users and touch-native behavior.
- Adithya's compiled design system CSS (Tailwind v4 utility output, captured from the reference) plus the custom layer for marquees, reveal states, hover motion, and accessibility fallbacks.
- No backend, database, authentication, or runtime environment variables.

## Routes and build

| Source | Built route |
| --- | --- |
| `index.html` | `/` |
| `projects/vyapaar-ai/index.html` | `/projects/vyapaar-ai` |
| `projects/ar-bites/index.html` | `/projects/ar-bites` |
| `projects/synthetic-sentinel/index.html` | `/projects/synthetic-sentinel` |
| `projects/meditwin/index.html` | `/projects/meditwin` (Digital Twin & AI Drug Analysis) |
| `projects/predictive-traffic-density/index.html` | `/projects/predictive-traffic-density` |
| `projects/ar-healthcare-training/index.html` | `/projects/ar-healthcare-training` |
| `projects/phishing-email-classifier/index.html` | `/projects/phishing-email-classifier` |
| `projects/voice-authentication/index.html` | `/projects/voice-authentication` |
| `projects/employee-inventory/index.html` | `/projects/employee-inventory` |

`vite.config.js` declares all ten HTML inputs in MPA mode and rewrites clean URLs such as `/projects/vyapaar-ai` to the matching `index.html` in both dev and preview. `npm run build` writes to `dist/`, which is the publishable static root. Vite's dev server runs on port 3000 for Preview.

## Source layout

- `index.html` — home document.
- `projects/*/index.html` — case-study documents.
- `src/main.js` — shared interaction layer: navigation, reveals, hero motion, typewriter, sticker physics, project filters, awards tabs, preview, cursor, modal, clock, counters, timeline, copy link, back-to-top.
- `src/styles.css` — compiled design system CSS (fonts + reference Tailwind bundle) followed by the custom interaction/motion layer.
- `scripts/generate_pages.py` — generator that builds the HTML documents from the reference captures in `/home/ubuntu/adithya-ref` (project metadata, data hooks, and reveal attributes are embedded in the markup; `src/main.js` reads them from the DOM). It asserts that every expected section, card, filter and counter hook is found.
- `scripts/copy_overrides.py` — the editorial copy pass, applied by selector after hooks are set; a missing selector fails the build. Project taglines and Problem/Built/Result copy are defined once in `PROJECTS` and shared by the home cards and case-study pages.
- `public/assets/images/` — generated project visuals (`<slug>-1600.webp`, `<slug>-800.webp`, 16:10) and Adithya's portrait (`profile.jpeg`, `profile-640.jpeg`).
- `public/assets/fonts/` — self-hosted Bricolage Grotesque, Plus Jakarta Sans, Caveat and Fira Code subsets.
- `public/Adithya_Kumar_Resume.pdf` — resume used by the modal.
- `public/favicon.svg`, `icon.png`, `apple-icon.png` — red "A" mark.
- `public/manus-routes.json` — route manifest.
- `app.config.ts` — project branding metadata.
- `qa/` — local QA scripts, screenshots, and JSON results (ignored by Git).

## Page composition

Every page shares the same shell: scroll progress bar, fixed navbar, mobile directory, main content, footer, resume modal, custom cursor, project preview card, and back-to-top button. The home document is composed from the reference section markup; case-study documents reuse the reference article markup. Shared behavior lives in one module and activates only when the relevant elements exist.

## Animation model

- **Load**: navbar and hero elements are driven by Motion One spring/keyframe animations.
- **Scroll reveals**: `data-reveal` elements start offset, rotated, and transparent; an IntersectionObserver adds `.is-visible` once. CSS custom properties set distance, rotation, scale, delay, and rest rotation.
- **Hover**: CSS transitions handle lift, shadow, tilt, and tag wobble. Tailwind's individual `translate`, `rotate`, and `scale` properties compose with the reveal `transform`.
- **Stickers**: an anchor element receives pointer drag transforms; an inner wrapper floats continuously; release runs a spring animation back to the origin.
- **Continuous**: skills marquees use CSS keyframes and pause on hover; the portrait, stickers, and sparkle use looping Motion One keyframes.
- **Progress**: scroll progress and the experience timeline line use spring-smoothed motion values.
- **Counters**: `[data-counter]` values animate when scrolled into view; the graduation year starts at target − 10 (2018 → 2028) to match the reference.
- **Awards**: tabs filter the 14 award cards by `data-award-place`; cards are marked visible on filter so a filtered view never shows faded slots.

## Responsive strategy

- Preserve the reference breakpoints (`sm` 640px, `md` 768px, `lg` 1024px) and utility classes.
- Fluid images with `srcset`/`sizes`; below-the-fold images lazy-load; flagship, compact and case-study images each get sizes tuned to their column width.
- Hero switches from two columns to stacked; project cards switch from image-left to stacked; skills cards from two columns to one; timeline cards scroll horizontally with snap.
- Targeted safeguards for narrow phones: smaller hero type, wrapping role line, non-overflowing buttons, mobile-safe modal header, and no horizontal page overflow.
- Pointer-only effects (custom cursor, hover preview) are gated behind `(hover: hover) and (pointer: fine)`.

## Accessibility

- Semantic landmarks, heading order, skip link, labelled icon links, `aria-expanded` on the menu, `role="dialog"` and `aria-modal` on the resume viewer, `aria-pressed` on project and award filters, Escape-to-close, visible focus styles, and reduced-motion overrides.
