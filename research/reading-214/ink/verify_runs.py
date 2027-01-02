"""Local, aggregate-only replay of three existing one-line runs."""
from collections import Counter
from hashlib import sha256
import json
from pathlib import Path
import sys
import zlib

from pack import compare

SOURCE = "025c6c8a2c212ebd51b072da63dece7ac5602e1a22ed8d892c070045d009b96d"
TOTAL = 10_000
CHUNK = 1_000
LIMIT = 64 * 1024 * 1024
ARMS = ("p0", "p1", "p2")
METRICS = ("literal", "positioned")
STATUSES = ("stop", "unfinished", "missing", "invalid")


def sources(path):
    raw = path.read_bytes()
    if sha256(raw).hexdigest() != SOURCE:
        raise ValueError()
    rows = json.loads(raw.decode("utf-8", errors="strict"))
    if (len(rows) != TOTAL or Counter(row[0] for row in rows) != {"ru": 5000, "en": 5000}
            or not all(type(row) is list and len(row) == 2 and type(row[1]) is str for row in rows)):
        raise ValueError()
    return rows


def read_block(path):
    try:
        stream = path.read_bytes()
    except FileNotFoundError:
        return None
    d = zlib.decompressobj()
    try:
        raw = d.decompress(stream, LIMIT + 1)
        if not d.eof or d.unused_data or d.unconsumed_tail or len(raw) > LIMIT:
            raise ValueError()
        rows = json.loads(raw.decode("utf-8", errors="strict"))
        if type(rows) is not list or len(rows) != CHUNK:
            raise ValueError()
        return rows
    except (zlib.error, ValueError, RecursionError):
        # Never shift following rows into the slot of a corrupt block.
        return [None] * CHUNK


def assess(original, row):
    # Finish is inspected before any use of a returned string.
    if type(row) is not list or len(row) != 2 or type(row[0]) is not str:
        return "invalid", None, None
    if row[0] != "stop":
        return "unfinished", None, None
    text = row[1]
    if type(text) is not str:
        return "invalid", None, None
    try:
        text.encode("utf-8", errors="strict")
    except UnicodeError:
        return "invalid", None, None
    return "stop", int(text == original), compare(original, text)


def load_arm(originals, directory, model, arm):
    outcomes = []
    for start in range(0, TOTAL, CHUNK):
        rows = read_block(directory / f"{20 + model}_{arm}_{start}")
        if rows is None:
            outcomes.extend([("missing", None, None)] * CHUNK)
        else:
            outcomes.extend(assess(originals[start + i][1], row) for i, row in enumerate(rows))
    return outcomes


def single(values):
    counts = Counter(values)
    return {"included": counts[0] + counts[1], "excluded": counts[None],
            "same": counts[1], "different": counts[0]}


def paired(old, new):
    counts = Counter((a, b) for a, b in zip(old, new, strict=True)
                     if a is not None and b is not None)
    gains, losses = counts[0, 1], counts[1, 0]
    return {"included": counts.total(), "excluded": len(old) - counts.total(),
            "both_same": counts[1, 1], "both_different": counts[0, 0],
            "gains": gains, "losses": losses, "net": gains - losses}


def aggregate(originals, runs, lang=None):
    ids = [i for i, row in enumerate(originals) if lang is None or row[0] == lang]
    out = {"rows": len(ids), "arms": {}, "pairs": {}}
    data = {}
    for arm in ARMS:
        rows = [runs[arm][i] for i in ids]
        status = Counter(row[0] for row in rows)
        data[arm] = {name: [r[j] for r in rows] for j, name in enumerate(METRICS, 1)}
        out["arms"][arm] = {
            **{k: status[k] for k in STATUSES},
            "ungraded": len(ids) - status["stop"],
            "outside_display": sum(r[0] == "stop" and r[2] is None for r in rows),
            **{k: single(values) for k, values in data[arm].items()}
        }
    for a, b in (("p0", "p1"), ("p0", "p2"), ("p1", "p2")):
        out["pairs"][f"{b}_vs_{a}"] = {k: paired(data[a][k], data[b][k]) for k in METRICS}
    return out


def audit(path, directory, model):
    if model not in range(6) or not directory.is_dir():
        raise ValueError()
    original = sources(path)
    runs = {arm: load_arm(original, directory, model, arm) for arm in ARMS}
    total = aggregate(original, runs)
    return {"idx": model, "complete": all(item["ungraded"] == 0 for item in total["arms"].values()),
            "all": total, "ru": aggregate(original, runs, "ru"), "en": aggregate(original, runs, "en")}


if __name__ == "__main__":
    try:
        if len(sys.argv) != 4:
            raise ValueError()
        report = audit(Path(sys.argv[1]), Path(sys.argv[2]), int(sys.argv[3]))
    except Exception:
        print("Check lines.json checksum, evidence directory and index 0..5", file=sys.stderr)
        sys.exit(2)
    print(json.dumps(report, separators=(",", ":")))
