'use strict';

(() => {
  if (!document.body.matches('.portfolio-v3')) return;
  const reduced = window.matchMedia('(prefers-reduced-motion: reduce)');
  const small = window.matchMedia('(max-width: 760px)');
  const clamp = value => Math.max(0, Math.min(1, value));
  const chapters = [...document.querySelectorAll('#music, #drive, #growth, #bike, #care')];
  const gallery = document.querySelector('.music-gallery');
  const coupon = document.querySelector('.coupon-visual');
  const about = document.querySelector('#about');
  const progress = document.querySelector('.reading-progress');
  const dock = document.querySelector('.chapter-dock');
  const dockLinks = [...dock.querySelectorAll('a')];
  const images = [...document.querySelectorAll('.care-photograph, .bike-visual')];
  const parallaxTargets = [gallery, coupon, ...images].filter(Boolean);
  const inView = new Set();
  const animations = new Set();
  let frame = 0;
  let current = '';
  let pageHeight = document.documentElement.scrollHeight;

  function play(element, keyframes, options) {
    if (reduced.matches || !element.animate) return;
    const animation = element.animate(keyframes, options);
    animations.add(animation);
    animation.finished.catch(() => {}).finally(() => animations.delete(animation));
  }

  // One shared frame per scroll event; never a continuously running animation loop.
  function schedule() {
    if (!frame && !document.hidden) frame = requestAnimationFrame(render);
  }
  function render() {
    frame = 0;
    const height = window.innerHeight;
    const scroll = window.scrollY;
    // Read layout before applying any styles.
    const chapterBoxes = chapters.map(element => ({element, box: element.getBoundingClientRect()}));
    const targets = [...inView].map(element => ({element, box: element.getBoundingClientRect()}));
    const aboutTop = about.getBoundingClientRect().top;
    const pageProgress = clamp(scroll / Math.max(1, pageHeight - height));
    const active = chapterBoxes.filter(({box}) => box.top <= height * .42).at(-1)?.element;
    const dockVisible = chapterBoxes[0].box.top < height * .35 && aboutTop > height * .7;

    progress.style.transform = `scaleX(${pageProgress})`;
    if (dock.hidden === dockVisible) dock.hidden = !dockVisible;
    if (active && active.id !== current) {
      current = active.id;
      dockLinks.forEach(link => {
        const selected = link.hash === `#${current}`;
        if (selected) link.setAttribute('aria-current', 'location');
        else link.removeAttribute('aria-current');
      });
    }

    for (const {element, box} of targets) {
      const p = clamp((height * .86 - box.top) / (box.height + height * .24));
      if (element === coupon) {
        const stage = reduced.matches ? 2 : Math.min(2, Math.floor(p * 3));
        element.dataset.scrollStage = String(stage);
        element.style.setProperty('--path-progress', reduced.matches ? 1 : p);
      }
      if (reduced.matches) continue;
      if (element === gallery) {
        element.style.setProperty('--gallery-scale', small.matches ? 1 : .94 + .06 * clamp(p * 2.4));
        element.style.setProperty('--image-pan', `${(p - .5) * (small.matches ? 10 : 32)}px`);
      } else if (element !== coupon) {
        element.style.setProperty('--image-pan', `${(p - .5) * (small.matches ? 8 : 24)}px`);
      }
    }
  }

  if ('IntersectionObserver' in window) {
    const viewportObserver = new IntersectionObserver(entries => {
      entries.forEach(entry => {
        if (entry.isIntersecting) inView.add(entry.target);
        else inView.delete(entry.target);
      });
      schedule();
    }, {rootMargin: '120px 0px'});
    parallaxTargets.forEach(element => viewportObserver.observe(element));

    const revealObserver = new IntersectionObserver(entries => {
      for (const entry of entries) {
        if (!entry.isIntersecting) continue;
        const element = entry.target;
        revealObserver.unobserve(element);
        if (element.matches('.music-gallery')) {
          element.querySelectorAll('figure').forEach((figure, i) => {
            play(figure, [
              {clipPath:'inset(18% 0 0 0)', transform:'translateY(42px)', opacity:.35},
              {clipPath:'inset(0% 0 0 0)', transform:'translateY(0)', opacity:1}
            ], {duration:1000, delay:i * 110, easing:'cubic-bezier(.16,1,.3,1)', fill:'backwards'});
          });
        } else if (element.matches('.music-intro h1')) {
          element.querySelectorAll('.title-line > span').forEach((line, i) => {
            play(line, [{transform:'translateY(110%)'}, {transform:'translateY(0)'}],
              {duration:850, delay:i * 100, easing:'cubic-bezier(.16,1,.3,1)', fill:'backwards'});
          });
        } else {
          const items = element.matches('.project-copy') ? [...element.children] : [element];
          items.forEach((item, i) => play(item,
            [{opacity:0, transform:`translateY(${small.matches ? 16 : 28}px)`}, {opacity:1, transform:'translateY(0)'}],
            {duration:720, delay:Math.min(i * 65, 260), easing:'cubic-bezier(.22,1,.36,1)', fill:'backwards'}));
        }
      }
    }, {threshold:.08, rootMargin:'0px 0px -35px'});
    document.querySelectorAll('.music-intro h1, .music-gallery, .music-intro .music-description, .music-summary, .festival-browser, .company-heading, .project-copy, .message-visual, .bike-visual, .care-section .lead-visual, .career-row').forEach(element => revealObserver.observe(element));
  }

  function refresh() {
    pageHeight = document.documentElement.scrollHeight;
    schedule();
  }
  window.addEventListener('scroll', schedule, {passive:true});
  window.addEventListener('resize', refresh, {passive:true});
  window.addEventListener('load', refresh, {once:true});
  window.addEventListener('pageshow', refresh);
  document.addEventListener('visibilitychange', () => {
    if (document.hidden) { cancelAnimationFrame(frame); frame = 0; }
    else refresh();
  });
  if ('ResizeObserver' in window) new ResizeObserver(refresh).observe(document.querySelector('main'));
  document.fonts?.ready.then(refresh);
  reduced.addEventListener('change', () => {
    animations.forEach(animation => animation.cancel());
    parallaxTargets.forEach(element => {
      element.style.removeProperty('--image-pan');
      element.style.removeProperty('--gallery-scale');
    });
    refresh();
  });
  refresh();
})();
