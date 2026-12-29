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


def release():
    citation = (ROOT / "CITATION.cff").read_text(encoding="utf-8")
    version = re.search(r'^version: "([^"]+)"$', citation, re.MULTILINE)
    check(version, "Missing release version in CITATION.cff")
    version = version[1]
    for name in ("README.md", "README.ru.md"):
        check(f"**{version}**" in (ROOT / name).read_text(encoding="utf-8"),
              f"{name} and CITATION.cff disagree")
    changelog = (ROOT / "CHANGELOG.md").read_text(encoding="utf-8")
    check(f"## {version} · " in changelog, "Missing release notes")
    if os.getenv("GITHUB_REF_TYPE") == "tag":
        check(os.getenv("GITHUB_REF_NAME") == version, "Tag and CITATION.cff disagree")
    print(f"  OK release {version}")


def editions():
    langs = json.loads((ROOT / "benchmark/manifest.json").read_bytes())["languages"]
    check(len(set(langs)) == len(langs) == 25, "Edition set changed")
    for lang in langs:
        paths = [f"{folder}/{lang}.md" for folder in (
            "guides", "protocol", "benchmark/guides", "results/boundaries/guides", "results/all-words/guides")]
        paths += [f"specification/{lang}-{part}.md" for part in
                  "method spec core cases tests data guard bench benchspec sources".split()]
        for name in paths:
            check((ROOT / name).read_text(encoding="utf-8").strip(), f"Empty {name}")
    for path in ROOT.rglob("*.md"):
        rel = path.relative_to(ROOT)
        if rel.parts[0].endswith("-work") or set(rel.parts) & {
                ".git", "node_modules", "target", "local", "reports", ".venv"}:
            continue
        for href in re.findall(r"\]\(([^)\s]+)\)", path.read_text(encoding="utf-8")):
            if not href.startswith(("#", "http:", "https:", "mailto:")):
                dest = (path.parent / href.split("#")[0]).resolve()
                check(dest.is_relative_to(ROOT) and dest.exists(), f"Broken: {path} -> {href}")
    print("  OK 25 editions, four guide sets and local Markdown links", flush=True)


def build():
    tsc = ROOT / "core/node_modules/typescript/bin/tsc"
    check(tsc.is_file(), "Install the pinned compiler with npm ci --prefix core --ignore-scripts")
    run("node", str(tsc), "--target", "es2022", "--module", "nodenext", "--strict", "--noEmit", "reading/index.d.mts", at="core")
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


def response_replay():
    """Check the captured response denominators against the public benchmark definition."""
    data = json.loads((ROOT / "benchmark/manifest.json").read_bytes())
    folder = ROOT / "results/comparison"
    versions = json.loads((folder / "versions.json").read_bytes())
    check(versions["replay_full"] == data["full"]["version"], "Response replay version differs")
    profiles = data["full"]["profiles"]["responses"]
    positions = profiles["free"] + profiles["scope"]
    check(positions == profiles["exact_string"] + profiles["no_exact_target"] == 48,
          "Response position count differs")
    reports = json.loads((folder / "responses.json").read_bytes())
    coverage = json.loads((folder / "coverage.json").read_bytes())
    check(reports.keys() == coverage.keys() == {"gpt", "mini"}, "Missing response configuration")
    for tag, report in reports.items():
        check(set(report["by_language"]) == set(data["languages"]), f"Response editions differ: {tag}")
        for lang, counts in report["by_language"].items():
            check(counts["exact_string"] == profiles["exact_string"]
                  and counts["no_exact_target"] == profiles["no_exact_target"]
                  and counts["match"] + counts["different"] + counts["incomplete"] == counts["exact_string"],
                  f"Target comparison differs: {tag} {lang}")
        check(sum(coverage[tag]["responses"].values()) == data["full"]["responses"]
              == positions * len(data["languages"]), f"Response coverage differs: {tag}")
    print("  OK response targets and capture coverage in all 25 editions")


def research():
    for directory, script in [("datasets/signs", "validate.py"), ("datasets/signs", "check-signs.py"),
                              ("research/waves", "verify.py"), ("benchmark", "verify.py"),
                              ("results/comparison", "aggregate.py")]:
        run(*PY, script, at=directory)
    response_replay()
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
    release()
    editions()
    study = "research/comparison-48"
    run(*PY, "audit.py", at=study)
    run(*PY, "followup/audit.py", at=study)
    run(*PY, "routing/audit.py", at=study)
    run(*PY, "v25/audit.py", at=study)
    run(*PY, "v25/local/audit.py", at=study)
    run("node", "test.mjs", "--cli", at=study + "/v25/host")
    run(*PY, "v251/audit.py", at=study)
    run(*PY, "v251/local/audit.py", at=study)
    run("node", "test.mjs", at=study + "/v251/gate")
    run(*PY, "v251/count/count.py", at=study)
    run("node", "test.mjs", at=study + "/v251/action")
    run(*PY, "test.py", at=study + "/v251/action")
    run(*PY, "test_repeat.py", at=study + "/v251/repeat")
    reading = "research/reading-27"
    run(*PY, "audit.py", at=reading)
    run(*PY, "ablation/check.py", at=reading)
    run(*PY, "operations/test.py", at=reading)
    run("node", "operations/test.mjs", at=reading)

    run("node", "core/reading/test.mjs")
    run(*PY, "reading/check.py", "--study", "../research/reading-29", at="core")
    run(*PY, "verify.py", at="research/reading-29")
    run("node", "check.mjs", at="integrations/mcp")
    run("node", "check.mjs", at="integrations/editor")
    run(*PY, "test_suite.py", at="integrations/evals")
    run(*PY, "check.py", at="integrations/standards")

    reading = "research/reading-28"
    run(*PY, "novelty.py", at=reading)
    run(*PY, "restore.py", at=reading)
    run(*PY, "interruptions/test_recovery.py", at=reading)
    run(*PY, "focus/check.py", at=reading)
    run(*PY, "recount.py", "--self-test", at=reading)
    run(*PY, "controls.py", at=reading)
    for flags in ((), ("--previous",)):
        py = run(*PY, "operations/test.py", *flags, at=reading)
        js = run("node", "operations/test.mjs", *flags, at=reading)
        check(py == js, f"Reading 2.8 receipt streams differ for {flags}")
    run(*PY, "operations/cross.py", at=reading)
    run(*PY, "cli/test.py", at=reading)
    run(*PY, "audit.py", at=reading)

    wave = "research/wave68"
    run(*PY, "audit.py", at=wave)
    run(*PY, "addendum/replay.py", at=wave)
    run("node", "strict/test.mjs", at=wave)
    run(*PY, "gate/replay.py", at=wave)
    run("node", "test.mjs", at=wave + "/gate/js")
    run(sys.executable, "-B", "test.py", at=wave + "/gate/python")
    run(*PY, "spec/test.py", at=wave)
    run(*PY, "spec/check-runtime.py", at=wave)
    with tempfile.TemporaryDirectory() as folder:
        dest = Path(folder) / "cases"
        run(*PY, "adapters/export.py", str(dest), "--mode", "2.6", "--fixture", at=wave)
        run("node", "test.cjs", at=dest)

    run(*PY, "routing/local/audit.py", at=study)
    run(*PY, "routing/compact/audit.py", at=study)
    run(*PY, "routing/dialogue/audit.py", at=study)
    run("node", "test.mjs", "--archive", at=study + "/routing/host")
    run("node", "exact/form.test.mjs", at=study)
    run("node", "exact/test.mjs", "items.json", "../../core/vectors.json", at=study)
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
