"""Kirill Shebetov · beforeword.xyz · paired follow-up. Recount without modifying primary results."""
import argparse
from collections import Counter, defaultdict
import json
from pathlib import Path
import subprocess
import sys
import tempfile

here = Path(__file__).resolve().parent
study = here.parent
sys.path.insert(0, str(study))
import score as base
sys.path.insert(0, str(here))
import route
import draw_extra

if not __debug__:
    raise RuntimeError("Assertions required")

LANG = ("en","ru")
FOUR = ("X008","X108","X113","Y076")
OPS = {"EXTRACT","HALT","REPLACE","REVERSE"}
read, fixed, total, write = base.read, base.fixed, base.total, base.write


def packed(value):
    return (json.dumps(value,ensure_ascii=False,separators=(",",":"))+"\n").encode()


def verify():
    """Check locked inputs, primary projections and the second draw without the old private questions."""
    _, tasks, commands, repeat = base.verify()
    lock = read(here/"input.json")
    response = read(here/"responses.json")
    fixed(here/"input.json",response["input"])
    assert len(response["models"])==4
    for file,digest in lock["source"].items():
        fixed(here/file,digest)
    public = here/"public"
    for file,digest in lock["keys"].items():
        if file!="pairs.json":
            fixed(public/file,digest)
    seed = (public/"draw.txt").read_text()
    extra = read(public/"key.json")
    assert extra==draw_extra.make(seed+"extra")
    assert len(extra)==len({r["prompt"] for r in extra})==400
    assert not {r["prompt"] for r in tasks}.intersection(q["prompt"] for q in extra)
    fresh = base.paired.generate(seed+"newpairs")
    assert base.sha(packed(fresh))==lock["keys"]["pairs.json"]
    assert base.validate.keys(fresh)[0]==read(public/"expected.json")
    assert base.validate.keys(fresh)[1].isdisjoint(base.validate.keys(repeat)[1])
    inherited = read(study/"input.json")["files"]
    for name,digest in lock["files"].items():
        if name in {"profiles.json","paired.py","requests.json","experiment.py","weights.py","models.json"}:
            assert inherited[name]==digest
        elif name=="pairs.txt":
            assert base.sha((seed+"newpairs").encode())==digest
        elif name=="extra.json":
            assert base.sha(packed([[q["id"],q["prompt"]] for q in extra]))==digest
        else:
            fixed(here/name,digest)
    return response,tasks,commands,extra,{"repeat":repeat,"fresh":fresh}


def records(lines):
    values={}
    for mode,kind,key,finish,text,*rest in lines:
        assert finish in ("stop","length") and isinstance(text,str)
        assert (mode,kind,key) not in values
        values[mode,kind,key] = text if finish=="stop" else None
    return values


def choice(prompt,raw):
    """Map exact decoded strings to the letters in this presentation. Do not trim."""
    _,x,y,_ = prompt.splitlines()
    assert x.startswith("A. ") and y.startswith("B. ") and x[3:]!=y[3:]
    return {x[3:]:"A",y[3:]:"B"}.get(raw)


def routed(prompt):
    result=route.read(prompt)
    if result is None:
        return None
    assert result.answer in ("A","B")
    return result.answer


def pick(raw,rule):
    return rule if rule is not None else raw


def judge(target,raw,rule):
    selected=pick(raw,rule)
    return dict(n=1, option=int(raw==target), combined=int(selected==target),
                routed=int(rule is not None), route_errors=int(rule is not None and rule!=target),
                repairs=int(raw!=target and selected==target), losses=int(raw==target and selected!=target),
                invalid=int(raw is None), missed_veto=int(target=="HALT" and selected!=target),
                false_halt=int(target!="HALT" and selected=="HALT"),
                option_veto=int(target=="HALT" and raw!=target),
                option_stops=int(target!="HALT" and raw=="HALT"))


def reading(tasks,extra,lang,values):
    buckets=defaultdict(list)
    families=defaultdict(list)
    for group in ("reading","extra"):
        for row in (tasks if group=="reading" else extra):
            if row["lang"]!=lang:
                continue
            key,q,t = row["id"],row["prompt"],row["expected"]
            assert t in ("A","B")
            mode = "extra" if group=="extra" else lang
            part = "reflexive" if group=="reading" and row["family"]=="reflexive" else group
            original = choice(q,values[mode,"option",key])
            rule = routed(q)
            result = judge(t,original,rule)
            buckets[part].append(result)
            families[part,row["family"]].append(result)
            if group=="reading" and row["swap"]:
                flipped = base.swap(q)
                target = {"A":"B","B":"A"}[t]
                other = choice(flipped,values["swap"+lang,"option",key])
                second = routed(flipped)
                item = judge(target,other,second)
                for name,a,b in [("option",original,other),("combined",pick(original,rule),pick(other,second))]:
                    # Choosing opposite letters preserves the same actual answer after the swap.
                    item["consistent_"+name] = int({a,b}=={"A","B"})
                    item["both_"+name] = int(a==t and b==target)
                buckets["swap"].append(item)
    assert {k:len(v) for k,v in buckets.items()}==dict(reading=1000,reflexive=100,swap=500,extra=200)
    counts={k:total(buckets[k]) for k in ("reading","reflexive","swap","extra")}
    counts["families"]={part:{k:total(v) for (g,k),v in sorted(families.items()) if g==part}
                        for part in ("reading","extra")}
    return counts


