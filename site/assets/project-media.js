'use strict';
(() => {
  const dialog = document.querySelector('.media-dialog');
  if (!dialog) return;
  const image = dialog.querySelector('.media-dialog-image');
  const caption = dialog.querySelector('#media-dialog-caption');
  const sizeButton = dialog.querySelector('.media-dialog-size');
  sizeButton.addEventListener('click', () => {
    const original=dialog.classList.toggle('is-original');
    sizeButton.setAttribute('aria-pressed', String(original));
    sizeButton.textContent=original?'화면에 맞추기':'원본 크기';
  });
  const closeButton = dialog.querySelector('.media-dialog-close');
  const reduced = matchMedia('(prefers-reduced-motion: reduce)');
  let opener, previousOverflow, closing = false;
  document.querySelectorAll('.media-enlarge').forEach(button => {
    button.addEventListener('click', () => {
      if (dialog.open || closing) return;
      opener = button;
      dialog.classList.remove('is-original');
      sizeButton.setAttribute('aria-pressed','false');
      sizeButton.textContent='원본 크기';
      image.src = button.dataset.image;
      image.alt = button.querySelector('img').alt;
      caption.textContent = button.dataset.caption;
      previousOverflow = document.body.style.overflow;
      document.body.style.overflow = 'hidden';
      dialog.showModal();
      closeButton.focus({preventScroll:true});
      if (!reduced.matches) dialog.animate(
        [{opacity:0,transform:'translateY(8px) scale(.99)'},{opacity:1,transform:'translateY(0) scale(1)'}],
        {duration:320,easing:'cubic-bezier(.22,1,.36,1)'}
      );
    });
  });
  async function close() {
    if (!dialog.open || closing) return;
    closing = true;
    if (!reduced.matches) {
      const motion = dialog.animate([{opacity:1},{opacity:0}],{duration:180,fill:'both'});
      await motion.finished.catch(() => {});
      dialog.close();
      motion.cancel();
    } else dialog.close();
    document.body.style.overflow = previousOverflow;
    opener?.focus({preventScroll:true});
    closing = false;
  }
  closeButton.addEventListener('click',close);
  dialog.addEventListener('cancel',event => {event.preventDefault();close();});
  dialog.addEventListener('click',event => {
    if (event.target !== dialog) return;
    const box=dialog.getBoundingClientRect();
    if (event.clientX<box.left || event.clientX>box.right || event.clientY<box.top || event.clientY>box.bottom) close();
  });
})();
