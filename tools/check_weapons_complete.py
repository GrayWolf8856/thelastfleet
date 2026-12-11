#!/usr/bin/env python3
"""Completeness check for the Runners weapons section (wiki/runners/weapons/).

Both directions, read from the game repo the pages are built from (game/data/shared/fittings.json):
  1. every weapon, launcher, mine rack, deck item and bow refit in the game has a page and a card on the index;
  2. every page in wiki/runners/weapons/ belongs to a weapon still in the game (no stale pages);
  3. every page shows a picture, and the picture file exists.
Items kept only so old saves load (weapons.OLD_SAVES_ONLY) are listed but not required.

    python3 tools/check_weapons_complete.py [--game <repo>] [--game-ref origin/main]
Exit code 1 if anything is missing.
"""
import argparse, os, re, sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import build_wiki as wiki  # noqa: E402
import weapons as W  # noqa: E402

ap = argparse.ArgumentParser()
ap.add_argument('--game', default=wiki.DEFAULTS['game']); ap.add_argument('--game-ref', default='origin/main')
a = ap.parse_args()
site = Path(__file__).resolve().parent.parent
wdir = site / 'wiki' / 'runners' / 'weapons'

items = W._git_json(a.game, a.game_ref, W.FITTINGS)['items']
renderers = ('deck', 'deck_item', 'secondary', 'auxiliary', 'bow', 'native_battery', 'native_missile')
in_game = {k for k, v in items.items()
           if v['kind'] in ('weapon', 'secondary') or (v.get('full_runtime') or {}).get('renderer') in renderers
           or (v.get('stats') or {}).get('action') == 'mine'}
required = in_game - W.OLD_SAVES_ONLY
ws, gone = W.load(a.game, a.game_ref)
by_id = {w['id']: w for w in ws}
index = (wdir / 'index.html').read_text()
pages = {p.name for p in wdir.glob('*.html') if p.name != 'index.html'}

problems = []
expected_pages = {}
for i in sorted(required):
    w = by_id.get(i)
    if w is None:
        problems.append('no page: ' + i); continue
    name = W.slug_for(w, wiki.slug)
    expected_pages[name] = i
    if name not in pages: problems.append('page file missing: %s (%s)' % (name, i))
    if 'href="%s"' % name not in index: problems.append('not on the index: %s (%s)' % (name, i))
    html = (wdir / name).read_text() if name in pages else ''
    pics = re.findall(r'<img src="\.\./\.\./([^"]+)"', html)
    if not pics: problems.append('no picture: %s (%s)' % (name, i))
    for p in pics:
        if not (site / 'wiki' / p).is_file(): problems.append('picture file missing: %s on %s' % (p, name))
stale = sorted(pages - set(expected_pages))
for s in stale: problems.append('stale page (weapon not in the game): ' + s)

print('weapons in the game: %d (+%d kept for old saves only: %s)' % (len(required), len(in_game - required), ', '.join(sorted(in_game - required))))
print('weapon pages: %d; on the index: %d' % (len(pages), sum('href="%s"' % n in index for n in expected_pages)))
print('game -> pages missing: %d; pages -> game stale: %d; pages without a picture: %d' % (
    sum(p.startswith(('no page', 'page file missing', 'not on the index')) for p in problems), len(stale),
    sum(p.startswith(('no picture', 'picture file missing')) for p in problems)))
for p in problems: print('  ' + p)
sys.exit(1 if problems else 0)
