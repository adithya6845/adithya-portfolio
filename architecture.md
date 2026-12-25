# Architecture

## Stack

- **Vite 8** multi-page static build. Each route is a real HTML document, so links work without client-side routing.
- **Vanilla ES modules** for behavior.
- **Motion One (`motion`)** for spring-based load animations, scroll progress smoothing, counters, and elastic sticker returns.
- **Lenis** for inertial smooth scrolling, disabled for reduced-motion users and touch-native behavior.
- Original compiled design system CSS (Tailwind utility output) plus a small custom layer for marquees, reveal states, hover motion, and accessibility fallbacks.
- No backend, database, authentication, or runtime environment variables.

## Routes and build

| Source | Built route |
| --- | --- |
| `index.html` | `/` |
| `projects/lumora/index.html` | `/projects/lumora` |
| `projects/sentinal-sre/index.html` | `/projects/sentinal-sre` |
| `projects/orchestrix/index.html` | `/projects/orchestrix` |
| `projects/vision-transformer/index.html` | `/projects/vision-transformer` |

`vite.config.js` declares all five HTML inputs in MPA mode and rewrites clean URLs such as `/projects/lumora` to the matching `index.html` in both dev and preview. `npm run build` writes to `dist/`, which is the publishable static root. Vite's dev server runs on port 3000 for Preview.

## Source layout

- `index.html` — home document.
- `projects/*/index.html` — case-study documents.
- `src/main.js` — shared interaction layer: navigation, reveals, hero motion, typewriter, sticker physics, filters, preview, cursor, modal, clock, counters, timeline, copy, back-to-top.
- `src/styles.css` — original design system CSS, responsive safeguards, animation states, and accessibility rules.
- `scripts/generate_pages.py` — one-time generator that produced the HTML documents from the reference captures (project metadata, data hooks, and reveal attributes are embedded in the markup; `src/main.js` reads them from the DOM).
- `public/assets/` — optimized responsive images and fonts.
- `public/*.pdf` — resume versions.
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

## Responsive strategy

- Preserve the reference breakpoints (`sm` 640px, `md` 768px, `lg` 1024px) and utility classes.
- Fluid images with `srcset`/`sizes`; below-the-fold images lazy-load.
- Hero switches from two columns to stacked; project cards switch from image-left to stacked; skills cards from four columns to two to one; timeline cards scroll horizontally with snap.
- Add targeted safeguards for narrow phones: smaller hero type, wrapping role line, non-overflowing buttons, mobile-safe modal header, and no horizontal page overflow.
- Pointer-only effects (custom cursor, hover preview) are gated behind `(hover: hover) and (pointer: fine)`.

## Accessibility

- Semantic landmarks, heading order, skip link, labelled icon links, `aria-expanded` on the menu, modal `role="dialog"` and `aria-modal`, Escape-to-close, visible focus styles, and reduced-motion overrides.
