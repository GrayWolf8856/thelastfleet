# The Last Fleet wiki: how to update it

The wiki at `wiki/` on thelastfleet.com is where the Runners ship status now lives. It replaces the old asset board pages
(`asset-board/BOARD.md`, `board.html` and `tools/build_asset_board.py`). Kyle, 17 Nov 2026: "We can just move the board to the
wiki. Which would be on TheLastFleet website ... it was always the goal and where the source of truth should live anyways."

Every page in `wiki/` is generated. Do not edit the HTML by hand: change the sources or `tools/wiki-status.json`, then run the
generator again. `tools/` itself is kept off the live site by `_config.yml`.

## Rules

1. **Pictures only.** Kyle, 17 Nov 2026: "The wiki can just be pictures it meant for other people to see. Not for people to
   download assets. Assets should stay inside the games."
   - No model files of any kind (GLB, glTF, Draco or meshopt copies, FBX, .blend). No 3D viewer.
   - No download links to models, textures or source files.
   - Pictures are renders and screenshots, made into web JPEGs (at most 1600 px). The generator refuses to write a model file.
2. **Status and date only** (Kyle, 17 Nov 2026). Public pages do not name the makers (ChatGPT, Claude Opus, Claude Fable
   and so on) or who approved what. The generator strips notes like "(Kyle, 13 Nov 2026)" and refuses to publish a maker
   name. Equipment is approved when it is in the game (Kyle, 17 Nov 2026: "the equipment is approved if it's in the game"); it shows no pictures until then (no candidate pictures). `--show-makers` and
   `--equipment-candidates` exist only for a local look; never publish with them.
3. **Public site.** Only game-facing content goes in: names, roles, pictures, lore and status. These stay out:
   - AI prompts, maker hand-back notes, review notes, check results;
   - file paths, model files and hashes of files that are not approved;
   - rejected or archived models;
   - anything Kyle marks private: add the word to `PRIVATE_WORDS` in the script, which then drops any sentence holding
     it. The list is empty since Kyle made the drone ships and Dex public (17 Nov 2026).
   - For bounties: rewards, escort counts and health numbers (Kyle, 15 Nov 2026).
4. **The asset board is read only.** `asset-board/` is frozen by `.active-repair-preservation-hold.json`. The generator only
   reads it. Never run `build_asset_board.py`, never touch the hold file, never write into the board.
5. **Not live until Kyle says so.** Work on a branch and open a draft PR. Kyle merges to `main` (which is the live site) only
   when he has looked at it.
6. **The World Atlas is the lore bible.** Quote it or link it; never contradict it. If the atlas does not settle a lore
   question, put a placeholder on the page and ask. Do not guess.

## Run it

```sh
python3 tools/build_wiki.py --dry-run      # read everything, write nothing, show what would change
python3 tools/build_wiki.py                # write wiki/ (only wiki/; it never commits or pushes)
python3 tools/build_wiki.py --show-redactions   # also list every sentence left out as private or internal
python3 tools/preview_wiki.py --port 8771  # look at it on the LAN: http://<the Mac mini>:8771/wiki/
```

Run it with the system `python3` (it uses `sips` for pictures). The source paths default to the Mac mini's drives. Change them
with `--board`, `--decisions`, `--guide`, `--atlas`, `--lore-from` and `--game` (the Runners game repo; run `git fetch` in it first), or the `LASTFLEET_*` environment variables at the top
of the script.

## Where the status comes from (in order; the later one wins)

1. **The asset board** (`board.json`): the card's own status.
2. **`ship-guide-site/decisions/ship-decisions.json`**, written when Kyle approves or rejects a model on the final review
   page (final.html). Approved means **Final**, with the maker, version, date and SHA-256 of the approved file. Rejected
   means **Not used**. The generator checks each final model's file against its SHA-256 and warns if it has changed.
3. **`tools/wiki-status.json`**: decisions Kyle makes anywhere else (in chat, in Notion), recorded here. This is how an
   agent changes a status from now on: add or change one entry, with Kyle's words and the date, then rebuild.

