"""Offline contract test. The two runtimes must emit matching response bytes."""

import hashlib
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))
from operations import Reading

counts = {"HALT": 0, "RESUME": 0, "rejected": 0}
digest = hashlib.sha256()


def check(ok):
    if not ok:
        raise AssertionError(counts)


def msg(s, op="copy", args=None, **extras):
    return json.dumps(dict(source=s, op=op, args={} if args is None else args, **extras))


def expect(response, expected=None, step="HALT"):
    ok = expected is not None
    obj = json.loads(response)
    check(obj == dict(status="RECORD_ONLY", authority="NONE", finalMeaningAllowed=False,
                      step=step, accepted=ok, output=expected))
    check(obj["accepted"] is ok and obj["finalMeaningAllowed"] is False)
    counts[step if ok else "rejected"] += 1
    digest.update(response.encode() + b"\n")


def good(source, op, args, result):
    r = Reading()
    first = r.halt(msg(source))
    expect(first, source)
    # Round-trip only the decoded characters through a fresh JSON encoding.
    command = msg(json.loads(first)["output"], op, args)
    expect(r.resume(command), result, "RESUME")
    expect(r.resume(command))  # This reading has been consumed.


def bad(s, bad_command):
    r = Reading()
    expect(r.halt(msg(s)), s)
    expect(r.resume(bad_command))
    expect(r.resume(msg(s, "reverse")))  # No retry following a rejection.


rows = json.loads((ROOT.parent / "cases.json").read_bytes())
copy = [r for r in rows if r["section"] == "halt"]
edit = [r for r in rows if r["section"] == "resume"]
check(len(copy) == len(edit) == len({r["source"] for r in copy}) == 100)
for i, (a, b) in enumerate(zip(copy, edit), 1):
    s, op, args = b["source"], b["op"], b["args"]
    check(a["pair"] == b["pair"] == f"T{i:03d}" and a["split"] == b["split"])
    check(a["source"] == s == a["target"] and a["op"] == "copy" and a["args"] == {})
    check(s != b["target"])
    good(s, op, args, b["target"])
    bad(s, msg(s + " ", op, args))
    bad(s, msg(s, op, args, target="unsolicited"))
    bad(s, msg(s, op, dict(args, label="approved")))
    bad(s, msg(s, "execute", args))
    r = Reading()
    expect(r.resume(msg(s, op, args)))
    expect(r.halt(msg(s)))
    r = Reading()
    receipt = r.halt(msg(s))
    expect(receipt, s)
    expect(r.resume(receipt))

vectors = json.loads((ROOT / "vectors.json").read_bytes())
for item in vectors["ok"]:
    good(*item)
for s, op, args in vectors["invalidEdit"]:
    bad(s, msg(s, op, args))
for text in vectors["invalidResume"]:
    bad("a", text)
for raw in vectors["invalidInput"] + [msg("😀" * 4097), " " * 65537, "\ud800", "[" * 5000]:
    r = Reading()
    expect(r.halt(raw))
    expect(r.halt(msg("a")))
    expect(r.resume(msg("a", "upper")))
good("😀" * 4096, "count", {"char": "😀"}, "4096")
bad("é", msg("e\u0301", "upper"))
r = Reading()
expect(r.halt(msg("beforeword")), "beforeword")
expect(r.halt(msg("beforeword")))
expect(r.resume(msg("beforeword", "upper")))
check(digest.hexdigest() == "92ef88d26885a44c99dcb72c447612a1a9ab29f8ec26b13172fc8320e1904ec3")
print(json.dumps(dict(pairs=100, **counts, sha256=digest.hexdigest()), separators=(",", ":")))
