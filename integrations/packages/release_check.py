"""Repeat the build, install the five local archives offline and test the public APIs."""
import argparse
import base64
import json
import os
from pathlib import Path
import re
import subprocess
import sys
import tarfile
import tempfile
import venv

sys.path.insert(0, str(Path(__file__).resolve().parent))
from release import build, HERE, ROOT, PREVIEW, VERSION, WASM, python

INTEROP = ROOT / "integrations" / "interop"
PY = [sys.executable, "-IB"]
if not __debug__:
    raise RuntimeError("Run with assertions enabled.")


def verify(archives, wheelhouse, tsc, temp):
    home = temp / "home"
    home.mkdir()
    env = dict(PATH=os.environ["PATH"], HOME=str(home), TMPDIR=str(temp), LANG="en_US.UTF-8",
               PIP_CONFIG_FILE=os.devnull, PIP_DISABLE_PIP_VERSION_CHECK="1", PIP_NO_INDEX="1",
               PIP_NO_CACHE_DIR="1", PYTHONDONTWRITEBYTECODE="1", npm_config_cache=str(home / "cache"),
               npm_config_userconfig=os.devnull, npm_config_update_notifier="false", npm_config_offline="true",
               npm_config_audit="false", npm_config_fund="false", npm_config_ignore_scripts="true")
    for key in ("SYSTEMROOT", "WINDIR", "COMSPEC", "PATHEXT"):
        if key in os.environ:
            env[key] = os.environ[key]

    def call(*args, data=b"", fail=False):
        result = subprocess.run(args, cwd=temp, env=env, input=data, capture_output=True, timeout=240)
        if bool(result.returncode) != fail:
            raise RuntimeError(args, result.returncode, result.stdout[-1800:], result.stderr[-1800:])
        return result.stdout

    repeat = temp / "repeat"
    repeat.mkdir()
    build(repeat)
    assert len(list(repeat.iterdir())) == 5
    for path in repeat.iterdir():
        archive = archives / path.name
        assert path.read_bytes() == archive.read_bytes(), f"Rebuild differs for {path.name}"
        if path.suffix == ".tgz":
            with tarfile.open(archive, "r:gz") as tar:
                files = {item.name: tar.extractfile(item).read() for item in tar}
                manifest = json.loads(files["package/package.json"])
                assert manifest["version"] == VERSION and manifest["author"] == "Kirill Shebetov"
                assert not set(manifest).intersection(("dependencies", "scripts", "private"))
                assert all(n.startswith("package/") and ".." not in Path(n).parts and
                           not n.endswith((".sig", ".asc", ".jws", ".p7s")) for n in files)
                if manifest["name"] != "beforeword-mcp":
                    wrapper, = [data for n, data in files.items() if n.endswith("/wasm/wasm.mjs")]
                    encoded, = re.findall(rb'const encoded = "([^"]+)";', wrapper)
                    assert base64.b64decode(encoded, validate=True) == (WASM / "beforeword.wasm").read_bytes()
    print("Rebuilt all five archives byte for byte", flush=True)

    def package(name):
        return archives / f"{name}-{VERSION}.tgz"

    print(call(*PY, PREVIEW / "check.py", "--archive", package("beforeword-mcp")).decode(), flush=True)
    print(call(*PY, HERE / "check.py", "--out", repeat, "--npm", package("beforeword-transform")).decode(), flush=True)

    (temp / "package.json").write_text('{"private":true,"type":"module"}', encoding="ascii")
    call("npm", "install", "--offline", "--ignore-scripts", "--no-package-lock", "--no-fund", "--no-audit",
         *sorted(archives / path.name for path in repeat.glob("*.tgz")))
    prefix = temp / "node_modules"
    cli = prefix / ".bin" / "beforeword"
    demo = [json.loads(line) for line in call(cli, "demo").splitlines()]
    assert demo[-2:] == [{"step":"RETURN","accepted":True,"output":"key beforeword"},
                        {"step":"HALT","accepted":False,"output":None}]
    original = "\ufeffbeforeword Я😀e\u0301\r\n"
    assert json.loads(call(cli, "record", data=original.encode()))["source"] == original
    assert json.loads(call(cli, "compare", "A", "a", fail=True))["equal"] is False
    init = {"jsonrpc": "2.0", "id": 1, "method": "initialize",
            "params": {"protocolVersion":"2025-11-25","capabilities":{},"clientInfo":{"name":"local","version":"1"}}}
    assert json.loads(call(cli, "mcp", data=json.dumps(init).encode() + b"\n"))["result"]["serverInfo"]["version"] == VERSION
    inputs = (INTEROP / "inputs.jsonl").read_bytes()

    def compare(*args):
        observations = call(*args, data=inputs)
        print(call(*PY, INTEROP / "verify.py", "-", data=observations).decode().strip(), flush=True)

    print("beforeword wasm", flush=True)
    compare(cli, "wasm")
    def edge_cases(*args):
        valid = b'{"id":"edge","steps":[["halt","78"]]}'.ljust(262144, b" ")
        for ending in (b"", b"\n"):
            output = call(*args, data=valid + ending)
            assert json.loads(output) == {"id":"edge","results":[["HALT",True,"78"]]}
        for bad in (b"{", b"\xff", b'{"id":"bad","steps":[["missing"]]}', valid+b" \n"):
            assert call(*args, data=bad, fail=True) == b""

    edge_cases(cli, "wasm")

    for name in ("beforeword", "beforeword-transform"):
        print(name + "/wasm", flush=True)
        readme = (prefix / name / "README.md").read_text(encoding="utf-8")
        native, wasm = re.findall(r"```js\n(.*?)```", readme, re.S)
        assert call("node", "--input-type=module", "-e", native).strip() == b"true"
        assert json.loads(call("node", "--input-type=module", "-e", wasm)) == ["RETURN", True, "78"]
        runner = f'import {{run}} from "{name}/wasm";' + '''
import {readFileSync} from "node:fs";
for (const line of readFileSync(0, "utf8").trimEnd().split("\\n")) {
  console.log(JSON.stringify(run(JSON.parse(line))));
}
'''
        compare("node", "--input-type=module", "-e", runner)
        if tsc:
            typed = temp / "example.mts"
            typed.write_text(wasm + f'\nimport {{fromString}} from "{name}/record";\nfromString("beforeword");\n',
                             encoding="utf-8")
            call(tsc, "--strict", "--noEmit", "--target", "ES2022", "--module", "NodeNext", typed)

    py_example = re.findall(r"```python\n(.*?)```", (HERE / "README.md").read_text(encoding="utf-8"), re.S)[1]
    for suffix in ("-py3-none-any.whl", ".tar.gz"):
        archive = archives / (python.BASE + suffix)
        destination = temp / ("venv-" + archive.suffix[1:])
        venv.create(destination, with_pip=True)
        interpreter = destination / ("Scripts/python.exe" if os.name == "nt" else "bin/python")
        call(interpreter, "-IB", "-m", "pip", "install", "--no-index", "--find-links", wheelhouse,
             f"beforeword-reading[wasm] @ {archive.as_uri()}")
        call(interpreter, "-IB", "-m", "pip", "check")
        assert call(interpreter, "-IB", "-c", py_example).strip() == b"['RETURN', True, '78']"
        print(archive.name, flush=True)
        compare(interpreter, "-IB", "-m", "beforeword_reading.wasm")
        edge_cases(interpreter, "-IB", "-m", "beforeword_reading.wasm")
    print("PASS offline native and WebAssembly checks" + (" and TypeScript examples" if tsc else ""))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--archives", type=Path, required=True)
    parser.add_argument("--wheelhouse", type=Path, required=True, help="Folder with a Wasmtime 51.0.0 wheel")
    parser.add_argument("--tsc", type=Path, help="Optional TypeScript 5.9.3 executable")
    options = parser.parse_args()
    with tempfile.TemporaryDirectory() as folder:
        verify(options.archives.resolve(), options.wheelhouse.resolve(),
               options.tsc.resolve() if options.tsc else None, Path(folder).resolve())
