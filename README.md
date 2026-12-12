# thelastfleet.com

Static site for The Last Fleet games by Crosswake Studios. GitHub Pages serves `main` at https://thelastfleet.com. Each game has a folder with `index.html`, `privacy.html` and `support.html`.

## Player navigation

The shared header and search live in `site.js` and `fleet.css`. After adding,
renaming or removing pages, run `python3 tools/build_search.py` from the repo
and commit `search.json` with the content. Edit the two wiki landing pages
in `tools/build_wiki.py` so future exports keep their links. The world guide
retains its own URLs and the shared header links it back to the directory.
