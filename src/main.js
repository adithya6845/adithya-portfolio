import './styles.css';
import { animate } from 'motion';
import Lenis from 'lenis';

/* -------------------------------------------------------------------------- */
/*  Environment + helpers                                                     */
/* -------------------------------------------------------------------------- */

const html = document.documentElement;
const reduceMotionQuery = window.matchMedia('(prefers-reduced-motion: reduce)');
const finePointerQuery = window.matchMedia('(hover: hover) and (pointer: fine)');
const desktopQuery = window.matchMedia('(min-width: 768px)');

const $ = (selector, root = document) => root.querySelector(selector);
const $$ = (selector, root = document) => Array.from(root.querySelectorAll(selector));
const clamp = (value, min, max) => Math.min(Math.max(value, min), max);
const prefersReduced = () => reduceMotionQuery.matches;

const ROLES = [
  'AI & AR/VR Engineer',
  'Web Dev Intern (Vayu Aarambh)',
  'Computer Vision & WebAR Builder',
  '14× Hackathon Winner · 5 Firsts',
  'Open to Internships (Bengaluru)',
];

const RESUME_VERSIONS = {
  main: {
    label: 'AI · AR/VR · Software',
    title: 'Adithya_Kumar_Resume.pdf',
    file: '/Adithya_Kumar_Resume.pdf',
  },
};

const PROJECT_DATES = {
  'vyapaar-ai': 'Voice AI',
  'ar-bites': 'WebAR',
  'synthetic-sentinel': 'Computer Vision',
  meditwin: 'Digital Twin',
  'predictive-traffic-density': 'LSTM Forecast',
  'ar-healthcare-training': 'AR Training',
  'phishing-email-classifier': 'NLP Security',
  'voice-authentication': 'Voice Biometrics',
  'employee-inventory': 'Full-stack',
};

/* -------------------------------------------------------------------------- */
/*  Spring ticker                                                             */
/* -------------------------------------------------------------------------- */

/** @type {{ state: {value:number, velocity:number, target:number, stiffness:number, damping:number, mass:number, restDelta?:number}, apply: (value:number) => void }[]} */
const springs = [];

function addSpring(state, apply) {
  springs.push({ state, apply });
  apply(state.value);
}

function makeSpring(value, stiffness, damping, mass = 1, restDelta = 0.0005) {
  return {
    value,
    velocity: 0,
    target: value,
    stiffness,
    damping,
    mass,
    restDelta,
  };
}

function stepSpring(state, dt, instant) {
  if (instant) {
    state.value = state.target;
    state.velocity = 0;
    return;
  }

  const acceleration = ((state.target - state.value) * state.stiffness - state.velocity * state.damping) / state.mass;
  state.velocity += acceleration * dt;
  state.value += state.velocity * dt;

  if (Math.abs(state.target - state.value) < (state.restDelta ?? 0.0005) && Math.abs(state.velocity) < 0.001) {
    state.value = state.target;
    state.velocity = 0;
  }
}

function initTicker() {
  let last = performance.now();

  const frame = (now) => {
    const dt = Math.min((now - last) / 1000, 0.032);
    last = now;

    if (springs.length) {
      const instant = prefersReduced();
      for (const spring of springs) {
        stepSpring(spring.state, dt, instant);
        spring.apply(spring.state.value);
      }
    }

    requestAnimationFrame(frame);
  };

  requestAnimationFrame(frame);
}

/* -------------------------------------------------------------------------- */
/*  Lenis smooth scrolling                                                    */
/* -------------------------------------------------------------------------- */

let lenis = null;

function initLenis() {
  if (prefersReduced()) return;

  lenis = new Lenis({
    duration: 1.2,
    easing: (t) => Math.min(1, 1.001 - Math.pow(2, -10 * t)),
    orientation: 'vertical',
    gestureOrientation: 'vertical',
    smoothWheel: true,
    wheelMultiplier: 1,
    touchMultiplier: 1.5,
  });

  const raf = (time) => {
    lenis.raf(time);
    requestAnimationFrame(raf);
  };

  requestAnimationFrame(raf);
}

/* -------------------------------------------------------------------------- */
/*  Scroll progress bar                                                       */
/* -------------------------------------------------------------------------- */

function initScrollProgress() {
  const bar = $('#scroll-progress-bar');
  if (!bar) return;

  const state = makeSpring(0, 180, 24, 1, 0.0003);

  const updateTarget = () => {
    const max = document.documentElement.scrollHeight - window.innerHeight;
    state.target = max > 0 ? clamp(window.scrollY / max, 0, 1) : 0;
  };

  updateTarget();
  state.value = state.target;

  addSpring(state, (value) => {
    bar.style.transform = `scaleX(${value})`;
  });

  window.addEventListener('scroll', updateTarget, { passive: true });
  window.addEventListener('resize', updateTarget);
  window.addEventListener('load', updateTarget);
}

/* -------------------------------------------------------------------------- */
/*  Hero load choreography                                                    */
/* -------------------------------------------------------------------------- */

