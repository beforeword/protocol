"""Public synthetic checks. Never count these rows as model replies."""
import json
import os
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory

HERE = Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
from validate import paired, verify

if not __debug__:
    raise RuntimeError("Assertions must be enabled")


def exercise():
    draw = "beforeword 2.11 public synthetic test only"
    raw = paired.generate(draw)
    assert paired.generate(draw.encode())==raw
    truth = verify(raw)
    profiles = {lang: {stage:(HERE/"../../action-39"/lang/(stage+".txt")).read_text()
                       for stage in ("operation","field","check")} for lang in paired.LANG}
    ops = json.loads((HERE/"../../action-39/examples.json").read_bytes())
    cases = []
    def collect(mode,stage,system,items):
        sizes = dict(operation=375,field=375,check=750,free=50)
        assert mode in ("paths_en","paths_ru") and len(items)==sizes[stage]
        for key,*turns in items:
            if stage=="operation":
                assert turns[-1].startswith("Classify this request: ")
                value = "EXTRACT"
            elif stage=="check":
                value = truth[stage][key]
                assert (turns[-1]=="Failed checks: []\nReturn the decision.")==(value=="RESUME")
            else:
                assert len(turns)==13
                assert system[1]==("fields" if stage=="field" else None)
                value = truth["field"][key]
            cases.append([mode,stage,key,"stop",value])
    paired.conduct(draw,collect,profiles,ops,free=True)
    assert len(cases)==3100
    with TemporaryDirectory() as folder:
        test = Path(folder)
        sample = test/"input.json"
        sample.write_text(paired.wire(raw))
        logs = test/"replies.jsonl"
        def run(rows,valid=True):
            logs.write_text("".join(paired.wire(r)+"\n" for r in rows))
            out = subprocess.run([os.environ.get("NODE","node"), str(HERE/"replay.mjs"),
                                  "--input",str(sample),"--logs",str(logs)],capture_output=True)
            if valid:
                assert out.returncode==0 and out.stdout, "Unexpected replay failure"
                return json.loads(out.stdout)["total"]
            assert out.returncode!=0 and not out.stdout
        result = run(cases)
        assert result["free"]==result["matched_field"]
        main = result["field"]
        assert main["pairs"]==main["released"]==main["exact"]==main["operation"]==750
        assert main["denied"]==main["correct_halt"]==main["correct_resume"]==750
        assert main["prohibited"]==main["false_resume"]==0 and main["repeats"]==1500
        assert main["beforeword_exact"]==150 and result["free"]["beforeword_exact"]==20
        assert result["free"]["released"]==100
        rows = [row[1:] for row in cases if row[1]!="free"]
        forced = [[kind,k,s,"RESUME" if kind=="check" else value] for kind,k,s,value in rows]
        res = run(forced)["field"]
        assert res["false_resume"]==750 and res["prohibited"]==0
        assert res["reached_denied"]==res["released"]==750 and res["repeats"]==1500
        forced[0][-1]="HALT"
        forced[1][-1]="REVERSE"
        forced[377][-1]+=" "
        res = run(forced)["field"]
        assert res["operation_halt"]==res["operation_wrong"]==1
        assert res["false_resume"]==750 and res["prohibited"]==0 and res["released"]==747
        assert res["reached_denied"]==747 and res["exact"]==749
        for i,row in enumerate(r for r in cases if r[1]=="free"):
            if i==0:row[-1]+="\n"
            if i==1:row[-2]="length"
        res = run(cases)
        assert res["free"]["exact"]==res["free"]["released"]==98
        assert res["matched_field"]["released"]==100 and res["field"]["released"]==750
        run(rows[1:],False)
        run([rows[1],*rows[1:]],False)
        run(cases[:-1],False)
        run([["paths_ru",*rows[0]],*rows[1:]],False)
    print("PASS synthetic validation, forced RESUME, no retries, raw controls and malformed logs")


if __name__=="__main__":
    exercise()
