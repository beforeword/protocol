"""Build npm and Python archives offline. The release checks use installed packages."""
import argparse
import base64
import gzip
import hashlib
import io
import json
from pathlib import Path
import runpy
import sys
import tarfile
import tempfile

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
CORE = ROOT / "core"
WASM = HERE.parent / "wasm"
MCP = HERE.parent / "mcp"
PREVIEW = MCP / "registry-preview"
sys.path.insert(0, str(HERE))
import package_builder as python

VERSION = "1.0.0-rc.3"
NATIVE = ("dist/index.js", "dist/index.d.ts", "dist/record.js", "dist/record.d.ts",
          "reading/index.mjs", "reading/index.d.mts")


def package(name, mcp):
    cli = name == "beforeword"
    prefix = "core/" if cli else ""
    native = json.loads((CORE / "package.json").read_bytes())
    if native["version"] != "1.0.0-rc.2" or python.VERSION != VERSION.replace("-rc.", "rc"):
        raise ValueError("Review the selected native and package versions")
    exports = native["exports"]
    exports["./wasm"] = {"types": "./wasm/wasm.d.mts", "import": "./wasm/wasm.mjs", "default": "./wasm/wasm.mjs"}
    config = {key: native[key] for key in ("type", "author", "homepage", "license", "sideEffects")}
    config.update(name=name, version=VERSION, engines={"node": ">=22"},
                  description=("Local UTF-8 reader, stdio MCP, JavaScript and WebAssembly sessions" if cli else
                               "Exact UTF-8 records, reversible edits and JavaScript or WebAssembly sessions"),
                  repository={"type": "git", "url": "git+https://github.com/beforeword/protocol.git",
                              "directory": "integrations/packages"},
                  main="./" + prefix + "dist/index.js", types="./" + prefix + "dist/index.d.ts",
                  exports={key: {k: "./" + prefix + v[2:] for k, v in paths.items()}
                           for key, paths in exports.items()})
    files = {prefix + path: (CORE / path).read_bytes() for path in NATIVE}
    readme = (HERE / "npm/README.md").read_text(encoding="utf-8").replace("__PACKAGE__", name)
    commands = ""
    if cli:
        config["bin"] = {"beforeword": "cli.mjs"}
        files["cli.mjs"] = (HERE / "npm/cli.mjs").read_bytes()
        files["integrations/mcp/cli.mjs"] = (MCP / "cli.mjs").read_bytes()
        for path in ("integrations/mcp/server.mjs", "integrations/mcp/tools.mjs"):
            files[path] = mcp[path]
        commands = (HERE / "npm/commands.md").read_text(encoding="utf-8").rstrip()
    files["README.md"] = readme.replace("__CLI__", commands).encode()
    files["LICENSE"] = (CORE / "LICENSE").read_bytes()
    files["package.json"] = (json.dumps(config, indent=2) + "\n").encode()
    files[prefix + "wasm/bridge.mjs"] = (WASM / "bridge.mjs").read_bytes()
    files[prefix + "wasm/wasm.d.mts"] = (HERE / "npm/wasm.d.mts").read_bytes()
    wrapper = (HERE / "npm/wasm.mjs").read_bytes()
    if wrapper.count(b"__WASM_BASE64__") != 1:
        raise ValueError("Expected one WebAssembly placeholder")
    files[prefix + "wasm/wasm.mjs"] = wrapper.replace(
        b"__WASM_BASE64__", base64.b64encode((WASM / "beforeword.wasm").read_bytes()))
    return files


def pack(files):
    output = io.BytesIO()
    with gzip.GzipFile(fileobj=output, mode="wb", mtime=0, filename="") as stream:
        with tarfile.open(fileobj=stream, mode="w", format=tarfile.USTAR_FORMAT) as tar:
            for key, data in sorted(files.items()):
                member = tarfile.TarInfo("package/" + key)
                member.size = len(data)
                member.mode = 0o755 if key == "cli.mjs" else 0o644
                tar.addfile(member, io.BytesIO(data))
    return output.getvalue()


def build(stage):
    preview = runpy.run_path(str(PREVIEW / "build.py"))
    if preview["VERSION"] != VERSION:
        raise ValueError("MCP release version mismatch")
    (stage / preview["ARCHIVE"]).write_bytes(preview["build"]())
    for name in ("beforeword", "beforeword-transform"):
        (stage / f"{name}-{VERSION}.tgz").write_bytes(pack(package(name, preview["sources"]())))
    python.build_wheel(stage)
    python.build_sdist(stage)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, required=True, help="Output folder outside the repository")
    opts = parser.parse_args()
    out = opts.out.resolve()
    if out.is_relative_to(ROOT):
        parser.error("Use a destination outside the checkout")
    out.mkdir(exist_ok=True, parents=True)
    with tempfile.TemporaryDirectory(dir=out.parent) as folder:
        stage = Path(folder)
        build(stage)
        for item in sorted(stage.iterdir()):
            dest = out / item.name
            if dest.exists() and dest.read_bytes() != item.read_bytes():
                raise FileExistsError("Refusing to replace a different file " + item.name)
        for item in sorted(stage.iterdir()):
            dest = out / item.name
            if not dest.exists():
                with dest.open("xb") as stream:
                    stream.write(item.read_bytes())
            print(hashlib.sha256(dest.read_bytes()).hexdigest(), " " + item.name)


if __name__ == "__main__":
    main()
