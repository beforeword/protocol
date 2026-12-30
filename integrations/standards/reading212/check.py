"""Kirill Shebetov · beforeword.xyz · 2.12 record-map comparison without model answers."""
import argparse
from collections import Counter
from decimal import Decimal
from hashlib import sha256
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
from tempfile import TemporaryDirectory, TemporaryFile

HERE = Path(__file__).resolve().parent
STD = HERE.parent
ROOT = STD.parents[1]
PYTHON_MAP = ROOT / "core/reading/beforeword_reading.py"
GO = STD / "implementations/go/main.go"
JS = STD / "lab/reference.mjs"
DRAFT = STD / "submission/draft-shebetov-beforeword-protocol-00.xml"
sys.path.insert(0, str(PYTHON_MAP.parent))
from beforeword_reading import record_input

HEADER = dict(protocol="beforeword/1.0", status="RECORD_ONLY", authority="NONE",
              encoding="UTF-8", finalMeaningAllowed=False)


def require(ok, message):
    if not ok:
        raise ValueError(message)


def line(obj):
    """Stable local comparison encoding. It is not a wire format requirement."""
    return (json.dumps(obj, ensure_ascii=True, sort_keys=True, separators=(",", ":"),
                       allow_nan=False)+"\n").encode("ascii")


def rows(path):
    obj = json.loads(path.read_bytes())
    source = obj["rows"] if isinstance(obj, dict) else obj
    # Project immediately. No response, reference selection or label fields are used.
    items = sorted((r["id"],r["lang"],r["text"]) for r in source if r["kind"] == "copy")
    require(len(items) == len({i for i,_,_ in items}) == 3000, "Expected 3,000 distinct copy IDs")
    require(Counter(lang for _,lang,_ in items) == {"en":1500,"ru":1500}, "Wrong language counts")
    for key, lang, text in items:
        require(type(key) is str and key and type(text) is str, "Invalid source")
        require(text.count("[") == text.count("]") == 1 and text.index("[") < text.index("]"),
                "Expected one ordered pair of ASCII brackets")
        yield key,lang,text


def units(s):
    return len(s.encode("utf-16-le"))//2


def vectors(text, counts):
    """Use strict codecs and the Python record implementation as separate checks."""
    raw = text.encode("utf-8")
    wide = text.encode("utf-16-le")
    first, last = text.index("[")+1, text.index("]")
    selected = text[first:last]
    original = record_input(raw)["record"]

    # Derive both axes from encoded scalar widths with no normalization.
    byte, unit = [0], [0]
    digits, cells, values, slots = [], [], [], []
    for i,c in enumerate(text):
        n = len(c.encode("utf-8"))
        digits.append(str(n))
        byte.append(byte[-1]+n)
        unit.append(unit[-1]+units(c))
        cell = dict(id=i, byteStart=byte[i], byteEnd=byte[i+1],
                    utf16Start=unit[i], utf16End=unit[i+1])
        cells.append(cell)
        values.append(dict(**cell, value=c, codePoint=f"U+{ord(c):04X}"))
        slots.append({"from":i,"to":i+1})
    require(line(original) == line(dict(**HEADER,source=text,cells=values,slots=slots)),
            "Python reference record differs from direct encoding")
    recovered = "".join(cell["value"] for cell in original["cells"]).encode("utf-8")
    require(recovered == raw and byte[-1] == len(raw) and unit[-1]*2 == len(wide),
            "Source recovery failed")
    widths = "".join(digits)
    structure = dict(**HEADER, cells=cells, slots=slots)
    compact = dict(**HEADER, widths=widths)
    yield dict(op="map",hex=raw.hex()), dict(record=original, structure=structure,
        compact=compact, expanded=structure, recovered=recovered.hex())
    yield dict(op="utf16",units=[int.from_bytes(wide[i:i+2],"little")
                                 for i in range(0,len(wide),2)]),dict(hex=raw.hex())

    left, right = len(text[:first].encode("utf-8")), len(text[:last].encode("utf-8"))
    start, end = units(text[:first]), units(text[:last])
    require((left,right,start,end) == (byte[first],byte[last],unit[first],unit[last]),
            "Prefix and scalar offsets differ")
    require(raw[left:right] == selected.encode("utf-8") and
            wide[2*start:2*end].decode("utf-16-le") == selected and
            "".join(c["value"] for c in original["cells"][first:last]) == selected,
            "Selected source differs between axes")
    span = {"from":first, "to":last}
    yield dict(**span, op="span",widths=widths), dict(**span, byteStart=left,
        byteEnd=right,utf16Start=start,utf16End=end)

    counts.update(sources=1, scalars=len(text), utf8_bytes=len(raw), utf16_units=len(wide)//2,
                  selected_scalars=len(selected), selected_utf8_bytes=right-left,
                  selected_utf16_units=end-start, beforeword_selections=int("beforeword" in selected))
    # Check every integer position, including the terminal boundary, every
    # interior UTF-8 byte or surrogate split, and one position past the end.
    for axis, offsets in (("byte",byte),("utf16",unit)):
        valid = {offset:index for index,offset in enumerate(offsets)}
        for offset in range(offsets[-1]+2):
            if offset in valid:
                result = {"index":valid[offset]}
                counts[axis+"_boundaries"] += 1
            elif offset > offsets[-1]:
                result = {"error":"INVALID_RANGE"}
                counts[axis+"_past_end"] += 1
            else:
                result = {"error":"NOT_BOUNDARY","offset":offset}
                counts[axis+"_interior"] += 1
            yield dict(op="boundary",widths=widths,axis=axis,offset=offset),result


