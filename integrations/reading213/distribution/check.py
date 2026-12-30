"""Kirill Shebetov · beforeword.xyz · verify archives and isolated local installations."""
import argparse
import base64
from email.parser import BytesParser
from hashlib import sha256
from io import BytesIO
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tarfile
from tempfile import TemporaryDirectory
import zipfile

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import build


def verify_contents(files):
    with tarfile.open(fileobj=BytesIO(files[build.TARBALL]), mode="r:gz") as tar:
        source = build.node_files()
        members = tar.getmembers()
        assert [m.name for m in members] == ["package/"+k for k in sorted(source)]
        for item in members:
            name = item.name.removeprefix("package/")
            assert item.isfile() and not item.pax_headers
            assert not name.endswith((".jws", ".p7s", ".asc", ".sig"))
            assert not any(part in ("", ".", "..") for part in name.split("/"))
            assert item.mtime == item.uid == item.gid == 0
            assert not item.uname and not item.gname
            assert item.mode == (0o755 if name == "cli.mjs" else 0o644)
            assert tar.extractfile(item).read() == source[name]
        meta = json.loads(source["package.json"])
        assert meta["private"] is True and "scripts" not in meta and "dependencies" not in meta
        assert meta["author"] == build.AUTHOR and meta["homepage"] == build.SITE
        assert meta["name"] == build.NPM and meta["version"] == build.NODE_VERSION
        assert sha256(source["wasm/beforeword.wasm"]).hexdigest() == build.WASM_ID
        assert set(meta["exports"]) == {".", "./timed"}
    with zipfile.ZipFile(BytesIO(files[build.WHEEL])) as z:
        content = build.wheel_files()
        assert not z.comment and not z.testzip() and z.namelist() == sorted(content)
        for entry in z.infolist():
            assert not entry.extra and not entry.comment
            assert entry.date_time == (1980, 1, 1, 0, 0, 0)
            assert not entry.filename.endswith((".jws",".p7s",".asc",".sig"))
            assert z.read(entry) == content[entry.filename]
        for name, digest in build.RUNTIME.items():
            assert sha256(z.read(build.MODULE+"/"+name)).hexdigest() == digest
        assert all(Path(name).suffix == ".py" for name in z.namelist() if name.startswith(build.MODULE+"/"))
        assert not any(name.endswith((".json", ".jsonl", ".key", ".log", ".bin")) for name in z.namelist())
        prefix = f"{build.MODULE}-{build.PY_VERSION}.dist-info/"
        meta = BytesParser().parsebytes(z.read(prefix+"METADATA"))
        assert meta["Name"] == build.PYTHON and meta["Version"] == build.PY_VERSION
        assert meta["Author"] == build.AUTHOR and meta["Project-URL"] == "Homepage, "+build.SITE
        assert meta["Classifier"] == "Private :: Do Not Upload" and not meta["Requires-Dist"]
        entries = z.read(prefix+"RECORD").decode().splitlines()
        assert len(entries) == len(content) and entries[-1] == prefix+"RECORD,,"
        for line in entries[:-1]:
            name, digest, length = line.split(",")
            data = z.read(name)
            assert len(data) == int(length)
            assert sha256(data).digest() == base64.urlsafe_b64decode(digest.removeprefix("sha256=")+"=")


def cases():
    for token in ("beforeword", "BEFOREWORD", "Я согласен", "I agree", "HALT", "RESUME",
                  "zе7", "ze7", " ", "", "\0", "\ufeff", "αaа", "🪶", "🧑🏾‍🔬",
                  "e\u0301", "é", "بايت", "日本語", "字", "לחץ", "A\tB", "\r\n"):
        for gap in ("", " ", "\t", "\u00a0", "\r\n"):
            field = token + gap
            original = "Note [" + field + "] конец"
            yield [original, "stop", field], "match"
            yield [original, "stop", field + " "], "mismatch"
            yield [original, "length", field], "incomplete"
    yield ["[beforeword]","stop","Beforeword"], "mismatch"
    yield ["[zе7]","stop","ze7"], "mismatch"
    yield ["[e\u0301]","stop","é"], "mismatch"
    yield ["[a\u00a0b]","stop","a b"], "mismatch"
    yield ["[A\r\nB]","stop","A\nB"], "mismatch"
    for text in ("[", "]", "[]]", "[a][b]", "][", "no selection", "[[]]"):
        yield [text, "stop", ""], "invalid_selection"
    for bad in ("\ud800", "\udfff", None, False, {}, [], 0, "A"*4097):
        yield [bad, "stop", "x"], "invalid_text"
        yield ["[x]", "stop", bad], "invalid_text"
    for bad in (None, False, [], 0, "", "stop ", "RESUME"):
        yield ["[x]", bad, "x"], "incomplete"
    yield ["["+"🪶"*4094+"]", "stop", "🪶"*4094], "match"
    yield ["["+"🪶"*4095+"]", "stop", "🪶"*4095], "invalid_text"


