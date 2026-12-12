(() => {
  const viewer = document.querySelector('.study-viewer');
  if (!viewer || typeof viewer.showModal !== 'function') return;
  const entries = [...document.querySelectorAll('.studies .study')];
  const image = viewer.querySelector('img');
  const original = viewer.querySelector('a');
  let index = 0;
  let touch;

  function show(n) {
    index = (n + entries.length) % entries.length;
    const entry = entries[index];
    const title = entry.querySelector('strong').textContent;
    image.alt = entry.querySelector('img').alt;
    image.src = original.href = entry.href;
    viewer.querySelector('#study-title').textContent = title;
    viewer.querySelector('#study-count').textContent = (index + 1) + ' / ' + entries.length;
  }

  entries.forEach((entry, i) => entry.addEventListener('click', event => {
    if (event.metaKey || event.ctrlKey || event.altKey || event.shiftKey) return;
    event.preventDefault();
    show(i);
    viewer.showModal();
  }));
  viewer.querySelector('[data-prev]').onclick = () => show(index - 1);
  viewer.querySelector('[data-next]').onclick = () => show(index + 1);
  viewer.querySelector('[data-close]').onclick = () => viewer.close();
  viewer.addEventListener('keydown', e => {
    if (e.key === 'ArrowLeft') show(index - 1);
    if (e.key === 'ArrowRight') show(index + 1);
  });
  image.addEventListener('touchstart', e => {
    touch = e.touches.length === 1 ? e.touches[0] : null;
  }, {passive: true});
  image.addEventListener('touchend', e => {
    if (!touch || e.touches.length) return;
    const dx = e.changedTouches[0].clientX - touch.clientX;
    const dy = e.changedTouches[0].clientY - touch.clientY;
    touch = null;
    if (Math.abs(dx) > Math.max(48, Math.abs(dy) * 1.5)) show(index + (dx < 0 ? 1 : -1));
  }, {passive: true});
})();