```json
"P-TOL-3": {"status": "approved", "decided": "2026-11-16", "decidedBy": "Kyle: \"I approve just keep building and merging\""}
```

The status keys are `final`, `approved`, `review`, `doing`, `todo` and `notused`. An entry can also hold `maker`,
`version`, `note` (shown on the page), `facts` (replaces a row of a ship's sheet, for example `{"Price": "26,000 CR"}`) and
`publishStory: true` (publishes the "Her story" text from the story card, once the lore is confirmed). A player ship can
also have `pictures` (her own render folder under the asset board or the ship guide; loaded views come first) and
`loadedCaption` (what those loaded views show, for example "fully loaded, with a gun on every mount").

Since 28 Nov 2026 every player ship's `pictures` is `ship-guide-site/wiki-renders/fully-loaded/<card>/`: the approved
file with a box on every container spot, a loaded pallet on every pallet place clear of a box, and a gun on every mount
(small twin heavy MG, medium 40 mm, large 76 mm, the ship's own main gun). The jobs that made them are described in
`wiki-renders/fully-loaded/README.md`.

`wiki/runners/status.json` is the full list as the site shows it, for other tools to read.

## What each page uses

| Section | Source | Pictures |
|---|---|---|
| Player ships (S-xx) | `2-ships/*/STORY_CARD.md` (only the part above "On the asset board"), atlas "Runners 2055 - Ships.md" | the approved model's renders; game stills from `ship-guide-site/game-photos.json` |
| Fleet table (`ships/fleet.html`) | every player ship's sheet, grouped by class: picture on the left, hull, speed, price, size, cargo, weapon mounts and gear on the right | each ship's first loaded render, 800 px |
| NPC ships (N-xx) | `3-npc-ships/npc_specs.json`, one role line from the NPC list | the approved model's renders |
| Faction-dressed ships (R-xx) | `5-dressed-ships/dress_specs.json`, one line from the dress list | the approved model's renders |
| Pirate ships | the ladder in `6-pirate-ships/HANDBACK.md` | `6-pirate-ships/<faction>_<ship>/from-claude/*.png` |
| Bounty ships | `7-bounty-ships/bounty_ships.json`: name, alias, ship, hull, look only | cut from `7-bounty-ships/sheet_<faction>.png` |
| Drone ships (D-xx) | `board.json`, one role line from the drone list | the approved model's renders |
| Equipment (E-xx) | `board.json` cards; **approved when it is in the game** (its kit part is in the Runners game repo, main, or `wiki-status.json` says it is in the game under another model) | one render when approved; none while in review |

The ship cards and fleet table read container capacity and separate pallet spaces from the selected game's shared storage table. Fitted weapon mount counts and deck gear slots come from the same revision's shared fitting list. The published game photos live in `wiki/runners/img/deck-layouts/`. Run `python3 tools/build_wiki.py --ships-only --game /path/to/runners` to refresh the fleet and its entry points. Use `tools/ship_specs.py --game /path/to/runners --world runners/world/world-data.js` to sync the world map's ship stats before regenerating the World Atlas lore ship pages.

Pictures are picked by name: whole-ship views (bow quarter, side, stern quarter) first. Close-ups, damage, check sheets,
drafts and other versions are skipped. To change a pick, change the `GOOD` and `BAD` lists in the script, not the page.

## Runners hull portraits

The first picture on each ship page shows the hull at sea in Full. Put the web JPEGs in
`wiki/runners/hull-photos/` as a pair named after the lowercase wiki ID, for example
`s-00.jpg` (1600 × 1000) and `s-00-small.jpg` (480 × 300). The small picture appears on the
section card. The fleet table keeps its loaded deck view. Leave the pictures off entries marked
**Not used** and the two raft entries without exposed plating. A picture does not change a design's status.

The Rust Bucket also has a paint comparison. Keep the same framing on the hull number for the Full and
Lite stills, and update `PAINT_STUDIES` in `build_wiki.py` when changing the captions or filenames.
These JPEGs live outside the generated model image cache. Run the normal wiki build to include them.

## Adding a game later

Give a game its own
folder (`wiki/artemis-protocol/`, `wiki/runners-lite/`) and its own sources in the generator. Never mix ships between games.


## Concept Art

The separate Concept Art gallery is generated from `tools/concept-art.json` by `tools/concept_art.py`; the full wiki build includes it and preserves its pages. Public entries show the concept status/date and the separate game-model status. Images are web JPEGs under `wiki/concept-art/img/`, outside the model-render pruning directory. No model downloads, private story links, maker names or prompt receipts belong in the public gallery.

For a gallery-only update, run `python3 tools/build_concept_art.py`. It regenerates the gallery and its two wiki entry points using the existing model-status snapshot, without rebuilding or pruning model renders.

## Weapons (wiki/runners/weapons/)

`tools/weapons.py` builds the Runners weapons index and fitting pages from `game/data/shared/fittings.json` and `hull_pads.json` in the Runners repository. The 17 released 2045 fittings appear in their own groups. Fitting descriptions and image alt text live in `tools/weapons-2045.json`. Prices, mounts, finite supplies and combat values come from the shared data.

Each 2045 fitting uses its approved model render, `wiki/runners/weapons/media/<slug>/picture.jpg`, for both the index thumbnail and the full picture on the fitting page. The earlier in-game captures remain at their existing media URLs. Rebuild just the weapons pages and their two entry points with `python3 tools/build_weapons.py`.

Legacy weapon portraits with a gray studio background use `wiki/runners/weapons/media/<slug>/picture-grey.jpg` on the weapons index and page. The equipment gallery keeps its original pictures and model links.

On-deck screenshots use `fitted-full.jpg` and `fitted-lite.jpg` in the same weapon media folders. Add their captions in `FITTED_PHOTOS` in `weapons.py` and rebuild the weapons pages.


## Runners Lite weapon models

`python3 tools/lite_weapons.py` builds just `wiki/runners-lite/weapons/index.html`. Both weapons and full wiki builds also include this page. Run `python3 tools/build_search.py` after changing any names or anchor IDs.

`tools/lite-weapons.json` records the Lite revision, display names, shared models and the ship in each picture. Names follow Lite’s fitting catalog, including the shared wiki display name for the built-in battery. The group order comes from `weapons.GROUPS`. Check coverage against the Lite revision before adding a fitting.

Use Lite’s `FittingPhotos.model` with its runtime IDs to group the actual showroom models. Save the model ID for a reused picture under `models`. For a different on-deck appearance, add a dedicated picture under the fitting’s own ID in `photos`, as for the Scrapper’s starter. The ram bow has separate Scrapper and Gunrunner views. Three drone entries have an additional picture of the aircraft.

The gallery uses stills from the Lite mobile renderer with the camera close to the ship, and studio renders with the game’s showroom materials. Keep pictures under `wiki/runners-lite/weapons/media/`. Use the ID with hyphens plus `-deck.jpg` or `-studio.jpg` at 1440 × 900 and `-deck-small.jpg` or `-studio-small.jpg` at 512 × 320. Drone portraits use `-flight.jpg`. No model or texture files belong here.

## Artemis Protocol fleet guide

Run `python3 -B tools/build_artemis.py` to generate the shipbuilding guide and its link on the wiki home page. Then run `python3 -B tools/build_search.py` for the individual boat links. The full build includes the guide. The page works without JavaScript. Search, mode filtering and portrait enlargement are optional enhancements.

`tools/artemis-fleet.json` holds surface ship names, menu labels, prices, crew, times and ordered research paths. Match these to the RTS Shipbuilder list and the actual location checks in that game. A boat appearing in the list of candidates alone does not make it buildable at a rig. The crew and costs in the ship entries are per hull. Research prices are the normal, one-time values after the research ring multiplier and rounding. `rigs` is the campaign requirement and `matchRigs` applies to standalone matches.

Use the current hull from the game for each studio portrait. Keep the 780 × 376 JPEG under `wiki/artemis-protocol/img/`, with the filename formed from the lowercase hyphenated display name. Update incoming links and search when changing a name. Only the pictures belong in this repository.
