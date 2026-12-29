"""Rebuild and test both public APIs from installed archives, offline. Kirill Shebetov."""
import argparse
from base64 import b64decode
import json
import os
from pathlib import Path
import re
import subprocess
import sys
import tarfile
from tempfile import TemporaryDirectory
import venv
import zipfile

sys.path.insert(0, str(Path(__file__).resolve().parent))
from build import BASE, HOST, NPM, ROOT, SDIST, WASM, WHEEL, build, change, text

if not __debug__:
    raise RuntimeError("Enable assertions")

INTEROP = ROOT / "integrations/interop"
RESULT = [{"step": "RETURN", "output": "beforeword"}, {"step": "HALT", "output": None}]


def check_files(out, temp):
    repeat = temp / "repeat"
    repeat.mkdir()
    build(repeat)
    assert sorted(x.name for x in repeat.iterdir()) == sorted([NPM, WHEEL, SDIST])
    for artifact in repeat.iterdir():
        assert artifact.read_bytes() == (out / artifact.name).read_bytes(), artifact.name
    license_text = (ROOT / "core/LICENSE").read_bytes()
    module = (WASM / "beforeword.wasm").read_bytes()
    with tarfile.open(out / NPM) as tar:
        files = {m.name: tar.extractfile(m).read() for m in tar}
        assert len(files) == len(tar.getmembers())
        assert files["package/LICENSE"] == license_text
        assert files["package/host/index.mjs"] == (HOST / "index.mjs").read_bytes()
        assert files["package/host/index.d.mts"] == (HOST / "index.d.mts").read_bytes()
        assert files["package/wasm/beforeword.wasm"] == module
        encoded, = re.findall(rb'const encoded = "([^"]+)";', files["package/wasm/wasm.mjs"])
        assert b64decode(encoded, validate=True) == module
        config = json.loads(files["package/package.json"])
        assert set(config["exports"]) == {".", "./reading", "./record", "./wasm", "./host"}
        assert not {"scripts", "bin", "dependencies", "private"}.intersection(config)
        assert not any("mcp" in name or "cli" in name for name in files)
        assert not any(name.endswith((".asc", ".sig", ".jws", ".p7s")) for name in files)
    with zipfile.ZipFile(out / WHEEL) as wheel:
        name, = [s for s in wheel.namelist() if s.endswith("/licenses/LICENSE")]
        assert wheel.read(name) == license_text
        assert wheel.read("beforeword_reading/beforeword.wasm") == module
        for name, src in (("__init__.py", ROOT / "core/reading/beforeword_reading.py"),
                          ("__main__.py", BASE / "beforeword_reading/__main__.py"),
                          ("_bridge.py", WASM / "run_python.py"), ("_wasm_check.py", WASM / "durable_wasm.py")):
            assert wheel.read("beforeword_reading/" + name) == src.read_bytes()
        assert not any(name.endswith((".asc", ".sig", ".jws", ".p7s")) for name in wheel.namelist())
        meta, = [s for s in wheel.namelist() if s.endswith("/METADATA")]
        with tarfile.open(out / SDIST) as tar:
            info, = [m for m in tar if m.name.endswith("/PKG-INFO")]
            assert tar.extractfile(info).read() == wheel.read(meta)
        return wheel.read(meta).decode()


