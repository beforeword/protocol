"""Extracted kit checks. No model calls, package downloads or provider configuration."""
import argparse
import hashlib
import os
from pathlib import Path
import sqlite3
import subprocess
import sys
import tempfile

ROOT = Path(__file__).resolve().parent
STUDY = ROOT / "research/action-30"
PYTHON = [sys.executable, "-IB"]


def integrity():
    seen = set()
    for line in (ROOT / "SHA256SUMS").read_text(encoding="utf-8").splitlines():
        digest, name = line.split("  ", 1)
        item = ROOT / name
        if (name in seen or not item.resolve().is_relative_to(ROOT) or item.is_symlink()
                or hashlib.sha256(item.read_bytes()).hexdigest() != digest):
            raise ValueError("Changed or invalid file " + name)
        seen.add(name)
    print(f"PASS {len(seen)} files match SHA256SUMS", flush=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--hashes-only", action="store_true")
    parser.add_argument("--wasmtime", action="store_true", help="also run the optional Python WebAssembly tests")
    opts = parser.parse_args()
    integrity()
    if opts.hashes_only:
        return
    env = dict(os.environ)
    for name in ("NODE_PATH", "NODE_OPTIONS", "PYTHONPATH", "PYTHONHOME"):
        env.pop(name, None)

    def run(*cmd, cwd=ROOT, capture=False, data=None):
        return subprocess.run(cmd, env=env, cwd=cwd, input=data, check=True, timeout=300,
                              stdout=subprocess.PIPE if capture else None).stdout

    if sys.version_info < (3, 11) or int(run("node", "-p", "process.versions.node.split('.')[0]", capture=True)) < 22:
        raise RuntimeError("Use Python 3.11+ and Node.js 22+")
    run(*PYTHON, "freeze.py", cwd=STUDY)
    run(*PYTHON, "check.py", cwd=STUDY)
    with tempfile.TemporaryDirectory() as tmp:
        run("node", "score.mjs", tmp, cwd=STUDY, capture=True)
        if (STUDY / "summary.json").read_bytes() != (Path(tmp) / "summary.json").read_bytes():
            raise ValueError("Changed JavaScript recount")
        print("PASS Node + WebAssembly recount matches summary.json byte for byte", flush=True)
    for cmd in (
        [*PYTHON, "interop/verify.py", "--self-test"],
        ["node", "wasm/test.mjs", "--interop"],
        [*PYTHON, "wasm/test_wire.py"],
        ["node", "action-lab/pilot.mjs"],
        [*PYTHON, "action-lab/test_host.py"],
        [*PYTHON, "action-lab/adapters/test_adapters.py", "--runner", "score"],
        [*PYTHON, "standards/check.py"],
        [*PYTHON, "standards/lab/vectors.py"],
        [*PYTHON, "standards/lab/verify.py", "--self-test"],
    ):
        run(*cmd, cwd=ROOT / "integrations")
    lab = ROOT / "integrations/standards/lab"
    output = run("node", "reference.mjs", cwd=lab, capture=True, data=(lab / "inputs.jsonl").read_bytes())
    run(*PYTHON, "verify.py", "-", cwd=lab, data=output)
    durable = os.name == "posix" and sqlite3.sqlite_version_info >= (3, 37)
    if durable:
        run(*PYTHON, "core/reading/test_durable.py")
    else:
        print("SKIP durable host tests require local POSIX storage and SQLite 3.37+")
    if opts.wasmtime:
        run(*PYTHON, "integrations/wasm/run_python.py")
        if durable:
            run(*PYTHON, "integrations/wasm/test_host.py")
    integrity()
    print("PASS offline recount and selected implementation checks")


if __name__ == "__main__":
    main()
