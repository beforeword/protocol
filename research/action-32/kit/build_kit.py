"""Build a deterministic offline decision kit. Kirill Shebetov · beforeword.xyz."""
import argparse
from hashlib import sha256
from io import BytesIO
import json
from pathlib import Path
import re
import subprocess
import sys
from tempfile import TemporaryDirectory
from zipfile import ZipFile, ZipInfo, ZIP_STORED

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
TOP = "beforeword-decision"
METADATA = {
    "name": "beforeword-decision", "author": "Kirill Shebetov", "homepage": "https://beforeword.xyz/",
    "description": "Offline one-use decision host for exact extraction in JavaScript and Python",
}
# Closed list of inputs. No study responses, tasks, answer files, scores or runtime caches.
FILES = {
    "core": ("LICENSE",),
    "core/reading": ("beforeword_reading.py","durable.py","test_durable.py"),
    "integrations/wasm": ("beforeword.c","beforeword.wasm","build.sh","bridge.mjs","durable_wasm.py","test.mjs"),
    "integrations/decision": ("index.mjs","index.d.mts","test.mjs"),
    "integrations/decision/python": ("decision.py","demo.py","test_decision.py","parity.mjs","README.md"),
    "research/action-32/en": ("read.txt","draft.txt","decide.txt"),
    "research/action-32/ru": ("read.txt","draft.txt","decide.txt"),
    "research/action-32/kit": ("demo.mjs","verify.py","build_kit.py"),
}


def source(path):
    if path.resolve()!=path or not path.is_file():
        raise ValueError(f"Expected regular file {path.name}")
    return path.read_bytes()


def members():
    files = {folder+"/"+name:source(ROOT/folder/name) for folder,names in FILES.items() for name in names}
    # Repository guides live beside this builder. In the unpacked kit they are at its root.
    metadata = (json.dumps(METADATA,ensure_ascii=False,indent=2)+"\n").encode()
    guide = HERE
    if not (HERE/"README.md").exists():
        if source(ROOT/"metadata.json")!=metadata:
            raise ValueError("Unrecognized kit")
        guide = ROOT
    for name in ("README.md","README.ru.md"):
        doc = source(guide/name)
        files[name] = doc.replace(b"](../../../",b"](") if guide==HERE else doc
    files["metadata.json"] = metadata
    if sha256(files["integrations/wasm/beforeword.wasm"]).hexdigest()!=(
            "cbee3a8492f9ff14d5589c6f39bc6b0a7ec562c5504f0767c251f69d222e9d2f"):
        raise ValueError("Unexpected WebAssembly module")
    for name,data in files.items():
        if name.endswith(".md"):
            for href in re.findall(r"\]\(([^)]+)\)",data.decode("utf-8")):
                if href.startswith(("https://","#")):
                    continue
                path = ((ROOT/name).parent/href.split("#")[0]).resolve().relative_to(ROOT)
                if str(path) not in files:
                    raise ValueError(f"Broken kit link {name} / {href}")
    files["SHA256SUMS"] = "".join(sha256(data).hexdigest()+"  "+name+"\n"
                                    for name,data in sorted(files.items())).encode()
    return files


def pack(files):
    stream = BytesIO()
    # Stored entries avoid a dependency on a compressor version or local timezone.
    with ZipFile(stream,"w",compression=ZIP_STORED) as archive:
        for name,data in sorted(files.items()):
            info = ZipInfo(TOP+"/"+name,(1980,1,1,0,0,0))
            info.create_system = 3
            info.external_attr = 0o100644<<16
            archive.writestr(info,data)
    return stream.getvalue()


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output",type=Path)
    parser.add_argument("--wasmtime",action="store_true",help="Run both runtimes after extraction")
    args=parser.parse_args()
    if args.output.is_symlink() or args.output.resolve().is_relative_to(ROOT):
        parser.error("Choose an output path outside the project or unpacked kit")
    files=members()
    data=pack(files)
    if data!=pack(members()):
        raise ValueError("Rebuild mismatch")
    with ZipFile(BytesIO(data)) as archive, TemporaryDirectory() as tmp:
        expected=[TOP+"/"+name for name in sorted(files)]
        if archive.namelist()!=expected or archive.testzip() is not None:
            raise ValueError("Invalid ZIP contents")
        archive.extractall(tmp)
        folder=Path(tmp)/TOP
        if not all((folder/name).read_bytes()==raw for name,raw in files.items()):
            raise ValueError("Extraction mismatch")
        command=[sys.executable,"-IB","research/action-32/kit/verify.py"]
        if args.wasmtime:
            command.append("--wasmtime")
        subprocess.run(command,cwd=folder,check=True,timeout=600)
    args.output.parent.mkdir(exist_ok=True,parents=True)
    if args.output.exists():
        if args.output.read_bytes()!=data:
            raise FileExistsError("Refusing to replace a different archive")
    else:
        with args.output.open("xb") as f:
            f.write(data)
    print(f"{len(files)} files · {len(data)} bytes · SHA-256 {sha256(data).hexdigest()}")


if __name__=="__main__":
    main()
