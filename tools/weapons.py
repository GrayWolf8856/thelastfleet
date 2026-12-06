#!/usr/bin/env python3
"""The Runners weapons pages (wiki/runners/weapons/): one page for every weapon in the game, and a table of them all.

Everything comes from the Runners game repo, read with git at a branch (origin/main by default), so the pages match what
is in the game: game/data/shared/fittings.json (the one fitting list Full and Lite share) and game/data/shared/hull_pads.json
(which ships carry a weapon built in, and which hulls take which torpedo tubes). Nothing in the game repo is changed.

Pictures are the approved renders the Equipment pages already show (wiki/runners/img/equipment/); a weapon without one
says so. Lore lines are from the World Atlas, "Weapons in 2055" (Kyle, 6 Dec 2026).

Used by build_wiki.py (full build) and build_weapons.py (weapons pages only, nothing else touched).
"""
import json, os, shutil, subprocess

FITTINGS = 'game/data/shared/fittings.json'
HULL_PADS = 'game/data/shared/hull_pads.json'

# Groups in the order the table shows them: key, title, blurb, ids. Every in-game weapon must be in one group
# (the build stops if the game adds a weapon that is not placed here, so the wiki never misses one).
GROUPS = [
    ('mg', 'Machine guns', 'Fast, light fire for small boats. The single MG is the gun every runner starts with.',
     ['single_mg', 'heavy_mg', 'twin_mg']),
    ('deck', 'Deck gun refits', 'The starter deck gun after its Weapons refits at a port.',
     ['deck_gun_mk2', 'deck_gun_mk3']),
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
    'native_naval_gun': 'A twin-barrel naval gun that comes built into the ship.',
    'native_naval_gun_mk1': 'The built-in twin-barrel naval gun, Mk 1.',
    'native_naval_gun_mk2': 'The built-in twin-barrel naval gun, Mk 2: harder hits and more reach.',
    'native_naval_gun_mk3': 'The built-in twin-barrel naval gun, Mk 3: the hardest-hitting of the three.',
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
            v['sellers'] = [ports.get(s, s) for s in v.get('sellers', [])]
            v['built_in'] = sorted({n[0].upper() + n[1:] for n in built_in.get(i, set())})
            v['fits'] = sorted({n[0].upper() + n[1:] for n in fits.get(i, set())})
            out.append(v)
    return out, gone


def _num(x):
    if x is None: return None
    x = float(x)
    return format(int(x), ',') if x == int(x) else ('%.2f' % x).rstrip('0').rstrip('.')


def slug_for(w, slug): return slug(w['name']) + '.html'


def sheet(w):
    """The weapon's sheet rows (label, plain text), read from the game data."""
    s = w.get('stats') or {}; ammo = w.get('ammo') or {}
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
    if ammo.get('capacity'):
        rows.append(('Magazine', '%s %s' % (_num(ammo['capacity']), 'rounds' if w['kind'] == 'weapon' else ROUND.get(ammo.get('round'), 'rounds').lower())))
    if ammo.get('price_per_round'):
        rows.append(('Ammo', '%s CR each in Runners · unlimited in Runners Lite' % _num(ammo['price_per_round'])))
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
        hit = sorted(p for p in pics if p.endswith('-%s-1.jpg' % slug(w['name'])) and p.startswith('e-'))
        return ('runners/img/equipment/' + hit[0], hit[0][:-6]) if hit else (None, None)
    def dl(rows): return '<dl class="stats">%s</dl>' % ''.join('<div><dt>%s</dt><dd>%s</dd></div>' % (esc(k), esc(v)) for k, v in rows)
    nav_tail = ('<p class="lore-link"><a class="btn ghost" href="index.html">All weapons</a></p>')
    pages = {}
    for w in ws:
        src, eq = picture(w)
        body = ['    <h1 class="h-st">%s</h1>' % esc(w['name']),
                '    <p class="wiki-note">Runners is in development. Details will change.</p>',
                '<p class="ship-meta">%s · %s · In Runners and Runners Lite</p>' % (esc(w['group_title']), esc(SIZE.get(w.get('size'), 'Stern gear'))),
                '<p class="wiki-lead">%s</p>' % esc(ROLE.get(w['id'], w.get('description', '')))]
        if src:
            body.append('<div class="gal caps wiki-gal"><figure><a href="../../%s"><img src="../../%s" alt="The %s" loading="lazy"></a><figcaption>The current model</figcaption></figure></div>' % (
                esc(src), esc(src), esc(w['name'])))
        else:
            body.append('<div class="nocap"><p>Picture to come</p></div>')
        body.append('<h2>Its sheet</h2>' + dl(sheet(w)))
        where = []
        if w['sellers']: where.append(('Sold at', ', '.join(w['sellers'])))
        if w['built_in']: where.append(('Built into', ', '.join(w['built_in'])))
        if w['fits'] and w['group'] == 'torpedo': where.append(('Fits', ', '.join(w['fits'])))
        if w['group'] == 'deck': where.append(('How to get it', 'A Weapons refit for the starter deck gun, at a port'))
        if not where: where.append(('How to get it', 'Not sold at any port yet'))
        body.append('<h2>Where to get it</h2>' + dl(where))
        if eq: body.append('<p class="lore-link"><a class="btn ghost" href="../equipment/%s.html">The model: its size and how it moves</a></p>' % esc(eq))
        body.append(nav_tail)
        crumbs = [('Wiki', '../../index.html'), ('Runners', '../index.html'), ('Weapons', 'index.html'), (w['name'], None)]
        desc = '%s: a weapon in Runners, The Last Fleet. %s' % (w['name'], ROLE.get(w['id'], ''))
        pages['runners/weapons/' + slug_for(w, slug)] = page(chrome, 3, w['name'], desc, crumbs, '\n    '.join(body), kick='Runners · Weapons')
    # the index: lore, then one table per group
    body = ['    <h1 class="h-st">Weapons</h1>',
            '    <p class="wiki-note">Runners is in development. Details will change.</p>',
            '    <p class="wiki-lead">Every weapon in Runners and Runners Lite: what it does, how hard it hits, how far it reaches, what it costs and where to get it. The numbers are read from the game.</p>',
            '    <p class="ship-meta">%d weapons · the same list in both games · ammo is bought in Runners and unlimited in Runners Lite</p>' % len(ws),
            '<blockquote class="atlas">%s<cite>World Atlas, Weapons in 2055</cite></blockquote>' % ''.join('<p>%s</p>' % esc(x) for x in LORE),
            '<nav class="cls-jump"><a href="#coming">Coming</a>%s</nav>' % ''.join('<a href="#%s">%s</a>' % (gk, esc(gt)) for gk, gt, _, ids in GROUPS if any(w['group'] == gk for w in ws))]
    cpages, cintro = coming_pages(site, page, chrome, esc)
    pages.update(cpages)
    if cintro: body.append(cintro)
    body.append('<h2 class="h-st" style="margin-top:28px">In the game now</h2>')
    for gk, gt, gb, _ in GROUPS:
        g = [w for w in ws if w['group'] == gk]
        if not g: continue
        cards = []
        for w in g:
            src, _ = picture(w)
            st = dict(sheet(w))
            sub = ' · '.join(x for x in [SIZE.get(w.get('size'), 'Stern'), st.get('Damage'), st.get('Targets'), st.get('Range'), st.get('Price')] if x)
            img = '<img src="../../%s" alt="" width="120" height="75" loading="lazy">' % esc(src) if src else '<span class="noimg"></span>'
            cards.append('<li><a class="wcard st-card" href="%s">%s<span class="wt"><b>%s</b><small>%s</small></span></a></li>' % (esc(slug_for(w, slug)), img, esc(w['name']), esc(sub)))
        body.append('<section class="cls" id="%s"><h2>%s</h2><p>%s</p><ul class="wiki-cards">%s</ul></section>' % (gk, esc(gt), esc(gb), ''.join(cards)))
    crumbs = [('Wiki', '../../index.html'), ('Runners', '../index.html'), ('Weapons', None)]
    pages['runners/weapons/index.html'] = page(chrome, 3, 'Weapons — Runners', 'Every weapon in Runners, The Last Fleet: damage, range, price and where to get it.',
                                               crumbs, '\n    '.join(body), kick='Runners')
    return pages, ws, gone


# ---------------------------------------------------------------- the 2045 weapons that are coming (in development)
COMING_JSON = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'weapons-coming.json')
COMING_SRC = os.environ.get('LASTFLEET_WEAPONS_2045', os.path.expanduser('~/dev/weapons-2045'))
PIC_PICK = ['three-quarter.png', 'gunrunner_bow-quarter.png', 'front.png']


