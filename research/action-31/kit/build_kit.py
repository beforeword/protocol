"""Kirill Shebetov · build the public extraction kit from an explicit file list."""
import argparse
from hashlib import sha256
from io import BytesIO
import json
from pathlib import Path
import posixpath
import re
import subprocess
import sys
from tempfile import TemporaryDirectory
from zipfile import ZipFile, ZipInfo, ZIP_DEFLATED

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
PREFIX = "beforeword-extraction/"
SUMMARY = "research/action-31/summary.json"

# No directory discovery. The four logs and the prompt bundle are the earlier PUBLIC study.
SOURCES = {
    "core": ("LICENSE",),
    "core/reading": ("beforeword_reading.py", "durable.py", "test_durable.py"),
    "integrations/host-extract": ("README.md", "README.ru.md", "index.mjs", "index.d.mts", "test.mjs",
                                  "host_extract.py", "test_python.py"),
    "integrations/wasm": ("beforeword.wasm", "beforeword.c", "build.sh", "bridge.mjs", "test.mjs",
                          "durable_wasm.py", "test_host.py"),
    "research/action-30": ("paths.json", "prompts.json", "models.json", "summary.json", "lock.json"),
    "research/action-30/logs": ("m0-instruction.jsonl", "m1-instruction.jsonl",
                                "m2-instruction.jsonl", "m3-instruction.jsonl"),
    "research/action-31": ("plan.md", "design.md", "lock.json", "candidate-en.txt", "candidate-ru.txt",
                           "local.mjs", "measure.py"),
    "research/action-31/audit": ("audit.json", "audit.py", "cases.html", "cases.template.html",
                                 "local.mjs", "test.py", "test.cjs", "README.md"),
    "research/action-31/kit": ("README.md", "build_kit.py", "check.py", "run_python.py"),
}
ALLOW = tuple(parent + "/" + name for parent, names in SOURCES.items() for name in names)


def require(test, why):
    if not test:
        raise ValueError(why)


def unique(pairs):
    result = dict(pairs)
    require(len(result) == len(pairs), "Duplicate summary key")
    return result


def validate_summary(raw, prior):
    require(0 < len(raw) <= 262144, "Unexpected summary size")
    data = json.loads(raw.decode("utf-8"), object_pairs_hook=unique)
    require(type(data) is dict and set(data) == {"author","completions","models","local","runs","changes"},
            "Review summary before distribution")
    require(data["author"] == "Kirill Shebetov" and type(data["completions"]) is int and data["completions"] > 0,
            "Missing author or response count")
    names = [row["id"] for row in json.loads(prior)]
    require(data["models"] == names and data["runs"] and data["local"] and data["changes"],
            "Incomplete public summary")

    def aggregate(value, depth=0):
        require(depth <= 10, "Unexpected nesting")
        if type(value) is dict:
            for key, item in value.items():
                require(re.fullmatch(r"[A-Za-z0-9_.:+/-]{1,96}", key), "Unexpected summary key")
                require(key.lower() not in {"prompt","prompts","messages","receipt","receipts","source","private",
                                            "request","logs","credentials","secret","seed","answers","raw","text"},
                        "Unreviewed summary field")
                aggregate(item, depth+1)
        elif type(value) is list:
            require(len(value) <= 128, "No row-level summary arrays")
            for item in value:
                aggregate(item, depth+1)
        elif type(value) is str:
            require(value in names or re.fullmatch(r"[A-Za-z0-9_.:+/-]{1,64}", value),
                    "No free text in summary")
        else:
            require(type(value) in (int,float) and -1e18 <= value <= 1e18, "Unexpected summary value")
    for key in ("runs", "local", "changes"):
        aggregate(data[key])


def load(name):
    path = ROOT / name
    require(path.resolve() == path and path.is_file(), "Missing or linked source " + name)
    raw = path.read_bytes()
    require(not any(flag in raw for flag in (b"/" + b"Users/", b"/" + b"tmp/bw-", b"PRIVATE" + b" KEY",
                                               b"github" + b"_pat_")), "Private marker " + name)
    return raw


def portable(name, raw):
    # File URLs cannot resolve the website's root-relative navigation.
    if name in ("research/action-31/audit/cases.html", "research/action-31/audit/cases.template.html"):
        return re.sub(rb"""(["'])(/(?:ru/)?protocol/ai-labs/)""", rb"\1https://beforeword.xyz\2", raw)
    if name == "research/action-31/audit/README.md":
        return raw.replace(b"](../../action-30/README.md)",
                           b"](https://github.com/beforeword/protocol/tree/3.0.0-rc.5/research/action-30)")
    if name in ("integrations/host-extract/README.md", "integrations/host-extract/README.ru.md"):
        return re.sub(rb"\]\((?:\.\./wasm/README|\.\./\.\./core/reading/DURABLE)(?:\.ru)?\.md\)",
                      b"](../../README.md#runtime)", raw)
    return raw


