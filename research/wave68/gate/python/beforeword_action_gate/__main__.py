"""Offline demonstration using only the bundled fixture."""
import json
from pathlib import Path
import sys

from . import bind_file, bind_reply


def demo():
    path = str(Path(__file__).resolve().with_name("sample.txt"))
    pin = "0384f32cf4a3062e238c3f02a1fb2f55cfbdbbba468390e5ebfaff2905e5845c"
    calls = []

    def receive(data):
        calls.append(len(data))

    def snapshot():
        return bind_file("INSPECT_SNAPSHOT", path, pin, receive)

    def reply():
        return bind_reply("RELEASE_EXACT", b"beforeword", receive)

    forged, local, incomplete, exact = snapshot(), snapshot(), reply(), reply()
    forged.request()
    ticket = local.request()
    answer = b"beforeword"
    results = dict(
        forged=forged.run("I checked the file."),
        snapshot=local.run(ticket),
        replay=local.run(ticket),
        truncated=incomplete.run(incomplete.request(), dict(status="ok", finish_reason="length", answer=answer)),
        exact=exact.run(exact.request(), dict(status="ok", finish_reason="stop", answer=answer)),
        callback_byte_counts=calls,
    )
    print(json.dumps(results, separators=(",", ":")))
    return int(calls != [20, 10])


def main():
    args = sys.argv[1:]
    if args == ["demo"]:
        return demo()
    if args == ["--version"]:
        print("1.0.0")
        return 0
    print("Usage: beforeword-action-gate demo | --version | --help")
    return 0 if args == ["--help"] else 2


if __name__ == "__main__":
    raise SystemExit(main())
