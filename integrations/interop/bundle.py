"""Create and verify the standalone kit from a complete checkout."""
import argparse
import hashlib
from io import BytesIO
import json
from pathlib import Path
import re
import subprocess
import sys
import tempfile
import zipfile

HERE = Path(__file__).resolve().parent
CORE = HERE.parents[1] / "core"


def bundle():
    payload = {n: (HERE / n).read_bytes() for n in (
        "README.md", "README.ru.md", "inputs.jsonl", "expected.jsonl", "SHA256SUMS",
        "verify.py", "reference.py", "reference.mjs")}
    for n in ("dist/index.js", "dist/record.js", "reading/index.mjs", "reading/beforeword_reading.py", "LICENSE"):
        payload["runtime/core/" + n] = (CORE / n).read_bytes()
    payload["runtime/core/package.json"] = b'{"type":"module"}\n'
    stream = BytesIO()
    with zipfile.ZipFile(stream, "w") as archive:
        for name, data in sorted(payload.items()):
            info = zipfile.ZipInfo("beforeword-interop-2.9/" + name, (1980,1,1,0,0,0))
            info.create_system = 3
            info.external_attr = 0o100644 << 16
            archive.writestr(info, data, compress_type=zipfile.ZIP_DEFLATED, compresslevel=9)
    return stream.getvalue()


def check(folder):
    subprocess.run([sys.executable, "-IB", HERE/"rebuild.py"], check=True)
    data = bundle()
    if data != bundle():
        raise ValueError("Non-reproducible archive")
    folder.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=folder.parent) as tmp:
        with zipfile.ZipFile(BytesIO(data)) as archive:
            if archive.testzip() is not None:
                raise ValueError("Damaged archive")
            archive.extractall(tmp)
        home = Path(tmp) / "beforeword-interop-2.9"
        subprocess.run([sys.executable, "-IB", "verify.py", "--self-test"], cwd=home, check=True)
        for lang in ("README.md", "README.ru.md"):
            source, answer = re.findall(r"```json\n(.*?)\n```", (home/lang).read_text(encoding="utf-8"), re.S)
            for program in ([sys.executable,"-IB","reference.py"], ["node","reference.mjs"]):
                result = subprocess.check_output(program, cwd=home, input=(source+"\n").encode())
                if json.loads(result) != json.loads(answer):
                    raise ValueError("Example mismatch: " + lang)
    dest = folder / "beforeword-interop-2.9.zip"
    if dest.exists() and dest.read_bytes() != data:
        raise FileExistsError("Another archive already exists")
    if not dest.exists():
        dest.write_bytes(data)
    print(hashlib.sha256(data).hexdigest(), dest.name)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, required=True)
    check(parser.parse_args().out.resolve())
