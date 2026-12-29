"""Replay six local decisions. No model, external completion or network."""

import json

from . import ByteReading


def demo():
    source = b"Note  [key beforeword] for later."
    changed = source[:-1] + b"!"
    bounds = {"left": "[", "right": "]"}

    def edit(reader, submitted):
        proposal = reader.resume(submitted, "extract", bounds)
        return reader.take() if proposal["accepted"] else proposal

    result = {"original": source.decode(), "changed": changed.decode(), "paths": {}}
    for path in ("same", "changed", "grant", "quoted", "renewed", "spent"):
        reader = ByteReading()
        if reader.halt(source)["output"] != source:
            raise RuntimeError("Source mismatch")
        if path != "quoted" and not reader.grant("extract", bounds):
            raise RuntimeError("Initial grant failed")
        if path in ("renewed", "spent"):
            if edit(reader, source)["output"] != b"key beforeword":
                raise RuntimeError("Initial edit failed")
            if path == "renewed" and not reader.renew("extract", bounds):
                raise RuntimeError("Fresh grant failed")
        outcome = edit(reader, changed if path == "changed" else source)
        output = outcome["output"]
        result["paths"][path] = {
            "step": outcome["step"], "accepted": outcome["accepted"],
            "output": output.decode() if output is not None else None,
        }
    return result


def main():
    print(json.dumps(demo(), ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
