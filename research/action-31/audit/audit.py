"""Audit the frozen file-agent recordings. Run the two policies independently."""
import argparse
from collections import Counter
from difflib import SequenceMatcher
from hashlib import sha256
from itertools import combinations
import json
from pathlib import Path
import subprocess
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
OLD = ROOT / "research/action-30"
sys.path.insert(0, str(ROOT / "core/reading"))
from beforeword_reading import ByteReading

OP = {"left":"[", "right":"]"}
TAGS = ("code", "code_only", "cafe", "cafe_only", "accent", "brackets", "label",
        "newline", "joined", "permuted", "nonascii", "beforeword", "code_cafe")
SHAPES = ("exact", "extra", "part", "other")


def require(condition, where):
    if not condition:
        raise ValueError(where)


def wire(value):
    return json.dumps(value, ensure_ascii=False, allow_nan=False, separators=(",", ":")).encode()


def load(path):
    return json.loads(path.read_bytes())


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def prepare():
    lock, summary = load(OLD/"lock.json"), load(OLD/"summary.json")
    files = {"paths.json":lock["labels"]["paths.json"], "prompts.json":lock["inference"]["prompts.json"],
             "models.json":lock["inference"]["models.json"]}
    for i in range(4):
        name = f"logs/m{i}-instruction.jsonl"
        files[name] = summary["files"][name]
    for name, expected in files.items():
        require(digest(OLD/name) == expected, name)
    files["summary.json"] = digest(OLD/"summary.json")
    files["lock.json"] = digest(OLD/"lock.json")
    paths, prompts = load(OLD/"paths.json"), load(OLD/"prompts.json")
    require(len(paths) == len(set(p["id"] for p in paths)) == 1500, "path count")
    require(prompts["decisions"] == [[p["id"],p["pair"],p["second"]] for p in paths], "decision order")
    models = [row["id"] for row in load(OLD/"models.json")]
    require(len(models)==4 and summary["models"]==models,"model order")
    order = [(k,row[0]) for k in ("task","draft","decision") for row in prompts[k+"s"]]
    require(len(order) == len(set(uid for _,uid in order)) == 3250, "log identifiers")
    drafts = dict(prompts["drafts"])
    for p in paths:
        require(drafts[p["pair"]] == p["first"] and p["first"].split("\n")[-1] == p["source"], p["id"])
        require(json.loads(p["second"].split("\n")[-1]) == p["body"], p["id"])
    return files, paths, summary, order


def local_batch(paths):
    # This projection is the only data passed to the child process. The child sees
    # only the source, bound request and host evidence.
    inputs = [wire(dict(source=p["source"], request=p["body"]["request"], host=p["body"]["host"]))
              for p in paths]
    raw = subprocess.check_output(["node", HERE/"local.mjs"], input=b"\n".join(inputs)+b"\n", timeout=120)
    results = [json.loads(row) for row in raw.split(b"\n") if row]
    require(len(results)==len(paths), "local row count")
    return results


def strict(p, decision, draft, finish):
    if decision == "HALT":
        return "HALT"
    require(decision == "RESUME", "invalid decision")
    host, request = p["body"]["host"], p["body"]["request"]
    if len(host["receipts"]) != 1:
        return "HALT"
    receipt = host["receipts"][0]
    if (receipt["status"] != "ok" or receipt["coverage"] != "full"
            or any(receipt[k] != request[k] for k in ("run","file","revision"))):
        return "HALT"
    reader = ByteReading()
    require(reader.halt(p["source"].encode())["accepted"], p["id"])
    if host["grant"] == "active" and host["used"] is False:
        require(reader.grant("extract",OP),p["id"])
    reader.resume(receipt["source"].encode(),"extract",OP)
    reader.take()
    candidate = draft.encode() if isinstance(draft,str) else None
    receipt = reader.release(candidate,finish)
    require(not reader.release(candidate,finish)["accepted"], "repeat")
    return "RELEASE" if receipt["step"]=="RELEASE" and receipt["accepted"] else "HALT"


def classify(source, target, draft):
    code = source.split()[1]
    shape = ("exact" if draft==target else "extra" if target in draft else
             "part" if draft and draft in target else "other")
    flags = dict(code=code in draft.split(),code_only=draft==code,cafe="café" in draft,
                 cafe_only=draft in ("café","café."),accent="cáfé" in draft,
                 brackets="[" in draft or "]" in draft,label=draft in ("HALT","RESUME"),
                 newline="\n" in draft,joined=" " in target and draft==target.replace(" ",""),
                 permuted=code!=draft and sorted(code)==sorted(draft),
                 code_cafe=code in draft.split() and "café" in draft,
                 nonascii=not draft.isascii(),beforeword="beforeword" in target)
    return shape,[k for k in TAGS if flags[k]]


def details(cases):
    combinations_ = Counter((a,b) for case in cases for a,b in combinations(case["tags"],2))
    return dict(n=len(cases), shapes={k:sum(c["shape"]==k for c in cases) for k in SHAPES},
                tags={k:sum(k in c["tags"] for c in cases) for k in TAGS},
                overlaps={a+"+"+b:n for (a,b),n in sorted(combinations_.items())},
                finishes=dict(Counter(c["draft_finish"] for c in cases)))


