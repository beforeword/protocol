"""Regenerate or verify the public map challenge in Python without a Core import."""
from collections import Counter
from copy import deepcopy
import hashlib
import json
from pathlib import Path
import sys
from xml.etree import ElementTree

HERE = Path(__file__).resolve().parent
XML = HERE.parent / "draft-shebetov-beforeword-protocol-00.xml"
EXAMPLES = {e.attrib["anchor"]: json.loads(e.text)
            for e in ElementTree.parse(XML).findall('.//sourcecode[@type="json"]')}
HEADER = {"protocol":"beforeword/1.0", "status":"RECORD_ONLY", "authority":"NONE",
          "finalMeaningAllowed": False, "encoding":"UTF-8"}
inputs, labels, totals = [], [], Counter()


def add(op, output, **request):
    totals[op] += 1
    identifier = f"{op}-{totals[op]:03d}"
    inputs.append({"id": identifier, "op": op, **request})
    labels.append({"id": identifier, "result": output})


def example(raw):
    text = raw.decode("utf-8", "strict")
    full, structure, slots, widths = [], [], [], ""
    byte = unit = 0
    for i, ch in enumerate(text):
        byte_end = byte + len(ch.encode("utf-8"))
        unit_end = unit + len(ch.encode("utf-16-le")) // 2
        position = {"id": i, "byteStart": byte, "byteEnd": byte_end, "utf16Start": unit, "utf16End": unit_end}
        structure.append(position)
        full.append({**position, "value": ch, "codePoint": f"U+{ord(ch):04X}"})
        slots.append({"from": i, "to": i+1})
        widths += str(byte_end - byte)
        byte, unit = byte_end, unit_end
    record = dict(HEADER, cells=full, slots=slots, source=text)
    geometry = dict(HEADER, cells=structure, slots=slots)
    return dict(record=record, structure=geometry, compact=dict(HEADER, widths=widths),
                expanded=geometry, recovered=raw.hex())


def require(ok):
    if not ok:
        raise ValueError("Draft and challenge disagree")


def number(x, maximum):
    return type(x) is int and 0 <= x <= maximum


