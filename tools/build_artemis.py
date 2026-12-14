#!/usr/bin/env python3
"""Generate only the Artemis Protocol fleet directory and its wiki home link."""
from html import escape
import json
from pathlib import Path
import re


def slug(text):
    return re.sub('[^a-z0-9]+', '-', text.lower()).strip('-')


def cost(values):
    return ' · '.join(f'{v:,} {k}' for k, v in values.items() if v)


def rig_count(n):
    return f'{n} rig' if n == 1 else f'{n} rigs'


def unlock(boat, projects):
    if not boat['projects']:
        return '<p class="ready">No research required</p>'
    chain = [projects[name] for name in boat['projects']]
    last = chain[-1]
    gate = 'No rig minimum'
    if last['rigs']:
        gate = (f'<span data-rigs="{last["rigs"]}" data-match="{last["matchRigs"]}">'
                f'{rig_count(last["rigs"])} in campaign' +
                ('' if boat['campaign'] else f' · {rig_count(last["matchRigs"])} in matches') + '</span>')
    steps = ''.join(f'<li><b>{escape(p["name"])}</b><small>{cost(p["cost"])}</small></li>' for p in chain)
    count = len(chain)
    return f'''<details class="plan">
          <summary>Research · {count} {"project" if count == 1 else "projects"}<small>{gate}</small></summary>
          <ol>{steps}</ol>
          <p>Each project normally takes 2 minutes. Skip any you already know.</p>
        </details>'''


def card(boat, projects, directory):
    key = slug(boat['name'])
    if not (directory / 'img' / (key + '.jpg')).is_file():
        raise ValueError('Missing ship portrait for ' + key)
    name, short = escape(boat['name']), escape(boat['short'])
    station = 'Port or rig' if boat['rig'] else 'Port only'
    mode = '<span>Campaign only</span>' if boat['campaign'] else ''
    role = escape(boat['role'])
    where = 'both' if boat['rig'] else 'port'
    return f'''<article id="{key}" data-boat="{name}" data-group="{boat['group']}" data-location="{where}" data-mode="{'campaign' if mode else 'both'}">
        <button class="portrait" type="button" aria-label="Enlarge {name}" disabled>
          <img width="780" height="376" loading="lazy" src="img/{key}.jpg" alt="{name} in a three-quarter view">
        </button>
        <div class="boat-text">
          <div class="station {where}"><b>{station}</b><span>{boat['group']}</span>{mode}</div>
          <h2><a href="#{key}">{name}</a></h2>
          <p class="purpose">{role}</p>
          <dl>
            <div><dt>Build cost</dt><dd>{cost(boat['cost'])}</dd></div>
            <div><dt>Crew</dt><dd>{boat['crew']}</dd></div>
            <div><dt>Build time</dt><dd>{boat['seconds']} s</dd></div>
            <div><dt>Menu name</dt><dd>{short}</dd></div>
          </dl>
          {unlock(boat, projects)}
        </div>
      </article>'''


