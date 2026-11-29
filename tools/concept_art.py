"""Data-driven concept gallery, kept separate from final game-model status."""
import html
import json
from pathlib import Path


def render_pages(site, page, chrome):
    entries = json.loads((Path(site) / 'tools/concept-art.json').read_text())['entries']
    esc = html.escape
    pages = {}
    cards = []
    for e in entries:
        image = '../../concept-art/img/' + e['image']
        title = esc(e['title'])
        date = esc(e['date'])
        status = esc(e['status'])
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
        cards.append(f'''<article class="concept-card"><a href="{esc(e['slug'])}.html"><img src="../../concept-art/img/{esc(e['image'])}" alt="{esc(e['alt'], quote=True)}" width="{e['width']}" height="{e['height']}"><div class="concept-card-body"><span class="st st-approved">{status}</span><h2>{title}</h2><p>{esc(e['subtitle'])}</p><time datetime="{date}">{date}</time></div></a></article>''')
    body = '<h1 class="h-st">Concept Art</h1><p class="wiki-lead">The visual ideas behind the ships, factions and places of Runners.</p><p class="wiki-note">These are concept illustrations. Each piece shows its design status; the in-game models are developed and reviewed separately.</p><div class="concept-grid">' + ''.join(cards) + '</div>'
    pages['runners/concept-art/index.html'] = stylesheet(page(chrome, 3, 'Concept Art', 'Explore the visual direction of Runners: ships, factions and places.', [('Wiki', '../../index.html'), ('Runners', '../index.html'), ('Concept Art', None)], body, kick='Runners · Art archive'), 3)
    return pages


def stylesheet(doc, depth):
    return doc.replace('</head>', '<link rel="stylesheet" href="' + '../' * depth + 'wiki/concept-art.css">\n</head>')
