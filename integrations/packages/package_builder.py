"""Small offline PEP 517 backend for the single Core reading module."""

import base64
import gzip
import hashlib
from io import BytesIO
import json
from pathlib import Path
import tarfile
import tomllib
import zipfile

HERE = Path(__file__).resolve().parent
PROJECT = tomllib.loads((HERE / "pyproject.toml").read_text(encoding="utf-8"))["project"]
NAME = PROJECT["name"].replace("-", "_")
VERSION = PROJECT["version"]
BASE = f"{NAME}-{VERSION}"
INFO = BASE + ".dist-info"
SOURCE = NAME + "/__init__.py"
CLI = NAME + "/__main__.py"


def contents(name):
    if name == SOURCE and not (HERE / SOURCE).exists():
        # In the checkout keep a single implementation. The source archive
        # carries a byte-for-byte copy and builds independently of the checkout.
        core = HERE.parents[1] / "core"
        npm = json.loads((core / "package.json").read_bytes())
        if npm["version"].replace("-rc.", "rc") != VERSION:
            raise ValueError("Core versions disagree")
        if (core / "LICENSE").read_bytes() != contents("LICENSE"):
            raise ValueError("License differs from Core")
        return (core / "reading/beforeword_reading.py").read_bytes()
    return (HERE / name).read_bytes()


def metadata():
    headers = [
        ("Metadata-Version", "2.4"), ("Name", PROJECT["name"]), ("Version", VERSION),
        ("Summary", PROJECT["description"]), ("Author", PROJECT["authors"][0]["name"]),
        ("Project-URL", "Homepage, " + PROJECT["urls"]["Homepage"]),
        ("Requires-Python", PROJECT["requires-python"]),
        ("License-Expression", PROJECT["license"]), ("License-File", "LICENSE"),
        ("Description-Content-Type", "text/markdown"),
    ]
    return ("".join(f"{k}: {v}\n" for k, v in headers) + "\n").encode() + contents(PROJECT["readme"])


def build_sdist(sdist_directory, config_settings=None):
    filename = BASE + ".tar.gz"
    entries = {name: contents(name) for name in
               ("pyproject.toml", "package_builder.py", "README.md", "LICENSE", SOURCE, CLI)}
    entries["PKG-INFO"] = metadata()
    with (Path(sdist_directory) / filename).open("wb") as raw:
        with gzip.GzipFile(filename="", mode="wb", fileobj=raw, mtime=0) as stream:
            with tarfile.open(mode="w", fileobj=stream, format=tarfile.PAX_FORMAT) as archive:
                for name, data in sorted(entries.items()):
                    info = tarfile.TarInfo(f"{BASE}/{name}")
                    info.mode, info.size, info.mtime = 0o644, len(data), 0
                    archive.addfile(info, BytesIO(data))
    return filename


def build_wheel(wheel_directory, config_settings=None, metadata_directory=None):
    filename = BASE + "-py3-none-any.whl"
    scripts = "".join(f"{k} = {v}\n" for k, v in PROJECT["scripts"].items())
    entries = {
        SOURCE: contents(SOURCE), CLI: contents(CLI),
        f"{INFO}/licenses/LICENSE": contents("LICENSE"),
        f"{INFO}/METADATA": metadata(),
        f"{INFO}/WHEEL": b"Wheel-Version: 1.0\nRoot-Is-Purelib: true\nTag: py3-none-any\n",
        f"{INFO}/entry_points.txt": ("[console_scripts]\n" + scripts).encode(),
    }
    lines = []
    for name, data in entries.items():
        digest = base64.urlsafe_b64encode(hashlib.sha256(data).digest()).rstrip(b"=").decode()
        lines.append(f"{name},sha256={digest},{len(data)}\n")
    entries[f"{INFO}/RECORD"] = ("".join(lines) + f"{INFO}/RECORD,,\n").encode()
    with zipfile.ZipFile(Path(wheel_directory) / filename, "w") as archive:
        for name, data in entries.items():
            info = zipfile.ZipInfo(name, (1980, 1, 1, 0, 0, 0))
            info.create_system = 3
            info.external_attr = 0o100644 << 16
            archive.writestr(info, data, compress_type=zipfile.ZIP_DEFLATED, compresslevel=9)
    return filename
