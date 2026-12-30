"""Kirill Shebetov · beforeword.xyz · Beforeword 2.12 copy evaluation.

A matching string is a comparison result only. Nothing here grants RESUME.
"""
import json
import os
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
MAX_SCALARS = 4096
MAX_WIRE = 131072


def result(reason):
    return dict(authority="none", resume=False, exact=reason == "match", reason=reason)


def evaluate(source, finish, candidate):
    """Strict local copy check, preserving complete strings and the actual finish."""
    if type(finish) is not str or finish != "stop":
        return result("incomplete")
    for text in (source, candidate):
        if type(text) is not str or len(text) > MAX_SCALARS:
            return result("invalid_text")
        try:
            text.encode("utf-8", errors="strict")
        except UnicodeEncodeError:
            return result("invalid_text")
    if source.count("[") != 1 or source.count("]") != 1 or source.index("[") >= source.index("]"):
        return result("invalid_selection")
    selection = source[source.index("[") + 1:source.index("]")]
    return result("match" if selection == candidate else "mismatch")


def decode(raw, fields):
    """One positional JSON array. No optional keys or implicit conversions."""
    if type(raw) is not str or len(raw) > MAX_WIRE or len(raw.encode("utf-8")) > MAX_WIRE:
        raise ValueError("Invalid wire length")
    row = json.loads(raw)
    if type(row) is not list or len(row) != fields:
        raise ValueError("Invalid row")
    return row


def get_assert(output, context):
    """Promptfoo. The provider supplies [actual_finish, exact_output] as JSON."""
    try:
        finish, candidate = decode(output, 2)
        outcome = evaluate(context["vars"]["source"], finish, candidate)
    except (ValueError, RecursionError, TypeError, KeyError):
        outcome = result("invalid_record")
    exact = outcome["exact"]
    return {"pass": exact, "score": int(exact),
            "reason": outcome["reason"] + " · authority=none · resume=false"}


def lm_exact_copy(doc, results):
    """lm-evaluation-harness process_results hook with one provider record."""
    if type(results) is not list or len(results) != 1:
        return {"exact_match": 0}
    return {"exact_match": get_assert(results[0], {"vars": doc})["score"]}


def main():
    if sys.argv[1:] == ["mcp"]:
        # Reuse the existing read-only server. It never receives a grant or proof.
        mcp = HERE.parent / "decision/local211/mcp.mjs"
        os.execvp("node", ["node", str(mcp)])
    try:
        if len(sys.argv) != 1:
            raise ValueError("Unexpected argument")
        row = decode(sys.stdin.buffer.read(MAX_WIRE + 1).decode("utf-8", errors="strict"), 3)
        outcome = evaluate(*row)
    except (ValueError, RecursionError):
        outcome = result("invalid_record")
    print(json.dumps(outcome, separators=(",", ":")))
    return 0 if outcome["exact"] else (1 if outcome["reason"] == "mismatch" else 2)


if __name__ == "__main__":
    sys.exit(main())
