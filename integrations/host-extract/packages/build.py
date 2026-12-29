"""Build the rc.4 transform and reading archives in isolation. Kirill Shebetov."""
import argparse
from hashlib import sha256
import json
from pathlib import Path
import runpy
from tempfile import TemporaryDirectory
import tomllib

HERE = Path(__file__).resolve().parent
HOST = HERE.parent
ROOT = HOST.parents[1]
WASM = HOST.parent / "wasm"
BASE = HOST.parent / "packages"
JS = "1.0.0-rc.4"
PY = "1.0.0rc4"
NPM = f"beforeword-transform-{JS}.tgz"
WHEEL = f"beforeword_reading-{PY}-py3-none-any.whl"
SDIST = f"beforeword_reading-{PY}.tar.gz"
DIGEST = "cbee3a8492f9ff14d5589c6f39bc6b0a7ec562c5504f0767c251f69d222e9d2f"
AUTHOR = "Kirill Shebetov"
SITE = "https://beforeword.xyz/"


def change(text, old, new):
    if text.count(old) != 1:
        raise ValueError(f"Review the source before replacing {old!r}")
    return text.replace(old, new)


def text(path):
    return path.read_bytes().decode("utf-8")


def node_files(prior, binary):
    files = prior["package"]("beforeword-transform", {})
    config = json.loads(files["package.json"])
    if (config["version"], config["author"], config["homepage"], config["license"]) != (
            "1.0.0-rc.3", AUTHOR, SITE, "MIT"):
        raise ValueError("Review npm metadata")
    config.update(version=JS, description="Exact UTF-8 records, reversible edits and one-use local extraction")
    config["repository"]["directory"] = "integrations/host-extract/packages"
    config["exports"]["./host"] = {
        "types": "./host/index.d.mts", "import": "./host/index.mjs", "default": "./host/index.mjs"}
    files["package.json"] = (json.dumps(config, indent=2) + "\n").encode()
    files["README.md"] = change(change(files["README.md"].decode(), "1.0.0-rc.3", JS),
                                "## Native JavaScript", text(HERE / "node.md") + "\n## Native JavaScript").encode()
    for name in ("index.mjs", "index.d.mts"):
        files["host/" + name] = (HOST / name).read_bytes()
    files["wasm/beforeword.wasm"] = binary
    if DIGEST.encode() not in files["host/index.mjs"] or files["wasm/bridge.mjs"] != (WASM / "bridge.mjs").read_bytes():
        raise ValueError("Review the host module and bridge")
    return files


