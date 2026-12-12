#!/usr/bin/env python3
"""The Runners weapons pages (wiki/runners/weapons/): one page for every weapon in the game, and a table of them all.

Everything comes from the Runners game repo, read with git at a branch (origin/main by default), so the pages match what
is in the game: game/data/shared/fittings.json (the one fitting list Full and Lite share) and game/data/shared/hull_pads.json
(which ships carry a weapon built in, and which hulls take which torpedo tubes). Nothing in the game repo is changed.

Pictures are approved studio renders and in-game screenshots. A weapon without one says so.
Lore lines are from the World Atlas, "Weapons in 2055" (Kyle, 6 Dec 2026).

Used by build_wiki.py (full build) and build_weapons.py (weapons pages only, nothing else touched).
"""
import json, os, subprocess
from pathlib import Path

FITTINGS = 'game/data/shared/fittings.json'
HULL_PADS = 'game/data/shared/hull_pads.json'
GEAR_2045 = json.loads(Path(__file__).with_name('weapons-2045.json').read_text())

# (RUN-609, 11 Dec 2026) the twin cannon's and the triple turret's on-deck photos showed the old models; dropped until
# they are photographed again on the refreshed models.
FITTED_PHOTOS = {
    'emp_cannon': [('emp-cannon', 'full', 'The EMP cannon on the Patrol Escort in Runners')],
    'microwave_gun': [('microwave-gun', 'full', 'The microwave gun on the Blockade Runner in Runners')],
    'railgun': [('railgun', 'full', 'The railgun on the Corvette in Runners')],
    'tank_turret': [('tank-turret', 'full', 'The salvaged tank turret on the Patrol Escort in Runners'),
                    ('tank-turret', 'lite', 'The salvaged tank turret on the Patrol Escort in Runners Lite')],
    'strike_drones': [('strike-drones', 'full', 'The strike drone crate on a marked equipment spot'),
                      ('strike-drones', 'empty', 'The same spot with the crate stowed')],
    'explosive_drones': [('explosive-drones', 'full', 'The explosive drone crate on the Patrol Escort')],
    'tether_drone': [('tether-drone', 'full', 'The tethered spotter on the Patrol Escort')],
}

# The round each launcher fires (RUN-609 weapon refresh, 11 Dec 2026): a second picture on its page.
ROUND_PICTURES = {
    'missile_box': ('missile', 'The missile it fires'), 'missile_launcher': ('missile', 'The missile it fires'),
    'native_naval_missile': ('missile', 'The missile it fires'),
    'torpedo_twin': ('torpedo', 'The torpedo it fires'), 'torpedo_quad': ('torpedo', 'The torpedo it fires'),
    'torpedo_beam': ('torpedo', 'The torpedo it fires'), 'hull_tubes': ('torpedo', 'The torpedo it fires'),
    'mine_rack': ('mine', 'The mine it drops'),
}

# A caption in place of "The current model" where the picture is not of the gun on its own.
CAPTIONS = {'native_naval_aa': 'Built into the Battleship: her light guns are part of the hull',
            'native_naval_secondary': 'Built into the Battleship: her secondary turrets are part of the hull'}