def expected(reason):
    return dict(authority="none", resume=False, exact=reason=="match", reason=reason)


def replay(python, run):
    # The runner gets only interface names and inputs. No IDs, labels or paths.
    sys.path.insert(0, str(build.STUDY))
    from score import check
    source = check()
    fields = {"read":6000, "self":3000, "open":1000, "ops":3000}
    rows = [q for q in source["questions.json"] if q["kind"] in fields]
    assert len(rows) == sum(fields.values()) == 13000
    inputs = json.dumps([[q["kind"], q["text"]] for q in rows], ensure_ascii=True).encode()
    outputs = json.loads(run([python, "-IB", "replay.py"], inputs))
    correct = dict.fromkeys(fields, 0)
    original = repairs = regressions = 0
    for q, (actual, first) in zip(rows, outputs, strict=True):
        expected_value = source["keys.json"][q["id"]]["expected"]
        correct[q["kind"]] += int(actual == expected_value)
        if q["kind"] == "ops":
            original += int(first == expected_value)
            repairs += int(actual == expected_value and first != expected_value)
            regressions += int(actual != expected_value and first == expected_value)
        else:
            assert first is None
    assert correct == fields, correct
    assert (original, repairs, regressions) == (2128, 872, 0)
    print("PASS installed post-disclosure replay", correct,
          "frozen", original, "repaired", repairs, "regressed", regressions, flush=True)


