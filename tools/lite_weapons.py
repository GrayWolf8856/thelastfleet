"""Static photos from Runners Lite. Rebuild with python3 tools/lite_weapons.py."""
import json
from html import escape
from pathlib import Path

DIRECTORY = 'runners-lite/weapons/'
DRONES = ('strike_drones', 'explosive_drones', 'tether_drone')
BOWS = ('ram_bow_scrapper', 'ram_bow_gunrunner')


def render_gallery(site, page, chrome, groups):
    catalog = json.loads(Path(__file__).with_name('lite-weapons.json').read_text())
    names, shared, photos = (catalog[k] for k in ('names', 'models', 'photos'))
    placed = {key for _, _, _, keys in groups for key in keys}
    if placed != set(names):
        raise ValueError('Check Lite gallery coverage: ' + str(sorted(placed ^ set(names))))
    models = set()
    cards, options = [], []
    folder = Path(site) / 'wiki' / DIRECTORY

    def picture(key, view):
        path = f'media/{key.replace("_", "-")}-{view}'
        for suffix in ('.jpg', '-small.jpg'):
            if not (folder / (path + suffix)).is_file():
                raise ValueError('Missing Lite photo: ' + path + suffix)
        return path

    for group, title, _, keys in groups:
        options.append(f'<option value="{group}">{escape(title)}</option>')
        for key in keys:
            for variant in BOWS if key == 'ram_bow' else [key]:
                model = shared.get(variant, variant)
                models.add(model)
                # The starter uses a scaled model with the Scrapper's own finish.
                deck = variant if variant in photos else model
                ship = escape(photos[deck])
                name = escape(names[key]) + (' · ' + ship if key == 'ram_bow' else '')
                others = [escape(label) for other, label in names.items()
                          if other != key and shared.get(other, other) == model]
                fitted, studio = picture(deck, 'deck'), picture(model, 'studio')
                slug = variant.replace('_', '-')
                drone = ''
                if key in DRONES:
                    path = f'media/{slug}-flight.jpg'
                    if not (folder / path).is_file():
                        raise ValueError('Missing Lite drone: ' + path)
                    drone = f' data-drone="{path}"'
                cards.append(f'''<li id="{slug}" data-group="{group}" data-ship="{ship}" data-shared="{', '.join(others)}">
          <a class="model-card" href="{fitted}.jpg" data-deck="{fitted}" data-studio="{studio}"{drone}>
            <img src="{fitted}-small.jpg" alt="" width="512" height="320" loading="{'eager' if len(cards)<3 else 'lazy'}">
            <span><small>{escape(title)}</small><b>{name}</b></span>
          </a>
        </li>''')

    def switch(extra=''):
        return f'''<div class="view-switch" role="group" aria-label="Picture view">
          <button type="button" data-view="deck" aria-pressed="true">On deck</button>
          <button type="button" data-view="studio" aria-pressed="false">Studio</button>{extra}
        </div>'''

    drone_button = '<button type="button" class="drone" aria-pressed="false" hidden>Drone</button>'
    body = f'''    <div class="models-head">
      <h1 class="h-st">Weapon models</h1>
      <a href="../../runners/weapons/index.html">Runners weapons guide ↗</a>
    </div>
    <p class="models-summary">{len(names)} fittings · {len(models)} fitted models · {len(DRONES)} drones</p>
    <div class="model-tools" hidden>
      <label class="model-search">
        <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" aria-hidden="true"><circle cx="10" cy="10" r="7"/><path d="m15 15 6 6"/></svg>
        <input type="search" aria-label="Filter by fitting or ship" placeholder="Name or ship" autocomplete="off">
      </label>
      <select aria-label="Category"><option value="">All categories</option>{''.join(options)}</select>
      {switch()}
    </div>
    <div class="model-results" hidden><span role="status"></span><button type="button">Clear filters</button></div>
    <ul class="model-grid">
        {chr(10).join(cards)}
    </ul>
    <dialog class="model-viewer" aria-labelledby="model-title">
      <div class="model-top">
        <div aria-live="polite"><small></small><h2 id="model-title"></h2></div>
        <button type="button" aria-label="Close" autofocus>×</button>
      </div>
      <img alt="" width="1440" height="900">
      <div class="model-actions">
        <button type="button" aria-label="Previous fitting">‹</button>
        {switch(drone_button)}
        <button type="button" aria-label="Next fitting">›</button>
      </div>
      <div class="model-info" aria-live="polite"></div>
    </dialog>
    <script defer src="gallery.js"></script>'''
    crumbs = [('Wiki', '../../index.html'), ('Runners Lite', '../../../runners-lite/'), ('Weapons', None)]
    html = page(chrome, 3, 'Weapon models — Runners Lite',
                'See the weapons and deck gear from Runners Lite on ships at sea and in studio close-ups.',
                crumbs, body, kick='Runners Lite')
    return html.replace('class="wiki">', 'class="wiki wiki-wide lite-models">', 1).replace(
        '</head>', '<link rel="stylesheet" href="gallery.css">\n</head>', 1)


if __name__ == '__main__':
    import build_wiki as wiki
    from weapons import GROUPS
    html = render_gallery(wiki.REPO, wiki.page, wiki.site_chrome(wiki.REPO), GROUPS)
    if wiki.MAKER_WORDS.search(html) or wiki.INTERNAL.search(html):
        raise ValueError('Internal text in Lite gallery')
    (Path(wiki.REPO) / 'wiki' / DIRECTORY / 'index.html').write_text(html)
