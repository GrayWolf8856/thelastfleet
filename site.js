// Small helpers for thelastfleet.com. No libraries.
(function () {
  // YouTube: a thumbnail link (a.yt[data-yt]) becomes the player when pressed.
  // Without JavaScript the link simply opens the video on YouTube.
  document.addEventListener('click', function (e) {
    var a = e.target.closest && e.target.closest('a.yt[data-yt]');
    if (!a || e.metaKey || e.ctrlKey || e.shiftKey) return;
    e.preventDefault();
    var f = document.createElement('iframe');
    f.src = 'https://www.youtube-nocookie.com/embed/' + encodeURIComponent(a.dataset.yt) + '?autoplay=1&rel=0';
    f.title = a.getAttribute('aria-label') || 'Video';
    f.allow = 'accelerometer; autoplay; clipboard-write; encrypted-media; gyroscope; picture-in-picture; web-share';
    f.referrerPolicy = 'strict-origin-when-cross-origin';
    f.allowFullscreen = true;
    var box = document.createElement('div');
    box.className = a.className;
    box.appendChild(f);
    a.replaceWith(box);
  });

  // Gallery: pictures inside .gal (with or without captions) open large; arrows or the side buttons step through.
  var lb, set = [], at = 0;
  function show(i) {
    at = (i + set.length) % set.length;
    lb.querySelector('img').src = set[at].href;
    lb.querySelector('img').alt = set[at].querySelector('img').alt;
  }
  function close() { if (lb) { lb.remove(); lb = null; } }
  document.addEventListener('click', function (e) {
    var a = e.target.closest && e.target.closest('.gal a');
    if (a) {
      e.preventDefault();
      set = Array.prototype.slice.call(a.closest('.gal').querySelectorAll('a'));
      lb = document.createElement('div');
      lb.className = 'lb';
      lb.innerHTML = '<img alt=""><button class="p" aria-label="Previous picture">‹</button><button class="n" aria-label="Next picture">›</button>';
      document.body.appendChild(lb);
      show(set.indexOf(a));
      return;
    }
    if (!lb || !lb.contains(e.target)) return;
    if (e.target.className === 'p') show(at - 1);
    else if (e.target.className === 'n') show(at + 1);
    else close();
  });
  document.addEventListener('keydown', function (e) {
    if (!lb) return;
    if (e.key === 'Escape') close();
    if (e.key === 'ArrowLeft') show(at - 1);
    if (e.key === 'ArrowRight') show(at + 1);
  });

  // Phone: bring the current game's tab into view in the scrolling tab strip.
  var on = document.querySelector('nav.links.tabs a.on');
  if (on && on.scrollIntoView) on.scrollIntoView({ block: 'nearest', inline: 'center' });

  // Visit counter: GoatCounter (no cookies, no personal data). Dashboard: https://thelastfleet.goatcounter.com
  var gc = document.createElement('script');
  gc.async = true;
  gc.src = 'https://gc.zgo.at/count.js';
  gc.dataset.goatcounter = 'https://thelastfleet.goatcounter.com/count';
  document.head.appendChild(gc);

  // Count presses on links that leave the site (beta sign-ups, stores, Discord) and on video plays.
  var named = [
    [/testflight\.apple\.com/, 'beta-iphone-testflight'],
    [/groups\.google\.com\/g\/holdout-android-testers/, 'beta-android-group'],
    [/play\.google\.com\/apps\/testing/, 'beta-android-play-optin'],
    [/^intent:|play\.google\.com\/store/, 'android-play-store'],
    [/play\.google\.com\/redeem/, 'android-play-redeem'],
    [/apps\.apple\.com/, 'iphone-app-store'],
    [/discord\.(gg|com)/, 'discord'],
    [/^mailto:/, 'email']
  ];
  function event(path, title) {
    if (window.goatcounter && window.goatcounter.count)
      window.goatcounter.count({ path: path, title: title, event: true });
  }
  document.addEventListener('click', function (e) {
    var a = e.target.closest && e.target.closest('a[href]');
    if (!a) return;
    if (a.matches('a.yt[data-yt]')) return event('play-video/' + a.dataset.yt, a.getAttribute('aria-label') || 'Video');
    var href = a.getAttribute('href');
    for (var i = 0; i < named.length; i++)
      if (named[i][0].test(href)) return event('click/' + named[i][1], location.pathname);
    if (a.host && a.host !== location.host && /^https?:/.test(a.protocol)) event('out/' + a.host, location.pathname);
  }, true);
})();

