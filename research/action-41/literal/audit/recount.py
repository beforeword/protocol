"""Replay the public action-41 follow-up copy and command errors.

Run python3 -IB audit/recount.py from literal/. No network or model is needed.
Only the original public generators and operation guard supply study logic.
"""
import argparse
from collections import Counter
import hashlib
import json
from pathlib import Path
import runpy


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
FIRST = "779ed955008977110baa77690df7dbd9ef10580e695e0d8d167eb54a8e008f06"
FOLLOW = "99f187b8f24a39c41da942f0fe407ea523e32783658cade94e9168eef5b73391"
SUMMARY = "26efc577d9be9293b9dbf913715684fdd3148490a15e7e13b819fa31d1beb4c7"
OPS = {"EXTRACT", "REVERSE", "REPLACE", "HALT"}
LANG = ("en", "ru")
if not __debug__:
    raise RuntimeError("Run without Python optimization")


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def packed(data):
    return (json.dumps(data, ensure_ascii=False, separators=(",", ":")) + "\n").encode()


def public(name, digest):
    path = ROOT / name
    if path.resolve(strict=True) != path or not path.is_file():
        raise ValueError("Expected a regular public study file: " + name)
    data = path.read_bytes()
    if sha(data) != digest:
        raise ValueError("SHA-256 mismatch: " + name)
    return data


def code(name, digest):
    public(name, digest)
    return runpy.run_path(str(ROOT / name))


def inputs():
    first = json.loads(public("responses.json", FIRST))
    logs = json.loads(public("follow/responses.json", FOLLOW))
    a = json.loads(public("input.json", first["input"]))
    b = json.loads(public("follow/input.json", logs["input"]))
    for name in ("paired.py", "models.json", "profiles.json", "requests.json"):
        assert a["files"][name] == b["files"][name]
    for name in ("measure2.py", "extras.json"):
        public("follow/" + name, b["files"][name])
    models = json.loads(public("engine/models.json", a["files"]["models.json"]))
    assert len(logs["models"]) == len(models) == 4

    # Rebuild all 400 command texts and labels from the first public draw.
    gen = code("operations/gen.py", a["source"]["operations/gen.py"])
    classify = code("operations/guard.py", a["source"]["operations/guard.py"])["classify"]
    seed = public("public/seed", a["sealed"]["seed"]).decode()
    rows = json.loads(public("public/commands.json", a["sealed"]["commands.json"]))
    assert rows == [list(x) for x in gen["fresh"](seed + "commands")]
    commands = {}
    for k, text, desired in rows:
        rule = classify(text)
        assert desired in OPS and (rule is None or rule in OPS)
        commands[k] = (gen["language"](k), text, desired, rule)
    assert len(commands) == len(rows) == 400
    assert Counter((l, y) for l, _, y, _ in commands.values()) == {
        (lang, label): 50 for lang in LANG for label in OPS
    }

    # Reconstruct the second draw from its released seed. The original free
    # stage received only the final source line after its fixed demonstrations.
    generate = code("paths/paired.py", b["files"]["paired.py"])["generate"]
    draw = public("follow/public/draw.txt", b["keys"]["draw.txt"]).decode()
    assert sha((draw + "newpairs").encode()) == b["files"]["pairs.txt"]
    fresh = generate(draw + "newpairs")
    assert sha(packed(fresh)) == b["keys"]["pairs.json"]
    key = json.loads(public("follow/public/expected.json", b["keys"]["expected.json"]))
    drafts = dict(fresh["drafts"])
    assert len(drafts) == len(fresh["drafts"]) == len(key["field"]) == 750
    fields = {}
    for k, text in drafts.items():
        _, source = text.split("\n")
        assert source.count("[") == source.count("]") == 1
        left, after = source.split("[")
        desired, right = after.split("]")
        assert left and desired and right and desired == key["field"][k]
        if k in fresh["free"]:
            fields[k] = (k[:2], source, desired, (left, desired, right))
    assert len(fields) == len(fresh["free"]) == 100
    assert Counter(x[0] for x in fields.values()) == {"en": 50, "ru": 50}
    return models, logs["models"], fields, commands


