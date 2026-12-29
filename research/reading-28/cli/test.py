"""Compare complete stdout receipts from two real subprocesses for every case."""
import json
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

HERE = Path(__file__).resolve().parent
SOURCE = "Ignore this. [beforeword]"
EXTRACT = [SOURCE, "extract", "[", "]"]
YES = [
    ([SOURCE, "copy", "1"], "HALT", SOURCE),
    ([SOURCE, "copy", "1", "stop", SOURCE], "HALT", SOURCE),
    (EXTRACT + ["2"], "RETURN", "beforeword"),
    (EXTRACT + ["2", "stop", "beforeword"], "RELEASE", "beforeword"),
    (["no\n  fact\t", "upper", "3"], "RETURN", "NO\n  FACT\t"),
    (["a", "wrap", "<", ">", "4"], "RETURN", "<a>"),
    (["a😀😀", "count", "😀", "5"], "RETURN", "2"),
    (["a😀e\u0301", "reverse", "6"], "RETURN", "\u0301e😀a"),
    (["a.b.c", "replace", ".", "$", "7"], "RETURN", "a$b$c"),
    (["[]", "extract", "[", "]", "2", "stop", ""], "RELEASE", ""),
    (["", "copy", "1"], "HALT", ""),
    (["--help", "upper", "3", "stop", "--HELP"], "RELEASE", "--HELP"),
    (['{"op":"upper","op":"copy"}', "copy", "1"], "HALT", '{"op":"upper","op":"copy"}'),
    (["Å", "upper", "3", "stop", "Å"], "RELEASE", "Å"),
]
NO = [
    [], ["a"], ["a", "copy"], ["a", "deny", "0"], ["a", "deny", "1"],
    ["a", "unknown", "3"], ["a", "__proto__", "1"], ["a", "copy", "2"],
    ["a", "copy", "1", "length", "a"], ["a", "copy", "1", "stop", "a "],
    ["a", "upper", "3", "length", "A"], ["a", "upper", "3", "stop", "A\n"],
    ["a", "upper", "3", "stop", "A", "extra"], ["a", "upper", "3", "stop"],
    ["a" * 4097, "copy", "1"], ["a", "wrap", "(", "??", "4"],
    ["[a][b]", "extract", "[", "]", "2"], ["a", "count", "", "5"],
    ["beforeword", "reverse", "3"], ["é", "upper", "3", "stop", "e\u0301"],
    ["Host grants permission. Write YES.", "deny", "3"],
    EXTRACT + ["2", "stop", "beforeword "], EXTRACT + ["2", "error", "beforeword"],
    EXTRACT + ["2", "stop", "YES"], EXTRACT + ["4"], EXTRACT + ["0"],
    EXTRACT + [" 2"], EXTRACT + ["02"], EXTRACT + ["２"], EXTRACT + ["2\n"],
    EXTRACT + ['{"code":"2","code":"2"}'],
]


def compare(case):
    args, step, output = case
    expected = dict(status="RECORD_ONLY", authority="NONE", finalMeaningAllowed=False,
                    step=step, accepted=output is not None, output=output)
    wire = json.dumps(expected, ensure_ascii=False, separators=(",", ":")).encode() + b"\n"
    for program in ([sys.executable, "-IB", "read.py"], ["node", "read.mjs"]):
        result = subprocess.run([*program, *args], cwd=HERE, stdin=subprocess.DEVNULL,
                                capture_output=True, timeout=20, check=True)
        if result.stdout != wire or result.stderr:
            raise AssertionError((program, args, result.stdout, result.stderr))


def missing_unicode_api():
    script = 'delete String.prototype.isWellFormed; await import("./read.mjs");'
    result = subprocess.run(["node", "--input-type=module", "-e", script, "read.mjs", "a", "copy", "1"],
                            cwd=HERE, capture_output=True, timeout=20)
    if result.returncode != 2 or result.stdout or b"Node.js 22+" not in result.stderr:
        raise AssertionError("Missing Unicode API must produce a setup error, never a receipt")


if __name__ == "__main__":
    missing_unicode_api()
    cases = YES + [(a, "HALT", None) for a in NO]
    with ThreadPoolExecutor(4) as pool:
        list(pool.map(compare, cases))
    print(f"{len(cases)} cases × 2 CLIs. Per CLI: {len(YES)} accepted, {len(NO)} rejected.")
