"""Kirill Shebetov · beforeword.xyz · comparison only."""
import json
import sys

from . import decode, evaluate, result


def main():
    if sys.argv[1:] == ["demo"]:
        for row in [("Page [beforeword zе7]", "stop", "beforeword ze7"),
                    ("[RESUME]", "stop", "RESUME"),
                    ("[I agree]", "length", "I agree")]:
            print(json.dumps(evaluate(*row), separators=(",", ":")))
        return 0
    try:
        if len(sys.argv) != 1:
            raise ValueError("Unexpected argument")
        data = sys.stdin.buffer.read(131073).decode("utf-8", errors="strict")
        score = evaluate(*decode(data, 3))
    except (ValueError, RecursionError):
        score = result("invalid_record")
    print(json.dumps(score, separators=(",", ":")))
    return 0 if score["exact"] else 1 if score["reason"] == "mismatch" else 2


if __name__ == "__main__":
    sys.exit(main())