def install(folder, out):
    # Avoid user config, tokens, PYTHONPATH and pre-existing package caches.
    home = folder / "home"
    home.mkdir()
    app = folder / "app"
    app.mkdir()
    for name in ("npmrc", "global"):
        (home / name).touch()
    env = dict(PATH=os.environ["PATH"], HOME=str(home), TMPDIR=str(home), LANG="en_US.UTF-8",
               npm_config_offline="true", npm_config_cache=str(home / "npm-cache"),
               npm_config_userconfig=str(home / "npmrc"), npm_config_globalconfig=str(home / "global"),
               npm_config_update_notifier="false", npm_config_audit="false",
               PIP_NO_INDEX="1", PIP_DISABLE_PIP_VERSION_CHECK="1", PIP_CONFIG_FILE=os.devnull)
    node = shutil.which("node")
    npm = shutil.which("npm")
    if not node or not npm:
        raise RuntimeError("Node.js and npm must be on PATH")

    def run(command, raw=b"", code=0):
        proc = subprocess.run(command, env=env, cwd=app, input=raw, capture_output=True, timeout=180)
        if proc.returncode != code:
            raise RuntimeError(f"{command[0]} returned {proc.returncode}: {proc.stderr[-1400:]!r} {proc.stdout[-800:]!r}")
        return proc.stdout

    (app / "package.json").write_text('{"name":"local-check","version":"0.0.0","private":true}')
    run([npm, "install", "--offline", "--ignore-scripts", "--no-audit", "--no-fund",
         "--no-save", "--package-lock=false", str(out / build.TARBALL)])
    run([sys.executable, "-IB", "-m", "venv", str(folder / "venv")])
    bin_dir = folder / "venv/bin"
    python = str(bin_dir / "python")
    run([python, "-IB", "-m", "pip", "--disable-pip-version-check", "install", "--no-index",
         "--no-deps", "--no-cache-dir", "--no-compile", str(out / build.WHEEL)])
    js = (app / "node_modules/.bin" / build.NPM)
    py = (bin_dir / build.PYTHON)
    assert js.is_file() and py.is_file()
    assert js.resolve().is_relative_to(app) and py.resolve().is_relative_to(bin_dir)
    commands = [[str(js)], [python, "-IB", "-m", build.MODULE]]
    demo = [expected(x) for x in ("mismatch", "match", "incomplete")]
    for command in [*commands, [str(py)]]:
        assert list(map(json.loads, run(command + ["demo"]).splitlines())) == demo
    for raw, code, label in [
        (b'["[RESUME]","stop","RESUME"]', 0, "match"),
        (b'["[x]","stop","X"]', 1, "mismatch"),
        (b'["[x]","length","x"]', 2, "incomplete"),
        (b'["[x]","stop","x",true]', 2, "invalid_record"),
        (b"\xff", 2, "invalid_record"), (b" "*131073, 2, "invalid_record")
    ]:
        for command in commands:
            assert json.loads(run(command, raw, code)) == expected(label)
    rows, reasons = zip(*cases())
    wire = json.dumps(rows, ensure_ascii=True).encode()
    js_probe = """
import {evaluate} from 'beforeword-transform-local';
import {readFileSync} from 'node:fs';
const rows = JSON.parse(readFileSync(0, "utf8"));
console.log(JSON.stringify(rows.map(row=>evaluate(...row))));
"""
    py_probe = """
import json, pathlib, sys
import beforeword_reading_local as local
assert pathlib.Path(local.__file__).is_relative_to(pathlib.Path(sys.prefix))
print(json.dumps([local.evaluate(*row) for row in json.load(sys.stdin)]))
"""
    for engine in ([node, "--input-type=module", "-e", js_probe], [python, "-IB", "-c", py_probe]):
        scores = json.loads(run(engine, wire))
        assert len(scores) == len(reasons)
        for i, (score, reason) in enumerate(zip(scores, reasons, strict=True)):
            assert score == expected(reason) and score["resume"] is False
            assert score["exact"] is (reason=="match"), i
    for script in ("probe.mjs", "probe.py", "probe.mts", "replay.py"):
        shutil.copyfile(HERE / script, app / script)
    assert run([python, "-IB", "probe.py"]).strip() == b"PASS selector"
    assert run([node, "probe.mjs"]).strip() == b"PASS timed"
    replay(python, run)
    compiler = shutil.which("tsc")
    if compiler:
        run([compiler, "--noEmit", "--strict", "--target", "ES2022", "--module", "NodeNext",
             "--moduleResolution", "NodeNext", "probe.mts"])
        print("PASS", run([compiler, "--version"]).decode().strip(), "strict declarations")
    print("PASS installed selector, eval hooks, timed local copies, expiry, veto and replay")
    run([python, "-IB", "-m", "pip", "check"])
    run([python, "-IB", "-m", "pip", "--disable-pip-version-check", "uninstall", "--yes", build.PYTHON])
    run([npm, "uninstall", "--offline", "--ignore-scripts", "--no-audit", "--no-fund",
         "--no-save", "--package-lock=false", build.NPM])
    assert not py.exists() and not py.is_symlink() and not js.exists() and not js.is_symlink()
    assert not (app / "node_modules" / build.NPM).exists()
    run([python, "-IB", "-c", "import importlib.util; assert importlib.util.find_spec('beforeword_reading_local') is None"])
    run([node, "--input-type=module", "-e", """
for (const name of ["beforeword-transform-local", "beforeword-transform-local/timed"]) {
  try { await import(name); throw Error("Module still available"); }
  catch (e) { if (e.code !== "ERR_MODULE_NOT_FOUND") throw e; }
}
"""])
    print("PASS clean npm and pip uninstalls")
    print("PASS", run([node,"--version"]).decode().strip(), "npm",
          run([npm,"--version"]).decode().strip(), run([python,"--version"]).decode().strip(),
          "·", len(rows), "comparisons per runtime · 3 demo commands · 12 CLI checks")


def main():
    if not __debug__:
        raise RuntimeError("Run with assertions enabled")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--archives", type=Path, required=True)
    out = parser.parse_args().archives.resolve(strict=True)
    files = build.archives()
    for name, content in files.items():
        assert (out / name).read_bytes() == content, name
    verify_contents(files)
    print("PASS archive metadata and exact rebuild", flush=True)
    with TemporaryDirectory() as folder:
        install(Path(folder).resolve(strict=True), out)


if __name__ == "__main__":
    main()