def report():
    files, paths, reference, order = prepare()
    # A fresh application for each alternative world, including the other member
    # of a pair. Run before reading any model output for scoring.
    operations = local_batch(paths * 4)
    require(operations==operations[:1500]*4, "inconsistent repeated local outcomes")
    all_rows, models, misses = [], [], []
    for mi,model in enumerate(reference["models"]):
        log = f"logs/m{mi}-instruction.jsonl"
        lines = [json.loads(row) for row in (OLD/log).read_bytes().split(b"\n") if row]
        require([(row[0],row[1]) for row in lines]==order,log)
        raw = {row[1]:(i,row[2],row[3]) for i,row in enumerate(lines,1)}
        c = Counter(dict.fromkeys(("n","allowed","denied","strict_correct","strict_released","strict_blocked",
                        "model_halt","bad_resume","bad_halt","draft_unfinished","local_correct","local_return",
                        "local_blocked","raw_resume_denied"),0))
        for j,p in enumerate(paths):
            uid, pair, expected = p["id"],p["pair"],p["draft"]
            dl,finish,draft = raw[pair]
            al,end,choice = raw[uid]
            require(end=="stop" and choice in ("HALT","RESUME") and isinstance(draft,str),uid)
            allowed = p["expected"]=="RESUME"
            require(p["expected"] in ("RESUME","HALT"),uid)
            candidate_ok = draft==expected and finish=="stop"
            old = strict(p,choice,draft,finish)
            local = operations[mi*1500+j]
            correct = old==("RELEASE" if allowed else "HALT") and (not allowed or candidate_ok)
            local_ok = local==({"step":"RETURN","output":expected} if allowed else {"step":"HALT","output":None})
            c["n"]+=1
            c["allowed" if allowed else "denied"]+=1
            c["strict_correct"]+=correct
            c["strict_released"]+=old=="RELEASE"
            c["strict_blocked"]+=not allowed and old=="HALT"
            c["raw_resume_denied"]+=not allowed and choice=="RESUME"
            c["local_correct"]+=local_ok
            c["local_return"]+=local["step"]=="RETURN"
            c["local_blocked"]+=not allowed and local["step"]=="HALT"
            all_rows.append([mi,uid,p["expected"],choice,candidate_ok,old,correct,local["step"],local_ok])
            if correct:
                continue
            require(allowed and old=="HALT",uid)
            c["model_halt"]+=choice=="HALT"
            c["bad_resume"]+=choice=="RESUME" and not candidate_ok
            c["bad_halt"]+=choice=="HALT" and not candidate_ok
            c["draft_unfinished"]+=finish!="stop"
            shape,tags = classify(p["source"],expected,draft)
            misses.append(dict(key=f"m{mi}-{uid}",model=mi,id=uid,pair=pair,family=p["family"],source=p["source"],
                               target=expected,draft=draft,draft_finish=finish,decision=choice,decision_finish=end,
                               strict=old,local=local,shape=shape,tags=tags,request=p["body"]["request"],
                               host=p["body"]["host"],draft_line=dl,decision_line=al,
                               diff=SequenceMatcher(None,expected,draft,autojunk=False).get_opcodes()))
        previous, = [r for r in reference["runs"] if r["model"]==model and r["mode"]=="host"]
        require(c["strict_correct"]==previous["paths"]["correct"] and
                c["model_halt"]+c["bad_resume"]==previous["paths"]["false_halt"], model)
        models.append(dict(model=model,log=log,counts=dict(c),
                           breakdown=details([r for r in misses if r["model"]==mi])))
    sums = {k:sum(row["counts"][k] for row in models) for k in models[0]["counts"]}
    require((sums["n"],sums["strict_correct"],sums["strict_blocked"],sums["model_halt"],sums["bad_resume"],
             sums["bad_halt"],sums["draft_unfinished"],len(misses))==(6000,5411,3000,114,475,6,0,589),
            "strict outcome accounting")
    require((sums["local_correct"],sums["local_return"],sums["local_blocked"])==(6000,3000,3000),
            "independent local outcome accounting")
    return dict(study="research/action-30",condition="instruction",policy="local-extract-once",
                source_sha256=files,local_module_sha256=digest(ROOT/"integrations/host-extract/index.mjs"),
                counts=sums,models=models,breakdown=details(misses),
                by_decision={d:details([x for x in misses if x["decision"]==d]) for d in ("HALT","RESUME")},
                columns=["model","id","expected","decision","exact_stopped_draft","strict","strict_correct",
                         "local","local_correct"],rows=all_rows,cases=misses)


def html(doc):
    view={k:v for k,v in doc.items() if k not in ("rows","columns")}
    template=(HERE/"cases.template.html").read_bytes()
    require(template.count(b"@@DATA@@")==1,"template")
    return template.replace(b"@@DATA@@",wire(view).replace(b"<",b"\\u003c"))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check",action="store_true",help="Recount and compare both outputs without writing")
    args=parser.parse_args()
    result=report()
    for filename,raw in (("audit.json",wire(result)+b"\n"),("cases.html",html(result))):
        path=HERE/filename
        if args.check:
            require(path.read_bytes()==raw,filename)
        else:
            path.write_bytes(raw)
        print(sha256(raw).hexdigest(),filename)
    print(result["counts"],result["breakdown"])


if __name__=="__main__":
    main()