def python_files(prior):
    meta = text(BASE / "pyproject.toml").replace("1.0.0rc3", PY)
    meta = change(meta, 'wasm = ["wasmtime==51.0.0"]',
                  'wasm = ["wasmtime==51.0.0"]\nhost = ["wasmtime==51.0.0"]')
    meta = change(meta, "single-use editing sessions and optional WebAssembly",
                  "single-use sessions and optional local extraction with WebAssembly")
    project = tomllib.loads(meta)["project"]
    if (project["name"], project["version"], project["authors"], project["urls"], project["license"]) != (
            "beforeword-reading", PY, [{"name": AUTHOR}], {"Homepage": SITE}, "MIT"):
        raise ValueError("Review Python metadata")
    # The sdist must remain self-contained when built with no checkout and no network.
    backend = text(BASE / "package_builder.py")
    backend = change(backend, "PACKAGE_FILES = (SOURCE, CLI, WASM, ADAPTER, BINARY)",
                     'PACKAGE_FILES = (SOURCE, CLI, WASM, ADAPTER, BINARY,\n'
                     '                 NAME + "/host.py", NAME + "/_durable.py", NAME + "/_wasm_check.py")')
    backend = (backend[:backend.index("def contents(name):")] +
               'def contents(name):\n    return (HERE / name).read_bytes()\n\n\n' +
               backend[backend.index("def metadata():"):])
    readme = text(BASE / "README.md").replace("1.0.0rc3", PY)
    readme = change(readme, "adds a WebAssembly adapter", "adds a trusted local extraction API")
    readme = change(readme, "Install the pinned release from PyPI.", "For installation from a registry carrying this version, pin the package.")
    readme = change(readme, "## Extract a passage", text(HERE / "python.md") + "\n## Extract a passage")
    files = {name: prior.contents(name) for name in (*prior.PACKAGE_FILES, "LICENSE")}
    files.update({"pyproject.toml": meta.encode(), "package_builder.py": backend.encode(),
                  "README.md": readme.encode()})
    prefix = "beforeword_reading/"
    files[prior.WASM] = change(files[prior.WASM].decode(), "1.0.0rc3", PY).encode()
    ledger = change(text(ROOT / "core/reading/durable.py"),
                    "if __package__:\n    from . import beforeword_reading as core\nelse:\n    import beforeword_reading as core",
                    "import beforeword_reading as core")
    host = change(text(HOST / "host_extract.py"), "from core.reading.durable import", "from ._durable import")
    host = change(host, "from integrations.wasm.durable_wasm import WasmCheck\n", "")
    host = change(host, "        self._db = (Ledger.create", f'''        try:
            from ._wasm_check import WasmCheck
        except ModuleNotFoundError as exc:
            if exc.name != "wasmtime":
                raise
            raise RuntimeError('Install "beforeword-reading[host]=={PY}" to use LocalHost.') from None
        self._db = (Ledger.create''')
    files[prefix + "_durable.py"] = ledger.encode()
    files[prefix + "host.py"] = host.encode()
    files[prefix + "_wasm_check.py"] = (WASM / "durable_wasm.py").read_bytes()
    if DIGEST.encode() not in files[prefix + "_wasm_check.py"]:
        raise ValueError("Review the Wasmtime checker")
    return files


def build(stage):
    prior = runpy.run_path(str(BASE / "release.py"))
    binary = (WASM / "beforeword.wasm").read_bytes()
    if prior["VERSION"] != "1.0.0-rc.3" or sha256(binary).hexdigest() != DIGEST:
        raise ValueError("Unexpected baseline or WebAssembly module")
    js = node_files(prior, binary)
    py = python_files(prior["python"])
    if (js["LICENSE"] != py["LICENSE"] or js["LICENSE"] != (ROOT / "core/LICENSE").read_bytes()
            or py["beforeword_reading/beforeword.wasm"] != binary):
        raise ValueError("Inconsistent license or module")
    (stage / NPM).write_bytes(prior["pack"](js))
    with TemporaryDirectory() as root:
        project = Path(root)
        for name, data in py.items():
            dest = project / name
            dest.parent.mkdir(exist_ok=True, parents=True)
            dest.write_bytes(data)
        backend = runpy.run_path(str(project / "package_builder.py"))
        if backend["build_wheel"](stage) != WHEEL or backend["build_sdist"](stage) != SDIST:
            raise ValueError("Unexpected Python artifact name")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", required=True, type=Path)
    out = parser.parse_args().out.resolve()
    if out.is_relative_to(ROOT):
        parser.error("Choose a directory outside the checkout")
    out.mkdir(exist_ok=True, parents=True)
    with TemporaryDirectory(dir=out.parent) as root:
        stage = Path(root)
        build(stage)
        items = {name: (stage / name).read_bytes() for name in (NPM, WHEEL, SDIST)}
        for name, data in items.items():
            dest = out / name
            if dest.is_symlink() or (dest.exists() and dest.read_bytes() != data):
                raise FileExistsError(f"Refusing to replace {name}")
        for name, data in items.items():
            dest = out / name
            if not dest.exists():
                with dest.open("xb") as stream:
                    stream.write(data)
            print(sha256(dest.read_bytes()).hexdigest(), " " + name)


if __name__ == "__main__":
    main()
