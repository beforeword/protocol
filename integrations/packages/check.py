"""Build the wheel and sdist, install both offline, and compare the npm example."""

from __future__ import annotations

import argparse
import base64
import csv
import hashlib
import io
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tarfile
import tempfile
import venv
import zipfile

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(HERE))
import package_builder as builder

if not __debug__:
    raise RuntimeError("Keep assertions enabled for these checks.")


def check_files(wheel, source):
    core = (ROOT / "core/reading/beforeword_reading.py").read_bytes()
    with zipfile.ZipFile(wheel) as archive:
        files = {n: archive.read(n) for n in archive.namelist()}
        assert len(files) == len(archive.namelist()) == 10
        assert files[builder.SOURCE] == core
        assert files[builder.ADAPTER] == (ROOT / "integrations/wasm/run_python.py").read_bytes()
        assert files[builder.BINARY] == (ROOT / "integrations/wasm/beforeword.wasm").read_bytes()
        record = builder.INFO + "/RECORD"
        rows = list(csv.reader(io.StringIO(files[record].decode())))
        assert len(rows) == len(files) and {row[0] for row in rows} == files.keys()
        for name, digest, size in rows:
            if name == record:
                assert digest == size == ""
                continue
            expected = base64.urlsafe_b64encode(hashlib.sha256(files[name]).digest()).decode().rstrip("=")
            assert digest == "sha256=" + expected and int(size) == len(files[name])
        metadata = files[builder.INFO + "/METADATA"]
        assert b"Provides-Extra: wasm\n" in metadata
        assert b'Requires-Dist: wasmtime==51.0.0; extra == "wasm"\n' in metadata
        assert b"Author: Kirill Shebetov\n" in metadata
        assert b"Project-URL: Homepage, https://beforeword.xyz/\n" in metadata
        assert all(b"Generator:" not in data for data in files.values())
        assert not any(name.endswith((".jws", ".p7s", ".asc", ".sig")) for name in files)
    with tarfile.open(source, "r:gz") as archive:
        assert all(n.isfile() and n.name.startswith(builder.BASE + "/") and ".." not in Path(n.name).parts
                   and n.uid == n.gid == n.mtime == 0 and not n.uname and not n.gname for n in archive)
        assert archive.extractfile(builder.BASE + "/" + builder.SOURCE).read() == core
        assert archive.extractfile(builder.BASE + "/PKG-INFO").read() == metadata


def check_demo(data):
    text = b"Note  [key beforeword] for later."
    expected = {"original": text.decode(), "changed": text[:-1].decode()+"!", "paths": {}}
    for name in ("same", "changed", "grant", "quoted", "renewed", "spent"):
        valid = name in ("same", "grant", "renewed")
        expected["paths"][name] = dict(step="RETURN" if valid else "HALT", accepted=valid,
                                       output="key beforeword" if valid else None)
    assert json.loads(data) == expected


CONTROLS = """
import importlib.metadata as metadata
import sys
from pathlib import Path
import beforeword_reading as installed
assert Path(installed.__file__).resolve().is_relative_to(Path(sys.prefix).resolve())
assert metadata.version("beforeword-reading") == sys.argv[2]
root = Path(sys.argv[1])
module = root / 'core' / 'reading' / 'beforeword_reading.py'
assert Path(installed.__file__).read_bytes() == module.read_bytes()
# Load the released controls after importing the installed module into sys.modules.
import runpy
suite = runpy.run_path(str(module.with_name("check.py")))
assert suite["ByteReading"] is installed.ByteReading
suite['host_checks']()
checks = list(suite['paths']()) + list(suite['controls']())
study = root / 'research' / 'reading-29'
if (study / 'groups.json').exists():
    checks.extend(suite['study_paths'](study))
for n, (steps, expected) in enumerate(checks):
    assert suite['execute'](steps) == expected, n
print(len(checks), "controls passed")
"""


def verify(out, npm):
    out.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix="test-", dir=out.parent) as temp:
        base = Path(temp)
        env = dict(os.environ, TMPDIR=temp, TEMP=temp, TMP=temp, PIP_CONFIG_FILE=os.devnull,
                   npm_config_cache=str(base/"npm-cache"), npm_config_update_notifier="false",
                   npm_config_offline="true", npm_config_audit="false", npm_config_fund="false",
                   npm_config_ignore_scripts="true", PIP_DISABLE_PIP_VERSION_CHECK="1",
                   PIP_NO_INDEX="1", PIP_NO_CACHE_DIR="1", PYTHONDONTWRITEBYTECODE="1")

        def run(*args, cwd=base):
            result = subprocess.run(args, cwd=cwd, env=env, capture_output=True, timeout=180)
            if result.returncode:
                raise RuntimeError((args, result.stdout[-1000:], result.stderr[-2000:]))
            return result.stdout

        wheel = base / builder.build_wheel(base)
        source = base / builder.build_sdist(base)
        other = base / "repeat"
        other.mkdir()
        assert wheel.read_bytes() == (other / builder.build_wheel(other)).read_bytes()
        assert source.read_bytes() == (other / builder.build_sdist(other)).read_bytes()
        check_files(wheel, source)
        snippet, wasm_example = re.findall(r"```python\n(.*?)```", (HERE/"README.md").read_text(encoding="utf-8"), re.S)
        demo = None
        for archive, name in ((wheel, "wheel"), (source, "source")):
            folder = base / name
            venv.create(folder, with_pip=True)
            scripts = folder / ("Scripts" if os.name == "nt" else "bin")
            py = scripts / ("python.exe" if os.name == "nt" else "python")
            cli = scripts / ("beforeword-reading.exe" if os.name == "nt" else "beforeword-reading")
            run(py, "-IB", "-m", "pip", "install", "--no-index", "--no-cache-dir", "--no-deps", archive)
            run(py, "-IB", "-m", "pip", "check")
            run(py, "-IB", "-c", "from beforeword_reading.wasm import run")
            missing = subprocess.run([py, "-IB", "-c", wasm_example], cwd=base, env=env, capture_output=True)
            assert missing.returncode and b"beforeword-reading[wasm]" in missing.stderr
            data = run(py, "-IB", "-m", "beforeword_reading")
            check_demo(data)
            if demo is None:
                demo = data
            assert demo == data == run(cli)
            assert run(py, "-IB", "-c", snippet).strip() == b"key beforeword"
            print(name, run(py, "-IB", "-c", CONTROLS, ROOT, builder.VERSION).decode().strip(), flush=True)
        if npm is not None:
            consumer = base / "consumer"
            consumer.mkdir()
            (consumer / "package.json").write_text('{"private":true,"type":"module"}')
            shutil.copyfile(HERE / "demo.mjs", consumer / "demo.mjs")
            run("npm", "install", "--offline", "--ignore-scripts", "--no-package-lock",
                "--no-fund", "--no-audit", npm, cwd=consumer)
            js = run("node", "demo.mjs", cwd=consumer)
            check_demo(js)
            assert json.loads(js) == json.loads(demo)
            print("npm demo verified against both Python installations")
        for artifact in (wheel, source):
            dest = out / artifact.name
            if dest.exists() and dest.read_bytes() != artifact.read_bytes():
                raise FileExistsError("Different file already exists: " + dest.name)
            if not dest.exists():
                shutil.copyfile(artifact, dest)
            print(hashlib.sha256(dest.read_bytes()).hexdigest(), dest.name)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, required=True, help="Directory for verified Python artifacts")
    parser.add_argument("--npm", type=Path, help="Check an existing local npm archive as well")
    opts = parser.parse_args()
    verify(opts.out.resolve(), opts.npm.resolve() if opts.npm else None)