def _jpg(src, dst, px):
    os.makedirs(os.path.dirname(dst), exist_ok=True)
    subprocess.run(['sips', '-s', 'format', 'jpeg', '-s', 'formatOptions', '78', '-Z', str(px), src, '--out', dst], capture_output=True, check=True)


def coming_media(site, src_dir=COMING_SRC):
    """Copy each coming weapon's video, picture strip and one picture into wiki/runners/weapons/media/<slug>/ (pictures and
    video only; never a model file). Items without a build folder keep whatever media is already on the site."""
    data = json.load(open(COMING_JSON))
    for it in data['items']:
        src = os.path.join(src_dir, it['slug']); out = os.path.join(site, 'wiki', 'runners', 'weapons', 'media', it['slug'])
        if not os.path.isdir(src): continue
        os.makedirs(out, exist_ok=True)
        if os.path.isfile(os.path.join(src, 'recording.mp4')): shutil.copy2(os.path.join(src, 'recording.mp4'), os.path.join(out, 'video.mp4'))
        if os.path.isfile(os.path.join(src, 'contact.jpg')): _jpg(os.path.join(src, 'contact.jpg'), os.path.join(out, 'strip.jpg'), 1600)
        pick = next((f for f in PIC_PICK if os.path.isfile(os.path.join(src, f))), None)
        if pick: _jpg(os.path.join(src, pick), os.path.join(out, 'picture.jpg'), 1400)