function initHero() {
  const nav = $('[data-hero="nav"]');
  const badge = $('[data-hero="badge"]');
  const note = $('[data-hero="note"]');
  const role = $('[data-hero="role"]');
  const para = $('[data-hero="para"]');
  const actions = $('[data-hero="actions"]');
  const hint = $('[data-hero="hint"]');
  const portrait = $('[data-hero="portrait"]');
  const hoverNote = $('[data-hero="hover-note"]');

  if (prefersReduced()) {
    html.classList.add('hero-ready');
    return;
  }

  if (nav) {
    animate(nav, { opacity: [0, 1], y: [-30, 0] }, { type: 'spring', stiffness: 350, damping: 24 });
  }

  if (badge) {
    animate(
      badge,
      { opacity: [0, 1], scale: [0.85, 1], y: [-20, 0] },
      { type: 'spring', stiffness: 350, damping: 20, delay: 0.1 },
    );
  }

  if (note) {
    animate(note, { opacity: [0, 1], scale: [0, 1] }, { type: 'spring', stiffness: 300, damping: 20, delay: 0.8 });
  }

  $$('[data-hero="word"]').forEach((word, index) => {
    const computed = getComputedStyle(word);
    const enterRot = parseFloat(computed.getPropertyValue('--enter-rot')) || (index % 2 === 0 ? -6 : 6);

    animate(
      word,
      { opacity: [0, 1], y: [-45, 0], rotate: [enterRot, 0] },
      { type: 'spring', stiffness: 380, damping: 18, delay: 0.15 + 0.055 * index },
    );
  });

  if (role) {
    animate(role, { opacity: [0, 1], x: [-20, 0] }, { duration: 0.4, delay: 0.6, ease: 'easeOut' });
  }

  if (para) {
    animate(para, { opacity: [0, 1], y: [20, 0] }, { duration: 0.4, delay: 0.7, ease: 'easeOut' });
  }

  if (actions) {
    animate(actions, { opacity: [0, 1], y: [20, 0] }, { duration: 0.4, delay: 0.8, ease: 'easeOut' });
  }

  if (hint) {
    animate(hint, { opacity: [0, 1] }, { duration: 0.5, delay: 1.1, ease: 'easeOut' });
  }

  if (portrait) {
    animate(
      portrait,
      { opacity: [0, 1], scale: [0.75, 1], rotate: [-6, 2] },
      {
        opacity: { duration: 0.4, delay: 0.3, ease: 'easeOut' },
        scale: { type: 'spring', stiffness: 280, damping: 20, delay: 0.3 },
        rotate: { type: 'spring', stiffness: 200, damping: 15, delay: 0.4 },
      },
    );
  }

  if (hoverNote) {
    animate(
      hoverNote,
      { opacity: [0, 1], y: [-4, 0], rotate: [-6, -4] },
      { duration: 0.5, delay: 2.2, ease: 'easeOut' },
    );
  }

  window.setTimeout(() => {
    const underline = $('.hero-underline-path');
    if (underline) underline.classList.add('is-drawn');
  }, 900);

  window.setTimeout(() => {
    const arrow = $('.hero-arrow-path');
    if (arrow) arrow.classList.add('is-drawn');
  }, 1000);

  window.setTimeout(() => html.classList.add('hero-ready'), 500);
}

/* -------------------------------------------------------------------------- */
/*  Rotating role typewriter                                                  */
/* -------------------------------------------------------------------------- */

function initTypewriter() {
  const text = $('.type-text');
  if (!text) return;

  let index = 0;
  let scrambleTimer = null;

  text.textContent = ROLES[0];

  const scrambleTo = (next) => {
    window.clearInterval(scrambleTimer);

    if (prefersReduced()) {
      text.textContent = next;
      return;
    }

    const chars = '!<>-_\\/[]{}—=+*^?#________';
    let frame = 0;

    scrambleTimer = window.setInterval(() => {
      text.textContent = next
        .split('')
        .map((char, charIndex) => (charIndex < frame ? char : chars[Math.floor(Math.random() * chars.length)]))
        .join('');

      if (frame >= next.length) {
        window.clearInterval(scrambleTimer);
      }

      frame += 0.5;
    }, 28);
  };

  window.setInterval(() => {
    index = (index + 1) % ROLES.length;
    scrambleTo(ROLES[index]);
  }, 2800);
}

/* -------------------------------------------------------------------------- */
/*  Scroll reveals + animated highlighters                                    */
/* -------------------------------------------------------------------------- */

function initReveals() {
  const revealEls = $$('[data-reveal]');
  const highlighters = $$('.hl-sweep');

  if (prefersReduced()) {
    revealEls.forEach((el) => el.classList.add('is-visible'));
    highlighters.forEach((el) => el.classList.add('is-visible'));
    return;
  }

  if (revealEls.length) {
    const observer = new IntersectionObserver(
      (entries) => {
        for (const entry of entries) {
          if (!entry.isIntersecting) continue;
          entry.target.classList.add('is-visible');
          observer.unobserve(entry.target);
        }
      },
      { rootMargin: '0px 0px -50px 0px', threshold: 0.05 },
    );

    revealEls.forEach((el) => observer.observe(el));
  }

  if (highlighters.length) {
    const highlighterObserver = new IntersectionObserver(
      (entries) => {
        for (const entry of entries) {
          if (!entry.isIntersecting) continue;
          const target = entry.target;
          window.setTimeout(() => target.classList.add('is-visible'), 140);
          highlighterObserver.unobserve(target);
        }
      },
      { rootMargin: '0px 0px -40px 0px', threshold: 0.3 },
    );

    highlighters.forEach((el) => highlighterObserver.observe(el));
  }
}

/* -------------------------------------------------------------------------- */
/*  Count-up statistics                                                       */
/* -------------------------------------------------------------------------- */

