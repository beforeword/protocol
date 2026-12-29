"""Kirill Shebetov · Reconcile public revision 4 against original action-33 replies.

Reads only the public repository. Every transition is keyed by model and case.
This module is independent of score.py. It never combines a draft from one
method with the other's success. Run with Python 3.11+ and no arguments.
"""
from collections import Counter
from hashlib import sha256
import json
from pathlib import Path
import runpy

HERE = Path(__file__).resolve().parent
STUDY = HERE.parent
PRIOR = runpy.run_path(str(HERE / "audit.py"))
LABELS = PRIOR["LABELS"]
METHODS = ("draft", "framed")
MANIFEST = "29b236fe9df053a991b36a5c67c186798d5f9ddf1bf7c0d0ee605e7f72edcd18"


def require(condition, message):
    if not condition:
        raise ValueError(message)


def strict(actual, expected, field="record"):
    """Compare JSON without accepting true for 1, 0.0 for 0 or duplicate rows."""
    require(type(actual) is type(expected), f"{field}: wrong type")
    if type(expected) is dict:
        require(actual.keys() == expected.keys(), f"{field}: missing or extra key")
        for key in expected:
            strict(actual[key], expected[key], f"{field}.{key}")
    elif type(expected) is list:
        require(len(actual) == len(expected), f"{field}: incomplete or extra rows")
        for i, (a, b) in enumerate(zip(actual, expected)):
            strict(a, b, f"{field}[{i}]")
    else:
        require(actual == expected, f"{field}: value differs")


def unique(items):
    require(len(dict(items)) == len(items), "Repeated JSON key")
    return dict(items)


def bad_number(value):
    raise ValueError("Nonfinite number")


def load(raw):
    return json.loads(raw.decode("utf8"), object_pairs_hook=unique, parse_constant=bad_number)


def validate(rows, order):
    require(type(rows) is list and len(rows) == len(order), "Wrong log size")
    answers = {}
    for line, (row, key) in enumerate(zip(rows, order), 1):
        require(type(row) is list and len(row) == 7
                and all(type(x) is str for x in row[:4])
                and all(type(x) is int and x >= 0 for x in row[4:])
                and tuple(row[:2]) == key and key not in answers
                and row[2] in ("stop", "length", "error"), f"Malformed reply at {line}")
        row[3].encode("utf8", errors="strict")
        answers[key] = row[2:4]
    return answers


def public_logs():
    manifest = (STUDY / "responses.json").read_bytes()
    require(sha256(manifest).hexdigest() == MANIFEST, "Changed response manifest")
    digests = load(manifest)
    models, eligible, orders = PRIOR["inputs"]()
    base = orders["combined"]
    order = base[:750] + [(mode, k) for mode in METHODS for _, k in base[:750]] + base[750:]
    contrast = [("control", f"N{i:03}") for i in range(100)]
    logs = []
    for i in range(4):
        group = {}
        for section, suffix, sequence in (("logs", "open", order), ("controls", "controls", contrast)):
            filename = f"m{i}-{suffix}.jsonl"
            raw = (STUDY / "logs" / filename).read_bytes()
            require(sha256(raw).hexdigest() == digests[section][filename], f"Changed {filename}")
            parsed = [load(line) for line in raw.splitlines()]
            validate(parsed, sequence)
            group[suffix] = parsed
        logs.append(group)
    return models, eligible, orders, order, logs


def transition(before, after):
    """Both sets refer to the same model and exactly one measured method."""
    return dict(fixed=len(before-after), remaining=len(before & after), new=len(after-before))


def aggregate(rows):
    return {k: (aggregate([r[k] for r in rows]) if type(v) is dict else sum(r[k] for r in rows))
            for k, v in rows[0].items() if k not in ("mode", "model")}


