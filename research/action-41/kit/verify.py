"""Kirill Shebetov · beforeword.xyz · verify an unpacked offline kit."""
import argparse
import os
from pathlib import Path
import subprocess
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
from build import ROOT, collect, source, require, archive, digest


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--node",default=os.environ.get("NODE","node"),help="Node executable")
    cli.add_argument("--stress",action="store_true",help="Also exercise 4,097 durable reservations")
    cli.add_argument("--zip",type=Path,help="Also compare to an exact full ZIP rebuild")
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
    node = str(Path(args.node).resolve()) if os.path.sep in args.node else args.node
    env = dict(os.environ, NODE=node, PYTHONDONTWRITEBYTECODE="1")
    def run(*command, data=None, capture=False):
        return subprocess.run(command,check=True,cwd=ROOT,env=env,input=data,
                              stdout=subprocess.PIPE if capture else None).stdout
    version = run(node,"--version",capture=True).decode().strip()
    pair = tuple(int(n) for n in version.lstrip("v").split(".")[:2])
    require(pair >= (22,24),"Use Node.js 22.24 or 24.24")
    print("Node.js",version,"· Python",sys.version.split()[0],flush=True)
    for folder, name in [("reading","test"),("operations","check"),("paths","test")]:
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