# Groups in the order the table shows them: key, title, blurb, ids. Every in-game weapon must be in one group
# (the build stops if the game adds a weapon that is not placed here, so the wiki never misses one).
GROUPS = [
    ('2045-guns', '2045 guns', 'Pre-exchange heavy weapons, precision rifles and emitters.',
     ['railgun', 'microwave_gun', 'emp_cannon', 'cluster_gun', 'tank_turret', 'anti_materiel_rifle', 'recoilless_rifle']),
    ('2045-launchers', '2045 launchers', 'Indirect fire, guided rockets, airburst grenades and propeller nets.',
     ['mortar', 'rocket_pod', 'grenade_launcher', 'net_launcher']),
    ('2045-deck', '2045 deck gear', 'Flares, decoys and drones fit into an open deck spot.',
     ['star_shells', 'decoy_launcher', 'strike_drones', 'explosive_drones', 'tether_drone']),
    ('2045-refits', '2045 refits', 'Shipyard work on the hull.',
     ['ram_bow']),
    ('mg', 'Machine guns', 'Fast, light fire for small boats. The single MG is the gun every runner starts with.',
     ['single_mg', 'heavy_mg', 'twin_mg']),
    ('deck', 'Deck gun refits', 'The starter deck gun after its Weapons refits at a port.',
     ['deck_cannon_mk1', 'deck_gun_mk2', 'deck_gun_mk3']),
    ('cannon', 'Cannons', 'Shells instead of bullets: slower, harder-hitting and longer-reaching.',
     ['cannon_20', 'rotary_20', 'cannon_30', 'cannon_40', 'cannon_57', 'cannon_76', 'twin_cannon']),
    ('main', 'Main guns', "Warship guns that fit only a warship's own main-gun barbettes.",
     ['destroyer_main_gun', 'cruiser_main_gun', 'main_gun']),
    ('pd', 'Point defence', 'Guns that shoot down incoming missiles.',
     ['point_defence', 'tracking_ciws']),
    ('missile', 'Missiles and rockets', 'Homing missiles that lock on to a pirate.',
     ['missile_box', 'missile_launcher', 'native_naval_missile']),
    ('torpedo', 'Torpedoes', 'Heavy torpedoes that run straight under the surface.',
     ['torpedo_twin', 'torpedo_quad', 'torpedo_beam', 'hull_tubes']),
    ('mine', 'Mines', 'Contact mines dropped off the stern.',
     ['mine_rack']),
    ('native', 'Built-in ship guns', 'Guns that come built into a ship when you buy her. They cannot be bought on their own.',
     ['native_naval_gun', 'native_naval_gun_mk1', 'native_naval_gun_mk2', 'native_naval_gun_mk3', 'native_naval_aa',
      'native_naval_cannon', 'native_naval_secondary', 'native_naval_triple']),
]
# Kept in the game only so old saves still load; never sold, never fitted to a new ship. Not given pages.
OLD_SAVES_ONLY = {'legacy_mg', 'legacy_cannon', 'legacy_heavy', 'legacy_missile', 'legacy_torpedo'}
# Public names where the game's own name is a working label.
NAMES = {'native_naval_missile': 'Built-in missile battery'}
# One plain line each on what the weapon is for. Numbers stay in the sheet below it, read from the game.
ROLE = {
    'single_mg': 'The gun every runner starts with (it is the Deck gun Mk 1). Rapid, light fire for tracking small boats; it heats up if you hold the trigger.',
    'heavy_mg': 'Heavier automatic fire with longer reach than the single MG. Less punch per hit than a light cannon.',
    'twin_mg': 'Two heavy MGs on one mount: two rounds every volley, and it heats up faster.',
    'deck_cannon_mk1': 'The compact 40 mm deck cannon the Rust bucket comes with: one aimed shell at a time.',
    'deck_gun_mk2': 'The starter deck gun after its first Weapons refit: harder hits and more reach.',
    'deck_gun_mk3': 'The starter deck gun after its second Weapons refit: the hardest-hitting it gets.',
    'cannon_20': 'Slow, accurate single shells that hit hard. Make each shot count. Longer reach than any MG.',
    'rotary_20': 'A spinning-barrel 20 mm gun: a stream of light shells.',
    'cannon_30': 'The escort autocannon: steady, heavy shells out past the reach of the MGs.',
    'cannon_40': 'A single 40 mm naval gun: a slow, heavy shell.',
    'cannon_57': 'A 57 mm naval gun: hard hits out to long range.',
    'cannon_76': 'The 76 mm naval gun: the biggest gun a large mount takes.',
    'twin_cannon': 'Two heavy barrels firing together, two shells a salvo. Slow to reload.',
    'destroyer_main_gun': "The Destroyer's own forward gun: one heavy shell at long range. Her forward barbette only.",
    'cruiser_main_gun': "The Missile cruiser's own forward gun: one heavy shell at very long range. Her forward barbette only.",
    'main_gun': "The Battleship's own triple turret: three heavy shells a salvo at the longest range of any gun. Slow to turn and reload; her barbettes only.",
    'point_defence': 'Fires on incoming missiles by itself. It stops some of a salvo, never all of it. No use against ships or torpedoes.',
    'tracking_ciws': 'Radar-guided missile defence: with a working radar fitted it tracks and fires on incoming missiles by itself. In a blackout it stops tracking, but you can still fire it by hand.',
    'missile_box': 'A sealed four-cell box of homing missiles. Flick toward a pirate and each one locks on to the nearest in that direction, or hold to send it to a spot.',
    'missile_launcher': 'An eight-cell launcher of homing missiles, quick to fire.',
    'native_naval_missile': "Missile and rocket tubes built into the ship, on small boats on the wheelhouse roof. They come with her and keep their own magazine.",
    'torpedo_twin': 'Two fixed tubes. Point the bow near enough at the target and a heavy torpedo runs straight under the surface.',
    'torpedo_quad': 'Four tubes on a mount that turns: aim anywhere in its arc.',
    'torpedo_beam': "A destroyer's torpedoes: a twin mount on each side, between the funnel and the after deckhouse.",
    'hull_tubes': "The Frigate's own fixed tubes, one on each side.",
    'mine_rack': 'Drops contact mines off the stern. A mine arms a moment after it lands; a hull that touches it takes the full blast, and boats close by take half. Mines sink after a while.',
    'native_naval_gun': 'A naval gun that comes built into the ship.',
    'native_naval_gun_mk1': 'The built-in naval gun, Mk 1.',
    'native_naval_gun_mk2': 'The built-in naval gun, Mk 2: harder hits and more reach.',
    'native_naval_gun_mk3': 'The built-in naval gun, Mk 3: the hardest-hitting of the three.',
    'native_naval_aa': 'A light, fast-firing anti-aircraft gun built into the ship.',
    'native_naval_cannon': 'A heavy cannon built into the ship: hard hits at short range.',
    'native_naval_secondary': "A big warship's built-in secondary turret: long reach, slow fire.",
    'native_naval_triple': "The battleship's built-in triple turret: three shells a salvo.",
}
SIZE = {'S': 'Small mount', 'M': 'Medium mount', 'L': 'Large mount', 'XL': 'Main-gun barbette'}
ROUND = {'.50_cal': '.50-cal', '20mm': '20 mm', '30mm': '30 mm', 'cannon_40': '40 mm', 'cannon_57': '57 mm', 'cannon_76': '76 mm',
         'missile': 'Missiles', 'native_full_missile': 'Missiles', 'torpedo': 'Torpedoes', 'mine': 'Mines', 'rotary_20': '20 mm',
         'twin_cannon': 'Heavy shells', 'point_defence': 'Point-defence rounds'}
