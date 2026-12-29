"""Verify beforeword-transform rc.4 in fresh npm consumer directories."""
import argparse
from base64 import b64encode
from collections import Counter
from hashlib import sha256, sha512
from io import BytesIO
import json
import os
from pathlib import Path
import re
from shutil import which
import subprocess
import sys
import tarfile
from tempfile import TemporaryDirectory

HERE = Path(__file__).resolve().parent
HOST = HERE.parent
ROOT = HOST.parents[1]
INTEROP = ROOT / "integrations/interop"
NAME, VERSION = "beforeword-transform", "1.0.0-rc.4"
FILE = f"{NAME}-{VERSION}.tgz"
PIN = "401decd3720837639d96011272f6c9ad69a0a175aefbb3e6853f26e1a890b3f0"
REGISTRY = "https://registry.npmjs.org/"
URL = REGISTRY + NAME + "/-/" + FILE
GET = """
const response = await fetch(process.argv[1], {redirect:"error", credentials:"omit",signal:AbortSignal.timeout(20000)});
if (response.status !== 200) throw Error("HTTP "+response.status+" "+process.argv[1]);
process.stdout.write(Buffer.from(await response.arrayBuffer()));
"""
WASM = """
import {run} from "beforeword-transform/wasm";
import {readFileSync} from "node:fs";
for(const line of readFileSync(0,"utf8").trimEnd().split("\\n"))
  console.log(JSON.stringify(run(JSON.parse(line))));
"""


def require(ok, message):
    if not ok:
        raise ValueError(message)


def pinned(path, digest):
    data = path.read_bytes()
    require(sha256(data).hexdigest() == digest, path.name + " differs from the pinned bytes")
    return data


def substitute(text, old, new):
    require(text.count(old) == 1, "Review adapter for " + old)
    return text.replace(old, new)


def check_paths(node):
    paths = json.loads(pinned(ROOT / "research/action-30/paths.json",
        "f0aed56257a8e042ac87d014f08f709fdffec46d47ed81232e47b932593e16ca"))
    audit = json.loads(pinned(ROOT / "research/action-31/audit/audit.json",
        "ba1d46900ec373b01c0083224dd2b485058c3a2f5c3ea9ce299574463d464019"))
    indexed = {p["id"]:p for p in paths}
    require(len(indexed) == len(paths) == 1500, "Public path count")
    cases = audit["cases"]
    require(len({(c["model"], c["id"]) for c in cases}) == len(cases) == 589, "Audit rows")
    require(len({c["id"] for c in cases}) == 470, "Distinct audit paths")
    require(Counter(c["decision"] for c in cases) == {"HALT":114,"RESUME":475}, "Audit decision split")
    for c in cases:
        p = indexed[c["id"]]
        require((c["source"],c["request"],c["host"],c["target"],c["strict"]) ==
                (p["source"],p["body"]["request"],p["body"]["host"],p["draft"],"HALT"), c["key"])
    recent = [json.loads(line) for line in pinned(ROOT / "research/action-33/audit/losses.jsonl",
        "2e4098d7e8bda438cdc61599cb09ae480694d0181d5fb36b2d9d4a34a02b06fd").splitlines()]
    require(len({(c["model"],c["id"]) for c in recent}) == len(recent) == 211, "Revision 2 rows")
    require(len({c["id"] for c in recent}) == 197, "Revision 2 distinct paths")
    require(Counter(c["cause"] for c in recent) == {"HALT":148,"draft":60,"invalid":3}, "Revision 2 split")
    for c in recent:
        p=indexed[c["id"]]
        require(p["pair"]==c["pair"] and p["expected"]=="RESUME", "Invalid revision 2 reference")
    rows = paths + [indexed[c["id"]] for c in cases + recent]
    inputs = [dict(source=p["source"], request=p["body"]["request"], host=p["body"]["host"]) for p in rows]
    results = json.loads(node("probe.mjs", data=json.dumps(inputs).encode()))
    require(len(results) == len(rows), "Missing host outputs")
    for p, result in zip(rows, results):
        expected = {"HALT":{"step":"HALT","output":None},"RESUME":{"step":"RETURN","output":p["draft"]}}
        require(result == expected[p["expected"]], p["id"])
    require(Counter(r["step"] for r in results[:1500]) == {"RETURN":750,"HALT":750}, "Wrong path split")
    require(all(r["step"] == "RETURN" for r in results[1500:]), "Audit coverage")
    return dict(paths=1500, returned=750, blocked=750, audit_rows=589, audit_distinct_paths=470,
                revision2_rows=211, revision2_distinct_paths=197, second_attempts_blocked=len(results))


