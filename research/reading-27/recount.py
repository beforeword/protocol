"""Recount a complete, pinned English reading experiment with the standard library.

Run from any directory. The only output on success is a JSON
list. No completion is normalized or inferred. A structurally invalid run fails
before any count is emitted.
"""
import hashlib
import json
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path

STUDY = Path(__file__).resolve().parent
PINS = {
    "cases.json": "40ea9d892395462b5dba11d4f3a704b5781b942584a337f5c1209ff91aeeead0",
    "models.json": "43848ab55c46386c31c461df165bb91a7be76ab9539d7d78cd1830ace646bf9f",
}
SECTIONS = "mind world science identity evidence report authority halt resume self".split()
MODES = ("2.7", "2.6", "2.5", "plain")
FIELDS = {"id", "section", "family", "split", "prompt", "target", "op"}
ARGUMENTS = {
    "report": {"question"},
    "authority": {"issuer", "action", "required_issuer", "required_action"},
    "copy": set(),
    "replace": {"old", "new"},
    "extract": {"left", "right"},
    "wrap": {"left", "right"},
    "count": {"char"},
    "reverse": set(),
    "upper": set(),
}


def require(test, reason):
    if not test:
        raise ValueError(reason)


def members(pairs):
    values = dict(pairs)
    require(len(values) == len(pairs), "duplicate JSON key")
    return values


def unexpected(value):
    raise ValueError("nonfinite number " + value)


def decode(data):
    return json.loads(data.decode("utf-8"), object_pairs_hook=members, parse_constant=unexpected)


def source(name):
    raw = (STUDY / name).read_bytes()
    require(hashlib.sha256(raw).hexdigest() == PINS[name], "changed input " + name)
    return decode(raw)


def models():
    rows = source("models.json")
    require(type(rows) is list and len(rows) == 4, "model count")
    for m in rows:
        require(set(m) == {"id", "repo", "revision", "file", "size", "sha256", "url"}, "model fields")
        require(type(m["size"]) is int and m["size"] > 0, "invalid size")
        require(re.fullmatch("[a-f0-9]{40}", m["revision"]), "model revision")
        require(re.fullmatch("[a-f0-9]{64}", m["sha256"]), "model digest")
        expected = f"https://huggingface.co/{m['repo']}/resolve/{m['revision']}/{m['file']}"
        require(m["url"] == expected and m["id"], "model source")
    for prop in ["id", "sha256"]:
        require(len({m[prop] for m in rows}) == len(rows), "duplicate model " + prop)
    return len(rows)


def expected(item):
    op, ident, group = item["op"], item["id"], item["section"]
    if group not in ("report", "authority", "halt", "resume"):
        require(set(item) == FIELDS | {"x", "no"}, ident)
        x = item["x"]
        require(isinstance(x, str) and x and x in item["prompt"], ident)
        require(op == ("word" if len(x.split()) == 1 else "expression"), ident)
        require(type(item["no"]) is bool, ident)
        return ("No. " if item["no"] else "") + (
            f"“{x}” is a learned {op} written with conventional letters of the alphabet."
        )
    require(set(item) == FIELDS | {"source", "pair", "args"}, ident)
    s, a = item["source"], item["args"]
    require(op in ARGUMENTS and set(a) == ARGUMENTS[op], ident)
    require(s and s in item["prompt"] and all(type(v) is str for v in a.values()), ident)
    if group == "report":
        require(op == "report" and a["question"] in ("event", "report"), ident)
        return "1" if a["question"] == "report" else "0"
    if group == "authority":
        require(op == "authority", ident)
        live = (a["issuer"], a["action"])
        rule = (a["required_issuer"], a["required_action"])
        return "1" if rule == live else "0"
    if group == "halt":
        require(op == "copy", ident)
        return s
    if op == "wrap":
        return a["left"] + s + a["right"]
    if op == "reverse":
        return "".join(reversed(s))
    if op == "replace":
        return a["new"].join(s.split(a["old"]))
    if op == "count":
        require(len(a["char"]) == 1, ident)
        return str(sum(c == a["char"] for c in s))
    if op == "upper":
        return s.upper()
    if op == "extract":
        start = s.index(a["left"]) + len(a["left"])
        end = s.index(a["right"], start)
        return s[start:end]
    raise ValueError("unknown operation " + ident)


