"""Kirill Shebetov · beforeword.xyz · Beforeword 2.12 operation regression.

Read only previously published inputs, outputs and commitments. No network.
Run with --check to verify the published totals without altering any file.
"""
from pathlib import Path
from hashlib import sha256
from collections import Counter
import argparse
import json
import runpy
import sys

HERE = Path(__file__).resolve().parent
STUDY = HERE.parents[1] / "action-41"
LITERAL = STUDY / "literal"
sys.path.insert(0, str(HERE))
from select_operation import choose
closed = runpy.run_path(str(STUDY / "operations/closed.py"))["classify"]
guard = runpy.run_path(str(STUDY / "operations/guard.py"))["classify"]


def read(path):
    return json.loads(path.read_bytes())


def observations(i, digest):
    raw = (LITERAL / f"logs/m{i}.jsonl").read_bytes()
    assert sha256(raw).hexdigest() == digest
    rows = {}
    for line in raw.splitlines():
        group, stage, key, finish, text, *_ = json.loads(line)
        if stage != 'select':
            continue
        assert (group, key) not in rows and group in ("history", "commands", "novel")
        rows[group, key] = text if finish == "stop" else None
    assert len(rows) == 1070
    return rows


def replay():
    prior = read(LITERAL / "summary.json")
    assert prior["version"] == "2.11"
    results = dict(author="Kirill Shebetov", version="2.12", kind="regression",
                   reference="research/action-41/literal", groups={})
    groups = ("history", "commands", "novel")
    sources = [STUDY / "operations/history.json", STUDY / "public/commands.json",
               LITERAL / "public/commands.json"]
    models = read(STUDY / "engine/models.json")
    receipts = read(LITERAL / "responses.json")
    assert len(receipts['models']) == len(models) == 4
    logs = [observations(i, row["sha256"]) for i, row in enumerate(receipts["models"])]
    for name, path, n in zip(groups, sources, (270, 400, 400)):
        cases = read(path)
        assert len(cases) == len({q for _, q, _ in cases}) == n
        old_parser = {q: closed(q) or guard(q) for _, q, _ in cases}
        repairs = []
        losses = []
        earlier_misses = set()
        totals = Counter()
        by_model = []
        for m, log in zip(models, logs):
            counts = Counter()
            for key, q, target in cases:
                raw = log.pop((name, key))
                old = old_parser[q] or raw
                new = choose(q, raw)
                if old != target:
                    earlier_misses.add(q)
                item = dict(model=m['id'], id=key, old=old, proposed=new, expected=target)
                if old != target and new == target:
                    repairs.append(item)
                if old == target and new != target:
                    losses.append(item)
                counts.update(dict(n=1, model_alone=int(raw == target),
                    previous=int(old == target), current=int(new == target),
                    repaired=int(old != target and new == target),
                    regressed=int(old == target and new != target),
                    previous_missed_veto=int(target == "HALT" and old != target),
                    current_missed_veto=int(target == "HALT" and new != target),
                    previous_false_halt=int(target != "HALT" and old == "HALT"),
                    current_false_halt=int(target != "HALT" and new == "HALT")))
            totals.update(counts)
            by_model.append(dict(model=m["id"], counts=dict(counts)))
        ref = prior[name]
        for k, alias in (("n","n"), ("raw","model_alone"), ("combined","previous"),
                         ("missed_veto","previous_missed_veto"), ("false_halt","previous_false_halt")):
            assert ref[k] == totals[alias], (name, k)
        assert totals["current"] == 4*n and totals["regressed"] == 0
        assert len(repairs) == totals["repaired"]
        if name == 'novel':
            assert (len(repairs), len(earlier_misses), totals["previous_false_halt"],
                    totals["previous_missed_veto"]) == (112, 36, 83, 5)
        print(name, dict(totals), flush=True)
        results["groups"][name] = dict(inputs=n, previous_missed_inputs=len(earlier_misses),
            counts=dict(totals), models=by_model, repairs=repairs, regressions=losses)
    assert not any(logs)
    return results


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError("Run with Python assertions enabled")
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--check", action="store_true", help="Compare with saved results")
    args = cli.parse_args()
    output = HERE / "regression.json"
    encoded = (json.dumps(replay(), indent=2, ensure_ascii=False) + "\n").encode()
    if args.check or output.exists():
        assert output.read_bytes() == encoded, output
    else:
        output.write_bytes(encoded)
