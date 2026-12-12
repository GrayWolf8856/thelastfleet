// The linked deck photographs also work without JavaScript.
(() => {
  const tools = document.querySelector('.model-tools');
  const search = tools.querySelector('input');
  const category = tools.querySelector('select');
  const results = document.querySelector('.model-results');
  const cards = [...document.querySelectorAll('.model-grid li')];
  const viewer = document.querySelector('.model-viewer');
  const droneButton = viewer.querySelector('.drone');
  const picture = viewer.querySelector('img');
  const supportsDialog = typeof viewer.showModal === 'function';
  let shown = cards, current, view = 'deck';
  const name = card => card.querySelector('b').textContent;

  function filter() {
    const words = search.value.toLowerCase().trim().split(/\s+/);
    shown = cards.filter(card => {
      const text = (card.textContent + ' ' + card.dataset.ship).toLowerCase();
      card.hidden = !!(category.value && category.value !== card.dataset.group) ||
                    !words.every(word => text.includes(word));
      return !card.hidden;
    });
    results.hidden = shown.length === cards.length;
    results.querySelector('span').textContent = shown.length
      ? shown.length + (shown.length === 1 ? ' result' : ' results') : 'No matches';
    if (window.scrollY > 200) {
      document.querySelector('.model-grid').scrollIntoView({behavior:'instant'});
    }
  }
  function reset() {
    search.value = category.value = '';
    filter();
  }
  search.addEventListener('input', filter);
  category.addEventListener('change', filter);
  results.querySelector('button').addEventListener('click', () => {reset(); search.focus();});

  function display(card, drone = false) {
    current = card;
    const {ship,shared} = card.dataset;
    const photos = card.querySelector('a').dataset;
    droneButton.hidden = !photos.drone;
    droneButton.setAttribute('aria-pressed', String(drone));
    viewer.querySelectorAll('[data-view]').forEach(button =>
      button.setAttribute('aria-pressed', String(!drone && button.dataset.view === view)));
    const caption = drone ? 'Drone model' : view === 'deck' ? 'Model shown on the ' + ship : 'Studio view';
    picture.src = drone ? photos.drone : photos[view] + '.jpg';
    picture.alt = name(card) + ' · ' + caption;
    viewer.querySelector('small').textContent = card.querySelector('small').textContent +
      '  /  ' + (shown.indexOf(card) + 1) + ' of ' + shown.length;
    viewer.querySelector('h2').textContent = name(card);
    viewer.querySelector('.model-info').textContent = caption + (shared ? ' · Same model as ' + shared : '');
    viewer.querySelectorAll('.model-actions > button').forEach(button => button.disabled = shown.length < 2);
  }
  droneButton.onclick = () => display(current, true);
  function setView(next) {
    view = next;
    tools.querySelectorAll('[data-view]').forEach(button =>
      button.setAttribute('aria-pressed', String(button.dataset.view === view)));
    for (const card of cards) {
      const a = card.querySelector('a');
      a.href = a.dataset[view] + '.jpg';
      a.querySelector('img').src = a.dataset[view] + '-small.jpg';
    }
    if (viewer.open) display(current);
  }
  document.querySelectorAll('[data-view]').forEach(button =>
    button.addEventListener('click', () => setView(button.dataset.view)));
  tools.hidden = false;
  if (!supportsDialog) return;

  function open(card) {
    if (card.hidden) reset();
    display(card);
    if (!viewer.open) viewer.showModal();
  }
  function step(delta) {
    const index = (shown.indexOf(current) + delta + shown.length) % shown.length;
    display(shown[index]);
    history.replaceState(history.state, '', '#' + current.id);
  }
  for (const card of cards) {
    const link = card.querySelector('a');
    link.setAttribute('aria-haspopup', 'dialog');
    link.addEventListener('click', event => {
      if (event.metaKey || event.ctrlKey || event.shiftKey || event.altKey) return;
      event.preventDefault();
      history.pushState({gallery:true}, '', '#' + card.id);
      open(card);
    });
  }
  // User dismissal changes the URL. Browser navigation just reflects it.
  // Keep those paths separate so a delayed close cannot undo Forward.
  function dismiss() {
    viewer.close();
    if (history.state?.gallery) history.back();
    else history.replaceState(null, '', location.href.split('#')[0]);
  }
  viewer.addEventListener('cancel', event => {
    event.preventDefault();
    dismiss();
  });
  viewer.querySelector('.model-top button').onclick = dismiss;
  viewer.querySelector('.model-actions > button:first-child').onclick = () => step(-1);
  viewer.querySelector('.model-actions > button:last-child').onclick = () => step(1);
  let start;
  picture.addEventListener('touchstart', event => {
    start = event.touches.length === 1 ? event.touches[0] : null;
  }, {passive:true});
  picture.addEventListener('touchend', event => {
    if (!start || window.visualViewport?.scale > 1) return;
    const end = event.changedTouches[0];
    const dx = end.clientX - start.clientX;
    if (Math.abs(dx) > Math.max(55, Math.abs(end.clientY - start.clientY))) step(dx < 0 ? 1 : -1);
    start = null;
  });
  viewer.addEventListener('keydown', event => {
    if (event.key === 'ArrowLeft') step(-1);
    if (event.key === 'ArrowRight') step(1);
  });
  viewer.addEventListener('click', event => {
    if (event.target === viewer) dismiss();
  });
  function followLink() {
    const target = cards.find(card => '#' + card.id === location.hash);
    if (target) open(target);
    else if (viewer.open) viewer.close();
  }
  window.addEventListener('hashchange', followLink);
  followLink();
})();