function initCounters() {
  const counters = $$('[data-counter]');
  if (!counters.length) return;

  counters.forEach((el) => {
    const target = Number(el.dataset.counter) || 0;
    el.textContent = String(prefersReduced() ? target : target > 100 ? target - 10 : 0);
  });

  const animateCounter = (el) => {
    const target = Number(el.dataset.counter) || 0;
    const start = target > 100 ? target - 10 : 0;

    if (prefersReduced()) {
      el.textContent = String(target);
      return;
    }

    const duration = target > 100 ? 1600 : 1000;
    const startedAt = performance.now();

    const tick = (now) => {
      const progress = Math.min((now - startedAt) / duration, 1);
      const eased = 1 - Math.pow(1 - progress, 3);
      el.textContent = String(Math.floor(start + (target - start) * eased));

      if (progress < 1) {
        requestAnimationFrame(tick);
      } else {
        el.textContent = String(target);
      }
    };

    requestAnimationFrame(tick);
  };

  const observer = new IntersectionObserver(
    (entries) => {
      for (const entry of entries) {
        if (!entry.isIntersecting) continue;
        animateCounter(entry.target);
        observer.unobserve(entry.target);
      }
    },
    { rootMargin: '0px 0px -20px 0px', threshold: 0.1 },
  );

  counters.forEach((el) => observer.observe(el));
}

/* -------------------------------------------------------------------------- */
/*  Experience timeline progress line                                         */
/* -------------------------------------------------------------------------- */

function initTimelineProgress() {
  const line = $('.timeline-line-svg');
  const target = $('#experience-list');
  if (!line || !target) return;

  const state = makeSpring(0, 240, 28, 1, 0.0004);

  const updateTarget = () => {
    const rect = target.getBoundingClientRect();
    const top = rect.top + window.scrollY;
    const start = top - window.innerHeight * 0.75;
    const end = top + rect.height - window.innerHeight * 0.8;
    state.target = end > start ? clamp((window.scrollY - start) / (end - start), 0, 1) : 0;
  };

  updateTarget();
  state.value = state.target;

  addSpring(state, (value) => {
    line.style.setProperty('--timeline-progress', value.toFixed(4));
  });

  window.addEventListener('scroll', updateTarget, { passive: true });
  window.addEventListener('resize', updateTarget);
  window.addEventListener('load', updateTarget);
}

/* -------------------------------------------------------------------------- */
/*  Active nav pill + scroll spy                                              */
/* -------------------------------------------------------------------------- */

function initNav() {
  const navLinks = $('#nav-links');
  const pill = $('#nav-pill');
  if (!navLinks) return;

  const links = $$('[data-nav-section]', navLinks);
  if (!links.length) return;

  const sections = ['projects', 'about', 'experience', 'awards', 'skills', 'contact'];
  let active = 'projects';

  const positionPill = (id) => {
    const link = links.find((item) => item.dataset.navSection === id) || links[0];
    if (!link || !pill) return;

    const parentRect = navLinks.getBoundingClientRect();
    const rect = link.getBoundingClientRect();

    pill.style.left = `${rect.left - parentRect.left}px`;
    pill.style.top = `${rect.top - parentRect.top}px`;
    pill.style.width = `${rect.width}px`;
    pill.style.height = `${rect.height}px`;
    pill.style.right = 'auto';
    pill.style.bottom = 'auto';
    pill.classList.add('ready');
  };

  const update = () => {
    let next = 'projects';
    const probe = window.scrollY + 220;

    for (let i = sections.length - 1; i >= 0; i -= 1) {
      const section = document.getElementById(sections[i]);
      if (!section) continue;

      const top = section.getBoundingClientRect().top + window.scrollY;
      if (top <= probe) {
        next = sections[i];
        break;
      }
    }

    if (next !== active || (pill && !pill.classList.contains('ready'))) {
      active = next;
      positionPill(active);
    }
  };

  window.addEventListener('scroll', update, { passive: true });
  window.addEventListener('resize', () => positionPill(active));
  window.addEventListener('load', () => positionPill(active));

  if (document.fonts && document.fonts.ready) {
    document.fonts.ready.then(() => positionPill(active));
  }

  update();
  positionPill(active);
}

/* -------------------------------------------------------------------------- */
/*  Mobile menu                                                               */
/* -------------------------------------------------------------------------- */

let mobileMenu = null;

