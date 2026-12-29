"""Check the byte notation of all available JSONL readers, without any model."""
import argparse
import json
from pathlib import Path
import subprocess
import sys

HERE = Path(__file__).resolve().parent
CASES = ("4a", "4A", "4a ", "4a  4a", "4a\n", "4", "gg", "", "00", None)
rows = [{"id": str(i), "steps": [["halt", data], ["grant", "upper"]]} for i, data in enumerate(CASES)]
wire = b"".join(json.dumps(r).encode("ascii") + b"\n" for r in rows)
want = []
for row, data in zip(rows, CASES):
    accepted = data in ("4a", "", "00")
    want.append({"id": row["id"], "results": [["HALT", accepted, data if accepted else None], accepted]})


def run(cmd, directory):
    answer = subprocess.run(cmd, cwd=directory, input=wire, stdout=subprocess.PIPE, check=True, timeout=90)
    current = [json.loads(line) for line in answer.stdout.splitlines()]
    if json.dumps(current, sort_keys=True) != json.dumps(want, sort_keys=True):
        raise ValueError(f"Unexpected wire output in {cmd[0]}: {current!r}")
    def line(steps):
        return json.dumps({"id": "test", "steps": steps}).encode() + b"\n"

    sample = line([["halt", ""]])
    invalid = [sample.replace(b"test", b"\xff"), sample[:-1] + b" "*262144 + b"\n",
               line([]), line([["take"]] * 65), line([["halt", "00", "extra"]]),
               line([["release", "", "stop", "extra"]]), line([["unknown"]])]
    for data in invalid:
        failed = subprocess.run(cmd, cwd=directory, input=data, capture_output=True, timeout=90)
        if failed.returncode == 0 or failed.stdout:
            raise ValueError(f"Malformed row accepted in {cmd[0]}")
    print(f"PASS {cmd[0]} · {len(rows)} byte-notation checks and {len(invalid)} malformed rows")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--python", action="store_true", help="include Python with Wasmtime")
    parser.add_argument("--go", action="store_true", help="include Go with wazero")
    args = parser.parse_args()
    run(["node", "run.mjs"], HERE)
    if args.python:
        run([sys.executable, "-B", "run_python.py", "--stdio"], HERE)
    if args.go:
        run(["go", "run", "."], HERE/"go")