LORE = [
    'Every weapon in 2055 was built before the exchange in 2045. With the mainland gone, nobody has designed a new one since: what is out here is what the navies had when the bombs fell, kept running with salvage.',
    'A runner sails alone. Every gun, launcher and tube on her is remote-operated, a weapon on a turning mount with its own camera, fired from the wheelhouse.',
]


def _git_json(game, ref, path):
    r = subprocess.run(['git', '-C', game, 'show', '%s:%s' % (ref, path)], capture_output=True, text=True)
    if r.returncode: raise SystemExit('weapons: could not read %s at %s in %s: %s' % (path, ref, game, r.stderr.strip()[:200]))
    return json.loads(r.stdout)


def _find(o, key):
    if isinstance(o, dict):
        if isinstance(o.get(key), dict): return o[key]
        for v in o.values():
            r = _find(v, key)
            if r is not None: return r
    elif isinstance(o, list):
        for v in o:
            r = _find(v, key)
            if r is not None: return r


def load(game, ref):
    """The weapons, in table order, each with what the game says about it."""
    fit = _git_json(game, ref, FITTINGS)
    hulls = _git_json(game, ref, HULL_PADS)['hulls']
    items = fit['items']
    ports = {k: v.get('name', k) for k, v in fit.get('ports', {}).items()}
    built_in, fits = {}, {}
    for h in hulls.values():
        name = h.get('name') or h.get('id')
        for f in (h.get('native_default_fittings') or {}).values():
            built_in.setdefault(f.get('definition'), set()).add(name)
        t = _find(h, 'torpedo')
        if t and t.get('standard'): built_in.setdefault(t['standard'], set()).add(name)
        for w in (t or {}).get('fits', []) if t and 'fits' in t else []:
            fits.setdefault(w, set()).add(name)
    placed = [i for _, _, _, ids in GROUPS for i in ids]
    in_game = {k for k, v in items.items() if v['kind'] in ('weapon', 'secondary') or (v.get('stats') or {}).get('action') == 'mine'}
    missing = sorted(in_game - set(placed) - OLD_SAVES_ONLY)
    if missing: raise SystemExit('weapons: the game has weapons the wiki does not place in a group yet: %s (add them to GROUPS in tools/weapons.py)' % ', '.join(missing))
    gone = [i for i in placed if i not in items]
    out = []
    for gk, gt, gb, ids in GROUPS:
        for i in ids:
            if i in gone: continue
            v = dict(items[i]); v['group'] = gk; v['group_title'] = gt
            v['name'] = NAMES.get(i, v['name'])
            ammo = v.get('ammo') or {}
            v['finite_in_lite'] = ammo.get('finite_in_lite', False) or ammo.get('round') in fit['ammo_policy']['always_finite']
            v['sellers'] = [ports.get(s, s) for s in v.get('sellers', [])]
            v['built_in'] = sorted({n[0].upper() + n[1:] for n in built_in.get(i, set())})
            v['fits'] = sorted({n[0].upper() + n[1:] for n in fits.get(i, set())})
            out.append(v)
    return out, gone