function initMobileMenu() {
  const toggle = $('#menu-toggle');
  const menu = $('#mobile-menu');
  if (!toggle || !menu) return;

  const openIcon = toggle.querySelector('[data-menu-icon="open"]');
  const closeIcon = toggle.querySelector('[data-menu-icon="close"]');

  let isOpen = false;
  let token = 0;

  const setIcons = (open) => {
    if (openIcon) openIcon.classList.toggle('hidden', open);
    if (closeIcon) closeIcon.classList.toggle('hidden', !open);
  };

  const openMenu = () => {
    if (isOpen) return;
    isOpen = true;
    token += 1;

    menu.hidden = false;
    menu.setAttribute('aria-hidden', 'false');
    toggle.setAttribute('aria-expanded', 'true');
    setIcons(true);

    if (prefersReduced()) {
      menu.style.opacity = '1';
      menu.style.transform = 'none';
      return;
    }

    animate(
      menu,
      { opacity: [0, 1], y: [-15, 0], scale: [0.96, 1] },
      { type: 'spring', stiffness: 350, damping: 25 },
    );

    $$('[data-menu-link]', menu).forEach((link, index) => {
      const item = link.parentElement;
      if (!item) return;

      animate(
        item,
        { opacity: [0, 1], scale: [0.9, 1] },
        { duration: 0.25, delay: 0.04 * index, ease: 'easeOut' },
      );
    });
  };

  const closeMenu = (immediate = false) => {
    if (!isOpen) return;
    isOpen = false;
    const currentToken = ++token;

    toggle.setAttribute('aria-expanded', 'false');
    menu.setAttribute('aria-hidden', 'true');
    setIcons(false);

    if (immediate || prefersReduced()) {
      menu.hidden = true;
      return;
    }

    animate(menu, { opacity: 0, y: -15, scale: 0.96 }, { type: 'spring', stiffness: 350, damping: 25 }).finished.then(
      () => {
        if (currentToken === token) menu.hidden = true;
      },
    );
  };

  toggle.addEventListener('click', () => {
    if (isOpen) closeMenu();
    else openMenu();
  });

  menu.addEventListener('click', (event) => {
    if (event.target instanceof Element && event.target.closest('[data-menu-link]')) {
      closeMenu();
    }
  });

  window.addEventListener('resize', () => {
    if (window.innerWidth >= 768 && isOpen) closeMenu(true);
  });

  mobileMenu = {
    close: closeMenu,
    isOpen: () => isOpen,
  };
}

/* -------------------------------------------------------------------------- */
/*  Custom cursor                                                             */
/* -------------------------------------------------------------------------- */

function initCursor() {
  const cursor = $('#custom-cursor');
  const label = $('#cursor-label');
  if (!cursor || !label) return;

  const x = makeSpring(-100, 450, 24, 0.35, 0.01);
  const y = makeSpring(-100, 450, 24, 0.35, 0.01);

  const apply = () => {
    cursor.style.transform = `translate3d(${x.value}px, ${y.value}px, 0) translate(-50%, -50%)`;
  };

  addSpring(x, apply);
  addSpring(y, apply);

  window.addEventListener(
    'mousemove',
    (event) => {
      if (!finePointerQuery.matches || prefersReduced()) return;
      x.target = event.clientX;
      y.target = event.clientY;
      cursor.classList.add('is-active');
    },
    { passive: true },
  );

  document.addEventListener('mouseleave', () => {
    cursor.classList.remove('is-active');
  });

  document.addEventListener('mouseover', (event) => {
    if (!finePointerQuery.matches || prefersReduced()) return;

    const target = event.target instanceof Element ? event.target : null;
    if (!target) return;

    const viewTarget = target.closest('[data-cursor="view"], [data-slug], .project-card, a[href*="/projects/"]');
    if (viewTarget) {
      cursor.classList.add('cursor-view');
      cursor.classList.remove('cursor-hover');
      label.textContent = 'VIEW ↗';
      return;
    }

    if (target.closest('button, a, input, [role="button"]')) {
      cursor.classList.add('cursor-hover');
      cursor.classList.remove('cursor-view');
      label.textContent = '';
      return;
    }

    cursor.classList.remove('cursor-hover', 'cursor-view');
    label.textContent = '';
  });
}

/* -------------------------------------------------------------------------- */
/*  Project hover preview card                                                */
/* -------------------------------------------------------------------------- */

let previewController = {
  hide: () => {},
};

function initPreview() {
  const preview = $('#project-preview');
  const section = $('#projects');
  if (!preview || !section) return;

  const image = $('#preview-image', preview);
  const title = $('#preview-title', preview);
  const meta = $('#preview-meta', preview);

  const x = makeSpring(window.innerWidth / 2, 450, 28, 1, 0.05);
  const y = makeSpring(window.innerHeight / 2, 450, 28, 1, 0.05);

  addSpring(x, (value) => {
    preview.style.left = `${value}px`;
  });
  addSpring(y, (value) => {
    preview.style.top = `${value}px`;
  });

  let visible = false;
  let token = 0;

  const hide = () => {
    if (!visible) return;
    visible = false;
    const currentToken = ++token;
    preview.classList.remove('preview-visible');

    if (prefersReduced()) {
      preview.style.opacity = '0';
      return;
    }

    animate(
      preview,
      { opacity: 0, x: 28, y: -110, scale: 0.8, rotate: -2 },
      { duration: 0.18, ease: 'easeOut' },
    ).finished.then(() => {
      if (currentToken === token) preview.style.pointerEvents = 'none';
    });
  };

  const show = (card, event) => {
    if (prefersReduced() || !desktopQuery.matches) return;

    const slug = card.dataset.slug || '';
    const cardImage = $('img', card);
    const heading = $('h3, h4', card);

    if (image) {
      image.src = cardImage ? cardImage.currentSrc || cardImage.src : '';
      image.alt = heading ? heading.textContent.trim() : '';
    }

    if (title) title.textContent = heading ? heading.textContent.trim() : slug;
    if (meta) meta.textContent = `${card.dataset.category || 'Project'} · ${PROJECT_DATES[slug] || ''}`;

    x.target = event.clientX;
    y.target = event.clientY;

    preview.style.pointerEvents = 'none';
    preview.classList.add('preview-visible');
    visible = true;
    token += 1;

    animate(
      preview,
      { opacity: [0, 1], x: [28, 28], y: [-110, -110], scale: [0.75, 1], rotate: [-4, 2] },
      { type: 'spring', stiffness: 350, damping: 25 },
    );
  };

  section.addEventListener(
    'mousemove',
    (event) => {
      if (!desktopQuery.matches) return;
      x.target = event.clientX;
      y.target = event.clientY;
    },
    { passive: true },
  );

  $$('[data-project-card]').forEach((card) => {
    card.addEventListener('mouseenter', (event) => show(card, event));
    card.addEventListener('mouseleave', hide);
  });

  previewController = { show, hide };
}

