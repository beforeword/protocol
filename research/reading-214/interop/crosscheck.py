"""Run both local CLIs. Optionally use public example data from a pinned Git revision."""
import argparse
import hashlib
import json
from pathlib import Path
import platform
import subprocess as sp
import sys

ROOT = Path(__file__).resolve().parent
REV = "d83b90d535ba21d3ccfb63be31a1ebde17e6beba"


def require(condition, message):
    if not condition:
        raise ValueError(message)


def dump(value):
    return json.dumps(value, ensure_ascii=True, separators=(",", ":")).encode()


def sha(data):
    return hashlib.sha256(data).hexdigest()


def call(cmd, mode, data=b"", ok=True):
    r = sp.run(cmd + mode, input=data, stdout=sp.PIPE, stderr=sp.PIPE)
    require((r.returncode == 0) == ok, f"{cmd[-1]} {mode}: exit {r.returncode}")
    return r.stdout


def matrix(commands, rows, counts):
    """Send identical inputs independently. Compare every decoded value and the response bytes."""
    payload = dump([q for q, _ in rows])
    expected = dump([answer for _, answer in rows])
    responses = [call(c, ["--batch"], payload) for c in commands]
    for response in responses:
        require(dump(json.loads(response)) == expected, "coordinate table mismatch")
    require(responses[0] == responses[1], "output encoding mismatch")
    counts["requests"] = len(rows)
    counts["response_sha256"] = sha(responses[0])


def extend(grid, text, points):
    """Enumerate all ordered intervals including empty ones, then both ends of each forbidden cut."""
    raw = text.encode()
    n = len(points) - 1
    for start in range(n+1):
        for end in range(start, n+1):
            b, u = points[start]
            c, v = points[end]
            expected = {"span": {"from": start, "to": end, "byteStart": b, "byteEnd": c,
                                 "utf16Start": u, "utf16End": v},
                        "exact": text[start:end], "hex": raw[b:c].hex()}
            for axis, first, last in (("scalar", start, end), ("byte", b, c), ("utf16", u, v)):
                grid.append(({"source": text, "axis": axis, "from": first, "to": last}, expected))
    for i, axis in enumerate(("byte", "utf16")):
        limit = points[-1][i]
        for k in sorted(set(range(limit + 1)) - {p[i] for p in points}):
            for first, last in ((0, k), (k, limit)):
                grid.append(({"source": text, "axis": axis, "from": first, "to": last},
                             {"code": "NOT_BOUNDARY", "offset": k}))