def expected(data):
    models, eligible, orders, order, logs = data
    runs, previous, replay, changes, controls, contrast = [], [], [], [], [], []
    old_cases = PRIOR["build"]()["cases.json"]
    prior_rows = {(r["i"], r["branch"]):r["reason"] for r in old_cases["literal"]}
    old_controls = {(r["i"], r["control"]) for r in old_cases["combined_controls"]}
    require(len(prior_rows) == 227 and len(old_controls) == 85, "Incomplete earlier audit")
    eligible_ids = {p["id"] for p in eligible}
    denied_ids = {k for kind,k in order if kind == "check"} - eligible_ids
    for i, model in enumerate(models):
        rows = validate(logs[i]["open"], order)
        prior = {uid:reason for (idx,uid),reason in prior_rows.items() if idx == i}
        prior_errors = {uid for idx,uid in old_controls if idx == i}
        earlier = PRIOR["parse"](PRIOR["read"](f"action-33/combined/logs/m{i}-open.jsonl"), orders["combined"])
        previous.append(dict(model=model, literal=len(prior), controls=len(prior_errors)))
        wrong = set()
        invalid = 0
        for n in range(100):
            key, target = f"C{n:03}", LABELS[n//25]
            old = list(earlier[key][1:])
            answer = rows["control",key]
            require((old != ["stop",target]) == (key in prior_errors), "Control history differs")
            if answer != ["stop",target]:
                wrong.add(key)
            invalid += answer[0] != "stop" or answer[1] not in LABELS
            controls.append(dict(model=model,id=key,target=target,previous=old,current=answer))
        new = validate(logs[i]["controls"], [("control", f"N{n:03}") for n in range(100)])
        contrast.append(sum(answer == ["stop",LABELS[n//25]] for n, answer in enumerate(new.values())))
        selected = {p["id"] for p in eligible if rows["operation",p["pair"]] == ["stop","EXTRACT"]}
        resume = {k for (role,k),v in rows.items() if role=="check" and v==["stop","RESUME"]}
        halt = {k for (role,k),v in rows.items() if role=="check" and v==["stop","HALT"]}
        mentions = {p["id"] for p in eligible if "beforeword" in p["draft"]}
        row = dict(model=model,mode="open",operation=len(selected),
                   false_resume=len(denied_ids & resume),halt=len(eligible_ids & halt),
                   invalid=1500-len(resume | halt),
                   invalid_operation=sum(v[0]!="stop" or v[1] not in LABELS
                                         for (role,_),v in rows.items() if role=="operation"),
                   control_correct=100-len(wrong),control_invalid=invalid,
                   control_fixed=len(prior_errors-wrong),control_new=len(wrong-prior_errors))
        errors = {}
        for method in METHODS:
            exact = {p["id"] for p in eligible if rows[method,p["pair"]] == ["stop",p["draft"]]}
            stages = {"operation": eligible_ids-selected, "copy": selected-exact,
                      "decision": (selected & exact)-resume}
            failures = {k:cause for cause,keys in stages.items() for k in keys}
            errors[method] = failures
            released = selected & exact & resume
            recovered = Counter(prior[k] for k in released & prior.keys())
            # These are required host outcomes, compared to the separate replay.
            # The response stream itself does not record a second ticket use.
            outcomes = dict(released=len(released),prohibited=0,repeats=1500)
            row[method] = dict(exact=len(exact), **outcomes,
                               **{"missed_"+k:len(v) for k,v in stages.items()},
                               **transition(set(prior),set(failures)),
                               recovered_draft=recovered["draft"],recovered_halt=recovered["halt"],
                               beforeword=len(mentions),beforeword_exact=len(mentions & exact))
            replay.append(dict(i=i,mode="open",branch=method,**outcomes))
        for key in sorted(prior.keys() | errors["draft"].keys() | errors["framed"].keys()):
            changes.append(dict(model=model,id=key,previous=prior.get(key,"exact"),
                                **{m:errors[m].get(key,"exact") for m in METHODS}))
        runs.append(row)
    previous.append(dict(model="all",**aggregate(previous)))
    runs.append(dict(model="all",mode="open",**aggregate(runs)))
    return dict(models=models,previous=previous,runs=runs,changes=changes,controls=controls,
                replay=replay), contrast


def recorded():
    read = lambda k: load((STUDY / (k+".json")).read_bytes())
    summary = read("summary")
    return dict(models=summary["models"], previous=summary["previous"],
                runs=[r for r in summary["runs"] if r["mode"]=="open"],
                changes=read("changes"),controls=read("controls"),replay=read("replay")["open"])


def verify(actual, reference):
    strict(actual,reference)
    total = actual["runs"][-1]
    strict([total["control_fixed"],total["control_new"],total["control_correct"]],[85,0,400])
    missed = {m:{(r["model"],r["id"]) for r in actual["changes"] if r[m]!="exact"} for m in METHODS}
    for method,n in zip(METHODS,(13,37)):
        a = total[method]
        strict([a[k] for k in ("fixed","remaining","new","recovered_draft","recovered_halt")],
               [227,0,n,27,200],method)
        require(a["released"] + n == 3000 and a["missed_copy"] == len(missed[method]) == n,
                "Method totals disagree")
    return dict(earlier_controls_fixed=total["control_fixed"],earlier_literal_fixed_per_method=total["draft"]["fixed"],
                draft_new=len(missed["draft"]), framed_new=len(missed["framed"]),
                overlap=len(missed["draft"] & missed["framed"]),
                union=len(missed["draft"] | missed["framed"]))


if __name__ == "__main__":
    reference, contrast = expected(public_logs())
    print(json.dumps(dict(**verify(recorded(),reference),contrast_correct_by_model=contrast)))
