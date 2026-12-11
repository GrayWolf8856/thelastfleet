# Storage rigs wiki generation — LITE-250

The two patches record the changes made to the World Atlas `build/make_site_wiki.py`
and `build/export_site_world.py`. They are already applied in the source vault. They
use zero context so private source paths are not copied into this public repository.
To recover them against the prior generator version, use `git apply --unidiff-zero`
from the World Atlas directory. Do not apply twice.

The generators read the storage catalog from Full commit
`1dac520c59f51a1d72b6065419abaaf64de9509d`, without modifying that repository.
Catalog SHA-256: `02caad126b3f7a4f07ea74d5d27f56b48f49e203dd4ed16b802fff8d9453a0d0`.

Prepare `lite_rig_plan.json` from Lite commit `a1c8312`, then run the atlas exporter
with `LITE_PLAN_JSON` pointing to that file, `--site` pointing to this checkout,
and `--no-land --storage-only`. Run `make_site_wiki.py --site` next, followed by
the same command with `--check`. Do not run `tools/build_wiki.py` for this change.

`--storage-only` retains every existing chart field and replaces only storage
places. A full export also changed an unrelated Leviathan mount description;
that change is excluded. The final field comparison adds exactly six storage
places and leaves all 663 oil rigs and all other chart values unchanged.

Pictures are resized game stills from the Storage rigs 2026-11 collection:

| Source | Web picture |
| --- | --- |
| 508_tanner_bank_bought_day.png | storage-tanner-bank.jpg |
| 509_halfway_hall_crane.png | storage-halfway-hall.jpg |
| 510_tanner_bank_three_hulls_close.png | storage-three-berths.jpg |

Each JPEG is 1600 × 779; together they total 376,170 bytes. No model or texture
downloads are included. Existing drone pages and pictures are unchanged.

Validation on 28 November 2026: 112 generated pages pass public-text and internal
link checks, with zero stale pages; JavaScript syntax and whitespace checks pass.
The tables scroll horizontally on narrow viewports without widening the page.
Browser visual and interactive review remains pending because browser access is
disabled in the work environment. The draft must remain unmerged for review.

## Rig works (28 Nov 2026)

`make_site_wiki.rig-works.patch` adds `build_rig_works()` to the vault's `build/make_site_wiki.py`. It makes the planned Rig works page (`runners/wiki/rig-works.html`), adds a link on the wiki home and the storage rigs page, and is applied after the storage rigs patch. The page source is the World Build note's "Rig works" section.

## Rig works clarification (29 Nov 2026)

`make_site_wiki.rig-works-clarification.patch` is applied after the Rig works patch.
It records the owner's correction: recover cores from the established fleet wreckage
in Dex's Wake; ordinary stray drones are not core sources. No private dock, access
or story details are added. It labels the Armoury Full only and distinguishes the
implemented storage foundation from the planned expansion. Values remain provisional.

Validation: all 113 generated pages pass public-text and local-link checks with zero
stale pages; generator Python syntax and whitespace checks pass. The earlier
forbidden-word failures were corrected in the text without relaxing the scanner.
PR #30 contains the storage-page work from draft PR #28. Live state rechecked29 November: both target main and remain open; neither change is a publication claim.

## Weekly markets implemented (29 Nov 2026)

Apply `make_site_wiki.market-weeks-delivered.patch` after the clarification patch. Full RUN-544 PR139 has merged; the page now separates implemented weekly prices from planned machine refits, market-board forecasts and early tips. Public text contains no private dock or access details. Source QA is on RUN-544, with final acceptance separate.

## Furnace and compact platform implemented (29 Nov 2026)

Apply `make_site_wiki.furnace-compact.patch` and the matching `export_site_world.storage-catalog.patch` after the weekly-markets patch. Full source is PR140 merge09819bd4; the source catalog is pinned in the patch/receipt. Apply `make_site_wiki.furnace-mobile.patch` last with `git apply --unidiff-zero`. It records the completed Full copy merged as mobile PR288, while explicitly retaining pending device testing/distribution. The private Atlas remains the generator source; only safe incremental patches are retained here.

113 pages pass public-text and internal-link checks with zero stale pages after regeneration. Private dock, access and story text are unchanged. This updates existing open PR30; PR28 is still draft, both target main. No site publication or mobile release.

## Full oil supply implemented (29 Nov 2026)

Apply `make_site_wiki.oil-full.patch` after the mobile Furnace patch with `git apply --unidiff-zero`. FullPR142 mergedb92c7245: oil orders, reserved tank space, next-day delivery and timed tanker cargo pumps. The mobile oil copy remains pending. ExistingPR28 is still draft andPR30 remains open; no private story, site publication or release is included.

