"""Build and exercise a standalone reproducible local demo."""
import argparse
import hashlib
from io import BytesIO
from pathlib import Path
import subprocess
import sys
import tempfile
import zipfile

HERE = Path(__file__).resolve().parent
NAME = "beforeword-gateway-2.9"


def bundle():
    stream = BytesIO()
    with zipfile.ZipFile(stream, "w") as archive:
        for name in ("README.md", "README.ru.md", "beforeword_gateway.py", "demo.py", "test_gateway.py"):
            info = zipfile.ZipInfo(NAME + "/" + name, (1980, 1, 1, 0, 0, 0))
            info.create_system = 3
            info.external_attr = 0o100644 << 16
            archive.writestr(info, (HERE / name).read_bytes(), compress_type=zipfile.ZIP_DEFLATED, compresslevel=9)
    return stream.getvalue()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    parser.add_argument("--http", action="store_true", help="Also test the uvicorn loopback")
    args = parser.parse_args()
    data = bundle()
    if data != bundle():
        raise ValueError("Non-reproducible archive")
    args.output.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=args.output.parent) as tmp:
        with zipfile.ZipFile(BytesIO(data)) as archive:
            if archive.testzip() is not None:
                raise ValueError("Damaged archive")
            archive.extractall(tmp)
        test = [sys.executable, "-IB", "test_gateway.py", "-v"]
        if args.http:
            test.append("--http")
        subprocess.run(test, cwd=Path(tmp) / NAME, check=True)
    dest = args.output / (NAME + ".zip")
    if dest.exists() and dest.read_bytes() != data:
        raise FileExistsError("A different archive already exists")
    if not dest.exists():
        dest.write_bytes(data)
    print(hashlib.sha256(data).hexdigest(), dest.name)