/* -------------------------------------------------------------------------- */
/*  Project filters                                                           */
/* -------------------------------------------------------------------------- */

function initFilters() {
  const buttons = $$('[data-filter]');
  if (!buttons.length) return;

  const flagshipList = $('#flagship-list');
  const moreWrapper = $('#more-projects-wrapper');
  const moreGrid = $('#more-projects-grid');
  const moreCount = $('#more-projects-count');

  const flagshipCards = flagshipList ? $$('[data-project-card]', flagshipList) : [];
  const moreCards = moreGrid ? $$('[data-project-card]', moreGrid) : [];

  const activeClasses = ['bg-[#18181b]', 'text-white', 'shadow-[2px_2px_0px_#ef4444]'];
  const inactiveClasses = ['bg-white', 'text-[#18181b]', 'shadow-[2px_2px_0px_#18181b]', 'hover:bg-[#fde047]'];

  const revealObserver = new IntersectionObserver(
    (entries) => {
      for (const entry of entries) {
        if (!entry.isIntersecting) continue;
        entry.target.classList.add('is-visible');
        revealObserver.unobserve(entry.target);
      }
    },
    { rootMargin: '0px 0px -50px 0px', threshold: 0.05 },
  );

  const isInViewport = (card) => {
    const rect = card.getBoundingClientRect();
    return rect.top < window.innerHeight - 50 && rect.bottom > 0;
  };

  const revealCard = (card) => {
    if (prefersReduced()) {
      card.classList.add('is-visible');
      return;
    }

    revealObserver.unobserve(card);
    const inView = isInViewport(card);
    card.classList.remove('is-visible');

    if (inView) {
      void card.offsetWidth;
      card.classList.add('is-visible');
    } else {
      revealObserver.observe(card);
    }
  };

  const applyFilter = (filter) => {
    buttons.forEach((button) => {
      const isActive = button.dataset.filter === filter;
      button.classList.remove(...activeClasses, ...inactiveClasses);
      button.classList.add(...(isActive ? activeClasses : inactiveClasses));
      button.setAttribute('aria-pressed', String(isActive));
    });

    const showFlagship = filter === 'all' || filter === 'Flagship';
    flagshipCards.forEach((card) => {
      card.hidden = !showFlagship;
      if (showFlagship) revealCard(card);
      else revealObserver.unobserve(card);
    });

    let visibleMore = [];

    if (filter === 'all') {
      visibleMore = moreCards;
    } else if (filter !== 'Flagship') {
      visibleMore = moreCards.filter((card) => card.dataset.category === filter);
    }

    moreCards.forEach((card) => {
      const show = visibleMore.includes(card);
      card.hidden = !show;
      if (show) revealCard(card);
      else revealObserver.unobserve(card);
    });

    if (moreWrapper) moreWrapper.hidden = visibleMore.length === 0;
    if (moreCount) moreCount.textContent = `${visibleMore.length} ${visibleMore.length === 1 ? 'project' : 'projects'}`;

    previewController.hide();
  };

  buttons.forEach((button) => {
    button.addEventListener('click', () => applyFilter(button.dataset.filter || 'all'));
  });
}

/* -------------------------------------------------------------------------- */
/*  Awards filters                                                            */
/* -------------------------------------------------------------------------- */

function initAwards() {
  const tabs = $$('[data-award-tab]');
  const grid = $('#awards-grid');
  if (!tabs.length || !grid) return;

  const cards = $$('[data-award-place]', grid);
  if (!cards.length) return;

  const activeClasses = ['bg-[#18181b]', 'text-white', 'shadow-[2px_2px_0px_#fde047]'];
  const inactiveClasses = ['bg-white', 'shadow-[2px_2px_0px_#18181b]', 'hover:bg-[#fde047]'];

  const applyTab = (filter, { initial = false } = {}) => {
    tabs.forEach((tab) => {
      const isActive = tab.dataset.awardTab === filter;
      tab.classList.remove(...activeClasses, ...inactiveClasses);
      tab.classList.add(...(isActive ? activeClasses : inactiveClasses));
      tab.setAttribute('aria-pressed', String(isActive));
    });

    cards.forEach((card) => {
      const show = filter === 'all' || card.dataset.awardPlace === filter;
      card.hidden = !show;
      // Cards hidden by a previous filter may not have been observed yet;
      // mark them visible so a filtered view never shows empty slots.
      if (show && !initial) card.classList.add('is-visible');
    });
  };

  tabs.forEach((tab) => {
    tab.addEventListener('click', () => applyTab(tab.dataset.awardTab || 'all'));
  });

  applyTab('all', { initial: true });
}

/* -------------------------------------------------------------------------- */
/*  Draggable elastic stickers                                                */
/* -------------------------------------------------------------------------- */

