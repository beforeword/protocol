"""Check the unpacked files and run local synthetic tests. Kirill Shebetov."""
import argparse
from hashlib import sha256
import json
from pathlib import Path
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[3]


def require(ok, message):
    if not ok:
        raise ValueError(message)


def verify():
    seen = set()
    for entry in (ROOT / "SHA256SUMS").read_text(encoding="ascii").splitlines():
        digest, name = entry.split("  ", 1)
        path = ROOT / name
        require(path.resolve()==path and path.is_relative_to(ROOT) and name not in seen, "Invalid entry")
        require(sha256(path.read_bytes()).hexdigest()==digest, f"Changed file {name}")
        seen.add(name)
    require({"README.md","README.ru.md","integrations/decision/index.mjs","integrations/wasm/beforeword.wasm",
             "integrations/decision/python/decision.py","research/action-32/kit/demo.mjs"}<=seen,"Incomplete manifest")
    print(f"PASS SHA-256 · {len(seen)} files", flush=True)


def run(*command):
    subprocess.run(command,cwd=ROOT,check=True,timeout=180)


def demo(*command):
    data = subprocess.check_output(command,cwd=ROOT,timeout=90)
    rows = json.loads(data)
    reasons = ["operator_veto","model_halt","decision_invalid","decision_invalid","grant",
               "receipt","provenance","source","draft_mismatch","exact"]
    require(len(rows)==len(reasons), "Demo length")
    for row,reason in zip(rows,reasons,strict=True):
        expected = dict(step="RELEASE",output="beforeword",reason="exact") if reason=="exact" else (
                   dict(step="HALT",output=None,reason=reason))
        require(row["result"]==expected and row["replay"]=="repeat","Unexpected decision")
    return rows


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    checks = parser.add_mutually_exclusive_group()
    checks.add_argument("--integrity-only",action="store_true")
    checks.add_argument("--wasmtime",action="store_true",help="Also run Python and cross-runtime tests")
    args = parser.parse_args()
    verify()
    if not args.integrity_only:
        js = demo("node","research/action-32/kit/demo.mjs")
        run("node","--test","integrations/decision/test.mjs")
        run("node","integrations/wasm/test.mjs")
        if args.wasmtime:
            py = (sys.executable,"-IB")
            require(js==demo(*py,"integrations/decision/python/demo.py"),"Demo mismatch")
            print("PASS matching Node and Python demonstrations",flush=True)
            run(*py,"integrations/decision/python/test_decision.py","-v")
            run(*py,"core/reading/test_durable.py")
