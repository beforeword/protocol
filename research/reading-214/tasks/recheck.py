#!/usr/bin/env python3
"""Recount only the binary beforeword 2.14 panel. Python 3.9+, stdlib only.

python3 -B recheck.py heldout.jsonl mapping.json raw_directory MODEL

MODEL is 0, 1 or 2. Files are named MODEL_pMODE_OFFSET without a suffix.
The mapping gives the item ID at each raw position, shared by the three modes.
Missing/corrupt batches stop the recount. A failed reply in an existing batch
scores zero. Do not normalise, trim, extract, or coerce answer text.

All comparisons are descriptive within this fixed set of related tasks. A
language pair is correct only when BOTH contrast items are correct in that
language. A complete group requires both pairs on the SAME material. A win is
correct in the candidate and incorrect in the reference, a loss the reverse.
See RECHECK.md for output fields and family selection rules.
"""
import argparse
from collections import Counter, defaultdict
import hashlib
import json
from pathlib import Path
import sys
import zlib


N = 10_000
STEP = 1_000
MODES = (0, 1, 2)
LANGS = ("ru", "en")
PANEL_SHA256 = "d2932f8544093c132ef50520dfd92adceed36d358b694e7bbd91ade5e3886367"


def require(condition, reason):
    if not condition:
        raise ValueError(reason)


def digest(data):
    return hashlib.sha256(data).hexdigest()


def load_panel(panel, mapping):
    raw = panel.read_bytes()
    mapping_raw = mapping.read_bytes()
    order = json.loads(mapping_raw.decode("utf-8"))
    require(isinstance(order, list) and len(order) == N, "mapping size or type")
    require(all(isinstance(i, str) and i for i in order), "mapping ID type")
    require(len(set(order)) == N, "duplicate mapping ID")
    index = {}
    for n, line in enumerate(raw.splitlines(), 1):
        row = json.loads(line.decode("utf-8"))
        fields = ("id", "group", "family", "domain", "lang", "probe_key")
        require(isinstance(row, dict) and all(isinstance(row.get(k), str) and row[k]
                                             for k in fields), f"panel schema, line {n}")
        require(row["lang"] in LANGS and row["probe_key"] in ("0", "1"),
                f"language or binary key, line {n}")
        require(row["id"] not in index, f"duplicate panel ID, line {n}")
        index[row["id"]] = tuple(row[k] for k in fields[1:])
    require(set(order) == index.keys(), "mapping is not a permutation of the panel")
    groups = defaultdict(dict)
    labels = {}
    keys = []
    for position, row_id in enumerate(order):
        group, family, domain, lang, key = index[row_id]
        require(labels.setdefault(group, (family, domain)) == (family, domain),
                "group crosses family or domain")
        require((lang, key) not in groups[group], "repeated language and key in group")
        groups[group][lang, key] = position
        keys.append(key)
    require(len(groups) == N // 4 and all(len(g) == 4 for g in groups.values()),
            "incomplete bilingual group")
    cells = Counter(labels.values())
    require(len({f for f, _ in cells}) == 25 and len({d for _, d in cells}) == 10
            and len(cells) == 250 and set(cells.values()) == {10}, "panel strata")
    # Each tuple holds the two RU positions followed by the two EN positions.
    blocks = [(labels[g], tuple(positions[lang, k] for lang in LANGS for k in ("0", "1")))
              for g, positions in groups.items()]
    integrity = {"panel_sha256": digest(raw), "mapping_sha256": digest(mapping_raw),
                 "matches_frozen_panel": digest(raw) == PANEL_SHA256, "batch_sha256": {}}
    return keys, blocks, integrity


def read_batch(path):
    data = path.read_bytes()
    decoder = zlib.decompressobj()
    payload = decoder.decompress(data)
    require(decoder.eof and not decoder.unused_data and not decoder.unconsumed_tail,
            f"truncated or extra zlib data in {path.name}")
    batch = json.loads(payload.decode("utf-8"))
    require(isinstance(batch, list) and len(batch) == STEP, f"batch size in {path.name}")
    require(all(isinstance(p, list) and len(p) == 2 for p in batch),
            f"reply shape in {path.name}")
    return batch, digest(data)


def read_mode(directory, model, mode, keys, checksums):
    correct = set()
    valid = set()
    statuses = {s: {"n": 0, "valid_digit": 0, "correct": 0} for s in ("stop", "length", "other")}
    for start in range(0, N, STEP):
        name = f"{model}_p{mode}_{start}"
        batch, checksums[name] = read_batch(directory / name)
        for pos, (status, text) in enumerate(batch, start):
            status = status if status in ("stop", "length") else "other"
            counts = statuses[status]
            counts["n"] += 1
            if status != "other" and text in ("0", "1"):
                counts["valid_digit"] += 1
                valid.add(pos)
                if text == keys[pos]:
                    counts["correct"] += 1
                    correct.add(pos)
    return correct, valid, statuses


