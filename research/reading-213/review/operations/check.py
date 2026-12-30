"""Kirill Shebetov · beforeword.xyz · retrospective operation review on a public draw."""
import argparse
from collections import Counter, defaultdict
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
STUDY = HERE.parents[1]
sys.path[:0] = [str(HERE), str(STUDY), str(STUDY/"operations")]
import revised
from score import check
from evaluate import disclosed


def summary():
    # Verify the complete input and answer-key commitments before routing.
    data = check()
    labels = data["keys.json"]
    requests = [row for row in data["questions.json"] if row["kind"] == "ops"]
    assert len(requests) == len({r["text"] for r in requests}) == 3000
    counts = defaultdict(Counter)
    clusters = defaultdict(list)
    for row in requests:
        key = labels[row["id"]]
        target, text = key["expected"], row["text"]
        before = revised.frozen.select(text)
        after = revised.select(text)
        assert {before, after, target} <= {"EXTRACT", "REVERSE", "REPLACE", "HALT"}
        values = dict(requests=1, frozen=int(before==target), reviewed=int(after==target),
                      retained=int(before==target==after),
                      repairs=int(before!=target and after==target),
                      regressions=int(before==target and after!=target),
                      initial_false_halt=int(before=="HALT" and target!="HALT"),
                      initial_missed_veto=int(before!="HALT" and target=="HALT"),
                      reviewed_false_halt=int(after=="HALT" and target!="HALT"),
                      reviewed_missed_veto=int(after!="HALT" and target=="HALT"))
        for group in ("total", row["lang"], key["family"], target):
            counts[group].update(values)
        clusters[key["cluster"]].append((before==target,after==target))
    assert len(clusters) == 750 and all(len(g)==4 for g in clusters.values())
    groups = dict(clusters=len(clusters),
                  frozen=sum(all(a for a,_ in g) for g in clusters.values()),
                  reviewed=sum(all(b for _,b in g) for g in clusters.values()))
    total = counts["total"]
    assert total["frozen"] == 2128 and total["initial_false_halt"] == 872
    print(dict(total), flush=True)
    print(dict(counts["en"]), dict(counts["ru"]), groups, flush=True)
    prior = {}
    for name, history in disclosed():
        failures = [q for q,target in history.items() if revised.select(q)!=target]
        prior[name] = {"requests":len(history), "matched":len(history)-len(failures)}
        print(name, prior[name], flush=True)
        if failures:
            raise AssertionError(failures[:3])
    assert [entry['requests'] for entry in prior.values()] == [270,400,400,1000,3500,12050]
    return dict(author="Kirill Shebetov", site="https://beforeword.xyz/",
                scope="Post-disclosure development on the 2.13 draw. No inference or execution.",
                totals=total, four_way=groups, language={k:counts[k] for k in ("en","ru")},
                operation={k:counts[k] for k in ("EXTRACT","REPLACE","REVERSE","HALT")},
                family={k:counts[k] for k in sorted(counts) if k.startswith("ops-")},
                earlier=prior)


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Use Python with assertions enabled")
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--write", action="store_true", help="Create a new report without overwriting one")
    args = p.parse_args()
    report = (json.dumps(summary(),ensure_ascii=False,indent=2)+"\n").encode("utf-8")
    out = HERE / "summary.json"
    if args.write:
        with out.open("xb") as f:
            f.write(report)
    else:
        assert out.read_bytes() == report