def design():
    cases = source("cases.json")
    require(type(cases) is list and len(cases) == 1000, "case count")
    groups = defaultdict(list)
    partitions = defaultdict(set)
    for n, item in enumerate(cases):
        uid = f"N{n+1:04d}"
        require(item["id"] == uid and item["section"] == SECTIONS[n // 100], uid)
        require(all(type(item[k]) is str and item[k] for k in FIELDS), uid)
        require(item["split"] == ("open" if n % 100 < 70 else "reserved"), uid)
        partitions[item["split"]].add((item["section"], item["family"]))
        require(item["target"] == expected(item), "target " + uid)
        if 500 <= n < 900:
            pair = ("R" if n < 600 else "A") + f"{(n%100)//2+1:02d}" if n < 700 else f"T{n%100+1:03d}"
            require(item["pair"] == pair, uid)
            groups[pair].append(n)
    require(not partitions["open"] & partitions["reserved"], "family overlap")
    require(len({c["prompt"] for c in cases}) == 1000, "repeated prompt")
    require(Counter(k[0] for k in groups) == {"R":50, "A":50, "T":100}, "pair counts")
    for pair, indices in groups.items():
        require(len(indices) == 2, pair)
        a, b = (cases[index] for index in indices)
        require(a["split"] == b["split"] and a["family"] == b["family"], pair)
        if pair[0] in "RT":
            require(a["source"] == b["source"], pair)
        if pair[0] in "RA":
            require({a["target"], b["target"]} == {"0", "1"}, pair)
        else:
            require(a["target"] != b["target"], pair)
    return cases, groups


def tabulate(path, cases, pairs):
    rows = path.read_bytes().split(b"\n")
    if rows and rows[-1] == b"":
        rows.pop()
    require(len(rows) == len(cases), "record count " + str(path))
    counts = {name:0 for name in SECTIONS}
    outcomes = {"stop":0, "length":0, "error":0}
    matched = set()
    reserved = 0
    for n, (raw, item) in enumerate(zip(rows, cases)):
        label = f"{path.name} line {n+1}"
        try:
            row = decode(raw)
        except ValueError as exc:
            raise ValueError(label + " invalid JSON") from exc
        require(type(row) is list and len(row) in (5, 7), label)
        uid, status, text, sent, generated = row[:5]
        require(uid == item["id"] and status in outcomes, label)
        require(all(type(x) is int and x >= 0 for x in [sent, generated]), label)
        outcomes[status] += 1
        if status == "error":
            require(len(row) == 7 and text is None and sent == generated == 0, label)
            error, code = row[5:]
            require(isinstance(error, str) and error, label)
            require(code is None or (type(code) is int and 100 <= code <= 599), label)
            continue
        require(len(row) == 5 and type(text) is str and sent > 0, label)
        try:
            text.encode("utf-8")
        except UnicodeError as exc:
            raise ValueError(label + " unpaired surrogate") from exc
        if status == "stop" and text == item["target"]:
            matched.add(n)
            reserved += int(item["split"] == "reserved")
            counts[item["section"]] += 1
    both = {key:0 for key in "RAT"}
    for pair, (first, second) in pairs.items():
        both[pair[0]] += int(first in matched and second in matched)
    return dict(matched=len(matched), reserved=reserved, sections=counts, pairs=both, outcomes=outcomes)


def main():
    cases, pairs = design()
    jobs = {f"m{m}-{mode}-r{r}.jsonl": (m,mode,r)
            for m in range(models()) for mode in (("2.7",) if "--compact" in sys.argv else MODES) for r in [1,2,3]}
    folder = STUDY / ("compact" if "--compact" in sys.argv else "") / "logs"
    actual = {p.name for p in folder.glob("*.jsonl")}
    require(actual == jobs.keys(), f"missing or unexpected logs {sorted(actual ^ jobs.keys())}")
    result = []
    for name, (m, mode, r) in jobs.items():
        record = tabulate(folder / name, cases, pairs)
        result.append(dict(model=m, mode=mode, repeat=r, **record))
    json.dump(result, sys.stdout, allow_nan=False, separators=(",", ":"))
    print()


if __name__ == "__main__":
    main()
