'use strict';

const header = document.querySelector('.header');
function updateHeader() { header?.classList.toggle('scrolled', window.scrollY > 15); }
window.addEventListener('scroll', updateHeader, { passive: true });
updateHeader();

const filters = [...document.querySelectorAll('[data-filter]')];
const cards = [...document.querySelectorAll('[data-category]')];
for (const button of filters) {
  button.addEventListener('click', () => {
    const filter = button.dataset.filter;
    for (const item of filters) {
      const active = item === button;
      item.classList.toggle('active', active);
      item.setAttribute('aria-pressed', String(active));
    }
    let count = 0;
    for (const card of cards) {
      card.hidden = filter !== 'all' && card.dataset.category !== filter;
      card.classList.add('visible');
      if (!card.hidden) count++;
    }
    const status = document.querySelector('#filter-status');
    if (status) status.textContent = `${button.textContent.trim()} · 프로젝트 ${count}개`;
  });
}

for (const button of document.querySelectorAll('[data-step]')) {
  button.addEventListener('click', () => {
    for (const step of document.querySelectorAll('[data-step]')) {
      const active = step === button;
      step.classList.toggle('active', active);
      step.setAttribute('aria-pressed', String(active));
    }
    for (const panel of document.querySelectorAll('[data-panel]')) {
      panel.hidden = panel.dataset.panel !== button.dataset.step;
    }
  });
}

const timings = [...document.querySelectorAll('[data-timing]')];
timings.forEach((button, index) => button.addEventListener('click', () => {
  for (const item of timings) {
    item.classList.toggle('active', item === button);
    item.setAttribute('aria-pressed', String(item === button));
  }
  document.querySelector('#timing-label').textContent = button.dataset.timing;
  document.querySelector('#timing-indicator').style.left = `${index / (timings.length - 1) * 100}%`;
}));

document.querySelector('.print-button')?.addEventListener('click', () => window.print());

for (const button of document.querySelectorAll('[data-showcase]')) {
  button.addEventListener('click', () => {
    for (const item of document.querySelectorAll('[data-showcase]')) {
      const active = item === button;
      item.classList.toggle('active', active);
      item.setAttribute('aria-pressed', String(active));
    }
    for (const panel of document.querySelectorAll('[data-showcase-panel]')) {
      panel.hidden = panel.dataset.showcasePanel !== button.dataset.showcase;
    }
  });
}

if ('IntersectionObserver' in window) {
  const tocLinks = [...document.querySelectorAll('.case-toc a')];
  const tocObserver = new IntersectionObserver(entries => {
    for (const entry of entries) {
      if (!entry.isIntersecting) continue;
      for (const link of tocLinks) {
        const active = link.hash === `#${entry.target.id}`;
        link.classList.toggle('active', active);
        if (active) link.setAttribute('aria-current', 'location');
        else link.removeAttribute('aria-current');
      }
    }
  }, { rootMargin: '-12% 0px -60% 0px' });
  for (const link of tocLinks) {
    const target = document.querySelector(link.hash);
    if (target) tocObserver.observe(target);
  }
  if (!window.matchMedia('(prefers-reduced-motion: reduce)').matches) {
    const revealObserver = new IntersectionObserver(entries => {
      for (const entry of entries) {
        if (entry.isIntersecting) {
          entry.target.classList.add('visible');
          revealObserver.unobserve(entry.target);
        }
      }
    }, { threshold: 0.06 });
    for (const target of document.querySelectorAll('.work-card, .approach-list article, .timeline article')) {
      if (target.getBoundingClientRect().top > window.innerHeight) {
        target.classList.add('reveal-ready');
        revealObserver.observe(target);
      }
    }
  }
}

for (const button of document.querySelectorAll('[data-booking]')) {
  button.addEventListener('click', () => {
    const comparison = button.closest('.booking-compare');
    for (const item of comparison.querySelectorAll('[data-booking]')) {
      const active = item === button;
      item.classList.toggle('active', active);
      item.setAttribute('aria-pressed', String(active));
    }
    for (const panel of comparison.querySelectorAll('[data-booking-panel]')) {
      panel.hidden = panel.dataset.bookingPanel !== button.dataset.booking;
    }
  });
}

// Each festival shows its own participation design; independent groups per page.
document.querySelectorAll('.festival-browser').forEach((browser) => {
  const buttons = browser.querySelectorAll('[data-festival]');
  const panels = browser.querySelectorAll('[data-festival-panel]');
  buttons.forEach((button) => button.addEventListener('click', () => {
    buttons.forEach((item) => item.setAttribute('aria-pressed', String(item === button)));
    panels.forEach((panel) => { panel.hidden = panel.dataset.festivalPanel !== button.dataset.festival; });
  }));
});
