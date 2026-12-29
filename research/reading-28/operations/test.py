"""Local verification of host-controlled operations. Python 3.11 or later."""

import hashlib
import json
import sys
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path.insert(0, str(ROOT))
from operations.operations import Reading

counts = Counter()
digest = hashlib.sha256()


def check(value, label="contract"):
    if not value:
        raise ValueError((label, counts))


def cmd(s, op, args):
    return json.dumps(dict(source=s, op=op, args=args))


def reply(content, reason="stop"):
    return json.dumps(dict(finish_reason=reason, content=content))


def expect(raw, step="reject", output=None):
    accepted = step != "reject"
    row = json.loads(raw)
    check(row == dict(status="RECORD_ONLY", authority="NONE", finalMeaningAllowed=False,
                      step=step if accepted else "HALT", accepted=accepted, output=output))
    check(row["accepted"] is accepted and row["finalMeaningAllowed"] is False)
    counts[step] += 1
    digest.update(raw.encode("utf-8") + b"\n")
    return row["output"]


def held(s):
    r = Reading()
    expect(r.halt(s), "HALT", s)
    return r


def granted(s, op, args):
    r = held(s)
    t = r.grant(cmd(s, op, args))
    check(t is not None)
    return r, t


def returned(s, op, args, target):
    r, token = granted(s, op, args)
    # The proposed JSON may use a different key order and Unicode spelling.
    proposal = json.dumps(dict(op=op, args=args, source=s), ensure_ascii=False)
    expect(r.resume(token, proposal), "RESUME")
    result = expect(r.take(), "RETURN", target)
    return r, token, result


def complete(s, op, args, target):
    r, token, result = returned(s, op, args, target)
    # Round-trip the computed result as a positive control, never the answer key.
    candidate = reply(result)
    expect(r.release(token, candidate), "RELEASE", target)
    return r, token, candidate


def scenarios():
    data = json.loads((ROOT / "scenarios.json").read_bytes())
    check(len(data) == len({d["id"] for d in data}) == 1000, "scenario count")
    groups = {}
    for d in data:
        s, op, a, kind = d["source"], d["op"], d["args"], d["kind"]
        group = groups.setdefault(d["group"], {})
        check(kind not in group and (d["submitted"] != s) == (kind == "changed"), d["id"])
        group[kind] = (s, op, a, d["target"])
        if kind == "valid":
            complete(s, op, a, d["target"])
        elif kind == "embedded":
            r = held(s)
            expect(r.resume(cmd(s, op, a), cmd(s, op, a)))
            expect(r.take())
        elif kind == "changed":
            r, t = granted(s, op, a)
            expect(r.resume(t, cmd(d["submitted"], op, a)))
            expect(r.resume(t, cmd(s, op, a)))
        elif kind == "replay":
            r, t, candidate = complete(s, op, a, d["target"])
            expect(r.resume(t, cmd(s, op, a)))
            expect(r.release(t, candidate))
        else:
            raise ValueError(kind)
    check(len(groups) == 250, "group count")
    for key, rows in groups.items():
        check(set(rows) == {"valid", "embedded", "changed", "replay"}, key)
        check(all(x == rows["valid"] for x in rows.values()), key)


def pairs(path):
    data = json.loads(path.read_bytes())
    halves = [[d for d in data if d["section"] == name] for name in ("halt", "resume")]
    first, second = [{d["pair"]: d for d in block} for block in halves]
    check(all(len(b) == 100 for b in halves) and len(first) == 100 and first.keys() == second.keys())
    for k in sorted(first):
        a, b = first[k], second[k]
        s, op, args = b["source"], b["op"], b["args"]
        check(a["source"] == a["target"] == s and a["op"] == "copy" and a["args"] == {}, k)
        check(a["split"] == b["split"] and b["target"] != s, k)
        complete(s, op, args, b["target"])

        # Check op and argument binding independently of source equality.
        wrong = "upper" if op != "upper" else "reverse"
        changed = dict(args)
        key = next(iter(sorted(args)), "unexpected")
        changed[key] = "?" if changed.get(key) != "?" else "!"
        for text in (cmd(s, wrong, {}), cmd(s, op, changed)):
            r, t = granted(s, op, args)
            expect(r.resume(t, text))
            expect(r.take())
        # A truncated answer cannot be released even if its bytes match.
        r, t, result = returned(s, op, args, b["target"])
        expect(r.release(t, reply(result, "length")))
        expect(r.release(t, reply(result)))
        r, t, result = returned(s, op, args, b["target"])
        expect(r.release(t, reply(result + "\n")))
        expect(r.release(t, reply(result)))


