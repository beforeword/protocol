"""Kirill Shebetov · beforeword.xyz · reproducible Beforeword 2.11 offline archive."""
import argparse
import hashlib
import io
import json
import os
from pathlib import Path
import posixpath
import re
import tempfile
import zipfile

ROOT = Path(__file__).resolve().parents[3]
NAME = "beforeword-2.11"
KIT = "research/action-41/kit"
STUDY = "research/action-41"
# No recursive directory collection. Inputs consist solely of this allowlist.
SECTIONS = {
    "core": "LICENSE",
    "integrations/wasm": "beforeword.wasm bridge.mjs beforeword.c",
    "integrations/decision/operation": "index.mjs index.d.mts scope.mjs scope.d.mts",
    "integrations/decision/bound": "index.mjs index.d.mts test.mjs failures.mjs failures.test.mjs README.md failures.md",
    "integrations/decision/durable": "index.mjs index.d.mts test.mjs stress.mjs worker.mjs README.md README.ru.md",
    "integrations/decision/local211": "gateway.mjs chat.mjs inspect.mjs mcp.mjs demo.mjs test.mjs README.md README.ru.md",
    "integrations/standards/one-use": "inputs.jsonl expected.jsonl replay.mjs verify.py README.md",
    "research/action-36/fields": "choices.mjs",
    # The independent synthetic path and operation regression tests refer to these
    # previously published fixtures. None are model response logs.
    "research/action-39": "examples.json keys.json independent.json",
    "research/action-39/dev": "selection.json",
    "research/action-39/contrast": "challenge.json answers.json",
    "research/action-39/en": "operation.txt field.txt check.txt",
    "research/action-39/ru": "operation.txt field.txt check.txt",
    STUDY+"/reading": "inspect_text.py test.py en.txt ru.txt en.md ru.md",
    STUDY+"/public": "commands.json",
    STUDY+"/operations": "closed.py closed.md test_closed.py check.py gen.py guard.py selector.py history.json examples.json en.txt ru.txt README.md README.ru.md",
    STUDY+"/paths": "validate.py paired.py replay.mjs test.py en-check.txt ru-check.txt en-field.txt ru-field.txt README.md",
    STUDY+"/follow": "route.py read.txt extras.json measure2.py plan.md",
    KIT: "build.py verify.py frozen.json README.md README.ru.md",
}


def require(ok, message):
    if not ok:
        raise ValueError(message)


def digest(data):
    return hashlib.sha256(data).hexdigest()


def source(rel):
    p = ROOT/rel
    require(p.resolve() == p and p.is_file(), "Expected a regular file: "+rel)
    return p.read_bytes()


def collect():
    result = {}
    for folder, names in SECTIONS.items():
        for n in names.split():
            key = folder + "/" + n
            raw = source(key)
            require(raw and key not in result, key)
            if key.endswith("/bound/failures.md"):
                raw = raw.split(b"\nIn the checkout, add the public comparison")[0]
            if key == "integrations/standards/one-use/README.md":
                remote = b"https://github.com/beforeword/protocol/blob/main/integrations/"
                raw = raw.replace(b"](../README.md)", b"]("+remote+b"standards/README.md)")
                raw = raw.replace(b"](../../interop/README.md)", b"]("+remote+b"interop/README.md)")
            result[key] = raw
    frozen = json.loads(result[KIT + "/frozen.json"])
    for path, expected in frozen.items():
        require(digest(result[path]) == expected, "Changed frozen input: "+path)
    result["metadata.json"] = (json.dumps(
        {"author":"Kirill Shebetov","homepage":"https://beforeword.xyz/"},
        indent=2)+"\n").encode()
    # The package landing pages duplicate the guides with paths relative to the ZIP root.
    for filename in ["README.md","README.ru.md"]:
        guide = result[KIT+"/"+filename]
        result[filename] = guide.replace(b"](../../../",b"](").replace(
            b"](build.py)",b"]("+KIT.encode()+b"/build.py)").replace(
            b"](verify.py)",b"]("+KIT.encode()+b"/verify.py)")
    for path, raw in result.items():
        if not path.endswith(".md"):
            continue
        for href in re.findall(r"\]\(([^)]+)\)",raw.decode("utf-8")):
            dest = href.split("#",1)[0]
            if not dest or dest.startswith("https://"):
                continue
            target = posixpath.normpath(posixpath.join(posixpath.dirname(path),dest))
            require(target in result, f"Missing link in {path}: {href}")
    result["SHA256SUMS"] = "".join(digest(result[k])+"  "+k+"\n" for k in sorted(result)).encode()
    return result


def archive(files):
    stream = io.BytesIO()
    with zipfile.ZipFile(stream,"w",compression=zipfile.ZIP_STORED,allowZip64=False) as out:
        for key in sorted(files):
            entry = zipfile.ZipInfo(NAME+"/"+key, (1980,1,1,0,0,0))
            entry.create_system = 3
            entry.external_attr = 0o100644 << 16
            out.writestr(entry,files[key])
    raw = stream.getvalue()
    with zipfile.ZipFile(io.BytesIO(raw)) as z:
        require(not z.comment and not z.testzip(),"Invalid ZIP")
        require(z.namelist()==[NAME+"/"+k for k in sorted(files)],"ZIP member mismatch")
        for info in z.infolist():
            require(not info.extra and not info.comment and info.flag_bits==0, "Unexpected ZIP fields")
    return raw


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output",type=Path)
    args = parser.parse_args()
    files = collect()
    data = archive(files)
    dest = args.output
    require(dest.suffix.lower()==".zip" and not dest.is_symlink(),"Choose a regular .zip path")
    dest.parent.mkdir(parents=True,exist_ok=True)
    with tempfile.NamedTemporaryFile(dir=dest.parent, delete=False) as temp:
        temp.write(data)
    try:
        os.replace(temp.name,dest)
    finally:
        Path(temp.name).unlink(missing_ok=True)
    print(f"{len(files)} files · {len(data)} bytes · SHA-256 {digest(data)}")


if __name__=="__main__":
    main()