def coming_pages(site, page, chrome, esc):
    """{path: html} for one page per coming weapon, plus the index section (html) that lists them."""
    data = json.load(open(COMING_JSON)); pages = {}; sections = []
    def has(slug, f): return os.path.isfile(os.path.join(site, 'wiki', 'runners', 'weapons', 'media', slug, f))
    def dl(rows): return '<dl class="stats">%s</dl>' % ''.join('<div><dt>%s</dt><dd>%s</dd></div>' % (esc(k), esc(v)) for k, v in rows)
    for gk, gt, gb in data['groups']:
        cards = []
        for it in [i for i in data['items'] if i['group'] == gk]:
            s = it['slug']; m = 'media/%s/' % s
            body = ['    <h1 class="h-st">%s</h1>' % esc(it['name']),
                    '    <p class="wiki-note">Coming to Runners and Runners Lite. In development: the numbers are planned and may change.</p>',
                    '<div class="st-row"><span class="st st-review">In development</span> <span class="st-when">Since 2026-12-06</span></div>',
                    '<p class="ship-meta">%s · %s · Runners and Runners Lite</p>' % (esc(gt), esc(it['mount'])),
                    '<p class="wiki-lead">%s</p>' % esc(it['line'])]
            if has(s, 'video.mp4'):
                body.append('<video class="wiki-video" controls playsinline preload="metadata"%s src="%svideo.mp4" style="width:100%%;border-radius:4px;background:#000"></video>'
                            '<p class="f-draft">A look preview of the model and its effect, slowed down to read on a phone, with plain stand-in boats.</p>' % (
                                (' poster="%spicture.jpg"' % m) if has(s, 'picture.jpg') else '', m))
            pics = [(m + f, c) for f, c in (('picture.jpg', 'The model'), ('strip.jpg', 'From the preview, start to finish')) if has(s, f)]
            if pics:
                body.append('<div class="gal caps wiki-gal">%s</div>' % ''.join('<figure><a href="%s"><img src="%s" alt="%s: %s" loading="lazy"></a><figcaption>%s</figcaption></figure>' % (
                    esc(p), esc(p), esc(it['name']), esc(c.lower()), esc(c)) for p, c in pics))
            else:
                body.append('<div class="nocap"><p>Pictures to come</p></div>')
            body.append('<h2>What it does</h2><p>%s</p>' % esc(it['body']))
            body.append('<h2>Planned numbers</h2>' + dl([('Fits', it['mount'])] + [tuple(r) for r in it['planned']]))
            body.append('<p class="lore-link"><a class="btn ghost" href="index.html">All weapons</a></p>')
            crumbs = [('Wiki', '../../index.html'), ('Runners', '../index.html'), ('Weapons', 'index.html'), (it['name'], None)]
            pages['runners/weapons/coming-%s.html' % s] = page(chrome, 3, it['name'], '%s: coming to Runners, The Last Fleet. %s' % (it['name'], it['line']),
                                                                 crumbs, '\n    '.join(body), kick='Runners · Weapons · Coming')
            img = ('<img src="%spicture.jpg" alt="" width="120" height="75" loading="lazy">' % m) if has(s, 'picture.jpg') else '<span class="noimg"></span>'
            cards.append('<li><a class="wcard st-card" href="coming-%s.html">%s<span class="wt"><b>%s</b><small>%s</small><span class="st st-review">In development</span></span></a></li>' % (
                esc(s), img, esc(it['name']), esc(it['mount'] + ' · ' + it['line'])))
        if cards:
            sections.append('<section class="cls" id="coming-%s"><h3>%s</h3><p>%s</p><ul class="wiki-cards">%s</ul></section>' % (gk, esc(gt), esc(gb), ''.join(cards)))
    intro = ('<section class="cls" id="coming"><h2>Coming: the 2045 weapons</h2>%s%s</section>' % (
        ''.join('<p>%s</p>' % esc(x) for x in data['lore']), ''.join(sections))) if sections else ''
    return pages, intro
