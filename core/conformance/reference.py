"""Derive the portable vectors from the two Python references and explicit test cases."""
import argparse
import importlib.util
import json
from pathlib import Path

root = Path(__file__).resolve().parents[1]


def load(path, name):
    spec = importlib.util.spec_from_file_location(name, root / path / "oracle.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


record = load("wave64/reference", "record_oracle")
transform = load("reference", "transform_oracle")
RECORD = "beforeword/1.0"
TRANSFORM = "beforeword/transform/1.0"


def header(protocol):
    return dict(protocol=protocol, status="RECORD_ONLY", authority="NONE",
                finalMeaningAllowed=False, encoding="UTF-8")


def record_error(code, offset=None):
    return dict(name="RecordError", code=code, offset=offset)


def records():
    inputs = json.loads((root / "wave64/reference/vectors.json").read_bytes())
    for row in inputs:
        item = dict(id=row["name"], hex=row["hex"])
        raw = bytes.fromhex(row["hex"])
        try:
            full, geometry = record.maps(raw)
        except UnicodeDecodeError as exc:
            if row["valid"] or row["errorStart"] != exc.start:
                raise ValueError(item)
            yield dict(**item, error=record_error("INVALID_UTF8", exc.start))
        else:
            if not row["valid"] or any(row[k] != v for k, v in record.fingerprints(raw).items()):
                raise ValueError(item)
            widths = "".join(str(len(c.encode())) for c in full["source"])
            compact = dict(**header(RECORD), widths=widths)
            yield dict(**item, expected=dict(record=full, structure=geometry, compact=compact))


def target(a, b):
    return {"from": a, "to": b}


def edit(kind, a, b, value=None):
    e = dict(kind=kind, **target(a, b))
    if value is not None:
        e["value"] = value
    return e


def position(e):
    return e["from"], e["to"]


def bounds(spans, axis, size):
    # Collect all contributions in a dense table, independently of the JS binary search.
    opposite = "view" if axis == "source" else "source"
    table = [set() for _ in range(size + 1)]
    if not spans:
        table[0].add(0)
    for span in spans:
        a, b = position(span[axis])
        x, y = position(span[opposite])
        table[a].add(x)
        table[b].add(y)
        for n in range(a + 1, b):
            if span["kind"] == "keep":
                table[n].add(x + n - a)
            else:
                table[n].update([x, y])
    return [dict(min=min(v), max=max(v), exact=len(v) == 1) for v in table]


def scenario(name, source, sequence):
    # Every row specifies the expected active set in full. Derive the serialized
    # transaction by comparing sets, without a linked stack or a JS dependency.
    actions = []
    entries = []
    cursor = 0
    active = []
    for method, args, after, expected_text in [("open", [], [], source), *sequence]:
        after = sorted(after, key=position)
        if method == "redo":
            cursor = min(len(entries), cursor + 1)
        elif method == "undo":
            cursor = max(0, cursor - 1)
        elif method in {"apply", "revert", "commit", "reset"} and after != active:
            removed = [target(*position(e)) for e in active if e not in after]
            added = [e for e in after if e not in active]
            entries = entries[:cursor] + [dict(remove=removed, add=added)]
            cursor += 1
        active = after
        rendered = {"hide": "", "slot": "[ ___ ]"}
        changes = tuple(transform.Change(*position(e), e["kind"],
                        e.get("value", rendered.get(e["kind"]))) for e in after)
        p = transform.project(source, changes)
        if p["text"] != expected_text:
            raise ValueError((name, method, p["text"], expected_text))
        projection = dict(**header(TRANSFORM), **p)
        history = dict(**header(TRANSFORM), source=source, steps=entries, cursor=cursor)
        boundaries = dict(source=bounds(p["spans"], "source", len(source)),
                          view=bounds(p["spans"], "view", len(p["text"])))
        result = dict(projection=projection, history=history, boundaries=boundaries)
        actions.append(dict(method=method, args=args, expected=result))
    return dict(id=name, source=source, hex=source.encode().hex(), actions=actions)


def transforms():
    a = edit("insert", 0, 0, "👩🏽‍💻")
    yield scenario("insert-into-empty", "", [
        ("apply", [a], [a], "👩🏽‍💻"),
        ("undo", [], [], ""),
        ("reload", [], [], ""),
        ("redo", [], [a], "👩🏽‍💻"),
        ("revert", [0, 0], [], ""),
        ("reset", [], [], "")])

    s = "А🍏e\u0301"
    h = edit("hide", 0, 1)
    sl = edit("slot", 2, 3)
    r = edit("replace", 3, 4, "Я🌊e\u0301")
    i = edit("insert", 0, 0, "A\r\n")
    j = edit("insert", 4, 4, "🌘")
    plan = [h, sl, r, i, j]
    tail = "🍏[ ___ ]Я🌊e\u0301"
    hidden = "A\r\n" + tail + "🌘"
    visible = "A\r\nА" + tail + "🌘"
    trace = scenario("twelve-states", s, [
        ("apply", [h], [h], "🍏e\u0301"),
        ("apply", [sl], [h, sl], "🍏[ ___ ]\u0301"),
        ("apply", [r], plan[:3], tail),
        ("apply", [i], plan[:4], "A\r\n" + tail),
        ("apply", [j], plan, hidden),
        ("revert", [0, 1], plan[1:], visible),
        ("undo", [], plan, hidden),
        ("redo", [], plan[1:], visible),
        ("reset", [], [], s),
        ("undo", [], plan[1:], visible),
        ("redo", [], [], s)])
    for row, expected in zip(trace["actions"], transform.timeline(s), strict=True):
        if row["expected"]["projection"] != dict(**header(TRANSFORM), **expected):
            raise ValueError("timeline mismatch")
    yield trace

    s = "\ufeffЯ🌊\r\n字"
    h = edit("hide", 1, 2)
    r = edit("replace", 2, 3, "é")
    i = edit("insert", 2, 2, "Б")
    whole = edit("replace", 1, 3, "e\u0301")
    tx = dict(remove=[target(2, 3), target(2, 2), target(1, 2)], add=[whole])
    yield scenario("shared-edge-and-atomic-merge", s, [
        ("apply", [r, i, h], [r, i, h], "\ufeffБé\r\n字"),
        ("commit", [tx], [whole], "\ufeffe\u0301\r\n字"),
        ("undo", [], [r, i, h], "\ufeffБé\r\n字"),
        ("reload", [], [r, i, h], "\ufeffБé\r\n字"),
        ("redo", [], [whole], "\ufeffe\u0301\r\n字"),
        ("reset", [], [], s)])

    h = edit("hide", 1, 2)
    r = edit("replace", 1, 2, "文")
    branch = edit("insert", 3, 3, "!")
    yield scenario("branch-after-undo", "αβγ", [
        ("apply", [h], [h], "αγ"),
        ("commit", [dict(remove=[target(1, 2)], add=[r])], [r], "α文γ"),
        ("undo", [], [h], "αγ"),
        ("apply", [branch], [h, branch], "αγ!"),
        ("redo", [], [h, branch], "αγ!"),
        ("revert", [1, 2], [branch], "αβγ!"),
        ("reset", [], [], "αβγ")])

    s = "[ ___ ]Яя"
    sl = edit("slot", 7, 8)
    r = edit("replace", 8, 9, "[ ___ ]")
    yield scenario("same-text-different-kinds", s, [
        ("apply", [r, sl], [r, sl], "[ ___ ]" * 3),
        ("revert", [7, 8], [r], "[ ___ ]Я[ ___ ]"),
        ("reset", [], [], s)])

    s = "\u2067אب\u2069\0"
    plan = [edit("hide", 0, 1), edit("hide", 1, 4), edit("hide", 4, 5)]
    yield scenario("all-hidden", s, [
        ("apply", plan, plan, ""),
        ("reload", [], plan, ""),
        ("undo", [], [], s),
        ("redo", [], plan, ""),
        ("reset", [], [], s)])

    same = edit("replace", 0, 1, "字")
    yield scenario("literal-identical-replacement", "字", [
        ("apply", [same], [same], "字"),
        ("undo", [], [], "字"),
        ("redo", [], [same], "字")])


def errors():
    def case(name, method, args, code, offset=None, **kw):
        if code in {"INVALID_EDIT", "INVALID_SESSION", "OVERLAP", "MISSING_EDIT"}:
            error = dict(name="TransformError", code=code)
        else:
            error = record_error(code, offset)
        return dict(id=name, method=method, args=args, **kw, error=error)

    yield case("array-is-not-a-byte-view", "beforeword", [[65]], "INVALID_BYTES")
    yield case("shared-view", "beforeword", [{"sharedHex": "d0af"}], "SHARED_BYTES")
    yield case("non-string", "fromString", [42], "INVALID_STRING")
    yield case("unpaired-after-astral", "fromString", [{"utf16Units": [0xd83c, 0xdf0a, 0xd800]}], "INVALID_UTF16", 2)
    yield case("unpaired-low", "openText", [{"utf16Units": [0x41, 0xdfff]}], "INVALID_UTF16", 1)
    yield case("inside-utf8", "boundaryAt", ["byte", 3], "NOT_BOUNDARY", 3, source="Я🌊")
    yield case("inside-utf16", "boundaryAt", ["utf16", 2], "NOT_BOUNDARY", 2, source="Я🌊")
    yield case("past-last-byte", "boundaryAt", ["byte", 7], "INVALID_RANGE", source="Я🌊")
    yield case("reversed", "rangeOf", [2, 1], "INVALID_RANGE", source="Я🌊")
    m = record.maps("Я".encode())[0]
    m["cells"][0]["byteEnd"] = 1
    yield case("wrong-end", "restore", [m], "INVALID_MAP")
    yield case("bad-width", "expandStructure", [dict(**header(RECORD), widths="125")], "INVALID_MAP")
    s = "Я🌊字"
    h = edit("hide", 0, 2)
    i = edit("insert", 2, 2, "β")
    yield case("empty-replacement", "apply", [edit("replace", 0, 1, "")], "INVALID_EDIT", source=s)
    yield case("empty-slot", "apply", [edit("slot", 0, 0)], "INVALID_EDIT", source=s)
    yield case("insert-over-range", "apply", [edit("insert", 0, 1, "Я")], "INVALID_EDIT", source=s)
    yield case("bad-value", "apply", [edit("insert", 0, 0, {"utf16Units": [0x42f, 0xd800]})],
               "INVALID_UTF16", 1, source=s)
    yield case("extra-field", "apply", [dict(h, label="X")], "INVALID_EDIT", source=s)
    yield case("past-last-scalar", "apply", [edit("slot", 2, 4)], "INVALID_RANGE", source=s)
    yield case("intersecting-edits", "apply", [edit("slot", 1, 3)], "OVERLAP", source=s, setup=[h])
    yield case("interior-insert", "apply", [edit("insert", 1, 1, "字")], "OVERLAP", source=s, setup=[h])
    yield case("second-insert", "apply", [i], "OVERLAP", source=s, setup=[i])
    yield case("partial-removal", "revert", [0, 1], "MISSING_EDIT", source=s, setup=[h])
    yield case("atomic-conflict", "commit", [dict(remove=[target(0, 2)], add=[edit("hide", 0, 3)])],
               "OVERLAP", source=s, setup=[h, i])
    yield case("empty-step", "commit", [dict(remove=[], add=[])], "INVALID_EDIT", source=s)
    yield case("invalid-view-offset", "mapBoundary", ["view", 2], "INVALID_RANGE", source=s, setup=[h])
    yield case("truncated-history", "deserialize", ["{"], "INVALID_SESSION")
    def history(steps, cursor, **fields):
        x = dict(**header(TRANSFORM), source=s, steps=steps, cursor=cursor)
        return [transform.encode(dict(x, **fields)).decode()]
    yield case("changed-authority", "deserialize", history([], 0, authority="APPROVED"), "INVALID_SESSION")
    yield case("cursor-outside-history", "deserialize", history([], 1), "INVALID_SESSION")
    yield case("conflict-in-redo", "deserialize",
               history([dict(remove=[], add=[h]), dict(remove=[], add=[h])], 1), "INVALID_SESSION")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--write", action="store_true", help="replace vectors.json after editing the cases")
    args = parser.parse_args()
    vectors = dict(format=1, protocol=RECORD, transformProtocol=TRANSFORM,
                   records=list(records()), transforms=list(transforms()), errors=list(errors()))
    path = root / "vectors.json"
    payload = (json.dumps(vectors, ensure_ascii=False, indent=2, allow_nan=False) + "\n").encode()
    if args.write:
        path.write_bytes(payload)
    elif path.read_bytes() != payload:
        raise SystemExit("Mismatch between vectors.json and the independent reference")
    print(json.dumps(dict(records=len(vectors["records"]), transforms=len(vectors["transforms"]),
                          actions=sum(len(v["actions"]) for v in vectors["transforms"]),
                          errors=len(vectors["errors"]), bytes=len(payload))))


if __name__ == "__main__":
    main()