function initStickers() {
  const stickers = $$('.sticker-anchor');
  if (!stickers.length) return;

  stickers.forEach((anchor, index) => {
    const body = $('.sticker-body', anchor);
    if (!body) return;

    const enterY = parseFloat(getComputedStyle(body).getPropertyValue('--enter-y')) || (index < 2 ? -20 : 20);
    const delay = 0.5 + index * 0.1;

    if (!prefersReduced()) {
      animate(
        body,
        { opacity: [0, 1], scale: [0, 1], y: [enterY, 0] },
        {
          opacity: { duration: 0.2, delay, ease: 'easeOut' },
          scale: { type: 'spring', stiffness: 350, damping: 18, delay },
          y: { type: 'spring', stiffness: 350, damping: 18, delay },
        },
      );
    }

    if (prefersReduced()) return;

    let active = false;
    let pointerId = null;
    let startX = 0;
    let startY = 0;
    let baseX = 0;
    let baseY = 0;
    let x = 0;
    let y = 0;
    let snapAnimation = null;

    const apply = (nextX, nextY) => {
      anchor.style.transform = `translate3d(${nextX}px, ${nextY}px, 0)`;
    };

    const onPointerDown = (event) => {
      if (event.button !== undefined && event.button !== 0) return;

      if (snapAnimation) {
        snapAnimation.stop();
        snapAnimation = null;
        const matrix = new DOMMatrixReadOnly(getComputedStyle(anchor).transform);
        x = matrix.m41;
        y = matrix.m42;
      }

      active = true;
      pointerId = event.pointerId;
      startX = event.clientX;
      startY = event.clientY;
      baseX = x;
      baseY = y;

      anchor.classList.add('is-dragging');
      anchor.setPointerCapture?.(event.pointerId);
      event.preventDefault();
    };

    const onPointerMove = (event) => {
      if (!active || event.pointerId !== pointerId) return;

      x = baseX + (event.clientX - startX);
      y = baseY + (event.clientY - startY);
      apply(x, y);
    };

    const release = (event) => {
      if (!active || event.pointerId !== pointerId) return;
      active = false;
      anchor.classList.remove('is-dragging');
      anchor.releasePointerCapture?.(event.pointerId);

      snapAnimation = animate(
        anchor,
        { x: [x, 0], y: [y, 0] },
        { type: 'spring', stiffness: 320, damping: 18, mass: 0.8 },
      );

      snapAnimation.finished.then(() => {
        x = 0;
        y = 0;
        snapAnimation = null;
        apply(0, 0);
      });
    };

    anchor.addEventListener('pointerdown', onPointerDown);
    anchor.addEventListener('pointermove', onPointerMove);
    anchor.addEventListener('pointerup', release);
    anchor.addEventListener('pointercancel', release);
  });
}

/* -------------------------------------------------------------------------- */
/*  Resume modal                                                              */
/* -------------------------------------------------------------------------- */

function initResumeModal() {
  const modal = $('#resume-modal');
  if (!modal) return;

  const backdrop = $('#resume-backdrop');
  const panel = $('#resume-panel');
  const title = $('#resume-title');
  const openLink = $('#resume-open');
  const downloadLink = $('#resume-download');
  const closeButton = $('#resume-close');
  const pdfObject = $('#resume-object');

  const tabs = $$('[data-resume-tab]', modal);
  const fallbackTitle = $('.resume-fallback-title', modal);
  const fallbackOpen = $('.resume-fallback-open', modal);
  const fallbackDownload = $('.resume-fallback-download', modal);

  let currentVersion = 'main';
  let isOpen = false;
  let opener = null;
  let token = 0;

  const setVersion = (id) => {
    const version = RESUME_VERSIONS[id];
    if (!version) return;

    currentVersion = id;

    if (title) title.textContent = version.title;
    if (openLink) openLink.setAttribute('href', version.file);
    if (downloadLink) {
      downloadLink.setAttribute('href', version.file);
      downloadLink.setAttribute('download', version.title);
    }
    if (pdfObject) pdfObject.setAttribute('data', `${version.file}#view=FitH`);
    if (fallbackTitle) fallbackTitle.textContent = version.title;
    if (fallbackOpen) fallbackOpen.setAttribute('href', version.file);
    if (fallbackDownload) {
      fallbackDownload.setAttribute('href', version.file);
      fallbackDownload.setAttribute('download', version.title);
    }

    tabs.forEach((tab) => {
      const active = tab.dataset.resumeTab === id;
      tab.classList.toggle('bg-[#fde047]', active);
      tab.classList.toggle('text-[#18181b]', active);
      tab.classList.toggle('bg-white', !active);
      tab.classList.toggle('text-stone-600', !active);
      tab.classList.toggle('hover:bg-[#faf7ee]', !active);
      tab.setAttribute('aria-pressed', String(active));
    });
  };

  const openModal = () => {
    if (isOpen) return;
    isOpen = true;
    token += 1;
    opener = document.activeElement instanceof HTMLElement ? document.activeElement : null;

    modal.hidden = false;
    document.body.style.overflow = 'hidden';
    if (lenis) lenis.stop();
    setVersion(currentVersion);

    if (prefersReduced()) {
      if (backdrop) backdrop.style.opacity = '1';
      if (panel) {
        panel.style.opacity = '1';
        panel.style.transform = 'none';
      }
    } else {
      if (backdrop) animate(backdrop, { opacity: [0, 1] }, { duration: 0.25, ease: 'easeOut' });
      if (panel) {
        animate(
          panel,
          { opacity: [0, 1], scale: [0.95, 1], y: [15, 0], rotate: [-1, 0] },
          { type: 'spring', stiffness: 300, damping: 25 },
        );
      }
    }

    window.setTimeout(() => {
      if (isOpen && closeButton) closeButton.focus({ preventScroll: true });
    }, 60);
  };

  const closeModal = () => {
    if (!isOpen) return;
    isOpen = false;
    const currentToken = ++token;

    document.body.style.overflow = '';
    if (lenis) lenis.start();

    const restore = () => {
      if (currentToken !== token) return;
      modal.hidden = true;
      if (opener && document.contains(opener)) opener.focus({ preventScroll: true });
    };

    if (prefersReduced()) {
      restore();
      return;
    }

    if (backdrop) animate(backdrop, { opacity: 0 }, { duration: 0.2, ease: 'easeOut' });

    if (panel) {
      animate(
        panel,
        { opacity: 0, scale: 0.95, y: 15, rotate: 1 },
        { type: 'spring', stiffness: 300, damping: 25 },
      ).finished.then(restore);
    } else {
      restore();
    }
  };

  $$('[data-open-resume]').forEach((trigger) => {
    trigger.addEventListener('click', openModal);
  });

  if (backdrop) backdrop.addEventListener('click', closeModal);
  if (closeButton) closeButton.addEventListener('click', closeModal);

  tabs.forEach((tab) => {
    tab.addEventListener('click', () => setVersion(tab.dataset.resumeTab || 'main'));
  });

  modal.addEventListener('keydown', (event) => {
    if (event.key !== 'Tab' || !isOpen) return;

    const focusable = $$('a[href], button:not([disabled]), [tabindex]:not([tabindex="-1"])', modal).filter(
      (el) => el.offsetParent !== null,
    );

    if (!focusable.length) return;

    const first = focusable[0];
    const last = focusable[focusable.length - 1];

    if (event.shiftKey && document.activeElement === first) {
      event.preventDefault();
      last.focus();
    } else if (!event.shiftKey && document.activeElement === last) {
      event.preventDefault();
      first.focus();
    }
  });

  document.addEventListener('keydown', (event) => {
    if (event.key !== 'Escape') return;
    if (isOpen) closeModal();
    else if (mobileMenu && mobileMenu.isOpen()) mobileMenu.close();
  });

  setVersion('main');
}

