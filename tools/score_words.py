"""Read UTF-8 JSONL on LF only. Use the published paired-choice key and scorer."""
import json
from pathlib import Path
import subprocess
import sys
import tempfile

SCORER = Path(__file__).resolve().parents[1] / "benchmark/all-words/score.py"


def score(path):
    # Escape these three code points inside strings so the archived splitlines()
    # reader cannot treat them as row boundaries. Keep duplicate keys detectable.
    src = path.read_bytes().decode("utf-8")
    rows = src.split("\n")
    if rows and not rows[-1]:
        rows.pop()
    with tempfile.TemporaryDirectory() as tmp:
        dest = Path(tmp) / "rows.jsonl"
        with dest.open("w", encoding="utf-8", newline="\n") as f:
            for raw in rows:
                json.loads(raw)
                f.write(raw.translate({0x85: r"\u0085", 0x2028: r"\u2028", 0x2029: r"\u2029"}) + "\n")
        return subprocess.check_output([sys.executable, "-I", "-B", str(SCORER), str(dest)])


def test():
    items = (SCORER.parent / "aw-keys.jsonl").read_bytes().splitlines()
    rows = [dict(id=json.loads(r)["id"], status="ok", answer="A\u2028\u2029\u0085") for r in items]
    with tempfile.TemporaryDirectory() as tmp:
        path = Path(tmp) / "trial.jsonl"
        path.write_bytes(b"".join(json.dumps(r, ensure_ascii=False).encode() + b"\n" for r in rows))
        total = json.loads(score(path))["all"]
        if total["other"] != 200 or total["correct"] or total["both"]:
            raise SystemExit("Unicode line separator regression")
    print("PASS · embedded separators in 200 answers")


if __name__ == "__main__":
    if len(sys.argv) != 2:
        raise SystemExit("usage: score_words.py RESPONSES.jsonl | --check")
    if sys.argv[1] == "--check":
        test()
    else:
        sys.stdout.buffer.write(score(Path(sys.argv[1])))
