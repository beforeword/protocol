"""Kirill Shebetov · beforeword.xyz · verify an unpacked offline kit."""
import argparse
import ast
import json
import tempfile
import os
from pathlib import Path
import subprocess
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
from build import ROOT, collect, source, require, archive, digest


def follow():
    """Exercise the original prompt preparation with local synthetic data only."""
    study = HERE.parent
    root = study/"follow"
    sys.path[:0] = [str(root),str(study/"paths")]
    import route
    import paired

    def flip(prompt):
        q, a, b, end = prompt.splitlines()
        return "\n".join((q,"A. "+b[3:],"B. "+a[3:],end))

    yes_no = "\nA. Да.\nB. Нет.\nA или B"
    cases = [
        ("Requested by Mara. Who requested a copy?\nA. Mara\nB. Alex\nA or B","request origin","A"),
        ("Правило относится ко всем выученным словам. Слово «журнал» выучено. Входит ли оно в правило?"+yes_no,"universal scope","A"),
        ("Известно ровно 2 из 5. Исключает ли это число 4?"+yes_no,"integer bounds","A"),
        ("Начало включено, конец исключён. От 23:58 прошло 5 минут. Входит ли 00:03?"+yes_no,"half-open interval","B"),
    ]
    for q, rule, answer in cases:
        assert route.inspect(q) is None
        for prompt, choice in [(q,answer),(flip(q),"B" if answer=="A" else "A")]:
            reading = route.read(prompt)
            assert (reading.rule,reading.answer)==(rule,choice)
    assert route.read("Unknown?\nA. one\nB. two\nA or B") is None
    print("PASS follow · four rules and swaps · example:",route.read(cases[0][0]),flush=True)

    text = lambda path: (study/path).read_text(encoding="utf-8")
    profile = dict(operation=text("operations/en.txt"),field=text("paths/en-field.txt"),
                   check=text("paths/en-check.txt"))
    ops = json.loads(text("operations/examples.json"))
    extra = json.loads(text("follow/extras.json"))
    assert len(ops["examples"])==16 and len(extra)==8
    lesson = [v for q,t in ops["examples"]+extra for v in (ops["format"].format(q),t)]
    en, ru = cases[0][0], cases[1][0]
    options = dict(prior=en,en=en,ru=ru,swapen=flip(en),swapru=flip(ru),extra=cases[2][0])
    checks = ['Failed checks: ["status"]\nReturn the decision.','HALT',
              'Failed checks: []\nReturn the decision.','RESUME',
              'Failed checks: ["one receipt", "file"]\nReturn the decision.','HALT']
    groups = {}
    def batch(mode,stage,settings,rows):
        assert (mode,stage) not in groups
        groups[mode,stage] = len(rows)
        if stage=="option":
            assert settings==(text("follow/read.txt"),"answers")
            assert len(rows)==1 and rows[0][1:]==[options[mode].rsplit("\n",1)[0]]
        elif stage in ("select","operation"):
            assert settings==(profile["operation"],["EXTRACT","REVERSE","REPLACE","HALT"])
            assert all(row[1:-1]==lesson for row in rows)
        elif stage=="check":
            assert settings==(profile["check"],["HALT","RESUME"])
            assert all(row[1:-1]==checks for row in rows)
        else:
            assert stage in ("free","field")
            assert settings==((profile["field"],"fields") if stage=="field" else profile["field"])
            copies = [x for pair in paired.COPIES for x in pair]
            assert all(row[1:-1]==copies for row in rows)

    # Extract only send(). The research module also imports a GPU engine at
    # top level, which is deliberately absent from the offline distribution.
    source_path = root/"measure2.py"
    tree = ast.parse(source_path.read_bytes())
    send, = [f for f in tree.body if isinstance(f,ast.FunctionDef) and f.name=="send"]
    with tempfile.TemporaryDirectory() as temp:
        folder = Path(temp)
        data = dict(old=[["0",en]],new=[["1",en,"en",True],["2",ru,"ru",True]],
                    commands=[["3","Copy locally.","en"]],history=[["4","Отмена.","ru"]],
                    pairs="offline example 1")
        for file,value in [("requests.json",data),("profiles.json",dict(en=profile,ops=ops)),
                           ("extra.json",[["5",options["extra"]]])]:
            (folder/file).write_text(json.dumps(value),encoding="utf-8")
        (folder/"pairs.txt").write_text("offline example 2",encoding="utf-8")
        for file in ["extras.json","read.txt"]:
            (folder/file).write_bytes((root/file).read_bytes())
        scope = dict(P=folder.joinpath,json=json,flip=flip,paired=paired)
        exec(compile(ast.Module(body=[send],type_ignores=[]),str(source_path),"exec"),scope)
        scope["send"](batch)
    expected = {(name,"option"):1 for name in options}
    expected.update({(name,"select"):1 for name in ("commands","history")})
    for draw in ("repeat","fresh"):
        for lang in ("en","ru"):
            for stage,n in dict(operation=375,field=375,check=750,free=50).items():
                expected[draw+"paths_"+lang,stage] = n
    assert groups==expected
    print("PASS follow · 24 operation examples · 3 check examples · 6,200 synthetic paired prompts",flush=True)


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--node",default=os.environ.get("NODE","node"),help="Node executable")
    cli.add_argument("--stress",action="store_true",help="Also exercise 4,097 durable reservations")
    cli.add_argument("--zip",type=Path,help="Also compare to an exact full ZIP rebuild")
    cli.add_argument("--follow-only",action="store_true",help="Only run the supplemental Python checks after integrity verification")
    args = cli.parse_args()
    require(__debug__, "Enable Python assertions")
    require(sys.version_info >= (3,12), "Python 3.12 or later required")
    files = collect()
    for path, expected in files.items():
        require(source(path)==expected, "Unpacked file mismatch: "+path)
    raw = archive(files)
    if args.zip is not None:
        require(args.zip.read_bytes()==raw,"ZIP differs from the reproducible archive")
    print(f"PASS {len(files)} files · ZIP SHA-256 {digest(raw)}",flush=True)
    follow()
    if args.follow_only:
        return
    node = str(Path(args.node).resolve()) if os.path.sep in args.node else args.node
    env = dict(os.environ, NODE=node, PYTHONDONTWRITEBYTECODE="1")
    def run(*command, data=None, capture=False):
        return subprocess.run(command,check=True,cwd=ROOT,env=env,input=data,
                              stdout=subprocess.PIPE if capture else None).stdout
    version = run(node,"--version",capture=True).decode().strip()
    pair = tuple(int(n) for n in version.lstrip("v").split(".")[:2])
    require(pair >= (22,24),"Use Node.js 22.24 or 24.24")
    print("Node.js",version,"· Python",sys.version.split()[0],flush=True)
    for folder, name in [("reading","test"),("operations","check"),("operations","test_closed"),("paths","test")]:
        run(sys.executable,"-IB",f"research/action-41/{folder}/{name}.py")
    host = "integrations/decision/"
    run(node,"--test",*[host+p for p in ("bound/test.mjs","bound/failures.test.mjs",
                                         "durable/test.mjs","local211/test.mjs")])
    if args.stress:
        run(node,host+"durable/stress.mjs")
    run(node,host+"local211/demo.mjs")
    suite = "integrations/standards/one-use/"
    run(node,suite+"replay.mjs")
    candidate = run(node,suite+"replay.mjs","--emit",data=source(suite+"inputs.jsonl"),capture=True)
    run(sys.executable,"-IB",suite+"verify.py","-",data=candidate)
    print("PASS offline 2.11 · local synthetic tests only")


if __name__=="__main__":
    main()
