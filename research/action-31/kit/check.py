"""Kirill Shebetov · offline checks for the public extraction archive."""
import argparse
from hashlib import sha256
import json
import os
from pathlib import Path
import subprocess
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
NEW = ROOT / "research/action-31"
OLD = ROOT / "research/action-30"


def require(ok, message):
    if not ok:
        raise ValueError(message)


def integrity():
    names = set()
    for line in (ROOT / "SHA256SUMS").read_text(encoding="utf-8").splitlines():
        digest, name = line.split("  ", 1)
        path = ROOT / name
        require(name not in names and path.resolve().is_relative_to(ROOT) and not path.is_symlink(), name)
        require(sha256(path.read_bytes()).hexdigest() == digest, "Changed file " + name)
        names.add(name)
    lock = json.loads((NEW / "lock.json").read_bytes())
    for name in ("candidate-en.txt", "measure.py"):
        require(sha256((NEW/name).read_bytes()).hexdigest() == lock["inference"][name], name)
    for name in ("integrations/wasm/beforeword.wasm", "integrations/wasm/bridge.mjs",
                 "integrations/host-extract/index.mjs", "research/action-31/plan.md",
                 "research/action-31/design.md", "research/action-31/local.mjs"):
        require(sha256((ROOT/name).read_bytes()).hexdigest() == lock["protocol"][name], name)
    for label, name in (("previous.json","prompts.json"),("models.json","models.json")):
        require(sha256((OLD/name).read_bytes()).hexdigest() == lock["inference"][label], name)
    preview = "research/action-31/summary.json" not in names
    require(preview == ("PREVIEW.txt" in names), "Summary or preview marker missing")
    print(f"PASS {len(names)} archive digests and included study commitments", flush=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--hashes-only", action="store_true")
    parser.add_argument("--wasmtime", action="store_true", help="also check the optional Python assembly adapter")
    args = parser.parse_args()
    integrity()
    if args.hashes_only:
        return
    env = {key: value for key, value in os.environ.items()
           if key not in ("NODE_PATH","NODE_OPTIONS","PYTHONPATH","PYTHONHOME")}
    py = [sys.executable, "-IB"]
    require(sys.version_info >= (3,11), "Python 3.11+ required")
    major = subprocess.check_output(["node","-p","process.versions.node.split('.')[0]"],env=env)
    require(int(major) >= 22, "Node.js 22+ required")
    commands = [["node", "--test", "integrations/host-extract/test.mjs"],
                ["node", "integrations/wasm/test.mjs"],
                [*py, "research/action-31/audit/audit.py", "--check"],
                [*py, "research/action-31/audit/test.py"]]
    if args.wasmtime:
        commands.extend([[*py, "core/reading/test_durable.py"],
                         [*py, "integrations/wasm/test_host.py"],
                         [*py, "integrations/host-extract/test_python.py"]])
    for cmd in commands:
        subprocess.run(cmd, cwd=ROOT, env=env, check=True, timeout=300)
    integrity()
    print("PASS offline public audit and selected implementation checks")


if __name__ == "__main__":
    main()