def _num(x):
    if x is None: return None
    x = float(x)
    return format(int(x), ',') if x == int(x) else ('%.2f' % x).rstrip('0').rstrip('.')


def media_slug(w):
    return w['id'].replace('_', '-')


def slug_for(w, slug):
    return (media_slug(w) if w['id'] in GEAR_2045 else slug(w['name'])) + '.html'


def mount(w):
    return SIZE.get(w.get('size')) or {'deck': 'Deck spot', 'bow': 'Bow Refit'}.get(w.get('slot'), 'Stern')


def released_sheet(w):
    details = GEAR_2045[w['id']]
    s = w['stats']
    rows = [('Mount', mount(w))]
    if s.get('damage'):
        label = details.get('damage_label', 'Damage')
        value = _num(s['damage'])
        rows.append((label, value + (' a hit' if label == 'Damage' else '')))
    if s.get('range') and w['id'] != 'tether_drone':
        reach = _num(s['range'])
        if s.get('min_range'):
            reach = _num(s['min_range']) + '–' + reach
        rows.append(('Range', reach + ' m'))
    for label, key, template in details['stats']:
        rows.append((label, template.format(_num(s[key]))))
    if w['id'] == 'ram_bow':
        rows.extend([
            ('Damage to your ship', _num(100 * s['self_damage_mult']) + '% of a normal impact'),
            ('Top speed', _num(100 * (1 - s['speed_mult'])) + '% lower'),
        ])
    return rows


