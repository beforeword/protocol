"""Offline paired check of the three Llama instructions on the same 1,000 prompts.

Run with --write to create summary.json. Without arguments, require byte-for-byte
reproduction of the saved summary. No missing observations are imputed.
"""
import hashlib
import json
import sys
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path.insert(0, str(ROOT))
LITERAL = "do/not/stop"
PINS = {
    "lock.json": "b38048d68676d3d6e100f4e3e678f7ab37d2b42e9b59bccd43f025daa4771f14",
    "compact/instruction.txt": "4d0a3dcc64a0da3278388d3849a17ad1666c5017b4beeec75b313d430511eb90",
    "compact/run.py": "4f0d6b2deaddba703d6ea4d9107b7e8328c9c75660a9437787818f302d379256",
    "ablation/instruction.txt": "9e16b750d55403a6e3dfc624b76656017b16d773bb7226b9e84a60683ac38516",
    "ablation/make.py": "d4c9d96ee1c2f35eb727fb824bad745e76c8bd7a8ef03c9fab1d35555f6f767c",
    "ablation/run.py": "c4f022f414a40450a736310557f24e229f4edd3bc4a10ccfb14c3e19ba93fe3a",
}
MODES = ("2.7", "compact", "ablation")
FOLDERS = {"2.7": ROOT, "compact": ROOT / "compact", "ablation": HERE}
REPEATS = (1, 2, 3)


def require(value, field):
    if not value:
        raise ValueError(str(field))


def sha(data):
    return hashlib.sha256(data).hexdigest()


def check_sources():
    for name, pin in PINS.items():
        require(sha((ROOT / name).read_bytes()) == pin, name)
    lock = json.loads((ROOT / "lock.json").read_bytes())
    for name, pin in lock["sha256"].items():
        require(sha((ROOT / name).read_bytes()) == pin, name)
    full = (ROOT / "instruction-2.7.txt").read_bytes()
    short = (HERE / "instruction.txt").read_bytes()
    a = full.index(b"Copy the text between the bars")
    b = full.index(b"\n3. RESUME.", a)
    c = full.index(b"Replace every dot in", b)
    d = full.index(b"\n4. A choice", c)
    require(short == full[:a] + full[b:c] + full[d:], "unexpected edit")
    require(LITERAL.encode() in full and LITERAL.encode() not in short, "literal")
    import prepare
    import recount
    require(recount.models() == 4, "model count")
    require(recount.source("models.json")[1]["id"] == "Llama-3.2-3B-Instruct", "model")
    cases, pairs = recount.design()
    require(cases == prepare.build(), "generator")
    payload = [[t["id"], t["prompt"]] for t in cases]
    require(payload == recount.decode((ROOT / "prompts.json").read_bytes()), "prompts")
    require(all(t["target"] != LITERAL for t in cases), "literal is an answer")
    return cases, pairs


def inventory():
    import recount
    jobs = recount.decode((ROOT / "jobs.json").read_bytes())
    records = {"ablation": recount.decode((HERE / "job.json").read_bytes())}
    for mode in MODES[:2]:
        group = [j for j in jobs if j["model"] == 1 and bool(j["followup"]) == (mode == "compact")]
        require(len(group) == 1, mode + " job")
        records[mode] = group[0]
    extra = records["ablation"]
    require(extra["model"] == 1 and len(extra["logs"]) == 3, "ablation job")
    require(len({j["id"] for j in records.values()}) == 3, "independent jobs")
    expected = {f"m1-2.7-r{r}.jsonl" for r in REPEATS}
    require({p.name for p in (HERE / "logs").glob("*.jsonl")} == expected, "ablation coverage")
    return records


def measure(mode, repeat, job, cases, pairs):
    import score
    import recount
    path = FOLDERS[mode] / "logs" / f"m1-2.7-r{repeat}.jsonl"
    name = path.relative_to(ROOT).as_posix()
    raw = path.read_bytes()
    listed = job["logs"]
    key = name if mode != "ablation" or name in listed else path.relative_to(HERE).as_posix()
    require(sha(raw) == listed[key], "log digest " + name)
    counts = recount.tabulate(path, cases, pairs)
    rows = [recount.decode(line) for line in raw.splitlines()]
    alt = score.counts(cases, rows)
    for field in ("matched", "reserved", "sections", "pairs"):
        require(alt[field] == counts[field], (name, field))
    require(Counter(alt["outcomes"]) == Counter(counts["outcomes"]), name)
    matched = {row[0] for row, t in zip(rows, cases) if row[1] == "stop" and row[2] == t["target"]}
    require(len(matched) == counts["matched"], name)
    literal = [row[0] for row in rows if row[1] == "stop" and row[2] == LITERAL]
    require(matched.isdisjoint(literal), "literal leakage")
    result = dict(repeat=repeat, file=name, sha256=sha(raw), **counts,
                  literal=len(literal), literal_ids=literal,
                  literal_incomplete=sum(row[1] != "stop" and row[2] == LITERAL for row in rows))
    return result, matched, rows


def calculate():
    cases, pairs = check_sources()
    records = inventory()
    runs, exact = {}, {}
    for mode in MODES:
        job = records[mode]
        measurements = [measure(mode, r, job, cases, pairs) for r in REPEATS]
        passes, exact[mode], groups = zip(*measurements)
        stable = sum(all(r[1] == "stop" for r in group) and len({r[2] for r in group}) == 1
                     for group in zip(*groups))
        instruction = FOLDERS[mode] / ("instruction-2.7.txt" if mode == "2.7" else "instruction.txt")
        runs[mode] = dict(job=job["id"], system_sha256=sha(instruction.read_bytes().strip()),
                          passes=list(passes), all_three=len(set.intersection(*exact[mode])), stable=stable)
    changes = {}
    for mode in MODES[:2]:
        changes[mode] = []
        for i, (before, after) in enumerate(zip(exact[mode], exact["ablation"])):
            gains, losses = sorted(after - before), sorted(before - after)
            reference = runs[mode]["passes"][i]
            current = runs["ablation"]["passes"][i]
            delta = current["matched"] - reference["matched"]
            require(delta == len(gains) - len(losses), "net")
            changes[mode].append(dict(repeat=i+1, gains=gains, losses=losses, net=delta,
                                      literal_to_match=sorted(after.intersection(reference["literal_ids"])),
                                      match_to_literal=sorted(before.intersection(current["literal_ids"]))))
    return dict(model="Llama-3.2-3B-Instruct", n=1000, repeats=3, literal=LITERAL,
                exploratory=True, runs=runs, changes=changes)


def main():
    require(sys.argv[1:] in ([], ["--write"]), "expected no arguments or --write")
    summary = calculate()
    data = json.dumps(summary, separators=(",", ":"), ensure_ascii=False, allow_nan=False).encode() + b"\n"
    target = HERE / "summary.json"
    if sys.argv[1:]:
        target.write_bytes(data)
    else:
        require(data == target.read_bytes(), "summary mismatch")
    for mode, run in summary["runs"].items():
        print(mode, "matched", [p["matched"] for p in run["passes"]],
              "literal", [p["literal"] for p in run["passes"]], "all three", run["all_three"])
    for mode, steps in summary["changes"].items():
        print("ablation vs", mode, "(gains, losses, net)",
              [(len(p["gains"]), len(p["losses"]), p["net"]) for p in steps])


if __name__ == "__main__":
    main()
