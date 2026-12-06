#!/usr/bin/env python3
"""Build the Runners weapons pages and the two wiki home pages, without touching any other page, picture or status.

    python3 tools/build_weapons.py              # reads the game repo at origin/main (run git fetch in it first)
    python3 tools/build_weapons.py --game <repo> --game-ref <branch>
"""
import argparse, json
from pathlib import Path
from types import SimpleNamespace
import build_wiki as wiki
from weapons import render_pages, coming_media

ap = argparse.ArgumentParser()
ap.add_argument('--game', default=wiki.DEFAULTS['game']); ap.add_argument('--game-ref', default='origin/main')
a = ap.parse_args()
site = Path(__file__).resolve().parent.parent
status = json.loads((site / 'wiki/runners/status.json').read_text())
chrome = wiki.site_chrome(str(site))
coming_media(str(site))
pages, ws, gone = render_pages(str(site), wiki.page, chrome, a.game, a.game_ref, wiki.esc, wiki.slug)
pages['index.html'] = wiki.render_wiki_home(status['items'], chrome)
pages['runners/index.html'] = wiki.render_runners_home(status['items'], SimpleNamespace(site=str(site), lore_from=''), chrome, status['updated'])
for rel, content in pages.items():
    if wiki.MAKER_WORDS.search(content) or wiki.INTERNAL.search(content.replace('runners/img/', '')):
        raise SystemExit('Internal text in ' + rel)
    dest = site / 'wiki' / rel
    dest.parent.mkdir(parents=True, exist_ok=True)
    dest.write_text(content)
old = {p.name for p in (site / 'wiki/runners/weapons').glob('*.html')} - {Path(r).name for r in pages if r.startswith('runners/weapons/')}
for n in old: (site / 'wiki/runners/weapons' / n).unlink(); print('  removed old page weapons/%s' % n)
print('Wrote %d weapon pages and the two home pages; nothing else changed.' % (len(pages) - 2))
if gone: print('  Not in the game any more (no page): %s' % ', '.join(gone))