def stock_sheet(w, s):
    rows = [('Mount', SIZE.get(w.get('size'), 'Stern' if w['id'] == 'mine_rack' else None))]
    if w['kind'] == 'weapon':
        per = int(s.get('rounds_per_shot') or 1)
        if s.get('role') == 'pd' or not s.get('damage'):
            rows.append(('Targets', 'Incoming missiles only'))
        else:
            rows.append(('Damage', '%s a hit%s' % (_num(s['damage']), (', %d %s a salvo' % (per, 'rounds' if w['group'] == 'mg' else 'shells')) if per > 1 else '')))
        if s.get('interval'):
            rows.append(('Rate of fire', '%s %s a minute' % (_num(round(60.0 / float(s['interval']))), 'salvos' if per > 1 else 'shots')))
        rows.append(('Range', '%s m' % _num(s['range']) if s.get('range') else None))
    elif s.get('action') == 'mine':
        rows += [('Damage', '%s on contact; half to hulls within %s m' % (_num(s.get('damage')), _num(s.get('radius')))),
                 ('Afloat at once', _num(s.get('max_active'))), ('Arms after', '%s s' % _num(s.get('arm'))),
                 ('Lasts', '%s minutes' % _num(float(s.get('life', 0)) / 60.0) if s.get('life') else None)]
    else:
        kind = 'missiles' if s.get('launches') == 'missile' else 'torpedoes'
        rows += [('Damage', '%s a hit' % _num(s.get('damage'))), ('Range', '%s m' % _num(s.get('range')) if s.get('range') else None),
                 ('Ready to fire', '%s %s' % (_num(s.get('cells')), kind)), ('Reload', '%s s' % _num(s.get('reload')) if s.get('reload') else None),
                 ('Speed', '%s m/s' % _num(s.get('speed')) if s.get('speed') else None),
                 ('Fires', 'Within %s° of where the tubes face' % _num(s['fixed_arc']) if s.get('fixed_arc') else None)]
    return rows


def sheet(w):
    """Read the fitting sheet from the current game data."""
    s = w.get('stats') or {}
    ammo = w.get('ammo') or {}
    released = w['id'] in GEAR_2045
    rows = released_sheet(w) if released else stock_sheet(w, s)
    if ammo.get('capacity'):
        units = ('drones' if s.get('drone_kind') else
                 'shells' if w['id'] == 'star_shells' else
                 'nets' if w['id'] == 'net_launcher' else
                 'rockets' if w['id'] == 'rocket_pod' else
                 'rounds' if w['kind'] == 'weapon' else ROUND.get(ammo.get('round'), 'rounds').lower())
        rows.append(('Capacity' if released else 'Magazine', '%s %s' % (_num(ammo['capacity']), units)))
    if s.get('ammoless'):
        rows.append(('Supply', 'Ship power'))
    elif s.get('consumable_pack'):
        rows.append(('Supply', 'Replace the spent pack at a port in either edition'))
    elif ammo.get('price_per_round'):
        each = _num(ammo['price_per_round'])
        supply = each + ' CR each in Runners and Runners Lite' if w['finite_in_lite'] else each + ' CR each in Runners · unlimited in Runners Lite'
        rows.append(('Ammo', supply))
    rows += [('Power', '%s kW' % _num(w['power_kw']) if w.get('power_kw') else None),
             ('Weight', '%s kg' % _num(w['mass_kg']) if w.get('mass_kg') else None)]
    if w['group'] == 'native' or (w.get('built_in') and not w.get('price')):
        rows.append(('Price', 'Comes with the ship'))
    elif w['group'] == 'deck':
        rows.append(('Price', '%s CR (Weapons refit)' % _num(w['price'])))
    else:
        rows.append(('Price', '%s CR' % _num(w['price']) if w.get('price') else None))
    return [(k, v) for k, v in rows if v not in (None, '')]


