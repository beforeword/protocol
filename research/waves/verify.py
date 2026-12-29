"""Reconcile public aggregate files. Optional source check reads archived summaries only."""
from pathlib import Path
import argparse
import json
import re

HERE = Path(__file__).resolve().parent
WAVES = range(53, 68)


def require(test, detail):
    if not test:
        raise ValueError(detail)


def read(path):
    return json.loads(path.read_bytes())


def dump(value):
    return (json.dumps(value, indent=2, ensure_ascii=False, allow_nan=False) + "\n").encode()


def select(row, *keys):
    return {k: row[k] for k in keys if k in row}


def numeric(row):
    return {k: v for k, v in row.items() if type(v) in (bool, int, float)}


def tests(path):
    counts = {name: int(n) for name, n in re.findall(
        r"(?m)^ℹ (tests|pass|fail|cancelled|skipped|todo) (\d+)$", path.read_text(encoding="utf-8"))}
    require(len(counts) == 6, path.name)
    return counts


def family(row):
    if "count" in row:
        result = select(row, "passed", "count", "exact", "limited", "partial", "verified", "pending")
        result["p95ms"] = row["p95"]
        result["engineP95ms"] = row["calc"]
        if "read" in row:
            result["readP95ms"] = row["read"]
    else:
        result = select(row["counts"], "passed", "exactInput", "full", "anchorExact", "noAsk")
        result["count"] = row["n"]
        result["readP95ms"] = row["times"]["readMs"]["ms95"]
        result["engineP95ms"] = row["times"]["engineMs"]["ms95"]
    result["failed"] = result["count"] - result["passed"]
    return result


def legacy(w, base, folder):
    stats = read(folder / "stats.json")
    families = {name: family(row) for name, row in stats.items()}
    fresh = select(families["fresh"], "passed", "count", "failed")
    data = dict(wave=w, scope="extension", fresh=fresh, families=families,
                tests=tests(base / "units.log"))
    if w <= 61:
        grouped = read(folder / "groups.json")["all"]
        data["quality"] = {k: numeric(v) for k, v in grouped.items()}
        data["replayCounts"] = numeric(read(folder / "replay.json"))
    if w == 53:
        a = read(folder / "A-stats.json")
        data["separateRunA"] = {k:select(v,"passed","count","exact") for k,v in a.items()}
        c = read(folder / "C-verified.json")
        data["recheck"] = dict(**select(c,"total","rechecked","contextRejected"),
                               main={k: numeric(v) for k, v in c["main"].items()},
                               addedCases=len(c["added"]))
    if 56 <= w <= 61:
        data["structured"] = numeric(read(folder / "structured-small.json")["totals"])
        data["parity"] = numeric(read(folder / "parity.json"))
    if 57 <= w <= 61:
        data["orderPanels"] = {mode: {name: numeric(row) for name, row in table.items()}
                               for mode, table in read(folder / "order-panels.json").items()}
    if w >= 61:
        gates = read(folder / f"gates{w}.json")
        all_rows = gates["groups"]["all"]
        data["gates"] = dict(targets=numeric(gates["limits"]), clusters=all_rows["urls"], modes={})
        for mode, table in all_rows.items():
            if not isinstance(table, dict):
                continue
            data["gates"]["modes"][mode] = {
                k:select(v, "numerator", "denominator", "passes")
                for k, v in table.items() if k in {"recall", "precision", "implicit", "falseRate", "joint"}}
    if w == 62:
        later = read(folder / "finished" / "stats.json")
        data["repeat"] = {k:family(v) for k,v in later.items()}
        obs = read(folder / "offline-audit.json")
        data["offlineReview"] = dict(**numeric(obs), extra=numeric(obs["extra"]), base=numeric(obs["base"]))
    return data


