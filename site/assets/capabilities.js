'use strict';
(() => {
  // A second navigation can legitimately cancel the browser's page transition.
  for (const name of ['pageswap', 'pagereveal']) {
    window.addEventListener(name, event => {
      event.viewTransition?.ready.catch(() => {});
      event.viewTransition?.finished.catch(() => {});
    });
  }
  const reduced = matchMedia('(prefers-reduced-motion: reduce)');
  const hover = matchMedia('(hover: hover) and (min-width: 761px)');
  const capabilities = [...document.querySelectorAll('.capability')];
  let closeTimer;
  const menuMotions = new WeakMap();
  function setOpen(item, open) {
    const trigger = item.querySelector('button');
    const panel = item.querySelector('.capability-links');
    if ((trigger.getAttribute('aria-expanded') === 'true') === open) return Promise.resolve();
    // Capture an interrupted transition before cancelling it, so rapid movement never snaps.
    const previous = menuMotions.get(panel);
    const wasHidden = panel.hidden;
    const startStyle = getComputedStyle(panel);
    const startFrame = {
      opacity: wasHidden ? 0 : startStyle.opacity,
      transform: wasHidden ? 'translateY(-5px)' : startStyle.transform,
      height: wasHidden ? '0px' : `${panel.getBoundingClientRect().height}px`,
      paddingTop: wasHidden ? '0px' : startStyle.paddingTop,
      paddingBottom: wasHidden ? '0px' : startStyle.paddingBottom,
      marginBottom: wasHidden ? '0px' : startStyle.marginBottom
    };
    previous?.cancel();
    trigger.setAttribute('aria-expanded', String(open));
    item.classList.toggle('is-open', open);
    panel.inert = !open;
    panel.hidden = false;
    if (reduced.matches || !panel.animate) { panel.hidden = !open; return Promise.resolve(); }
    const natural = getComputedStyle(panel);
    const endFrame = {
      opacity: open ? 1 : 0,
      transform: open ? 'translateY(0)' : 'translateY(-5px)',
      height: open ? `${panel.getBoundingClientRect().height}px` : '0px',
      paddingTop: open ? natural.paddingTop : '0px',
      paddingBottom: open ? natural.paddingBottom : '0px',
      marginBottom: open ? natural.marginBottom : '0px'
    };
    // Desktop panels float; only mobile panels expand the document flow.
    if (hover.matches) {
      for (const key of ['height','paddingTop','paddingBottom','marginBottom']) {
        delete startFrame[key]; delete endFrame[key];
      }
    }
    const motion = panel.animate([startFrame,endFrame], {
      duration: open ? 340 : 230, easing:'cubic-bezier(.22,1,.36,1)', fill:'both'
    });
    menuMotions.set(panel,motion);
    return motion.finished.then(() => {
      if (menuMotions.get(panel) !== motion) return;
      panel.hidden = !open;
      motion.cancel();
      menuMotions.delete(panel);
    }).catch(() => {});
  }
  function openOnly(item) { capabilities.forEach(other => setOpen(other, other === item)); }
  capabilities.forEach(item => {
    const button = item.querySelector('button');
    item.addEventListener('pointerenter', event => {
      if (!hover.matches || event.pointerType === 'touch') return;
      clearTimeout(closeTimer);
      openOnly(item);
    });
    item.addEventListener('pointerleave', () => {
      if (!hover.matches) return;
      closeTimer = setTimeout(() => {
        if (!item.contains(document.activeElement)) setOpen(item, false);
      }, 160);
    });
    button.addEventListener('click', event => {
      const alreadyOpen = button.getAttribute('aria-expanded') === 'true';
      // A pointer click after hover must keep the newly exposed links available.
      if (hover.matches && event.detail > 0 && alreadyOpen) return;
      if (alreadyOpen) setOpen(item, false); else openOnly(item);
    });
    item.addEventListener('focusout', () => {
      setTimeout(() => { if (!item.contains(document.activeElement) && !item.matches(':hover')) setOpen(item, false); }, 0);
    });
    item.addEventListener('keydown', event => {
      if (event.key === 'Escape') { setOpen(item, false); button.focus(); }
    });
    item.querySelectorAll('a').forEach(link => link.addEventListener('click', async event => {
      // Project links now navigate to dedicated pages; keep native browser behavior.
      if (!link.getAttribute('href').startsWith('#')) return;
      event.preventDefault();
      const closing = setOpen(item, false);
      const target = document.getElementById(link.hash.slice(1));
      if (target) {
        target.tabIndex = -1; target.focus({preventScroll: true});
        await closing;
        history.pushState(null, '', link.hash);
        target.scrollIntoView({behavior: reduced.matches ? 'instant' : 'smooth', block:'start'});
      }
    }));
  });
  document.addEventListener('pointerdown', event => {
    if (!event.target.closest('.capability')) capabilities.forEach(item => setOpen(item, false));
  });
  hover.addEventListener('change', () => capabilities.forEach(item => setOpen(item, false)));
  document.querySelector('.print-button')?.addEventListener('click', () => print());

  const projects = [...document.querySelectorAll('[data-project]')];
  const dock = document.querySelector('.chapter-dock');
  const progress = document.querySelector('.reading-progress');
  const sectionNav = document.querySelector('.detail-sections');
  const sectionLinks = [...(sectionNav?.querySelectorAll('a[href^="#"]') || [])];
  const sectionTargets = sectionLinks.map(link => document.querySelector(link.hash));
  let activeSection = -1;
  function updateSectionNav() {
    if (!sectionNav) return;
    const threshold = Math.max(120, innerHeight * .22);
    const atBottom = scrollY + innerHeight >= document.documentElement.scrollHeight - 3;
    const index = atBottom ? sectionTargets.length - 1 : Math.max(0, sectionTargets.findLastIndex(section => section && section.getBoundingClientRect().top <= threshold));
    if (index !== activeSection) {
      activeSection = index;
      sectionLinks.forEach((link, i) => {
        if (i === index) link.setAttribute('aria-current', 'location');
        else link.removeAttribute('aria-current');
      });
    }
    const link = sectionLinks[index];
    sectionNav.style.setProperty('--section-left', `${link.offsetLeft}px`);
    sectionNav.style.setProperty('--section-width', `${link.offsetWidth}px`);
  }
  const inView = new Set();
  const animations = new Set();
  let frame = 0;
  let pageHeight = document.documentElement.scrollHeight;
  let current = -1;
  let dockVisible = false;
  let dockMotion;
  function showDock(visible) {
    if (!dock || dockVisible === visible) return;
    dockVisible = visible;
    const opacity = dock.hidden ? 0 : getComputedStyle(dock).opacity;
    dockMotion?.cancel();
    dock.hidden = false;
    dock.inert = !visible;
    if (reduced.matches) { dock.hidden = !visible; return; }
    const motion = dock.animate([{opacity}, {opacity:visible ? 1 : 0}], {duration:280,easing:'ease-out',fill:'both'});
    dockMotion = motion;
    motion.finished.then(() => {
      if (dockMotion !== motion) return;
      dock.hidden = !visible; motion.cancel();
    }).catch(() => {});
  }
  const clamp = n => Math.max(0, Math.min(1, n));
  function animate(element, frames, options) {
    if (reduced.matches || !element.animate) return;
    const animation = element.animate(frames, options);
    animations.add(animation);
    animation.finished.catch(() => {}).finally(() => animations.delete(animation));
  }
  function render() {
    frame = 0;
    const height = innerHeight;
    const boxes = projects.map(element => element.getBoundingClientRect());
    const visuals = [...inView].map(element => ({element, box:element.getBoundingClientRect()}));
    const index = boxes.findLastIndex(box => box.top < height * .42);
    progress.style.transform = `scaleX(${clamp(scrollY / Math.max(1,pageHeight-height))})`;
    updateSectionNav();
    if (dock && boxes.length) {
      showDock(index >= 0 && boxes.at(-1).bottom >= height * .35);
      if (index >= 0 && index !== current) {
        current = index;
        dock.querySelector('.current-project').textContent = projects[index].dataset.title;
        const next = projects[index + 1];
        const link = dock.querySelector('.next-project');
        link.href = next ? `#${next.id}` : '#capabilities';
        link.textContent = next ? '다음 프로젝트' : '역량 다시 보기';
      }
    }
    visuals.forEach(({element,box}) => {
      const p = clamp((height * .85-box.top)/(height*.4+box.height));
      element.style.setProperty('--visual-pan', `${reduced.matches ? 0 : (p-.5)*35}px`);
      const step = reduced.matches ? 2 : Math.min(2,Math.floor(p*3));
      element.querySelectorAll('.visual-flow li').forEach((li,i) => li.classList.toggle('is-active', i<=step));
    });
  }
  function schedule() { if (!frame && !document.hidden) frame=requestAnimationFrame(render); }
  function refresh() { pageHeight=document.documentElement.scrollHeight; schedule(); }
  if ('IntersectionObserver' in window) {
    const reveal = new IntersectionObserver(entries => entries.forEach(entry => {
      if (!entry.isIntersecting) return;
      reveal.unobserve(entry.target);
      entry.target.classList.add('is-visible');
      const media = entry.target.matches('.company-preview,.project-card-image,.media-item');
      animate(entry.target,
        media ? [{clipPath:'inset(7% 0 7% 0)',opacity:.6},{clipPath:'inset(0% 0 0% 0)',opacity:1}]
          : [{opacity:.45,transform:'translateY(12px)'},{opacity:1,transform:'translateY(0)'}],
        {duration:media ? 850 : 620,easing:'cubic-bezier(.22,1,.36,1)',fill:'backwards'});
      if (entry.target.matches('.music-art')) entry.target.querySelectorAll('.music-landscape,.music-posters').forEach((image,i) => {
        animate(image,[{opacity:.3,transform:'translateY(8px)'},{opacity:1,transform:'translateY(0)'}],{duration:850,delay:i*100,easing:'cubic-bezier(.22,1,.36,1)',fill:'backwards'});
      });
    }),{threshold:.08});
    document.querySelectorAll('.company-preview,.company-heading,.project-card-image,.media-item,.collection-heading,.capability-stage,.project-copy,.case-context>div,.outcome-stage,.case-reflection>div').forEach(element => reveal.observe(element));
    const visibility = new IntersectionObserver(entries => {
      entries.forEach(entry => entry.isIntersecting ? inView.add(entry.target) : inView.delete(entry.target)); schedule();
    },{rootMargin:'80px'});
    document.querySelectorAll('.project-visual').forEach(element => visibility.observe(element));
  }
  document.querySelectorAll('.overview h1>span').forEach((line, i) => {
    animate(line,[{opacity:0,transform:'translateY(14px)'},{opacity:1,transform:'translateY(0)'}],
      {duration:650,delay:i*100,easing:'cubic-bezier(.22,1,.36,1)',fill:'backwards'});
  });
  window.addEventListener('scroll',schedule,{passive:true});
  window.addEventListener('resize',refresh,{passive:true});
  window.addEventListener('load',refresh,{once:true});
  window.addEventListener('pageshow',refresh);
  if ('ResizeObserver' in window) new ResizeObserver(refresh).observe(document.querySelector('main'));
  document.fonts?.ready.then(refresh);
  reduced.addEventListener('change',() => {
    animations.forEach(animation => animation.cancel());
    capabilities.forEach(item => {
      const panel = item.querySelector('.capability-links');
      menuMotions.get(panel)?.cancel(); menuMotions.delete(panel);
      panel.hidden = item.querySelector('button').getAttribute('aria-expanded') !== 'true';
    });
    dockMotion?.cancel(); if (dock) dock.hidden = !dockVisible;
    refresh();
  });
  document.addEventListener('visibilitychange',() => {if(document.hidden){cancelAnimationFrame(frame);frame=0;}else refresh();});
  refresh();
  // Keep previously shared home anchors useful after the page split.
  if (document.body.classList.contains('portfolio')) {
    const oldProject = location.hash.slice(1);
    const ids = ['music','drive','fragrance','care','upgrade','growth','bike-case','bike','sports','dutyfree','d2c','seat48','bundle','senior','wifi','pss'];
    if (ids.includes(oldProject)) location.replace(`${oldProject}.html`);
    if (oldProject === 'company-hankook') location.replace('hankook.html');
    if (oldProject === 'company-jeju') location.replace('jeju.html');
  }
})();
