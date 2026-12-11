"""Read player-facing ship capacities from a specific Runners revision."""

import argparse
from collections import Counter
import json
from pathlib import Path
import re
import subprocess


MOUNT_NAMES = {"S": "small", "M": "medium", "L": "large", "XL": "main-gun barbette"}


def game_json(repo, ref, name):
    return json.loads(subprocess.check_output(
        ["git", "-C", str(repo), "show", f"{ref}:game/data/shared/{name}.json"]
    ))


def player_specs(repo, ref):
    storage = game_json(repo, ref, "ship_storage")
    hulls = game_json(repo, ref, "hull_pads")["hulls"]
    # RUN-588 (Kyle, 10 Dec 2026): one shared ship price list, game/data/shared/ship_prices.json. Older game revisions
    # still carry the price in ship_storage.json.
    try:
        prices = {r["id"]: r["price"] for r in game_json(repo, ref, "ship_prices")["ships"]}
    except subprocess.CalledProcessError:
        prices = {r["hull_id"]: r["price"] for r in storage["ships"]}
    result = {}
    for row in storage["ships"]:
        ship = hulls[row["hull_id"]]
        slots = {key for key in ship["utility"]["slots"] if re.fullmatch(r"deck[0-9]+", key)}
        if not set(ship["utility"].get("deck_positions", {})).issubset(slots):
            raise ValueError(f"{ship['name']}: a deck gear position has no fitting slot")
        mounts = Counter(pad["size"] for pad in ship["pads"])
        card = "S-00" if row["hull_id"] == "rust_bucket" else row["atlas_card"]
        result[card] = {
            **row, "price": prices[row["hull_id"]], "gear_slots": len(slots), "mounts": sum(mounts.values()),
            "mounts_detail": ", ".join(f"{mounts[k]} {v}" for k, v in MOUNT_NAMES.items() if mounts[k]),
            "pallets_per_container": storage["pallets_per_container"],
            "deck_revised": "/container-deck-v4/" in ship["full_model"] or card in ("S-00", "S-01"),
        }
    if len(result) != len(hulls) or set(row["hull_id"] for row in result.values()) != set(hulls):
        raise ValueError("Ship storage and shared fitting lists cover different player hulls")
    return result


def world_ship_stats(path, specs):
    source = path.read_text()
    prefix, raw = source.split("window.RUNNERS_WORLD=", 1)
    world = json.loads(raw.rstrip().removesuffix(";"))
    for card, row in specs.items():
        if card == "S-00":
            continue
        stats = world["ships"][row["hull_id"].replace("scrapper_refit", "scrapper")]["stats"]
        stats.update(
            containers=row["containers"], pallets=row["pallet_places"],
            price=row["price"], free=row["price"] == 0,
            mounts=row["mounts"], mountsDetail=row["mounts_detail"],
            deckGearSlots=row["gear_slots"], palletsPerContainer=row["pallets_per_container"],
        )
    world["ships"]["ghost"]["role"] = "The top smuggler, with honest cargo on deck over a separate hidden hold."
    path.write_text(prefix + "window.RUNNERS_WORLD=" + json.dumps(world, ensure_ascii=False, separators=(",", ":")) + ";\n")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--game", type=Path, required=True)
    parser.add_argument("--ref", default="origin/main")
    parser.add_argument("--world", type=Path, required=True)
    args = parser.parse_args()
    world_ship_stats(args.world, player_specs(args.game, args.ref))
