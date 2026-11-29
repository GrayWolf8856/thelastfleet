#!/usr/bin/env python3
"""Build the concept gallery and its home links without touching model renders."""
import json
from pathlib import Path
from types import SimpleNamespace
import build_wiki as wiki
from concept_art import render_pages

site = Path(__file__).resolve().parent.parent
status = json.loads((site / 'wiki/runners/status.json').read_text())
chrome = wiki.site_chrome(str(site))
pages = render_pages(site, wiki.page, chrome)
pages['index.html'] = wiki.render_wiki_home(status['items'], chrome)
pages['runners/index.html'] = wiki.render_runners_home(status['items'], SimpleNamespace(site=str(site), lore_from=''), chrome, status['updated'])
for rel, content in pages.items():
    if wiki.MAKER_WORDS.search(content):
        raise ValueError('Internal attribution in ' + rel)
    dest = site / 'wiki' / rel
    dest.parent.mkdir(parents=True, exist_ok=True)
    dest.write_text(content)
print('Wrote %d concept/gallery entry pages; model images and status unchanged.' % len(pages))