def cases():
    doc = EXAMPLES["vectors"]
    for h, widths in doc["valid"]:
        require(example(bytes.fromhex(h))["compact"]["widths"] == widths)
    one = example(bytes.fromhex("d0af"))
    large = example(bytes.fromhex("d0af20f09f8d800d0a"))
    require(one["record"] == EXAMPLES["record-example"])
    require(one["structure"] == EXAMPLES["structure-example"])
    require(large["compact"] == EXAMPLES["compact-example"])
    valid = [h.lower() for h, _ in doc["valid"]] + [
        "d0af", "d0af20f09f8d800d0a", "21", "2e", "efbfbd", "efbbbfefbbbf",
        "007fc280dfbfe0a080ed9fbfee8080efbfbff0908080f48fbfbf",
        "e281a7d7a9d79cd795d79de281a9e2808b", "f09f91a9e2808df09f92bb",
        "20205c2220090a0d", "e280a8e280a9", "4265666f7265776f7264206265666f7265776f7264",
        "f09f87b7f09f87ba", "01efb790efbfbe", "e38182e38299", "f09f8d80f09f8d80"]
    for h in valid:
        add("map", example(bytes.fromhex(h)), hex=h)
    invalid = [(h.lower(), n) for h, n in doc["invalid"]] + [
        ("80",0), ("ffc080",0), ("c1bf",0), ("e08080",0), ("e228a1",0),
        ("f0808080",0), ("f5808080",0), ("f09f28bc",0), ("c2",0), ("efbbbfedbfbf",3),
        ("f09f8d80c3",4), ("e282ac80",3), ("0061c328",2), ("65cc81f4908080",3)]
    for h, offset in invalid:
        try:
            bytes.fromhex(h).decode("utf-8", "strict")
        except UnicodeDecodeError as exc:
            require(exc.start == offset)
        else:
            raise ValueError("Malformed vector decoded")
        add("map", {"error": "INVALID_UTF8", "offset": offset}, hex=h)
    for units in ([], [0xfeff,0,13,10], [0xd800,0xdc00], [0xdbff,0xdfff], [0x41,0xd83c,0xdf40],
                  [0xd800], [0xdc00], [0x41,0xd800,0x42], [0x41,0xdc00,0xd800],
                  [0xd800,0xdc00,0xd800], [0xd800,0xd800,0xdc00]):
        wire = b"".join(u.to_bytes(2, "little") for u in units)
        try:
            answer = {"hex": wire.decode("utf-16-le", "strict").encode().hex()}
        except UnicodeDecodeError as exc:
            answer = {"error": "INVALID_UTF16", "offset": exc.start // 2}
        add("utf16", answer, units=units)
    for widths in ("", "21411", "1234"):
        byte = [0]
        unit = [0]
        for ch in widths:
            byte.append(byte[-1]+int(ch))
            unit.append(unit[-1]+(2 if ch == "4" else 1))
        for start in range(len(byte)):
            for end in range(start, len(byte)):
                span = {"from": start, "to": end, "byteStart": byte[start], "byteEnd": byte[end],
                        "utf16Start": unit[start], "utf16End": unit[end]}
                add("span", span, widths=widths, **{"from": start, "to": end})
        for axis, ends in (("byte",byte), ("utf16",unit)):
            for off in range(ends[-1]+1):
                value = ({"index": ends.index(off)} if off in ends else
                         {"error":"NOT_BOUNDARY", "offset":off})
                add("boundary", value, widths=widths, axis=axis, offset=off)
    for a,b in [(2,1),(-1,0),(0,6),(False,1),("0",1),(0,0.5),(-0.0,1),(0,9007199254740992)]:
        require(not (number(a,5) and number(b,5) and a <= b))
        add("span", {"error":"INVALID_RANGE"}, widths="21411", **{"from": a, "to": b})
    for axis, offset in [("byte",10),("utf16",7),("byte",-1),("scalar",0),("byte",False),
                         ("utf16",1.5),("byte","0"),("byte",-0.0),("byte",9007199254740992)]:
        add("boundary", {"error":"INVALID_RANGE"}, widths="21411", axis=axis, offset=offset)
    for data in (one, large, example(b""), example(b"!"), example(b".")):
        for form in ("record", "structure", "compact"):
            answer = {"valid": True}
            if form == "record":
                answer["recovered"] = data["recovered"]
            add("validate", answer, form=form, map=data[form])
    for form in ("record", "structure", "compact"):
        for key, value in [("protocol","beforeword/1.1"), ("authority","HOST"), ("status","record_only"),
                           ("finalMeaningAllowed",0), ("encoding","utf-8"), ("extra",None)]:
            add("validate", {"valid":False}, form=form, map={**one[form],key:value})
        altered = dict(one[form])
        del altered["authority"]
        add("validate", {"valid":False}, form=form, map=altered)
    for field, value in [("source",""), ("source","Я!"), ("source","Ю"), ("source",None),
                         ("slots",[]), ("cells",[])]:
        add("validate", {"valid":False}, form="record", map={**one["record"], field:value})
    for form in ("record", "structure"):
        changes = [("cells","id",1), ("cells","id",False), ("cells","id",-0.0),
                   ("cells","byteStart",1), ("cells","byteEnd",0), ("cells","byteEnd",5),
                   ("cells","utf16Start",1), ("cells","utf16End",2), ("slots","from","0"),
                   ("slots","to",2), ("slots","value","Я")]
        if form == "record":
            changes += [("cells","byteEnd",1), ("cells","codePoint","U+042f"),
                        ("cells","codePoint","U+42F"), ("cells","value","Ю"), ("cells","value","ЯЯ")]
        else:
            changes += [("cells","value","Я")]
        for field,key,value in changes:
            altered = deepcopy(one[form])
            altered[field][0][key] = value
            add("validate", {"valid":False}, form=form, map=altered)
        altered = deepcopy(large[form])
        altered["cells"][2]["byteStart"] += 1
        add("validate", {"valid":False}, form=form, map=altered)
    for widths in ("0","5","3 2","１","1\n",12,True,None,[]):
        add("validate", {"valid":False}, form="compact", map=dict(HEADER,widths=widths))
    for form, other in (("record","structure"),("structure","compact"),("compact","record")):
        add("validate", {"valid":False}, form=form, map=one[other])
    for raw, expected in ((b"!",b"."),(b"!",b"!"),("é".encode(),"e\u0301".encode()),
                          (b"beforeword",b"Beforeword"),(b"\xef\xbb\xbfA",b"A"),(b"\r\n",b"\n")):
        add("identity", {"same":raw==expected}, record=example(raw)["record"], hex=expected.hex())


def dump(rows):
    return "".join(json.dumps(row,ensure_ascii=True,separators=(",",":"),allow_nan=False)+"\n"
                   for row in rows).encode("ascii")


if __name__ == "__main__":
    if sys.argv[1:] not in ([], ["--write"]):
        raise SystemExit("Use --write to generate fixtures, or no arguments to verify")
    cases()
    files = {"inputs.jsonl":dump(inputs), "expected.jsonl":dump(labels),
             "../"+XML.name:XML.read_bytes()}
    files["SHA256SUMS"] = "".join(f"{hashlib.sha256(data).hexdigest()}  {name}\n"
                                   for name,data in files.items()).encode("ascii")
    for name,data in files.items():
        path = HERE/name
        if sys.argv[1:] and path.parent == HERE:
            path.write_bytes(data)
        if path.read_bytes() != data:
            raise ValueError("Mismatch in " + name)
    print(len(inputs),dict(totals))