/* -------------------------------------------------------------------------- */
/*  Copy email feedback                                                       */
/* -------------------------------------------------------------------------- */

function copyWithFallback(value) {
  const textarea = document.createElement('textarea');
  textarea.value = value;
  textarea.setAttribute('readonly', '');
  textarea.style.position = 'fixed';
  textarea.style.top = '-1000px';
  textarea.style.opacity = '0';
  document.body.appendChild(textarea);
  textarea.select();

  try {
    document.execCommand('copy');
  } catch {
    /* The clipboard API is unavailable in this browser. */
  }

  textarea.remove();
}

function initCopyEmail() {
  const button = $('#copy-email');
  if (!button) return;

  // The button carries the value to copy (a profile link here, an email on
  // other builds), so the same feedback logic works for any contact target.
  const value = button.dataset.copyValue || '';
  if (!value) return;
  const originalMarkup = button.innerHTML;
  const copiedMarkup =
    '<svg aria-hidden="true" class="lucide lucide-check w-3.5 h-3.5 text-[#22c55e]" fill="none" height="24" stroke="currentColor" stroke-linecap="round" stroke-linejoin="round" stroke-width="2" viewBox="0 0 24 24" width="24" xmlns="http://www.w3.org/2000/svg"><path d="M20 6 9 17l-5-5"></path></svg><span>Copied!</span>';

  let timer = null;

  button.addEventListener('click', async () => {
    try {
      if (navigator.clipboard && window.isSecureContext) {
        await navigator.clipboard.writeText(value);
      } else {
        copyWithFallback(value);
      }
    } catch {
      copyWithFallback(value);
    }

    button.innerHTML = copiedMarkup;
    window.clearTimeout(timer);
    timer = window.setTimeout(() => {
      button.innerHTML = originalMarkup;
    }, 2400);
  });
}

/* -------------------------------------------------------------------------- */
/*  Live Bengaluru (IST) clock                                                */
/* -------------------------------------------------------------------------- */

function initClock() {
  const clocks = $$('.js-ist-clock');
  if (!clocks.length) return;

  const format = () =>
    new Date().toLocaleTimeString('en-US', {
      timeZone: 'Asia/Kolkata',
      hour: '2-digit',
      minute: '2-digit',
      second: '2-digit',
      hour12: true,
    });

  const update = () => {
    const value = format();
    clocks.forEach((clock) => {
      clock.textContent = value;
    });
  };

  update();
  window.setInterval(update, 1000);
}

/* -------------------------------------------------------------------------- */
/*  Back to top                                                               */
/* -------------------------------------------------------------------------- */

function initBackToTop() {
  const button = $('#back-to-top');
  if (!button) return;

  let shown = false;
  let token = 0;

  const play = (keyframes, options) => {
    button.style.transition = 'none';
    const controls = animate(button, keyframes, options);
    controls.finished.finally(() => {
      button.style.transition = '';
    });
    return controls;
  };

  const setShown = (next) => {
    if (next === shown) return;
    shown = next;
    const currentToken = ++token;

    if (next) {
      button.hidden = false;

      if (prefersReduced()) {
        button.style.opacity = '1';
        button.style.transform = 'none';
        return;
      }

      play(
        { opacity: [0, 1], scale: [0.8, 1], rotate: [-10, 0] },
        { type: 'spring', stiffness: 350, damping: 25 },
      );
      return;
    }

    if (prefersReduced()) {
      button.hidden = true;
      return;
    }

    play({ opacity: 0, scale: 0.8, rotate: 10 }, { duration: 0.2, ease: 'easeOut' }).finished.then(() => {
      if (currentToken === token) button.hidden = true;
    });
  };

  const onScroll = () => setShown(window.scrollY > 400);

  window.addEventListener('scroll', onScroll, { passive: true });
  window.addEventListener('load', onScroll);
  onScroll();

  button.addEventListener('click', () => {
    if (lenis) {
      lenis.scrollTo(0, { duration: 1.2 });
    } else {
      window.scrollTo({ top: 0, behavior: prefersReduced() ? 'auto' : 'smooth' });
    }
  });
}

