// Progressive enhancement. Every boat and its unlock route are in the page source.
(() => {
  const filters = document.querySelector('#boat-filters');
  const query = filters.querySelector('#boat-query');
  const location = filters.querySelector('#boat-location');
  const group = filters.querySelector('#boat-group');
  const mode = filters.querySelector('#boat-mode');
  const count = filters.querySelector('#boat-count');
  const cards = Array.from(document.querySelectorAll('article[data-boat]'));
  const normalize = s => s.toLowerCase().replaceAll('armour', 'armor').replace(/[^a-z0-9]+/g, ' ').trim();
  const names = cards.map(c => normalize([c.dataset.boat, c.querySelector('dl > div:last-child dd').textContent].join(' ')));
  const search = cards.map((c,i) => normalize([names[i], c.dataset.group, c.querySelector('.purpose').textContent,
    ...Array.from(c.querySelectorAll('.plan li b'), b => b.textContent)].join(' ')));
  function update() {
    const terms = normalize(query.value).split(' ');
    // Prioritize a specific ship over other ships that mention it in their role or research path.
    const matches = text => terms.every(t => text.includes(t));
    const index = terms.length > 1 && names.some(matches) ? names : search;
    const match = mode.value === 'match';
    let n = 0;
    cards.forEach((c, i) => {
      const gate = c.querySelector('[data-rigs]');
      if (gate) {
        const rigs = match ? gate.dataset.match : gate.dataset.rigs;
        gate.textContent = rigs + ' active rig' + (rigs === '1' ? '' : 's') + ' required';
      }
      c.hidden = (match && c.dataset.mode === 'campaign') ||
        (location.value && location.value !== c.dataset.location) ||
        (group.value && group.value !== c.dataset.group) ||
        !matches(index[i]);
      if (!c.hidden) n++;
    });
    document.querySelector(".ap-grid").classList.toggle("single", n === 1);
    count.textContent = n ? n + (n === 1 ? ' boat' : ' boats') : 'No boats match. Try fewer filters.';
  }
  filters.hidden = false;
  filters.addEventListener('submit', e => e.preventDefault());
  filters.addEventListener('input', update);
  filters.addEventListener('change', update);
  filters.addEventListener('reset', () => requestAnimationFrame(update));
  update();

  function showTarget() {
    const card = document.querySelector('article[data-boat]:target');
    if (!card) return;
    if (card.hidden) { filters.reset(); update(); }
    card.scrollIntoView({block:'start'});
  }
  window.addEventListener('hashchange', showTarget);
  showTarget();

  const viewer = document.getElementById('boat-view');
  if (!viewer.showModal) return;
  viewer.querySelector('button').onclick = () => viewer.close();
  viewer.onclick = e => { if (e.target === viewer) viewer.close(); };
  for (const card of cards) {
    const opener = card.querySelector('.portrait');
    opener.disabled = false;
    opener.onclick = () => {
      const source = opener.querySelector('img'), image = viewer.querySelector('img');
      viewer.querySelector('strong').textContent = card.dataset.boat;
      image.src = source.src;
      image.alt = source.alt;
      viewer.showModal();
    };
  }
})();