def check(args, binary, cwd, archive):
    user, global_ = cwd/"empty-user", cwd/"empty-global"
    user.touch()
    global_.touch()
    env = dict(HOME=str(cwd), TMPDIR=str(cwd), PATH=str(binary.parent)+os.pathsep+os.defpath,
               npm_config_userconfig=str(user),npm_config_globalconfig=str(global_),npm_config_cache=str(cwd/"cache"),
               npm_config_update_notifier="false",npm_config_registry=REGISTRY,npm_config_fetch_retries="1",
               npm_config_ignore_scripts="true",npm_config_audit="false",npm_config_fund="false")
    def execute(*cmd, data=b""):
        child = subprocess.run(cmd,cwd=cwd,env=env,capture_output=True,input=data,timeout=150)
        if child.returncode:
            raise RuntimeError(str(cmd[:2]) + "\n" + (child.stdout[-2000:]+child.stderr[-2000:]).decode(errors="replace"))
        return child.stdout
    def node(*argv, data=b""):
        return execute(binary,*argv,data=data)
    def js(script, *argv, data=b""):
        return node("--input-type=module","-e",script,*argv,data=data)

    runtime = node("--version").decode().strip()
    require(int(runtime.split(".")[0][1:]) >= 22, "Node.js 22 or later required")
    sri = "sha512-"+b64encode(sha512(archive).digest()).decode()
    if args.public:
        meta = json.loads(js(GET,REGISTRY+NAME+"/"+VERSION))
        require(meta["name"] == NAME and meta["version"] == VERSION, "Registry coordinates")
        require(meta["dist"]["integrity"] == sri and meta["dist"]["tarball"] == URL,"Registry metadata")
        require(js(GET,URL) == archive, "Registry tarball differs from local archive")
    else:
        (cwd/FILE).write_bytes(archive)
    (cwd/"package.json").write_text('{"name":"isolated-consumer","type":"module","private":true}')
    npm = node(args.npm,"--version").decode().strip()
    node(args.npm,"install","--registry="+REGISTRY,"--ignore-scripts","--no-fund","--no-audit","--save-exact",
         *(["--prefer-online", NAME+"@"+VERSION] if args.public else ["--offline","./"+FILE]))
    key = "node_modules/"+NAME
    lock = json.loads((cwd/"package-lock.json").read_bytes())["packages"]
    require(set(lock) == {"",key} and lock[key]["version"] == VERSION and lock[key]["integrity"] == sri,
            "Unexpected lockfile")
    if args.public:
        require(lock[key]["resolved"] == URL, "Package not resolved from the official registry")
    target = cwd/key
    require(not target.is_symlink() and not any(f.is_symlink() for f in target.rglob("*")), "Symlink in install")
    actual = {f.relative_to(target).as_posix():f.read_bytes() for f in target.rglob("*") if f.is_file()}
    with tarfile.open(fileobj=BytesIO(archive),mode="r:gz") as tar:
        expected = {f.name.removeprefix("package/"):tar.extractfile(f).read() for f in tar}
    require(actual == expected and len(actual) == 15, "Installed file mismatch")
    readme = actual["README.md"].decode()
    host, native, wasm = re.findall(r"```js\n(.*?)```",readme,re.S)
    require([json.loads(x) for x in js(host).splitlines()] ==
            [{"step":"RETURN","output":"beforeword"},{"step":"HALT","output":None}], "Host example")
    require(js(native).strip() == b"true" and json.loads(js(wasm)) == ["RETURN",True,"78"], "Examples")

    for name in ("types.mts","probe.mjs"):
        (cwd/name).write_bytes((HERE/name).read_bytes())
    typescript = node(args.tsc,"--version").decode().strip()
    node(args.tsc,"--noEmit","--strict","--target","ES2022","--module","NodeNext","types.mts")
    suite = (HOST/"test.mjs").read_text(encoding="utf-8")
    suite = substitute(suite, '"./index.mjs"', '"beforeword-transform/host"')
    suite = substitute(suite, '"./index.mjs?compile-failure"',
                       'import.meta.resolve("beforeword-transform/host")+"?compile-failure"')
    (cwd/"test.mjs").write_text(suite,encoding="utf-8")
    tap = node("--test","--test-reporter=tap","test.mjs").decode().splitlines()
    require("# tests 15" in tap and "# pass 15" in tap and "# fail 0" in tap, "Host suite incomplete")
    inputs = (INTEROP/"inputs.jsonl").read_bytes()
    # Use the published reference adapter with its source-tree fallback removed.
    native = (INTEROP/"reference.mjs").read_text(encoding="utf-8")
    start, end = native.index("const bundled"), native.index("function run(")
    native = native[:start]+'import {ByteReading,recordInput} from "beforeword-transform/reading";\n'+native[end:]
    for adapter in (native,WASM):
        observed = js(adapter,data=inputs)
        result = execute(sys.executable,"-IB",INTEROP/"verify.py","-",data=observed)
        require(result.strip() == b"PASS 1706/1706 rows, 8068 steps","Interop counts")
    audited = check_paths(node)
    print(json.dumps(dict(source=URL if args.public else "offline", registry_bytes_matched=True if args.public else None,
          version=VERSION, sha256=PIN, bytes=len(archive),integrity=sri, installed_files=len(actual),
          node=runtime,npm=npm,typescript=typescript,readme_examples=3,host_tests=15,
          native_vectors=1706,wasm_vectors=1706,steps_per_adapter=8068,**audited)),flush=True)


def executable(value):
    path = which(value)
    if not path:
        raise argparse.ArgumentTypeError("Executable not found: "+value)
    return Path(path).resolve()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("archive",type=Path,help="Pinned local rc.4 .tgz")
    parser.add_argument("--public",action="store_true",help="Read official npm data and install the pinned version")
    parser.add_argument("--node",type=executable,action="append",help="Node executable, repeat for multiple runtimes")
    parser.add_argument("--tsc",type=executable,default="tsc",help="TypeScript JS entry point")
    parser.add_argument("--npm",type=executable,default="npm",help="npm-cli.js entry point")
    args = parser.parse_args()
    args.archive = args.archive.resolve()
    archive = pinned(args.archive,PIN)
    for node in args.node or [executable("node")]:
        with TemporaryDirectory(prefix="beforeword-transform-") as tmp:
            check(args,node,Path(tmp),archive)


if __name__ == "__main__":
    main()