## Mobile oil supply implemented (29 Nov2026)

Apply `make_site_wiki.oil-mobile.patch` after the Full oil patch with `git apply --unidiff-zero`. Lite PR289 mergedc68f321e after4269 selected checks, copying completed Full core/data/tests and adapting phone controls/holds. Both games now implement oil orders and tanker supply; physical phone testing/distribution remain pending. Existing PR28 remains draft and PR30 open. Private story details unchanged; no publication.

## Full Fish plant and manual cargo (29 November2026)

Apply `make_site_wiki.fish-manual.patch` after the mobile oil patch. FullPR144 merged0929a4ee; both products, lot freshness/cold capacity and actual workshop implemented. Lite Fish255 remains next. Confirmed: manual pickup, hauling and counter sales at ports or other oil rigs; automatic cargo routes are deferred. The new picture is an actual Full native frame. No private story text, site publication or release.

## Full bulk orders implemented (29 November 2026)

Apply `make_site_wiki.tenders-full.patch` after the mobile Market board patch. Full RUN-546 PR151 merged045e2d3d after10,734 scoped checks, including19 native delivery/save checks; Lite258 copy follows. This also corrects a stale mobile-board sentence. Public core wording covers the established surviving fleet and destroyed ships in Dex's Wake; private dock sales/access/story remain excluded. Initial generator percent-format and private-name scan failures were corrected without relaxing validation. All113 pages pass scans/links with zero stale pages. Existing PR30 updated; PR28 remains open/draft. No site publication or release.

29 November: `make_site_wiki.tenders-lite.patch` updates the public generator after Lite PR295. Both editions now have bulk orders in source; mobile hardware/distribution and remaining machines stay distinct. Private generator backups remain outside the public repository.

## Minimal in-world dock controls in progress (29 November 2026)

Apply `make_site_wiki.minimal-dock-planned.patch` after the Lite tenders patch. The design replaced the large dock GUI with a full-screen overhead world and a single direct Crane mode. The public page marks it in development, not merged, and retains Full-first/mobile-copy ordering. Private dock/access/story details remain excluded. Existing PR28 remains open/draft and PR30 open; no publication. Generator SHA-256: `ee102d2560792bc0af478cfce590020a56269c86125fc60e70ddffde68fb8fe5`.


## Minimal manual dock implemented in both editions (30 November2026)

Apply `make_site_wiki.minimal-dock-implemented.patch` after the planned patch with `git apply --unidiff-zero`. FullPR152 merged70abd542 and LitePR296 mergedfb380c5c. The public page now describes the implemented sky view, direct manual crane, supported stacking, finite workshop queues and visited oil counter. Dedicated scrap-magnet intake, steel repair and remaining machines are explicitly planned. Physical device acceptance remains separate. Existing PR28 remains open/draft;PR30 open. No site publication or private dock/access/story disclosure. Generator SHA-256: `7413381dd639866179921650276bfac60828c2237e7bbad979543d40acd16ea3`.

## Buried Medicine cargo scenario —30November2026

Apply `make_site_wiki.medical-scenario.patch` after the implemented minimal-dock patch. Full RUN-572 PR153 is merged and deployed to the tested launcher. Lite’s completed-Full copy is in development/testing; the page does not claim a mobile release. Public text describes only the testing scenario and existing locations; no private dock/access/story details. Existing PR30 is reused; PR28 stays open/draft and neither is published.

## Starter platform, crane guidance and scenario parity — 30 November 2026

Apply the starter-crane patches after the medical-scenario patch. Full PR157 supplies the pinned catalog7f938780: six complete platforms plus Bitter End converted from its existing ruined site. The public chart replaces its existing rig record with the storage place while retaining the same physical total669 and every other chart field. Northern remains a lantern settlement. Basic supports/deck/crane cost1,000CR each;20/50/100 containers.

The pages describe implemented stack inspection, valid/blocked landing ghosts and the Buried Medicine scenario in both editions. Repairs, dedicated scrap magnet, manual network planning, player drones and Full Armoury remain planned. Native before/after pictures are actual Full frames, with hashes in starter-native-images.json. Private dock/access/story details stay excluded.

PR28 remains open/draft and PR30 open, rechecked30 November. ReusePR30; no publication. Generator scans and links:113pages,0stale. Public map conversion initially failed forbidden internal-ID/currency checks; corrected the public slug and kept chart prose free of prices without relaxing the scanner. Exact field comparison is in starter-crane-validation.json.
