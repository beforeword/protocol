"""One local host decision per process. See README.md for the positional contract."""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from operations.operations import Reading

# Only the trusted operation determines the argument layout.
OPS = {
    "deny": ("0", ()), "copy": ("1", ()), "extract": ("2", ("left", "right")),
    "upper": ("3", ()), "wrap": ("4", ("left", "right")),
    "count": ("5", ("char",)), "reverse": ("6", ()), "replace": ("7", ("old", "new")),
}
CODES = {digit: op for op, (digit, _) in OPS.items()}


def command(source, op, args):
    return json.dumps(dict(source=source, op=op, args=args), ensure_ascii=False, separators=(",", ":"))


def run(argv):
    reader = Reading()

    def reject():
        return reader.resume(None, "{}")

    if len(argv) < 3 or argv[1] not in OPS:
        return reject()
    source, op, *tail = argv
    _, fields = OPS[op]
    if len(tail) not in (len(fields) + 1, len(fields) + 3):
        return reject()
    operands = dict(zip(fields, tail))
    code, *candidate = tail[len(fields):]
    held = reader.halt(source)
    if not json.loads(held)["accepted"] or op == "deny" or code == "0":
        return reject()
    if op == "copy":
        if code != "1" or (candidate and candidate != ["stop", source]):
            return reject()
        return held

    ticket = reader.grant(command(source, op, operands))
    if ticket is None:
        return reject()
    proposal = command(source, CODES.get(code, "invalid"), operands)
    resumed = reader.resume(ticket, proposal)
    if not json.loads(resumed)["accepted"]:
        return resumed
    result = reader.take()
    if not candidate or not json.loads(result)["accepted"]:
        return result
    finish_reason, content = candidate
    return reader.release(ticket, json.dumps(dict(finish_reason=finish_reason, content=content)))


if __name__ == "__main__":
    sys.stdout.buffer.write(run(sys.argv[1:]).encode("utf-8") + b"\n")