// One header for the homepage, game pages and both wiki collections.
// Keep the original HTML links available without JavaScript.
(function () {
  const header = document.querySelector('header.site,header#top');
  const brand = header && header.querySelector('.brand');
  if (!brand || !window.HTMLDialogElement) return;
  const root = new URL('.', document.currentScript.src);
  const url = path => new URL(path, root).href;
  const games = [
    ['Holdout','holdout/','iPhone · Out now'],
    ['Artemis Protocol','artemis-protocol/','Mac & Windows · Patreon playtest'],
    ['Runners','runners/','Mac & Windows · In development'],
    ['Runners Lite','runners-lite/','iPhone · In development'],
    ['Tradewinds','tradewinds/','Trading post · In development'],
    ['Mayday','mayday/','Radio rescue · In development'],
    ['Breakwater','breakwater/','Port builder · First look to come'],
    ['All games','#games','The Last Fleet']
  ];
  const resources = [
    ['All resources','wiki/','All games'],
    ['Holdout support','holdout/support.html','Holdout'],
    ['Artemis Protocol fleet','artemis-protocol/#fleet','Artemis Protocol'],
    ['Runners resources','wiki/runners/','Ships, gear and lore'],
    ['Weapon models','wiki/runners-lite/weapons/','Runners Lite'],
    ['World map','runners/world/','Runners'],
    ['Ports','runners/wiki/ports.html','Runners'],
    ['Factions','runners/wiki/factions/','Runners'],
    ['Compare ships','wiki/runners/ships/fleet.html','Runners'],
    ['Fleet Voices','runners/voices.html','Runners'],
    ['Fleet news','#news','The Last Fleet'],
    ['Trailers','#watch','The Last Fleet'],
    ['Community','#join','The Last Fleet']
  ];
  // The atlas exporter owns the world guide. Connect its pages to the
  // central directory even when the exporter refreshes the entire guide.
  if (location.pathname.startsWith(new URL('runners/wiki/',root).pathname)) {
    const crumbs = document.querySelector('.wiki-crumbs');
    if (crumbs) {
      const hub = document.createElement('a');
      hub.href = url('wiki/runners/');
      hub.textContent = 'Runners resources';
      crumbs.prepend(hub,' › ');
    }
    if (location.pathname.replace(/index\.html$/, '') === new URL('runners/wiki/',root).pathname) {
      document.querySelector('main h1').textContent='Runners world guide';
    }
  }
  const bar = document.createElement('div');
  bar.className = 'fleet-bar';
  bar.innerHTML = '<nav class="fleet-links" aria-label="Site"><button>Games<span> ▾</span></button><button>Wiki<span> &amp; resources ▾</span></button><a href="'+url('#news')+'">News</a><a href="'+url('#watch')+'">Trailers</a><a href="'+url('#join')+'">Community</a><button>Search</button></nav>';
  bar.prepend(brand);
  header.replaceChildren(bar);
  const panel = document.createElement('dialog');
  panel.className = 'fleet-panel';
  panel.setAttribute('aria-labelledby','fleet-title');
  panel.innerHTML = '<div class="fleet-head"><strong id="fleet-title"></strong><button>Close</button></div><input type="search" aria-label="Search the site" placeholder="Search games, maps, ships and ports"><div class="fleet-list" aria-live="polite"></div>';
  document.body.append(panel);
  const input = panel.querySelector('input'), list = panel.lastElementChild;
  function render(rows) {
    list.replaceChildren();
    for (const [name,path,info] of rows) {
      const a = document.createElement('a'), small = document.createElement('small');
      a.href = url(path);
      small.textContent = info;
      a.append(name,small);
      list.append(a);
    }
    if (!rows.length) list.textContent = 'No matches. Try “map”, “Rust Bucket” or a game name.';
  }
  let index;
  function search() {
    const q = input.value.trim().toLowerCase();
    if (!q) return render(games.slice(0,7));
    if (!index) {list.textContent='Loading…';return;}
    const words = q.split(/\s+/);
    const hits = index.map(([name,path,info]) => {
      const title = name.toLowerCase();
      const text = [title,info,path,path==='runners/world/'?'atlas chart maps':''].join(' ').toLowerCase();
      const score = title===q?100:title.startsWith(q)?50:words.filter(w=>title.includes(w)).length*10;
      return {row:[name,path,info],score,match:words.every(w=>text.includes(w))};
    }).filter(hit=>hit.match).sort((a,b)=>b.score-a.score);
    render(hits.map(hit=>hit.row));
  }
  input.addEventListener('input',search);
  input.addEventListener('keydown',e=>{
    if (e.key==='Escape') {e.preventDefault(); panel.close(); return;}
    if (e.key==='Enter' && list.firstElementChild) list.firstElementChild.click();
  });
  panel.addEventListener('click',e=>{
    if (e.target.closest('button,a') || e.target===panel) panel.close();
  });
  bar.querySelectorAll('button').forEach((button,i)=>{
    button.setAttribute('aria-haspopup','dialog');
    button.onclick = async ()=>{
      panel.querySelector('strong').textContent = ['Games','Wiki & resources','Search The Last Fleet'][i];
      input.hidden = i!==2;
      input.value='';
      render([games,resources,games.slice(0,7)][i]);
      panel.showModal();
      panel.scrollTop=0;
      if (i!==2) return;
      input.focus();
      if (index) return;
      try {
        index = await (await fetch(url('search.json'))).json();
      } catch {
        index = [...games,...resources];
      }
      if (!input.hidden) search();
    };
  });
})();