def collect(preview):
    files = {name: portable(name, load(name)) for name in ALLOW}
    if preview:
        files["PREVIEW.txt"] = b"Local test package. No action-31 summary included. Do not distribute.\n"
    else:
        raw = load(SUMMARY)
        validate_summary(raw, files["research/action-30/models.json"])
        files[SUMMARY] = raw

    def relink(match):
        link = match[1]
        if link.startswith(("#", "https://")):
            return match[0]
        return "](" + posixpath.normpath("research/action-31/kit/" + link) + ")"

    readme = files["research/action-31/kit/README.md"].decode("utf-8")
    top = re.sub(r"\]\(([^)]+)\)", relink, readme)
    if preview:
        top = "**PREVIEW · Без итоговой сводки**\n\n" + top
    else:
        top = top.replace("`research/action-31/summary.json`", "[summary.json](" + SUMMARY + ")")
    files["README.md"] = top.encode("utf-8")
    for name, raw in files.items():
        if not name.endswith(".md"):
            continue
        for url in re.findall(r"\]\(([^)]+)\)", raw.decode("utf-8")):
            if url.startswith(("https://", "#")):
                continue
            path = posixpath.normpath(posixpath.join(posixpath.dirname(name), url.split("#")[0]))
            require(path in files or any(f.startswith(path + "/") for f in files), name+" -> "+url)
    files["SHA256SUMS"] = "".join(f"{sha256(v).hexdigest()}  {n}\n" for n,v in sorted(files.items())).encode()
    require(set(files) == set(ALLOW) | {"README.md","SHA256SUMS", "PREVIEW.txt" if preview else SUMMARY},
            "Unexpected payload")
    return files


def build(files):
    stream = BytesIO()
    with ZipFile(stream, "w") as archive:
        for path, raw in sorted(files.items()):
            item = ZipInfo(PREFIX + path, (2026,12,30,0,0,0))
            item.create_system = 3
            item.external_attr = (0o100755 if path.endswith(".sh") else 0o100644) << 16
            archive.writestr(item, raw, compress_type=ZIP_DEFLATED, compresslevel=9)
    return stream.getvalue()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("destination", type=Path, nargs="?")
    parser.add_argument("--preview", action="store_true", help="test without loading a final summary or saving a ZIP")
    parser.add_argument("--wasmtime", action="store_true", help="also run Python with Wasmtime 51.0.0")
    parser.add_argument("--replay-python", action="store_true", help="also replay all earlier paths with SQLite")
    opts = parser.parse_args()
    if opts.preview == bool(opts.destination):
        parser.error("Use --preview alone or supply a final destination")
    files = collect(opts.preview)
    data = build(files)
    with TemporaryDirectory() as tmp:
        with ZipFile(BytesIO(data)) as archive:
            require(not archive.comment and archive.testzip() is None, "Damaged ZIP")
            require(not any(x.comment or x.extra for x in archive.infolist()), "Unexpected ZIP metadata")
            require(archive.namelist() == [PREFIX+n for n in sorted(files)], "Unexpected archive entry")
            archive.extractall(tmp)
        home = Path(tmp) / PREFIX
        args = [sys.executable,"-IB","research/action-31/kit/check.py"]
        if opts.wasmtime or opts.replay_python:
            args.append("--wasmtime")
        subprocess.run(args, check=True, cwd=home)
        if opts.replay_python:
            subprocess.run([sys.executable,"-IB","research/action-31/kit/run_python.py"], cwd=home, check=True)
    require(data == build(collect(opts.preview)), "Changed inputs or non-reproducible build")
    if not opts.preview:
        dest = opts.destination.resolve()
        require(dest.suffix == ".zip" and not dest.is_relative_to(ROOT), "Choose an external .zip destination")
        dest.parent.mkdir(parents=True, exist_ok=True)
        if dest.exists():
            require(dest.read_bytes() == data, "Different output already exists")
        else:
            with dest.open("xb") as stream:
                stream.write(data)
    print("PREVIEW · no file saved" if opts.preview else "FINAL", len(files), "files", len(data), "bytes",
          "SHA-256", sha256(data).hexdigest())


if __name__ == "__main__":
    main()