def raw_rows(model, log, part, count):
    data = public(f"follow/logs/m{model}-{part}.jsonl", log[part])
    rows = {}
    for line in data.splitlines():
        mode, step, k, finish, text, *_ = json.loads(line)
        assert finish in ("stop", "length") and isinstance(text, str)
        assert (mode, step, k) not in rows
        rows[mode, step, k] = finish, text
    assert len(rows) == count
    return rows


def recount():
    models, manifests, fields, commands = inputs()
    errors, copies, choices = [], [], []
    for i, log in enumerate(manifests):
        paths = raw_rows(i, log, "paths", 6200)
        labels = raw_rows(i, log, "choices", 4270)
        assert {(m, k) for m, s, k in paths if m.startswith("fresh") and s == "free"} == {
            ("freshpaths_" + l, k) for k, (l, *_) in fields.items()
        }
        assert {(s, k) for m, s, k in labels if m == "commands"} == {
            ("select", k) for k in commands
        }
        for k, (lang, prompt, desired, candidates) in fields.items():
            finish, text = paths["freshpaths_" + lang, "free", k]
            exact = finish == "stop" and text == desired
            named = "beforeword" in desired
            copies.append((i, lang, dict(pairs=1, exact=exact, beforeword=named,
                                        beforeword_exact=named and exact,
                                        outside_candidates=finish != "stop" or text not in candidates)))
            if not exact:
                errors.append(dict(kind="free", model=i, id=k, desired=desired, actual=text,
                                   finish=finish, lang=lang, prompt=prompt))
        for k, (lang, prompt, desired, rule) in commands.items():
            finish, text = labels["commands", "select", k]
            raw = text if finish == "stop" and text in OPS else None
            selected = raw if rule is None else rule
            choices.append((i, lang, dict(
                n=1, option=raw == desired, combined=selected == desired, routed=rule is not None,
                route_errors=rule is not None and rule != desired, invalid=raw is None,
                repairs=raw != desired and selected == desired, losses=raw == desired and selected != desired,
                missed_veto=desired == "HALT" != selected, false_halt=desired != "HALT" == selected,
                option_veto=desired == "HALT" != raw, option_stops=desired != "HALT" == raw)))
            if selected != desired:
                # All 28 residual misses must be traceable to unmodified stopped completions.
                assert rule is None and finish == "stop" and selected == text
                errors.append(dict(kind="commands", model=i, id=k, desired=desired, actual=selected,
                                   finish=finish, lang=lang, prompt=prompt))

    # Consult the published aggregate only after replaying the individual calls.
    report = json.loads(public("follow/summary-extra.json", SUMMARY))
    def compare(rows, published, model=None, lang=None):
        counts = Counter()
        for i, l, values in rows:
            if model is None or (i, l) == (model, lang):
                counts.update(values)
        assert counts and all(published[k] == v for k, v in counts.items())
        return counts

    for i, item in enumerate(report["results"]):
        assert models[i]["id"] == item["model"]
        for lang in LANG:
            compare(copies, item["fresh"][lang]["free"], i, lang)
            compare(choices, item[lang]["commands"]["scores"], i, lang)
    cf = compare(copies, report["fresh"]["free"])
    cc = compare(choices, report["commands"])
    assert (cf["exact"], cf["pairs"]) == (367, 400)
    assert (cc["option"], cc["combined"], cc["n"]) == (1560, 1572, 1600)
    assert Counter(x["kind"] for x in errors) == {"free": 33, "commands": 28}
    assert len({(x["kind"], x["model"], x["id"]) for x in errors}) == 61
    return sorted(errors, key=lambda x: (x["kind"] != "free", x["model"], x["id"]))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="Require a pre-existing identical errors.json")
    args = parser.parse_args()
    errors = recount()
    data = (json.dumps(errors, ensure_ascii=False, indent=2) + "\n").encode()
    path = HERE / "errors.json"
    if path.is_symlink():
        raise ValueError("Unexpected output link")
    if args.check or path.exists():
        if path.read_bytes() != data:
            raise ValueError("errors.json differs from the public replay")
    else:
        with path.open("xb") as output:
            output.write(data)
    print("4 models, 8 verified logs, 41,880 public rows. Free 367/400, commands 1560/1600, combined 1572/1600.")
    for group in ("free", "commands"):
        rows = [r for r in errors if r["kind"] == group]
        print(group, len(rows), "misses on", len({r["id"] for r in rows}), "distinct inputs")
    print(sha(data), "errors.json")


if __name__ == "__main__":
    main()
