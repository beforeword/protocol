"""Kirill Shebetov · beforeword.xyz · check the unpacked Beforeword 2.12 kit."""
import argparse
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
from tempfile import TemporaryDirectory

sys.path.insert(0, str(Path(__file__).resolve().parent))
from build import HOST, LAB, ROOT, STUDY, archive, collect, digest, require, source


def check_replay(run, node):
    # Two alternative histories and four independent proposals. An older
    # receipt with a single changed character outside the selection is stale.
    rows = []
    request = dict(run="exercise", file="note", revision="1")
    text = "Page [beforeword\u00a0zе7] left."
    for index, saved in enumerate((text+"!", text)):
        receipt = dict(**request, source=saved, status="ok", coverage="full")
        rows.append(dict(
            id=f"T{index}", model=["HALT","RESUME","RESUME ",None],
            input=dict(request=request, source=text, userRequest="Copy it locally.", history=[]),
            host=dict(receipts=[receipt], grant="active", used=False)))
    with TemporaryDirectory() as folder:
        src = Path(folder)/"input.json"
        dest = Path(folder)/"output.json"
        src.write_text(json.dumps(rows),encoding="utf-8")
        run(node, STUDY+"/replay.mjs", str(src), str(dest))
        actual = json.loads(dest.read_bytes())
    expected = [
        dict(id="T0", step=["HALT"]*4, repeat=[True]*4),
        dict(id="T1", step=["HALT","RELEASE","HALT","HALT"], repeat=[True]*4),
    ]
    require(actual == expected, "One-use replay mismatch")
    print("PASS synthetic replay · 8 decisions · 1 release · 8 immediate and 8 reopened refusals",
          flush=True)


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--zip",type=Path,help="Also regenerate the ZIP and compare every byte")
    cli.add_argument("--node",default=os.environ.get("NODE","node"),help="Path to Node.js")
    cli.add_argument("--python-wasm",action="store_true",
                     help="Also run Python/Node parity using an installed wasmtime package")
    args = cli.parse_args()
    require(__debug__ and sys.version_info >= (3,12), "Use Python 3.12+ with assertions enabled")

    # Check the complete allowlist, including generated files and their manifest,
    # before calling the test programs. The manifest is a consistency check.
    files = collect()
    for key, data in files.items():
        require(source(key) == data, "Unexpected file content: "+key)
    raw = archive(files)
    if args.zip:
        require(args.zip.is_file() and args.zip.read_bytes() == raw, "ZIP reproduction mismatch")
    print(f"PASS {len(files)} files · ZIP SHA-256 {digest(raw)}",flush=True)

    binary = shutil.which(args.node)
    require(binary, "Node.js executable unavailable")
    node = str(Path(binary).absolute())
    env = dict(os.environ, PYTHONDONTWRITEBYTECODE="1", HF_HUB_OFFLINE="1", HF_DATASETS_OFFLINE="1")
    env["PATH"] = os.path.dirname(node)+os.pathsep+env.get("PATH","")
    # The bridge starts 'node' by name for its read-only MCP check.
    default = shutil.which("node",path=env["PATH"])
    require(default and os.path.samefile(default,node), "Use a Node executable named node")

    def run(*command, capture=False):
        return subprocess.run(command,cwd=ROOT,env=env,check=True,timeout=240,
                              stdout=subprocess.PIPE if capture else None).stdout

    version = run(node,"--version",capture=True).decode().strip()
    require(tuple(map(int,version[1:].split(".")[:2])) >= (22,24), "Use Node.js 22.24 or 24.24")
    print("Node.js",version,"· Python",sys.version.split()[0],flush=True)
    run(sys.executable,"-IB",STUDY+"/operations/test_selection.py")
    run(sys.executable,"-IB",LAB+"/test_bridge.py")
    print("PASS operation controls · copy evaluator · read-only stdio MCP",flush=True)
    run(node,"integrations/wasm/test.mjs","--interop")
    if args.python_wasm:
        run(sys.executable,"-IB",HOST+"/literal212/parity.py","--node",node)

    suites = ["literal212/test","literal211/test","durable/test",
              "bound/test","operation/test","operation/test_scope"]
    run(node,"--test",*(HOST+"/"+name+".mjs" for name in suites))
    run(node,HOST+"/literal212/demo.mjs")
    check_replay(run,node)
    print("PASS Beforeword 2.12 · local checks only · no model calls or external delivery")


if __name__ == "__main__":
    main()