def check(out, wheelhouse, tsc, temp):
    metadata = check_files(out, temp)
    print("PASS identical archives, metadata, licenses and bundled modules", flush=True)
    home = temp / "home"
    home.mkdir()
    env = dict(PATH=os.environ["PATH"], HOME=str(home), TMPDIR=str(temp), LANG="en_US.UTF-8",
               PIP_CONFIG_FILE=os.devnull, PIP_DISABLE_PIP_VERSION_CHECK="1", PIP_NO_INDEX="1",
               PIP_NO_CACHE_DIR="1", PYTHONDONTWRITEBYTECODE="1", npm_config_cache=str(home / "cache"),
               npm_config_userconfig=os.devnull, npm_config_update_notifier="false", npm_config_offline="true",
               npm_config_audit="false", npm_config_fund="false", npm_config_ignore_scripts="true")

    def call(*args, data=b""):
        proc = subprocess.run(args, cwd=temp, env=env, input=data, capture_output=True, timeout=240)
        if proc.returncode:
            raise RuntimeError(args, proc.returncode, proc.stdout[-3200:], proc.stderr[-2400:])
        return proc.stdout

    def compare(*args):
        result = call(*args, data=(INTEROP / "inputs.jsonl").read_bytes())
        print(call(sys.executable, "-IB", INTEROP / "verify.py", "-", data=result).decode().strip(), flush=True)

    (temp / "package.json").write_text('{"private":true,"type":"module"}', encoding="ascii")
    call("npm", "install", "--offline", "--ignore-scripts", "--no-package-lock", "--no-fund", "--no-audit", out / NPM)
    js = ("node", "--input-type=module", "-e")
    readme = text(temp / "node_modules/beforeword-transform/README.md")
    host, native, wasm = re.findall(r"```js\n(.*?)```", readme, re.S)
    assert [json.loads(line) for line in call(*js, host).splitlines()] == RESULT
    assert call(*js, native).strip() == b"true"
    assert json.loads(call(*js, wasm)) == ["RETURN", True, "78"]
    test = change(text(HOST / "test.mjs"), '"./index.mjs"', '"beforeword-transform/host"')
    test = change(test, '"./index.mjs?compile-failure"',
                  'import.meta.resolve("beforeword-transform/host")+"?compile-failure"')
    (temp / "test.mjs").write_text(test, encoding="utf-8")
    call("node", "--test", "test.mjs")
    if tsc:
        types = temp / "example.mts"
        # Preserve literal types in the TypeScript form of the JavaScript example.
        typed_host = 'import type {Receipt, Evidence} from "beforeword-transform/host";\n'
        typed_host += change(change(host, "const receipt =", "const receipt: Receipt ="),
                             "const evidence =", "const evidence: Evidence =")
        types.write_text(typed_host + wasm + '\nimport {fromString} from "beforeword-transform/record";\n'
                         'fromString("beforeword");\n', encoding="utf-8")
        call(tsc, "--strict", "--noEmit", "--target", "ES2022", "--module", "NodeNext", types)
    print("PASS npm install, Node host suite and examples" + (" + TypeScript" if tsc else ""), flush=True)
    compare(*js, r'''import {run} from "beforeword-transform/wasm";
import {readFileSync} from "node:fs";
for (const line of readFileSync(0, "utf8").trimEnd().split("\n"))
  console.log(JSON.stringify(run(JSON.parse(line))));''')

    test = change(text(HOST / "test_python.py"),
                  "HERE = Path(__file__).resolve().parent\nsys.path[:0] = [str(HERE),str(HERE.parents[1])]"
                  "\nfrom host_extract import LocalHost, Unavailable", "from beforeword_reading.host import LocalHost, Unavailable")
    (temp / "test_host.py").write_text(test, encoding="utf-8")
    host, native, wasm = re.findall(r"```python\n(.*?)```", metadata, re.S)
    for name, extra in ((WHEEL, "host"), (SDIST, "wasm")):
        archive = out / name
        v = temp / ("venv-" + archive.suffix[1:])
        venv.create(v, with_pip=True)
        py = (v / "bin/python", "-IB")
        pip = (*py, "-m", "pip")
        if name == SDIST:
            call(*pip, "wheel", "--no-index", "--wheel-dir", temp, archive)
            assert (temp / WHEEL).read_bytes() == (out / WHEEL).read_bytes()
        call(*pip, "install", "--no-index", archive)
        assert call(*py, "-c", native).strip() == b"key beforeword"
        demo = call(*py, "-m", "beforeword_reading")
        assert demo == call(v / "bin/beforeword-reading")
        assert [row["accepted"] for row in json.loads(demo)["paths"].values()] == [True, False, True, False, True, False]
        call(*py, "-c", '''from beforeword_reading.host import LocalHost
from importlib.util import find_spec
assert find_spec("wasmtime") is None
try:
    LocalHost("missing.db", create=True)
except RuntimeError as exc:
    assert "beforeword-reading[host]" in str(exc)
else:
    raise RuntimeError("No Wasmtime requirement")
''')
        assert not (temp / "missing.db").exists()
        call(*pip, "install", "--no-index", "--find-links", wheelhouse, f"beforeword-reading[{extra}] @ {archive.as_uri()}")
        call(*pip, "check")
        assert call(*py, "-c", host).decode().splitlines() == list(map(str, RESULT))
        assert call(*py, "-c", wasm).strip() == b"['RETURN', True, '78']"
        call(*py, "test_host.py", "-v")
        print("PASS", name, "native demo, examples, durable host suite", flush=True)
        compare(*py, "-m", "beforeword_reading.wasm")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--archives", type=Path, required=True)
    parser.add_argument("--wheelhouse", type=Path, required=True)
    parser.add_argument("--tsc", type=Path)
    args = parser.parse_args()
    with TemporaryDirectory() as folder:
        check(args.archives.resolve(), args.wheelhouse.resolve(), args.tsc.resolve() if args.tsc else None,
              Path(folder).resolve())
