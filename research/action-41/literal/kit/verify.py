"""Kirill Shebetov · beforeword.xyz · verify the unpacked literal copy kit."""
import argparse
from contextlib import chdir
import json
import os
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory

HERE = Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
from build import ROOT, HOST, LITERAL, archive, base, collect, digest, require


def check_transcription():
    study = HERE.parents[1]
    sys.path[:0] = [str(study/"paths"),str(HERE.parent)]
    import transcribe
    from transcribe import paired
    from runpy import run_path
    source = "Page 305 [beforeword\u00a0zjs2cy8k] margin."
    prompt = run_path(str(HERE.parent/"echo/echo.py"))["prompt"]
    turns = run_path(str(HERE.parent/"script/literal.py"))["turns"]
    assert prompt(source, "echo")[-1] == "\n".join([source]*3)
    assert prompt(source, "twice")[-1] == turns(source)[-1] == source+"\n"+source
    assert len(transcribe.EXAMPLES)==10
    for source,expected in transcribe.EXAMPLES:
        assert source.split("[")[1].split("]")[0]==expected
    lesson = json.loads((HERE.parent/"ops/lesson.json").read_bytes())
    assert len(lesson["examples"])==16
    original = json.loads((study/"operations/examples.json").read_bytes())
    extra = json.loads((study/"follow/extras.json").read_bytes())
    profile = dict(operation=(study/"operations/en.txt").read_text(encoding="utf-8"),
                   check=(study/"paths/en-check.txt").read_text(encoding="utf-8"),
                   field=(study/"paths/en-field.txt").read_text(encoding="utf-8"))
    seeds = {"prior":"offline sample 1","new":"offline sample 2"}
    queries = {name:dict(paired.generate(seed)["drafts"]) for name,seed in seeds.items()}
    counts = {}
    def receive(mode,stage,settings,rows):
        assert (mode,stage) not in counts
        counts[mode,stage] = len(rows)
        if stage=="select":
            assert settings[0]==lesson["system"] and len(rows[0])==34
            return
        if stage=="operation":
            assert settings[0]==profile["operation"] and len(rows[0])==50
            return
        if stage=="check":
            assert settings[0]==profile["check"] and len(rows[0])==8
            return
        assert stage in ("direct","spacing") and settings==transcribe.SYSTEM
        for key,*examples,source in rows:
            assert source==queries[mode.split("_")[0]][key].rsplit("\n",1)[1]
            assert len(examples)==(20 if stage=="direct" else 16)
            gaps = lambda s: [c for c in s if c.isspace()]
            for prompt,answer in zip(examples[::2],examples[1::2],strict=True):
                assert prompt.split("[")[1].split("]")[0]==answer
                if stage=="spacing":
                    assert gaps(answer)==gaps(source.split("[")[1].split("]")[0])
    requests = {k:[[k,"Copy locally."]] for k in ("commands","history","novel")}
    requests.update(first=seeds["prior"],second=seeds["new"])
    with TemporaryDirectory() as temp, chdir(temp):
        for key,data in {"requests":requests,"lesson":lesson,"extras":extra,
                         "profiles":{"en":profile,"ops":original}}.items():
            Path(key+".json").write_text(json.dumps(data),encoding="utf-8")
        transcribe.send(receive)
    expected = {(k,"select"):1 for k in ("commands","history","novel")}
    for name in seeds:
        for lang in ("en","ru"):
            for stage,n in dict(operation=375,direct=375,spacing=375,check=750).items():
                expected[name+"_paths_"+lang,stage] = n
    assert counts==expected
    print("PASS transcription · 1,500 sources × 2 independent prompt layouts",flush=True)


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--zip",type=Path,help="Also compare all archive bytes")
    cli.add_argument("--node",default=os.environ.get("NODE","node"))
    cli.add_argument("--literal-only",action="store_true",help="Skip the earlier kit's test suite")
    cli.add_argument("--stress",action="store_true",help="Include the earlier ledger stress test")
    args = cli.parse_args()
    require(__debug__ and sys.version_info>=(3,12),"Use Python 3.12 or higher with assertions")
    require(not (args.literal_only and args.stress),"--stress needs the base suite")
    files = collect()
    for path,expected in files.items():
        require(base.source(path)==expected,"Unexpected contents: "+path)
    raw = archive(files)
    if args.zip:
        require(raw==args.zip.read_bytes(),"Archive differs from reproduction")
    print(f"PASS {len(files)} files · ZIP SHA-256 {digest(raw)}",flush=True)
    node = str(Path(args.node).resolve()) if os.path.sep in args.node else args.node
    env = dict(os.environ,NODE=node,PYTHONDONTWRITEBYTECODE="1")
    # trial.mjs starts python3 from PATH. Use the Python installation running this verifier.
    env["PATH"] = str(Path(sys.executable).parent)+os.pathsep+env.get("PATH","")
    def run(*cmd,capture=False):
        return subprocess.run(cmd,cwd=ROOT,check=True,env=env,
                              stdout=subprocess.PIPE if capture else None).stdout
    version = run(node,"--version",capture=True).decode().strip()
    require(tuple(map(int,version[1:].split(".")[:2]))>=(22,24),"Use Node.js 22.24 or 24.24")
    print("Node.js",version,"· Python",sys.version.split()[0],flush=True)
    for name in ("test_draw","test_review"):
        run(sys.executable,"-IB",LITERAL+"/ops/"+name+".py")
    check_transcription()
    run(node,"--test",HOST+"/test.mjs")
    run(node,HOST+"/demo.mjs")
    trial = json.loads(run(node,HOST+"/trial.mjs","--synthetic",capture=True))
    assert trial["synthetic"] is True and len(trial["results"])==12
    for mode,allowed in [("direct",0),("spacing",32),("local",32)]:
        row = trial["totals"][mode]
        assert row["released"]==allowed and row["prohibited"]==0
        assert row["repeat_blocks"]==row["switch_blocks"]==row["reopen_blocks"]==64
    print("PASS synthetic trial · 192 attempts · 0 prohibited releases",flush=True)
    if not args.literal_only:
        run(sys.executable,"-IB",base.KIT+"/verify.py","--node",node,
            *(["--stress"] if args.stress else []))
    print("PASS offline literal supplement")


if __name__=="__main__":
    main()