def render_guide(site, page, chrome):
    site = Path(site)
    directory = site / 'wiki/artemis-protocol'
    data = json.loads((site / 'tools/artemis-fleet.json').read_text())
    boats = data['ships']
    projects = {p['name']: p for p in data['projects']}
    if len({slug(b['name']) for b in boats}) != len(boats):
        raise ValueError('Ship links must be unique')
    opts = ''.join(f'<option>{group}</option>' for group in sorted({b['group'] for b in boats}))
    cards = '\n      '.join(card(b, projects, directory) for b in boats)
    body = f'''    <div class="ap-banner">
      <h1 class="h-st">Boats and shipbuilding</h1>
      <p>All {len(boats)} boats in the campaign Shipbuilder can be built at a port dry dock. Your rigs can also build the Fishing boat, Salvage launch and Supply runner.</p>
    </div>
    <div class="ap-paths">
      <div><strong>Port</strong><b>Dry dock → Shipbuilder</b><p>Open Port, choose a hull and press Build. The <kbd>Y</kbd> shortcut opens Port when nothing is selected.</p></div>
      <div><strong>Rig</strong><b>Boats → Small craft</b><p>Select a supplied rig and choose a boat. The three workboats need no Shipyard. Press <kbd>F6</kbd> with the rig selected to see the lineup.</p></div>
      <div><strong>Research</strong><b>ARTEMIS → Research</b><p>Press <kbd>F4</kbd> to unlock plans. Research is a one-time expense. Each new hull has its own build cost.</p></div>
    </div>
    <details id="building-help" class="ap-help">
      <summary>Why can’t I build a boat?</summary>
      <ul>
        <li><b>Early campaign.</b> Shipbuilding opens after the twelve-month jump. Pre-war ships cannot be built again. That includes ARTEMIS, her original escorts, the Fleet tanker and the Ocean survey ship.</li>
        <li><b>Wrong location.</b> Scout skiffs, Fuel launches and Recovery tugs all need a port. A rig Shipyard handles refits. It does not unlock extra surface boats.</li>
        <li><b>Damaged or busy.</b> Check the port’s Repair tab for a wrecked dry dock gate. At a rig, restore the platform or reconnect its supply line. Each queue has five slots.</li>
        <li><b>Out of crew.</b> Keep food in store to attract survivors. Add Crew quarters or capture another rig if the bunks are full.</li>
        <li><b>Research paused.</b> Restore damaged rigs and cover their upkeep. Losing active rigs can pause research. Completed plans stay unlocked. Tutorial projects may cost less or finish sooner.</li>
        <li><b>Special hulls.</b> If you own a mobile cruise liner, bring her within 700 m of a supplied rig with a Shipyard. The War liner conversion costs 450 scrap and 200 fuel and takes 60 seconds. Fixed port liners stay in place. Aircraft use a helipad or hangar and are outside this list.</li>
      </ul>
    </details>
    <form id="boat-filters" hidden>
      <label>Find a boat<input type="search" placeholder="Name or role" autocomplete="off" id="boat-query"></label>
      <label>Build location<select id="boat-location">
        <option value="">All locations</option><option value="both">Rig or port</option><option value="port">Port only</option>
      </select></label>
      <label>Boat type<select id="boat-group"><option value="">All types</option>{opts}</select></label>
      <label>Mode<select id="boat-mode">
        <option value="campaign">Campaign</option><option value="match">Skirmish / Versus</option>
      </select></label>
      <div class="ap-count"><span id="boat-count" role="status"></span><button type="reset">Clear filters</button></div>
    </form>
    <div class="ap-grid">
      {cards}
    </div>
    <p class="ap-tail">Build times are base values in game seconds. Pictures show the boats at different scales. Costs and unlocks may change during development.</p>
    <p class="ap-tail"><a href="#main">Back to top</a> <a href="../../artemis-protocol/#fleet">Meet the starting fleet</a></p>
    <dialog id="boat-view" aria-labelledby="boat-title">
      <div><strong id="boat-title"></strong><button type="button">Close</button></div>
      <img width="780" height="376" alt="">
    </dialog>'''
    content = page(chrome, 2, 'Boats and shipbuilding — Artemis Protocol',
                   'See each boat, where to build it, crew, materials and research in The Last Fleet: Artemis Protocol.',
                   [('Wiki', '../index.html'), ('Artemis Protocol', None)], body, kick='Artemis Protocol · Fleet guide')
    return content.replace('class="wiki">', 'class="wiki ap">', 1).replace(
        '</head>', '<link rel="stylesheet" href="fleet.css">\n<script src="fleet.js" defer></script>\n</head>')


def main():
    import build_wiki as wiki
    site = Path(__file__).resolve().parents[1]
    chrome = wiki.site_chrome(str(site))
    pages = {
        'index.html': wiki.render_wiki_home([], chrome),
        'artemis-protocol/index.html': render_guide(site, wiki.page, chrome),
    }
    for path, html in pages.items():
        if wiki.MAKER_WORDS.search(html) or wiki.PRIVATE.search(html) or wiki.INTERNAL.search(html):
            raise ValueError('Private text found in ' + path)
        (site / 'wiki' / path).write_text(html)
    print('Generated the fleet guide and wiki home. Run tools/build_search.py to refresh site search.')


if __name__ == '__main__':
    main()
