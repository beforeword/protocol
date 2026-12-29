"""Read one independent byte-session request per line and emit observations."""
import json
from pathlib import Path
import sys

here = Path(__file__).resolve().parent
core = here / "runtime/core/reading"
if not (core / "beforeword_reading.py").is_file() and len(here.parents) >= 2:
    core = here.parents[1] / "core/reading"
if (core / "beforeword_reading.py").is_file():
    sys.path.insert(0, str(core))
from beforeword_reading import ByteReading, record_input


def run(request):
    reader = ByteReading()
    operations = {"halt": reader.halt, "resume": reader.resume, "take": reader.take,
                  "release": reader.release, "grant": reader.grant, "renew": reader.renew,
                  "record": record_input}
    results = []
    for method, *args in request["steps"]:
        if method in ("record", "halt", "resume", "release") and args and type(args[0]) is str:
            args[0] = bytes.fromhex(args[0])
        value = operations[method](*args)
        if method in ("record", "grant", "renew"):
            results.append(value)
            continue
        output = value["output"]
        results.append([value["step"], value["accepted"], None if output is None else output.hex()])
    return {"id": request["id"], "results": results}


if __name__ == "__main__":
    for line in sys.stdin.buffer:
        row = run(json.loads(line.decode("utf-8")))
        sys.stdout.buffer.write(json.dumps(row, ensure_ascii=False, separators=(",", ":")).encode() + b"\n")
