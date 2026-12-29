"""Verify a checkout or source archive. No downloads, API calls or credentials."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import subprocess
import sys
import tempfile

ROOT = Path(__file__).resolve().parents[1]
PY = (sys.executable, "-I", "-B")
RUST = ("--locked", "--offline", "--manifest-path", "core/rust/Cargo.toml")


def check(ok, message):
    if not ok:
        raise SystemExit(message)


def run(*args, at=".", quiet=False):
    p = subprocess.run(args, cwd=ROOT / at, stdout=subprocess.PIPE,
                       stderr=subprocess.STDOUT, encoding="utf-8")
    if p.returncode:
        print(p.stdout[-5000:], flush=True)
        raise SystemExit(f"Failed in {at}: {' '.join(args)}")
    if not quiet:
        print("  OK", at, " ".join(args[3:] if args[:3] == PY else args), flush=True)
    return p.stdout


def integrity():
    total = 0
    for directory in ("core", "benchmark", "datasets/signs", "research/waves",
                      "results/comparison", "results/boundaries", "results/all-words", "."):
        base = ROOT / directory
        manifest = base / "SHA256SUMS"
        names = set()
        for row in manifest.read_text(encoding="utf-8").splitlines():
            digest, name = row.split("  ", 1)
            path = base / name
            check(path.resolve().is_relative_to(base) and name not in names,
                  f"Unsafe or repeated path: {path}")
            names.add(name)
            check(hashlib.sha256(path.read_bytes()).hexdigest() == digest,
                  f"Checksum mismatch: {path}")
        check(names, f"Empty manifest: {directory}")
        if directory == ".":
            print(f"  OK {len(names)} release files and {total} component entries")
        total += len(names)


def editions():
    langs = json.loads((ROOT / "benchmark/manifest.json").read_bytes())["languages"]
    check(len(set(langs)) == len(langs) == 25, "Edition set changed")
    for lang in langs:
        paths = [f"{folder}/{lang}.md" for folder in ("guides", "protocol", "benchmark/guides")]
        paths += [f"specification/{lang}-{part}.md" for part in
                  "method spec core cases tests data guard bench benchspec sources".split()]
        for name in paths:
            check((ROOT / name).read_text(encoding="utf-8").strip(), f"Empty {name}")
    for path in ROOT.rglob("*.md"):
        if set(path.relative_to(ROOT).parts) & {
                ".git", "node_modules", "target", "local", "reports", "review-work", ".venv"}:
            continue
        for href in re.findall(r"\]\(([^)\s]+)\)", path.read_text(encoding="utf-8")):
            if not href.startswith(("#", "http:", "https:", "mailto:")):
                dest = (path.parent / href.split("#")[0]).resolve()
                check(dest.is_relative_to(ROOT) and dest.exists(), f"Broken: {path} -> {href}")
    print("  OK 25 editions, both guide sets and local Markdown links", flush=True)


def build():
    tsc = ROOT / "core/node_modules/typescript/bin/tsc"
    check(tsc.is_file(), "Install the pinned compiler with npm ci --prefix core --ignore-scripts")
    with tempfile.TemporaryDirectory() as temp:
        out = Path(temp)
        run("node", str(tsc), "--outDir", str(out / "dist"), at="core")
        run("node", str(tsc), "--target", "es2022", "--module", "nodenext", "--strict",
            "--declaration", "--outDir", str(out / "guard"), "guard/gate.ts", at="core")
        paths = {p.relative_to(out) for p in out.rglob("*") if p.is_file()}
        expected = {p.relative_to(ROOT / "core") for p in (ROOT / "core/dist").iterdir()}
        expected |= {Path("guard/gate.js"), Path("guard/gate.d.ts")}
        check(paths == expected, f"Unexpected compiler output: {paths ^ expected}")
        for f in paths:
            check((out / f).read_bytes() == (ROOT / "core" / f).read_bytes(), f"Rebuild differs: {f}")
    print("  OK JavaScript and declarations match the TypeScript build")


def research():
    for directory, script in [("datasets/signs", "validate.py"), ("datasets/signs", "check-signs.py"),
                              ("research/waves", "verify.py"), ("benchmark", "verify.py"),
                              ("results/comparison", "aggregate.py"), ("research/review", "test_review.py")]:
        run(*PY, script, at=directory)
    run(*PY, "score.py", "--check", at="results/boundaries")
    run(*PY, "tools/score_words.py", "--check")
    for phase in ("original", "clarified"):
        base = ROOT / "results/all-words" / phase
        run(*PY, f"{phase}/assess.py", "--check", at="results/all-words")
        scores = json.loads((base / "scores.json").read_bytes())
        for model in ("gpt", "mini"):
            for i in range(3):
                path = base / "aw-capture" / f"{model}{i+1}.jsonl"
                score = run(*PY, "tools/score_words.py", str(path), quiet=True)
                check(json.loads(score) == scores[model][i], f"Mismatch: {path.name}")
    run(*PY, "tools/report.py")
    print("  OK all 12 paired-choice score reports")


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--suite", choices=("quick", "full"), default="full")
    ap.add_argument("--typescript", action="store_true", help="also rebuild with the pinned local compiler")
    args = ap.parse_args()
    check(sys.version_info >= (3, 11), "Use Python 3.11 or newer")
    os.environ["CARGO_NET_OFFLINE"] = "true"
    full = args.suite == "full"
    integrity()
    editions()
    if args.typescript:
        build()
    run("node", "check.mjs", *(["--full"] if full else []), at="core")
    run("node", "guard/test.mjs", at="core")
    run("node", "--test", "guard/host.test.mjs", "transform/edit.test.mjs")
    check(run("node", "examples/host.mjs").encode() == "Я".encode(), "Unexpected host output")
    run("node", "examples/roundtrip.mjs")
    run(*PY, "conformance/reference.py", at="core")
    if full:
        for script in ("reference/oracle.py", "wave64/reference/oracle.py"):
            run(*PY, script, "--self-test", at="core")
        run("cargo", "test", *RUST)
        run("node", "conformance/compare.mjs")
        research()
    print("PASS", args.suite, "· local artifacts only")


if __name__ == "__main__":
    main()
