"""Run after adding pages or changing titles. No third-party dependencies."""
from pathlib import Path
import re, html, json
root = Path(__file__).resolve().parents[1]
entries = []
special = {
    '': 'All games', 'wiki/': 'Wiki & resources', 'wiki/runners/': 'Runners resources',
    'runners/world/': 'Runners world map', 'runners/wiki/': 'Runners world guide',
    'wiki/runners/ships/fleet.html': 'Compare ships · Fleet table',
}
for page in sorted(root.rglob('*.html')):
    path = page.relative_to(root).as_posix()
    if path.startswith(('tools/', '.', '_')): continue
    url = re.sub('index.html$', '', path)
    source = page.read_text()
    title = html.unescape(re.search('<title>(.*?)</title>', source, re.S)[1]).split(' — ')[0]
    section = url.strip('/').split('/')
    if section[0] == 'wiki': section.pop(0)
    group = ' / '.join(x.replace('-', ' ').title() for x in section if not x.endswith('.html'))
    if url.startswith('runners/wiki/'): group = group.replace('Wiki','World guide')
    entries.append([special.get(url, title), url, group or 'The Last Fleet'])
    if url == 'wiki/artemis-protocol/':
        for key, name in re.findall(r'<article id="([^"]+)" data-boat="([^"]+)"', source):
            entries.append([html.unescape(name), url+'#'+key, 'Artemis Protocol / Boats'])
    if url == 'wiki/runners-lite/weapons/':
        for key, name in re.findall(r'<li id="([^"]+)" data-group="[^"]+"[^>]*>\s*<a class="model-card".*?<b>([^<]+)</b>', source, re.S):
            entries.append([html.unescape(name), url+'#'+key, 'Runners Lite / Weapons'])
    if url == 'runners/wiki/ports.html':
        for key, name in re.findall('<section class="port" id="([^"]+)"><h2>(.*?)</h2>', source):
            entries.append([html.unescape(name), url+'#'+key, 'Runners / Ports'])
(root/'search.json').write_text(json.dumps(entries,ensure_ascii=False,indent=None).replace('], [','],\n[')+'\n')
print(len(entries),'search entries')