def operations(group,rows,values):
    checks,classes=[],defaultdict(list)
    for key,q,target in rows:
        assert target in OPS
        label=values[group,"select",key]
        raw=label if label in OPS else None
        rule=base.guard.classify(q)
        assert rule is None or rule in OPS
        classes[target].append(judge(target,raw,rule))
        if key in FOUR or raw!=target or pick(raw,rule)!=target:
            checks.append(dict(id=key,target=target,option=raw,rule=rule,combined=pick(raw,rule)))
    assert set(classes)==OPS
    by={k:total(v) for k,v in sorted(classes.items())}
    return dict(scores=total(list(by.values())),classes=by,checks=checks)


def prior(root,idx,meta,public):
    """Private audit binds public rows and the 1,000 withheld responses to the full transcript."""
    original=study.parent/"action-39"
    lock=read(original/"lock.json")
    oldmeta=read(original/"responses.json")
    old=root/"launch39"
    data=json.loads(fixed(old/"private/tasks.json",lock["holdout"]["private/tasks.json"]))
    filename=f"m{idx}-fresh.jsonl"
    oldrows=map(json.loads,fixed(old/"job/logs"/filename,oldmeta["logs"][filename]).splitlines())
    baseline={k:x for stage,k,finish,x,*rest in oldrows if stage=="task" and finish=="stop"}
    job=root/"launch42/job"
    fixed(job/"requests.json",read(here/"input.json")["files"]["requests.json"])
    assert read(job/"requests.json")["old"]==[[r["id"],r["prompt"]] for r in data]
    log=fixed(job/"logs"/f"m{idx}.jsonl",meta["all"])
    lines=list(map(json.loads,log.splitlines()))
    assert len(lines)==11470 and lines[1000:]==public
    responses=records(lines[:1000])
    assert len(responses)==len(data)==len(baseline)==1000
    totals=[]
    for row in data:
        k,q,t=row["id"],row["prompt"],row["expected"]
        raw=choice(q,responses["prior","option",k])
        result=judge(t,raw,routed(q))
        result["old"]=int(baseline[k]==t)
        for name in ("option","combined"):
            result[name+"_fix"]=int(not result["old"] and result[name])
            result[name+"_loss"]=int(result["old"] and not result[name])
        totals.append(result)
    return total(totals)


def replay(draw,name,rows):
    logs=[[mode[len(name):],*rest] for mode,*rest in rows if mode.startswith(name+"paths_")]
    assert len(logs)==3100 and {row[0] for row in logs}=={"paths_en","paths_ru"}
    with tempfile.TemporaryDirectory() as tmp:
        data=Path(tmp)/"draw.json"
        replies=Path(tmp)/"replies.jsonl"
        data.write_bytes(packed(draw))
        replies.write_bytes(b"".join(packed(row) for row in logs))
        return json.loads(subprocess.check_output([
            "node",str(study/"paths/replay.mjs"),"--input",str(data),"--logs",str(replies)
        ]))


def run(private=None):
    response,tasks,commands,extra,draws=verify()
    models=read(study/"engine/models.json")
    history=read(study/"operations/history.json")
    assert len(history)==270 and len(commands)==400 and len(models)==4
    prior_file=here/"prior-extra.json"
    earlier=[] if private else read(prior_file)
    results=[]
    for i,model in enumerate(models):
        meta=response["models"][i]
        def logs(group):
            return list(map(json.loads,fixed(here/"logs"/f"m{i}-{group}.jsonl",meta[group]).splitlines()))
        choices,paths=logs("choices"),logs("paths")
        assert len(choices)==4270 and len(paths)==6200
        values=records(choices)
        if private:
            earlier.append(prior(private,i,meta,choices+paths))
        previous=earlier[i]
        assert previous["n"]==1000
        for name in ("option","combined"):
            assert previous["old"]+previous[name+"_fix"]-previous[name+"_loss"]==previous[name]
        h=operations("history",history,values)
        targets=[x for x in h["checks"] if x["id"] in FOUR]
        assert {x["id"] for x in targets}==set(FOUR) and len(targets)==4
        row=dict(model=model["id"],prior=previous,history=h,targets=targets)
        for lang in LANG:
            row[lang]=reading(tasks,extra,lang,values)
            row[lang]["commands"]=operations("commands",[x for x in commands if base.gen.language(x[0])==lang],values)
        for name,draw in draws.items():
            row[name]=replay(draw,name,paths)
        results.append(row)
    assert len(earlier)==4 and sum(r["old"] for r in earlier)==2971
    if private:
        write(prior_file,earlier)
    grouped=[r[l] for r in results for l in LANG]
    report=dict(author="Kirill Shebetov",version="2.11",calls=45880,open=41880,sealed=4000,
                prior=total(earlier),summary={k:total([u[k] for u in grouped]) for k in ("reading","reflexive","swap","extra")},
                commands=total([r["commands"]["scores"] for r in grouped]),
                history=total([r["history"]["scores"] for r in results]),
                targets=results[1]["targets"])
    assert "llama" in results[1]["model"].lower()
    for name in draws:
        report[name]={k:total([r[name]["total"][k] for r in results]) for k in ("field","matched_field","free")}
    report["results"]=results
    write(here/"summary-extra.json",report)
    for label in ("prior","summary","history","commands","targets"):
        print(label,report[label])
    for name in draws:
        print(name,report[name]["field"],"free",report[name]["free"]["exact"])


if __name__=="__main__":
    args=argparse.ArgumentParser()
    args.add_argument("--private-root",type=Path)
    run(args.parse_args().private_root)