def prepare(path, requests, reference):
    digest, wire, results = sha256(), sha256(), sha256()
    stats = {"en":Counter(),"ru":Counter()}
    count = 0
    for item, lang, text in rows(path):
        digest.update(line([item,lang,text]))
        for query, answer in vectors(text,stats[lang]):
            count += 1
            qid = f"r{count:06d}"
            request = line(dict(id=qid,**query))
            expected = line(dict(id=qid,result=answer))
            require(len(expected) <= 65536, "Response too long for the lab profile")
            requests.write(request)
            reference.write(expected)
            wire.update(request)
            results.update(expected)
    totals = stats["en"] + stats["ru"]
    return dict(corpus_sha256=digest.hexdigest(),queries=count,query_sha256=wire.hexdigest(),
                comparison_sha256=results.hexdigest(),languages=stats,total=totals)


def number(text):
    # A spelling such as 1e0 can still denote an integer. Avoid binary rounding
    # that would turn a fraction or a negative zero into an acceptable index.
    value = Decimal(text)
    require(value.is_finite() and not value.is_signed() and
            value <= 9007199254740991 and value == value.to_integral_value(),
            "Unexpected numeric field")
    return int(value)


def unique(pairs):
    d = dict(pairs)
    require(len(d) == len(pairs), "Duplicate JSON member")
    return d


def compare(stream, reference, count):
    reference.seek(0)
    digest = sha256()
    for i in range(1,count+1):
        raw = stream.readline(65537)
        require(len(raw) <= 65536 and raw.endswith(b"\n"), f"Missing or malformed reply {i}")
        value = line(json.loads(raw.decode("utf-8"), object_pairs_hook=unique,
                                parse_float=number,parse_int=number,parse_constant=number))
        require(value == reference.readline(), f"Comparison failed at reply {i}")
        digest.update(value)
    require(not stream.read(1) and not reference.read(1), "Extra replies")
    return digest.hexdigest()


def run(cmd, requests, reference, report, cwd):
    requests.seek(0)
    with TemporaryFile() as replies:
        subprocess.run(cmd,check=True,cwd=cwd,stdin=requests,stdout=replies,timeout=300)
        replies.seek(0)
        return compare(replies,reference,report["queries"])


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("subjects",type=Path,help="Public 2.12 subjects JSON")
    option = cli.add_mutually_exclusive_group()
    option.add_argument("--check",action="store_true",help="Compare the full run with summary.json")
    option.add_argument("--emit",type=Path,help="Write the input-only lab JSONL to a new file")
    option.add_argument("--candidate",type=Path,help="Check replies from a separate implementation")
    args = cli.parse_args()
    with TemporaryFile() as requests, TemporaryFile() as reference:
        report = prepare(args.subjects,requests,reference)
        if args.emit or args.candidate:
            published = json.loads((HERE/"summary.json").read_bytes())
            for field in ("corpus_sha256","query_sha256","queries","comparison_sha256"):
                require(report[field] == published[field], "Corpus or check changed: "+field)
        if args.emit:
            requests.seek(0)
            with args.emit.open("xb") as dest:
                shutil.copyfileobj(requests,dest)
            print(f"INPUT · {report['queries']} requests · SHA-256 {report['query_sha256']}")
            return
        if args.candidate:
            with args.candidate.open("rb") as stream:
                observed = compare(stream,reference,report["queries"])
            print(f"PASS · candidate · {report['queries']} replies · SHA-256 {observed}")
            return
        with TemporaryDirectory() as tmp:
            env = dict(os.environ,GOTOOLCHAIN="local",GOWORK="off",GOPROXY="off",GOENV="off")
            binary = str(Path(tmp).resolve()/"recordmap")
            subprocess.run(["go","build","-buildvcs=false","-o",binary,str(GO)],
                           env=env,check=True,cwd=tmp,timeout=240)
            report["go_sha256"] = run([binary],requests,reference,report,tmp)
            report["javascript_sha256"] = run(["node",str(JS)],requests,reference,report,tmp)
    require(report["go_sha256"] == report["javascript_sha256"] == report["comparison_sha256"],
            "Reply streams differ")
    report.update(author="Kirill Shebetov",draft=DRAFT.stem,protocol="beforeword/1.0",
                  draft_sha256=sha256(DRAFT.read_bytes()).hexdigest(),
                  selected_spans_agree=report["total"]["sources"], mismatches=0)
    raw = (json.dumps(report,indent=2,sort_keys=True)+"\n").encode()
    if args.check:
        require(raw == (HERE/"summary.json").read_bytes(), "Recorded comparison changed")
        print(f"PASS · {report['queries']} queries per implementation · "
              f"{report['selected_spans_agree']} selected spans")
    else:
        sys.stdout.buffer.write(raw)


if __name__ == "__main__":
    main()