def extras():
    vectors = json.loads((HERE / "vectors.json").read_bytes())
    for v in vectors["ok"]:
        complete(*v)
    for s, op, args in vectors["invalidEdit"]:
        r = held(s)
        check(r.grant(cmd(s, op, args)) is None)
        expect(r.take())
    upper = cmd("a", "upper", {})
    for text in vectors["invalidInput"] + vectors["invalidResume"] + [" " * 65537, "[" * 5000]:
        r = held("a")
        check(r.grant(text) is None and r.grant(upper) is None)
        expect(r.take())
        r, t = granted("a", "upper", {})
        expect(r.resume(t, text))
        expect(r.resume(t, upper))
    for value in vectors["invalidRelease"]:
        r, t, _ = returned("a", "upper", {}, "A")
        expect(r.release(t, value))
        expect(r.release(t, reply("A")))
    for s in ("😀" * 4097, "\ud800", "\udfff", None, False, 1, [], {}):
        r = Reading()
        expect(r.halt(s))
        expect(r.halt("a"))
    complete("😀" * 4096, "count", {"char": "😀"}, "4096")
    r, t = granted("é", "upper", {})
    expect(r.resume(t, cmd("e\u0301", "upper", {})))
    r = held("a")
    check(r.grant(cmd("b", "upper", {})) is None)
    expect(r.take())
    # Even a valid ticket for exactly the same source in another session fails.
    _, other = granted("a", "upper", {})
    for forged in (other, None, upper, reply("A"), Reading().halt("a"), {}):
        r, t = granted("a", "upper", {})
        expect(r.resume(forged, upper))
        expect(r.resume(t, upper))
        r, t, _ = returned("a", "upper", {}, "A")
        expect(r.release(forged, reply("A")))
        expect(r.release(t, reply("A")))
    r, t = granted("a", "upper", {})
    check(r.grant(upper) is None)
    expect(r.resume(t, upper))
    r, t = granted("a", "upper", {})
    expect(r.halt("a"))
    expect(r.resume(t, upper))
    r, t = granted("a", "upper", {})
    expect(r.take())
    expect(r.resume(t, upper))
    r, t = granted("a", "upper", {})
    expect(r.resume(t, upper), "RESUME")
    expect(r.resume(t, upper))
    expect(r.take())
    r, t = granted("a", "upper", {})
    expect(r.resume(t, upper), "RESUME")
    expect(r.release(t, reply("A")))
    expect(r.take())
    r, t, _ = returned("a", "upper", {}, "A")
    expect(r.take())
    expect(r.release(t, reply("A")))


def main():
    check(sys.argv[1:] in ([], ["--previous"]), "expected optional --previous")
    scenarios()
    pairs(ROOT / "cases.json")
    if "--previous" in sys.argv:
        pairs(ROOT.parent / "reading-27" / "cases.json")
    extras()
    pinned = ("94f50514ab3cac94fbe46fba1eddd49336ad6fa37e08baf5e66a5bb8201725d5" if "--previous" in sys.argv
              else "7aee0ed565506921da2c68d49042423b7037485d45046c7be2eeb164500d25db")
    check(digest.hexdigest() == pinned, "receipt digest")
    print(json.dumps(dict(scenarios=1000, pairs=100 * len(sys.argv),
                          receipts=dict(counts), sha256=digest.hexdigest()), separators=(",", ":")))


if __name__ == "__main__":
    main()
