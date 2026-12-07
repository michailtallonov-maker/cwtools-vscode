# HOI4 Soviet Union (SOV), 1936 map data extractor
# Save this file as hoi4_sov_1936_extractor.py and run:
#   python hoi4_sov_1936_extractor.py "C:\Program Files (x86)\Steam\steamapps\common\Hearts of Iron IV"
#
# It reads the installed game files, so IDs match YOUR installed HOI4 version.
# Output:
#   sov_1936_map_data.json  - structured data for programming
#   sov_1936_map_data.txt   - readable text export
#
# Included:
#   - country tag
#   - all states owned by SOV at the 1936 start
#   - state IDs, localisation keys, province IDs
#   - strategic-region IDs and their province IDs
#   - strategic regions intersecting Soviet-owned states

import json
import re
import sys
from pathlib import Path

def blocks(text, keyword):
    """Yield balanced {...} blocks following keyword = {."""
    pattern = re.compile(r'\b' + re.escape(keyword) + r'\s*=\s*\{')
    for match in pattern.finditer(text):
        start = text.find('{', match.start())
        depth = 0
        quote = False
        escaped = False
        for i in range(start, len(text)):
            ch = text[i]
            if quote:
                if escaped:
                    escaped = False
                elif ch == '\\':
                    escaped = True
                elif ch == '"':
                    quote = False
                continue
            if ch == '"':
                quote = True
            elif ch == '{':
                depth += 1
            elif ch == '}':
                depth -= 1
                if depth == 0:
                    yield text[match.start():i + 1]
                    break

def scalar(block, key):
    m = re.search(r'\b' + re.escape(key) + r'\s*=\s*("?[^"\s{}]+"?)', block)
    if not m:
        return None
    return m.group(1).strip('"')

def int_list(block, key):
    m = re.search(r'\b' + re.escape(key) + r'\s*=\s*\{([^}]*)\}', block, re.S)
    if not m:
        return []
    return [int(x) for x in re.findall(r'\b\d+\b', m.group(1))]

def parse_states(game):
    result = []
    folder = game / "history" / "states"
    for file in sorted(folder.glob("*.txt")):
        raw = file.read_text(encoding="utf-8-sig", errors="replace")
        for block in blocks(raw, "state"):
            sid = scalar(block, "id")
            if not sid or not sid.isdigit():
                continue
            history_blocks = list(blocks(block, "history"))
            history = history_blocks[0] if history_blocks else ""
            owner = scalar(history, "owner")
            if owner != "SOV":
                continue
            result.append({
                "state_id": int(sid),
                "name_key": scalar(block, "name"),
                "owner_1936": owner,
                "province_ids": int_list(block, "provinces"),
                "source_file": file.name
            })
    return sorted(result, key=lambda x: x["state_id"])

def parse_strategic_regions(game):
    result = []
    folder = game / "map" / "strategicregions"
    for file in sorted(folder.glob("*.txt")):
        raw = file.read_text(encoding="utf-8-sig", errors="replace")
        for block in blocks(raw, "strategic_region"):
            rid = scalar(block, "id")
            if not rid or not rid.isdigit():
                continue
            result.append({
                "strategic_region_id": int(rid),
                "name_key": scalar(block, "name"),
                "province_ids": int_list(block, "provinces"),
                "source_file": file.name
            })
    return sorted(result, key=lambda x: x["strategic_region_id"])

def main():
    if len(sys.argv) < 2:
        print('Usage: python hoi4_sov_1936_extractor.py "PATH_TO_HEARTS_OF_IRON_IV"')
        raise SystemExit(2)

    game = Path(sys.argv[1]).expanduser()
    if not (game / "history" / "states").is_dir():
        raise SystemExit("ERROR: history/states folder not found. Check the game path.")

    states = parse_states(game)
    strategic_regions = parse_strategic_regions(game)
    sov_provinces = sorted({p for s in states for p in s["province_ids"]})
    sov_state_ids = {s["state_id"] for s in states}
    sov_region_provinces = set(sov_provinces)

    for region in strategic_regions:
        region["contains_sov_owned_provinces"] = sorted(
            set(region["province_ids"]) & sov_region_provinces
        )
        region["intersects_sov_territory"] = bool(region["contains_sov_owned_provinces"])

    data = {
        "game": "Hearts of Iron IV",
        "start_date": "1936.1.1",
        "country": {
            "tag": "SOV",
            "name": "Soviet Union"
        },
        "states_owned_by_SOV": states,
        "unique_soviet_province_ids": sov_provinces,
        "strategic_regions": [
            r for r in strategic_regions if r["intersects_sov_territory"]
        ],
        "notes": [
            "State IDs and province IDs are different ID namespaces.",
            "A state is owned by SOV if its initial history block has owner = SOV.",
            "Strategic regions are geographic air/naval regions, not states.",
            "The extractor uses the local installed game files; results therefore follow the installed version and enabled base-game files."
        ]
    }

    (Path.cwd() / "sov_1936_map_data.json").write_text(
        json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8"
    )

    lines = [
        "# Hearts of Iron IV — Soviet Union (SOV), 1936",
        "# Generated from local game files",
        "",
        "[COUNTRY]",
        "tag = SOV",
        "name = Soviet Union",
        "",
        "[SOVIET_STATES]"
    ]
    for s in states:
        lines += [
            f'state_id = {s["state_id"]}',
            f'name_key = {s["name_key"] or "UNKNOWN"}',
            f'owner = {s["owner_1936"]}',
            "province_ids = " + " ".join(map(str, s["province_ids"])),
            ""
        ]

    lines += ["[UNIQUE_SOVIET_PROVINCE_IDS]",
              " ".join(map(str, sov_provinces)), "",
              "[STRATEGIC_REGIONS_INTERSECTING_SOVIET_TERRITORY]"]
    for r in data["strategic_regions"]:
        lines += [
            f'strategic_region_id = {r["strategic_region_id"]}',
            f'name_key = {r["name_key"] or "UNKNOWN"}',
            "province_ids = " + " ".join(map(str, r["province_ids"])),
            "soviet_owned_province_ids = " + " ".join(map(str, r["contains_sov_owned_provinces"])),
            ""
        ]

    (Path.cwd() / "sov_1936_map_data.txt").write_text(
        "\n".join(lines), encoding="utf-8"
    )

    print(f"Done. Soviet states: {len(states)}")
    print(f"Unique Soviet province IDs: {len(sov_provinces)}")
    print(f"Strategic regions intersecting Soviet territory: {len(data['strategic_regions'])}")
    print("Created sov_1936_map_data.json and sov_1936_map_data.txt")

if __name__ == "__main__":
    main()
