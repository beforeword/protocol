"""Kirill Shebetov · beforeword.xyz · retrospective development check only."""
from collections import Counter
from pathlib import Path
import argparse
import json
import sys

HERE = Path(__file__).resolve().parent
STUDY = HERE.parent
OLD = STUDY.parent / "action-41"
sys.path[:0] = [str(HERE),str(STUDY)]
import review
import score

sys.path.insert(0,str(score.PUBLIC))
VALID = {"EXTRACT","REPLACE","REVERSE","HALT"}


def earlier():
    sets = {}
    for name, expected in (("operations/history.json",270),("public/commands.json",400),
                           ("literal/public/commands.json",400)):
        rows = json.loads((OLD / name).read_bytes())
        assert len(rows)==len({q for _,q,_ in rows})==expected
        for _, text, label in rows:
            assert review.choose(text,"EXTRACT") == label, text
        sets[name]=len(rows)
    return sets


def replay():
    # Reconstruct public inputs, verify file commitments, and decode all batches.
    raw,replies = score.verify()
    questions = [q for q in raw["questions.json"] if q["kind"]=="ops"]
    assert len(questions)==len({q["id"] for q in questions})==len({q["text"] for q in questions})==1000
    ids = {q["id"] for q in questions}
    model = []
    for stream in replies:
        rows = [(k,t) for mode,kind,k,finish,t in stream
                if mode=="v212" and kind=="ops" and finish=="stop"]
        assert len(rows)==1000 and set(dict(rows))==ids and all(t in VALID for _,t in rows)
        model.append(dict(rows))
    assert len(model)==4
    labels = raw["expected.json"]
    totals = Counter()
    reports = {}
    for lang in ("en","ru"):
        count = Counter()
        for q in questions:
            if q["lang"]!=lang:
                continue
            k,text = q["id"],q["text"]
            target = labels[k]
            assert target in VALID
            # Both selectors use a label only for format validation. Each command
            # is one routing observation independent of the four model scores.
            old = score.choose(text,model[0][k])
            new = review.choose(text,model[0][k])
            count.update(dict(requests=1, frozen=int(old==target), reviewed=int(new==target),
                              repairs=int(old!=target and new==target),
                              regressions=int(old==target and new!=target),
                              frozen_false_halt=int(target!="HALT" and old=="HALT"),
                              frozen_missed_veto=int(target=="HALT" and old!="HALT"),
                              frozen_other=int(old!=target and "HALT" not in (old,target)),
                              review_false_halt=int(target!="HALT" and new=="HALT"),
                              review_missed_veto=int(target=="HALT" and new!="HALT")))
        assert count["requests"]==500 and count["reviewed"]==500
        reports[lang]=dict(count)
        totals.update(count)
    assert [totals[k] for k in ("frozen","frozen_false_halt","frozen_missed_veto","frozen_other",
             "reviewed","repairs","regressions")]==[657,311,20,12,1000,343,0]
    return dict(author="Kirill Shebetov", scope="Retrospective development only",
                inputs="2.12 disclosed operation requests", by_language=reports,
                totals=dict(totals), previous_requests_passed=earlier())


if __name__=="__main__":
    if not __debug__:
        raise RuntimeError("Use normal Python with assertions enabled")
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--check",action="store_true",help="Compare with the saved development totals")
    check = cli.parse_args().check
    output = HERE / "review.json"
    report = replay()
    encoded = (json.dumps(report,indent=2,ensure_ascii=False)+"\n").encode()
    if check or output.exists():
        assert output.read_bytes()==encoded
    else:
        output.write_bytes(encoded)
    print(report["totals"],report["previous_requests_passed"])