def render_pages(site, page, chrome, game, ref, esc, slug, item_url=None):
    """{path under wiki/: html} for the weapons index and one page per weapon."""
    ws, gone = load(game, ref)
    pic_dir = os.path.join(site, 'wiki', 'runners', 'img', 'equipment')
    pics = os.listdir(pic_dir) if os.path.isdir(pic_dir) else []
    def picture(w):
        if w['id'] in GEAR_2045:
            root = 'runners/weapons/media/' + media_slug(w)
            updated = root + '/picture-grey.jpg'
            render = updated if (Path(site) / 'wiki' / updated).is_file() else root + '/picture.jpg'
            if not (Path(site) / 'wiki' / render).is_file():
                raise SystemExit('Missing weapon render: ' + render)
            return render, None
        hit = sorted(p for p in pics if p.endswith('-%s-1.jpg' % slug(w['name'])) and p.startswith('e-'))
        model_slug = 'main-gun' if w['id'] == 'native_naval_triple' else media_slug(w)
        render = 'runners/weapons/media/' + model_slug + '/picture-grey.jpg'
        if (Path(site) / 'wiki' / render).is_file():
            return render, hit[0][:-6] if hit else None
        if not hit:
            return None, None
        return 'runners/img/equipment/' + hit[0], hit[0][:-6]
    def dl(rows): return '<dl class="stats">%s</dl>' % ''.join('<div><dt>%s</dt><dd>%s</dd></div>' % (esc(k), esc(v)) for k, v in rows)
    nav_tail = ('<p class="lore-link"><a class="btn ghost" href="index.html">All weapons</a></p>')
    pages = {}
    for w in ws:
        src, eq = picture(w)
        details = GEAR_2045.get(w['id'], {})
        description = details.get('description', ROLE.get(w['id'], w.get('description', '')))
        body = ['    <h1 class="h-st">%s</h1>' % esc(w['name']),
                '<p class="ship-meta">%s · %s · In Runners and Runners Lite</p>' % (esc(w['group_title']), esc(mount(w))),
                '<p class="wiki-lead">%s</p>' % esc(description)]
        if details:
            render = esc(src)
            alt = esc(details.get('picture_alt', w['name']))
            body.append(f'<figure class="weapon-picture"><a href="../../{render}">'
                        f'<img src="../../{render}" alt="{alt}" width="1400" height="1050"></a></figure>')
        elif src:
            body.append('<div class="gal caps wiki-gal"><figure><a href="../../%s"><img src="../../%s" alt="The %s" loading="lazy"></a><figcaption>%s</figcaption></figure></div>' % (
                esc(src), esc(src), esc(w['name']), esc(CAPTIONS.get(w['id'], 'The current model'))))
        else:
            body.append('<div class="nocap"><p>Picture to come</p></div>')
        if w['id'] in ROUND_PICTURES:
            rname, rcap = ROUND_PICTURES[w['id']]
            rsrc = 'runners/weapons/media/rounds/%s.jpg' % rname
            if not (Path(site) / 'wiki' / rsrc).is_file():
                raise SystemExit('Missing round picture: ' + rsrc)
            body.append('<div class="gal caps wiki-gal"><figure><a href="../../%s"><img src="../../%s" alt="%s" loading="lazy"></a><figcaption>%s</figcaption></figure></div>' % (
                esc(rsrc), esc(rsrc), esc(rcap), esc(rcap)))
        if w['id'] in FITTED_PHOTOS:
            figures = []
            for item, edition, caption in FITTED_PHOTOS[w['id']]:
                src = f'runners/weapons/media/{item}/fitted-{edition}.jpg'
                if not (Path(site) / 'wiki' / src).is_file():
                    raise SystemExit('Missing in-game weapon photo: ' + src)
                figures.append(f'<figure><a href="../../{esc(src)}"><img src="../../{esc(src)}" '
                               f'alt="{esc(caption)}" width="1440" height="810" loading="lazy"></a>'
                               f'<figcaption>{esc(caption)}</figcaption></figure>')
            body.append('<h2>Fitted on deck</h2><div class="gal caps wiki-gal">' + ''.join(figures) + '</div>')
        body.append('<h2>Its sheet</h2>' + dl(sheet(w)))
        where = []
        if w['sellers']: where.append(('Sold at', ', '.join(w['sellers'])))
        if w['built_in']: where.append(('Built into', ', '.join(w['built_in'])))
        if w['fits'] and w['group'] == 'torpedo': where.append(('Fits', ', '.join(w['fits'])))
        if details.get('source'):
            where.append(('Other sources', details['source']))
        if w['group'] == 'deck': where.append(('How to get it', 'A Weapons refit for the starter deck gun, at a port'))
        if not where: where.append(('How to get it', 'Not sold at any port yet'))
        body.append('<h2>Where to get it</h2>' + dl(where))
        if eq: body.append('<p class="lore-link"><a class="btn ghost" href="../equipment/%s.html">The model: its size and how it moves</a></p>' % esc(eq))
        body.append(nav_tail)
        crumbs = [('Wiki', '../../index.html'), ('Runners', '../index.html'), ('Weapons', 'index.html'), (w['name'], None)]
        desc = '%s in Runners, The Last Fleet. %s' % (w['name'], description)
        pages['runners/weapons/' + slug_for(w, slug)] = page(chrome, 3, w['name'], desc, crumbs, '\n    '.join(body), kick='Runners · Weapons')
    # the index: lore, then one table per group
    body = ['    <h1 class="h-st">Weapons</h1>',
            '    <p class="wiki-note">Runners is in development. Details will change.</p>',
            '    <p class="wiki-lead">Find weapons and combat gear in Runners and Runners Lite. Each page shows where to fit it, how it works and where to buy or recover it.</p>',
            '<p><a href="../../runners-lite/weapons/index.html">See the Runners Lite models on deck and in the studio.</a></p>',
            '    <p class="ship-meta">%d fittings · 2045 weapons in both editions</p>' % len(ws),
            '<blockquote class="atlas">%s<cite>World Atlas, Weapons in 2055</cite></blockquote>' % ''.join('<p>%s</p>' % esc(x) for x in LORE),
            '<nav class="cls-jump">%s</nav>' % ''.join('<a href="#%s">%s</a>' % (gk, esc(gt)) for gk, gt, _, ids in GROUPS if any(w['group'] == gk for w in ws))]
    for gk, gt, gb, _ in GROUPS:
        g = [w for w in ws if w['group'] == gk]
        if not g: continue
        cards = []
        for w in g:
            src, _ = picture(w)
            st = dict(sheet(w))
            sub = ' · '.join(x for x in [mount(w), st.get('Damage'), st.get('Targets'), st.get('Range'), st.get('Price')] if x)
            img = '<img src="../../%s" alt="" width="120" height="75" loading="lazy">' % esc(src) if src else '<span class="noimg"></span>'
            cards.append('<li><a class="wcard st-card" href="%s">%s<span class="wt"><b>%s</b><small>%s</small></span></a></li>' % (esc(slug_for(w, slug)), img, esc(w['name']), esc(sub)))
        body.append('<section class="cls" id="%s"><h2>%s</h2><p>%s</p><ul class="wiki-cards">%s</ul></section>' % (gk, esc(gt), esc(gb), ''.join(cards)))
    crumbs = [('Wiki', '../../index.html'), ('Runners', '../index.html'), ('Weapons', None)]
    pages['runners/weapons/index.html'] = page(chrome, 3, 'Weapons — Runners', 'Every weapon in Runners, The Last Fleet: damage, range, price and where to get it.',
                                               crumbs, '\n    '.join(body), kick='Runners')
    from lite_weapons import DIRECTORY, render_gallery
    pages[DIRECTORY + 'index.html'] = render_gallery(site, page, chrome, GROUPS)
    return pages, ws, gone