def axes(blocks):
    ru = {i for _, p in blocks for i in p[:2]}
    en = {i for _, p in blocks for i in p[2:]}
    return {"items": ru | en, "ru": ru, "en": en}


def paired(candidate, reference, universe):
    a = candidate & universe
    b = reference & universe
    return {"n": len(universe), "wins": len(a - b), "losses": len(b - a),
            "both_correct": len(a & b), "both_wrong": len(universe - (a | b)),
            "delta": len(a) - len(b)}


def summarize(blocks, outcomes):
    units = axes(blocks)
    groups = set(range(len(blocks)))
    modes = {}
    hits = {}
    for m, (correct, valid, _) in outcomes.items():
        ru = {j for j, (_, p) in enumerate(blocks) if p[0] in correct and p[1] in correct}
        en = {j for j, (_, p) in enumerate(blocks) if p[2] in correct and p[3] in correct}
        hits[m] = {"items": correct, "ru": correct, "en": correct,
                   "ru_2of2": ru, "en_2of2": en, "groups_4of4": ru & en}
        summary = {lang: {"n": len(ids), "correct": len(correct & ids),
                          "valid_digit": len(valid & ids)} for lang, ids in units.items()}
        summary.update({"groups": len(groups), "ru_2of2": len(ru), "en_2of2": len(en),
                        "groups_4of4": len(ru & en), "neither_pair": len(groups - (ru | en))})
        modes[str(m)] = summary
    units.update({"ru_2of2": groups, "en_2of2": groups, "groups_4of4": groups})
    comparisons = {}
    for a, b in ((1, 0), (2, 0), (2, 1)):
        va, vb = hits[a], hits[b]
        diff = {k: paired(va[k], vb[k], ids) for k, ids in units.items()}
        diff["items_valid_in_both"] = paired(va["items"], vb["items"],
                                             units["items"] & outcomes[a][1] & outcomes[b][1])
        diff["gained_both_pairs"] = len(va["groups_4of4"] - vb["ru_2of2"] - vb["en_2of2"])
        diff["lost_both_pairs"] = len(vb["groups_4of4"] - va["ru_2of2"] - va["en_2of2"])
        comparisons[f"p{a}_vs_p{b}"] = diff
    return {"modes": modes, "comparisons": comparisons}


def family_lists(families):
    complete = {str(m): [] for m in MODES}
    selected = {name: {"net_gain_all_three": [], "gain_without_pair_losses": [],
                       "gained_both_pairs_without_pair_losses": []}
                for name in next(iter(families.values()))["comparisons"]}
    for family, table in families.items():
        for mode, totals in table["modes"].items():
            if totals["groups_4of4"] == totals["groups"]:
                complete[mode].append(family)
        for name, comparison in table["comparisons"].items():
            tests = ("ru_2of2", "en_2of2", "groups_4of4")
            if all(comparison[k]["delta"] > 0 for k in tests):
                selected[name]["net_gain_all_three"].append(family)
                if all(comparison[k]["losses"] == 0 for k in tests):
                    selected[name]["gain_without_pair_losses"].append(family)
                    if comparison["gained_both_pairs"] > 0:
                        selected[name]["gained_both_pairs_without_pair_losses"].append(family)
    return {"all_groups_correct": complete, "comparisons": selected}


def recount(panel, mapping, directory, model):
    require(model in MODES, "model must be 0, 1 or 2")
    keys, blocks, integrity = load_panel(panel, mapping)
    outcomes = {m: read_mode(directory, model, m, keys, integrity["batch_sha256"]) for m in MODES}
    report = summarize(blocks, outcomes)
    report.update({"model": model, "integrity": integrity, "scope": "binary panel only",
                   "schema": "beforeword-2.14-binary-recheck-1"})
    for m, (_, _, counts) in outcomes.items():
        report["modes"][str(m)]["status"] = counts
    for dimension, label in enumerate(("families", "domains")):
        subsets = defaultdict(list)
        for block in blocks:
            subsets[block[0][dimension]].append(block)
        report[label] = {k: summarize(subsets[k], outcomes) for k in sorted(subsets)}
    report["family_lists"] = family_lists(report["families"])
    return report


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("panel", type=Path)
    parser.add_argument("mapping", type=Path)
    parser.add_argument("directory", type=Path)
    parser.add_argument("model", type=int, choices=MODES)
    args = parser.parse_args()
    try:
        report = recount(args.panel, args.mapping, args.directory, args.model)
    except (ValueError, OSError, zlib.error) as error:
        parser.error(str(error))
    json.dump(report, sys.stdout, sort_keys=True, ensure_ascii=False, separators=(",", ":"))
    print()


if __name__ == "__main__":
    main()