def later(w, folder):
    first = read(folder / "node.json")
    other_name = "dom" if w == 67 else "chrome"
    second = read(folder / (other_name + ".json"))
    corpus = read(folder / "corpus.json")
    count = corpus["cases"]
    require(first["passed"] and second["passed"], w)
    require(first["runSHA256"] == second["runSHA256"], w)
    for item in (first, second):
        require(item.get("totals", item)["cases"] == count, w)
    scope = {64: "record", 65: "transforms", 66: "chrome-panel", 67: "jsdom-panel"}[w]
    data = dict(wave=w, scope=scope, fresh=dict(passed=count, count=count, failed=0),
                corpus=numeric(corpus), matchingRunDigests=True)
    data["languages"] = ({k:v["cases"] for k,v in first["locales"].items()}
                         if w <= 65 else numeric(first["langs"]))
    data["families"] = {}
    for name, item in (("node",first), (other_name, second)):
        layer = dict(runtime=item["runtime"], **numeric(item))
        if "dom" in item:
            layer["dom"] = item["dom"]
        if "totals" in item:
            layer.update(numeric(item["totals"]))
        if "edgeTests" in item:
            layer["edgeTests"] = len(item["edgeTests"])
        data["families"][name] = layer
    if w <= 65:
        data["tests"] = tests(folder / "unit.log")
        data["selftest"] = numeric(read(folder / "selftest.json"))
        data["review"] = numeric(read(folder / "review.json"))
        if w == 64:
            data["review"]["compact"] = numeric(read(folder / "review.json")["compact"])
            data["schema"] = numeric(read(folder / "schema.json"))
            data["scale"] = [dict(mode=v["mode"], **numeric(v)) for v in read(folder / "scale.json")["checks"]]
        viewer = read(folder / "viewer.json")
        data["viewer"] = dict(passed=viewer["pass"], checks=len(viewer["checked"]), jsdom=viewer["jsdom"])
        bench = read(folder / "bench.json")
        data["benchmarks"] = dict(**select(bench,"runtime","arch","os","units"), series=[])
        for series in bench["series"]:
            sample = numeric(series)
            sample["timings"] = {op: select(sample, "samples", "reps", "p50", "p95")
                                 for op,sample in series["timings"].items()}
            data["benchmarks"]["series"].append(sample)
    else:
        data["worker"] = tests(folder / "worker.log")
        data["englishNovelty"] = numeric(read(folder / "english-novelty.json"))
        data["localeReview"] = numeric(read(folder / "locales.json"))
        data["packageFiles"] = len(read(folder/"package.json"))
    if w == 67:
        data["demo"] = tests(folder / "demo.log")
        data["edges"] = numeric(read(folder / "edges.json"))
        data["english"] = numeric(read(folder / "english.json"))
    return data


def extract(source, w):
    base = source / f"wave{w}"
    folder = base / ("artifacts/audit" if w <= 61 else "auditkit/results" if w == 62 else "results")
    return legacy(w, base, folder) if w <= 63 else later(w, folder)


def check(w, data):
    require(data["wave"] == w, w)
    head = data["fresh"]
    require(head["passed"] + head["failed"] == head["count"] == 1000, w)
    for name in ("tests", "worker", "demo"):
        if name in data:
            t = data[name]
            require(t["tests"] == sum(t[k] for k in ("pass","fail","cancelled","skipped","todo")), w)
    if w <= 63:
        f = data["families"]
        require(head == select(f["fresh"], "passed", "count", "failed"), w)
        for row in list(f.values()) + list(data.get("repeat",{}).values()):
            require(0 <= row["passed"] <= row["count"] and row["passed"] + row["failed"] == row["count"], w)
        for row in data.get("quality", {}).values():
            require(row["n"] == row["positive"] + row["control"], w)
            require(row["positive"] == row["exact"] + row["miss"] + row["partial"], w)
            require(row["false"] + row["clear"] == row["control"], w)
        if w == 53:
            for k,r in data["recheck"]["main"].items():
                require(f[k]["failed"] == r["firstChecksRejected"], k)
            require(head["passed"] == 999, w)
        if w >= 61:
            targets = data["gates"]["targets"]
            for mode in data["gates"]["modes"].values():
                for name, threshold in targets.items():
                    row = mode[name]
                    value = row["numerator"] / row["denominator"]
                    passed = value <= threshold if name == "falseRate" else value >= threshold
                    require(row["passes"] == passed, (w, name))
                require(mode["joint"]["passes"] == all(mode[k]["passes"] for k in targets), w)
    else:
        require(data["corpus"]["cases"] == sum(data["languages"].values()) == head["count"], w)
        require(len(data["languages"]) == data["corpus"]["locales"],w)
        for layer in data["families"].values():
            require(layer["passed"] and layer["cases"] == head["passed"], w)
        require(data["matchingRunDigests"], w)


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--sources", type=Path, help="parent of the original wave53 through wave67 directories")
    p.add_argument("--write", action="store_true", help="replace the combined file, and individual files if sources are supplied")
    options = p.parse_args()
    rows=[]
    for w in WAVES:
        path=HERE / f"wave{w}.json"
        row=extract(options.sources,w) if options.sources else read(path)
        check(w,row)
        if options.write and options.sources:
            path.write_bytes(dump(row))
        else:
            require(dump(row)==path.read_bytes(),path.name)
        rows.append(row)
    combined = HERE / "results.json"
    expected = dump(dict(format=1, waves=rows))
    if options.write:
        combined.write_bytes(expected)
    else:
        require(expected == combined.read_bytes(), combined.name)
    print(json.dumps(dict(waves=len(rows), first=rows[0]["wave"], last=rows[-1]["wave"],
                          checkedAgainstSources=bool(options.sources), consistent=True)))


if __name__ == "__main__":
    main()
