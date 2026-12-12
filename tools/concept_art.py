"""Data-driven concept gallery, kept separate from final game-model status."""
import html
import json
from pathlib import Path


def collection_body(entry):
    works = entry['works']
    date = html.escape(entry['date'])
    cards = []
    for i, w in enumerate(works, 1):
        src = '../../concept-art/img/' + html.escape(w['image'])
        thumb = '../../concept-art/img/' + html.escape(w['thumbnail'])
        title = html.escape(w['title'])
        loading = 'eager' if i <= 2 else 'lazy'
        cards.append(f'''<a class="study" href="{src}">
<img src="{thumb}" width="{w['width']}" height="{w['height']}" loading="{loading}" alt="{html.escape(w['alt'])}">
<span><b>{i:02d}</b> <strong>{title}</strong></span></a>''')
    return f'''<h1 class="h-st">{html.escape(entry['title'])}</h1>
<div class="concept-meta"><span class="st">{len(works)} paintings</span><time datetime="{date}">{date}</time></div>
<p class="wiki-lead">{html.escape(entry['summary'])}</p>
<p class="wiki-note">Select a painting to see it full size. These are concept illustrations.</p>
<div class="studies">{''.join(cards)}</div>
<dialog class="study-viewer" aria-labelledby="study-title">
  <div class="study-heading"><span id="study-count"></span><strong id="study-title"></strong><button type="button" data-close>Close</button></div>
  <img alt="">
  <div class="study-controls"><button type="button" data-prev>Previous</button><a href="#" target="_blank" rel="noopener">Full size</a><button type="button" data-next>Next</button></div>
</dialog>
<script defer src="../../concept-art/viewer.js"></script>'''


def render_pages(site, page, chrome):
    entries = json.loads((Path(site) / 'tools/concept-art.json').read_text())['entries']
    esc = html.escape
    pages = {}
    cards = []
    for e in entries:
        cover = e['works'][0] if e.get('works') else e
        image = '../../concept-art/img/' + cover['image']
        title = esc(e['title'])
        date = esc(e['date'])
        status = esc(e['status'])
        if e.get('works'):
            body = collection_body(e)
        else:
            body = f'''<h1 class="h-st">{title}</h1>
<p class="wiki-lead">{esc(e['subtitle'])}</p>
<p class="concept-meta"><span class="st st-approved">{status}</span> <time datetime="{date}">{date}</time> · Game model: {esc(e['model_status'])}</p>
<figure class="concept-sheet"><a href="{image}"><img src="{image}" width="{e['width']}" height="{e['height']}" alt="{esc(e['alt'], quote=True)}" fetchpriority="high"></a>
<figcaption>Concept art, not a gameplay screenshot. Select the image to view the full sheet.</figcaption></figure>
<p class="wiki-lead">{esc(e['summary'])}</p>
<div class="concept-details">'''
            for heading, text in e['details']:
                body += f'<section><h2>{esc(heading)}</h2><p>{esc(text)}</p></section>'
            body += '</div><h2>Colours and materials</h2><ul class="concept-palette">'
            for label, colour in e['palette']:
                if not __import__('re').fullmatch(r'#[0-9a-fA-F]{6}', colour):
                    raise ValueError('Invalid palette colour')
                body += f'<li><span class="swatch" style="--swatch:{colour}" aria-hidden="true"></span>{esc(label)}</li>'
            body += '</ul><p class="wiki-note">The armoured runner is the first ship being built from this direction. The corvette profile explores how the same style could carry across a larger hull.</p>'
        doc = page(chrome, 3, e['title'] + ' — concept art', e['subtitle'],
                   [('Wiki', '../../index.html'), ('Runners', '../index.html'), ('Concept Art', 'index.html'), (e['title'], None)], body, kick='Runners · Concept Art')
        pages[f"runners/concept-art/{e['slug']}.html"] = stylesheet(doc, 3)
        badge = f"{len(e['works'])} paintings" if e.get('works') else status
        badge_class = 'st' if e.get('works') else 'st st-approved'
        preview = cover.get('thumbnail', cover['image'])
        cards.append(f'''<article class="concept-card"><a href="{esc(e['slug'])}.html"><img src="../../concept-art/img/{esc(preview)}" alt="{esc(cover['alt'], quote=True)}" width="{cover['width']}" height="{cover['height']}"><div class="concept-card-body"><span class="{badge_class}">{badge}</span><h2>{title}</h2><p>{esc(e['subtitle'])}</p><time datetime="{date}">{date}</time></div></a></article>''')
    body = '<h1 class="h-st">Concept Art</h1><p class="wiki-lead">The visual ideas behind the ships, factions and places of Runners.</p><p class="wiki-note">Explore paintings and design sheets from the development of Runners and Runners Lite.</p><div class="concept-grid">' + ''.join(cards) + '</div>'
    pages['runners/concept-art/index.html'] = stylesheet(page(chrome, 3, 'Concept Art', 'Explore the visual direction of Runners: ships, factions and places.', [('Wiki', '../../index.html'), ('Runners', '../index.html'), ('Concept Art', None)], body, kick='Runners · Art archive'), 3)
    return pages


def stylesheet(doc, depth):
    return doc.replace('</head>', '<link rel="stylesheet" href="' + '../' * depth + 'wiki/concept-art.css">\n</head>')