/* -------------------------------------------------------------------------- */
/*  Project card clicks + internal page transitions                           */
/* -------------------------------------------------------------------------- */

let transitionTimer = null;

function navigateTo(href) {
  const overlay = $('#page-transition');

  if (!overlay || prefersReduced()) {
    window.location.href = href;
    return;
  }

  overlay.classList.add('is-active');
  overlay.setAttribute('aria-hidden', 'false');

  window.clearTimeout(transitionTimer);
  transitionTimer = window.setTimeout(() => {
    window.location.href = href;
  }, 260);
}

function initPageTransitions() {
  $$('[data-project-card]').forEach((card) => {
    const slug = card.dataset.slug;
    if (!slug) return;

    card.addEventListener('click', (event) => {
      if (event.defaultPrevented) return;
      if (event.target instanceof Element && event.target.closest('a, button')) return;
      if (event.metaKey || event.ctrlKey || event.shiftKey || event.altKey) return;
      navigateTo(`/projects/${slug}`);
    });
  });

  document.addEventListener('click', (event) => {
    if (event.defaultPrevented || event.button !== 0) return;
    if (event.metaKey || event.ctrlKey || event.shiftKey || event.altKey) return;

    const link = event.target instanceof Element ? event.target.closest('a[href]') : null;
    if (!link) return;
    if (link.target && link.target !== '_self') return;
    if (link.hasAttribute('download')) return;

    const raw = link.getAttribute('href');
    if (!raw || raw.startsWith('mailto:') || raw.startsWith('tel:') || raw.startsWith('javascript:')) return;

    const url = new URL(link.href, window.location.href);
    if (url.origin !== window.location.origin) return;

    const samePath = url.pathname === window.location.pathname && url.search === window.location.search;

    if (samePath && url.hash.length > 1) {
      const target = document.getElementById(decodeURIComponent(url.hash.slice(1)));
      if (target) {
        event.preventDefault();

        // Sections should rest 70px below the fixed header. Lenis (and native
        // scrollIntoView) also subtract the document's scroll-padding-top, so
        // compensate for it to match the reference landing position.
        const scrollPadding =
          Number.parseFloat(getComputedStyle(document.documentElement).scrollPaddingTop) || 0;

        if (lenis) {
          lenis.scrollTo(target, { offset: scrollPadding - 70 });
        } else {
          target.scrollIntoView({ behavior: prefersReduced() ? 'auto' : 'smooth', block: 'start' });
          if (scrollPadding !== 70) window.scrollBy(0, scrollPadding - 70);
        }

        window.history.pushState(null, '', raw);
        return;
      }
    }

    if (samePath && !url.hash) {
      event.preventDefault();
      if (lenis) lenis.scrollTo(0, { duration: 1.2 });
      else window.scrollTo({ top: 0, behavior: prefersReduced() ? 'auto' : 'smooth' });
      return;
    }

    const looksLikeAsset = /\.[a-z0-9]{2,5}$/i.test(url.pathname);
    const isInternalPath = raw.startsWith('/') && !raw.startsWith('//') && !looksLikeAsset;

    if (isInternalPath) {
      event.preventDefault();
      navigateTo(`${url.pathname}${url.search}${url.hash}`);
    }
  });

  window.addEventListener('pageshow', () => {
    const overlay = $('#page-transition');
    if (!overlay) return;
    overlay.classList.remove('is-active');
    overlay.setAttribute('aria-hidden', 'true');
  });
}

/* -------------------------------------------------------------------------- */
/*  Boot                                                                      */
/* -------------------------------------------------------------------------- */

function initInitialHash() {
  const hash = window.location.hash;
  if (!hash || hash.length < 2) return;

  const target = document.getElementById(decodeURIComponent(hash.slice(1)));
  if (!target) return;

  // Native hash scrolling respects scroll-padding-top (104px); pull the
  // section up so it rests 70px below the fixed header, like in-page anchors.
  const align = () => {
    const top = target.getBoundingClientRect().top;
    if (Math.abs(top - 70) > 2) window.scrollTo(0, window.scrollY + top - 70);
  };

  requestAnimationFrame(() => requestAnimationFrame(align));
  window.addEventListener('load', align, { once: true });
  window.setTimeout(align, 700);
}

function init() {
  initInitialHash();
  initLenis();
  initTicker();

  initScrollProgress();
  initHero();
  initTypewriter();
  initReveals();
  initCounters();
  initTimelineProgress();
  initNav();
  initMobileMenu();
  initCursor();
  initPreview();
  initFilters();
  initAwards();
  initStickers();
  initResumeModal();
  initCopyEmail();
  initClock();
  initBackToTop();
  initPageTransitions();
}

if (document.readyState === 'loading') {
  document.addEventListener('DOMContentLoaded', init, { once: true });
} else {
  init();
}