def local(commands, report):
    vectors = json.loads((ROOT / "vectors.json").read_bytes())
    require(len(set(v["id"] for v in vectors)) == len(vectors), "duplicate vector ID")
    langs = [r["id"][5:] for r in vectors if r["id"].startswith("lang-")]
    summaries = [json.loads(call(c, [])) for c in commands]
    require(summaries[0] == summaries[1], "suite totals")
    results = [call(c, ["--emit"]) for c in commands]
    require(results[0] == results[1], "result encoding")
    for c, d in (commands, commands[::-1]):
        requests = call(c, ["--requests"])
        output = call(d, ["--batch"], requests)
        require(output == results[0], "crossed request exchange")
        require(json.loads(call(c, ["--verify"], output)) == summaries[0], "crossed verification")
        bad = json.loads(output)
        bad[0]["same"] = 1
        call(c, ["--verify"], dump(bad), ok=False)
        call(c, ["--verify"], dump(bad[:-1]), ok=False)
        sample = "Я 🍀\r\n".encode()
        for args in (["scalar", "2", "3"], ["byte", "3", "7"], ["utf16", "2", "4"],
                     ["line", "[0,2]", "[0,4]"]):
            require(call(c, ["--extract"]+args, sample) == "🍀".encode(), "raw slice")
        require(call(c, ["--extract", "byte", "0", "9"], sample) == sample, "line endings")
        require(call(c, ["--extract", "scalar", "5", "5"], sample) == b"", "empty slice")
        for args, raw in ((["byte", "0", "5"], sample), (["utf16", "3", "4"], sample),
                          (["scalar", "0", "1"], b"a\xf0\x80")):
            require(not call(c, ["--extract"] + args, raw, False), "partial result")
    report["vectors"] = {**summaries[0], "locale_labels": len(langs),
                         "language_codes": len(set(tag.split("-")[0] for tag in langs)),
                         "response_sha256": sha(results[0]), "exchanges": 2,
                         "extract_tests_per_cli": 9, "rejected_submissions_per_cli": 2}
    grid, unique = [], set()
    for item in vectors:
        if "code" in item["expected"]:
            continue
        req = item["request"]
        s = req["source"] if "source" in req else bytes.fromhex(req["hex"]).decode()
        if s in unique:
            continue
        unique.add(s)
        # The fixed public selections have frozen expected values. This additional
        # sweep uses prefix lengths, without calling either selection routine.
        cuts = [(len(s[:i].encode()), len(s[:i].encode("utf-16-le")) // 2) for i in range(len(s)+1)]
        extend(grid, s, cuts)
    report["sweep"] = {"distinct_sources": len(unique),
                       "invalid_cuts": sum("code" in a for _, a in grid)}
    matrix(commands, grid, report["sweep"])


def pinned(commands, path, report):
    hashes = {}
    def fixture(key):
        data = sp.check_output(["git", "-C", path, "show", f"{REV}:{key}"])
        hashes[key] = sha(data)
        return json.loads(data)

    grid = []
    public = fixture("core/vectors.json")
    valid = errors = cells = 0
    for fixture_row in public["records"]:
        h = fixture_row["hex"]
        if "error" in fixture_row:
            errors += 1
            e = fixture_row["error"]
            grid.append(({"hex": h, "axis": "scalar", "from": 0, "to": 0},
                         {"code": e["code"], "offset": e["offset"]}))
            continue
        valid += 1
        record = fixture_row["expected"]["record"]
        require(record["protocol"] == "beforeword/1.0", "protocol")
        s = record["source"]
        require(s.encode().hex() == h, "reference bytes")
        edges = [(0, 0)]
        for k, cell in enumerate(record["cells"]):
            require((cell["byteStart"], cell["utf16Start"]) == edges[-1], "reference start")
            require(cell["id"] == k and cell["value"] == s[k], "reference sequence")
            edges.append((cell["byteEnd"], cell["utf16End"]))
        require(len(edges) == len(s) + 1, "reference cell count")
        cells += len(s)
        extend(grid, s, edges)
        grid.append(({"hex": h, "axis": "scalar", "from": 0, "to": len(s)},
                     {"span": {"from": 0, "to": len(s), "byteStart": 0, "byteEnd": edges[-1][0],
                               "utf16Start": 0, "utf16End": edges[-1][1]}, "exact": s, "hex": h}))
    advanced = 0
    for test in public["errors"]:
        method, args = test["method"], test["args"]
        if method in ("fromString", "openText"):
            value = args[0]
            if isinstance(value, dict):
                value = "".join(chr(c) for c in value["utf16Units"])
            req = {"source": value, "axis": "scalar", "from": 0, "to": 0}
        elif method == "boundaryAt":
            axis, k = args
            req = {"source": test["source"], "axis": axis, "from": k, "to": k}
        elif method == "rangeOf":
            req = {"source": test["source"], "axis": "scalar", "from": args[0], "to": args[1]}
        else:
            continue
        grid.append((req, {key: test["error"][key] for key in ("code", "offset")}))
        advanced += 1
    sample = fixture("integrations/editor/example.json")
    source = sample["text"]
    pos = lambda x: [x["line"], x["character"]]
    sel = fixture("integrations/editor/example.jsonld")["target"]["selector"]
    quote = next(t["exact"] for t in sel if t["type"] == "TextQuoteSelector")
    interval = next(t for t in sel if t["type"] == "TextPositionSelector")
    a, b = interval["start"], interval["end"]
    grid.append(({"source": source, "axis": "line", "from": pos(sample["range"]["start"]),
                  "to": pos(sample["range"]["end"])},
                 {"span": {"from": a, "to": b, "byteStart": len(source[:a].encode()),
                           "byteEnd": len(source[:b].encode()),
                           "utf16Start": len(source[:a].encode("utf-16-le")) // 2,
                           "utf16End": len(source[:b].encode("utf-16-le")) // 2},
                  "exact": quote, "hex": quote.encode().hex()}))
    report["repository"] = {"commit": REV, "files": hashes, "records": valid, "invalid_utf8": errors,
                            "cells": cells, "additional_errors": advanced, "editor_example": 1}
    matrix(commands, grid, report["repository"])


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--repo", help="optional local clone containing the pinned revision")
    parser.add_argument("--node", default="node")
    args = parser.parse_args()
    commands = [[sys.executable, "-IB", str(ROOT / "check.py")], [args.node, str(ROOT / "check.mjs")]]
    version = sp.check_output([args.node, "--version"]).decode().strip()
    require(int(version.lstrip("v").split(".")[0]) >= 24, "Node.js 24 or later required for crosscheck")
    report = {"python": platform.python_version(), "node": version,
              "files": {f: sha((ROOT / f).read_bytes()) for f in
                        ("check.py", "check.mjs", "crosscheck.py", "vectors.json")}}
    local(commands, report)
    if args.repo:
        pinned(commands, args.repo, report)
    print(json.dumps(report, indent=2))
