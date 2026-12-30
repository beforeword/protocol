"""Build the offline Beforeword 2.13 comparison preview. Kirill Shebetov · beforeword.xyz."""
import argparse
import ast
import base64
import gzip
from hashlib import sha256
from io import BytesIO
import json
from pathlib import Path
import tarfile
import zipfile

HERE = Path(__file__).resolve().parent
AUTHOR = "Kirill Shebetov"
SITE = "https://beforeword.xyz/"
SUMMARY = "Beforeword 2.13 offline research preview"
ROOT = HERE.parents[2]
INTEGRATIONS = ROOT / "integrations"
SELECTOR = ROOT / "research/reading-213/operations/selector.py"
SELECTOR_ID = "542a46143bbd4dc7198ed209d654f55edf943c543209f0181a89f85a61c76db2"
WASM_ID = "cbee3a8492f9ff14d5589c6f39bc6b0a7ec562c5504f0767c251f69d222e9d2f"
NPM = "beforeword-transform-local"
NODE_VERSION = "2.13.0-local.1"
PYTHON = "beforeword-reading-local"
PY_VERSION = "2.13.0.dev1+local"
MODULE = PYTHON.replace("-", "_")
TARBALL = f"{NPM}-{NODE_VERSION}.tgz"
WHEEL = f"{MODULE}-{PY_VERSION}-py3-none-any.whl"


def data(path):
    if path.is_symlink() or not path.is_file():
        raise ValueError(f"Missing source file {path.name}")
    source = path.read_bytes()
    # Pack UTF-8 source only, never a build machine path, bytecode or caches.
    source.decode("utf-8")
    if not source or b"\0" in source:
        raise ValueError(path.name)
    return source


def checked(path, expected):
    if path.is_symlink() or not path.is_file():
        raise ValueError(path.name)
    raw = path.read_bytes()
    if sha256(raw).hexdigest() != expected:
        raise ValueError(f"Unexpected source bytes in {path.name}")
    return raw


def node_files():
    manifest = {
        "name": NPM, "version": NODE_VERSION, "private": True,
        "description": SUMMARY + " for exact comparison and timed local copies", "author": AUTHOR, "homepage": SITE,
        "type": "module", "engines": {"node": ">=22.24.0"},
        "exports": {
            ".": {"types": "./index.d.mts", "import": "./index.mjs"},
            "./timed": {"types": "./timed.d.mts", "import": "./decision/literal213/index.mjs"},
        },
        "types": "./index.d.mts", "bin": {NPM: "./cli.mjs"},
    }
    files = {name:data(HERE / name) for name in ("index.mjs", "index.d.mts", "cli.mjs", "timed.d.mts", "README.md", "README.ru.md")}
    files["package.json"] = (json.dumps(manifest, indent=2) + "\n").encode()
    files["inspect.mjs"] = data(INTEGRATIONS / "decision/local211/inspect.mjs")
    # Keep existing import paths and the original protected source checks.
    for module in ("literal213", "literal212", "literal211", "durable", "bound", "operation"):
        name = f"decision/{module}/index.mjs"
        files[name] = data(INTEGRATIONS / name)
    for name in ("decision/operation/scope.mjs", "wasm/bridge.mjs"):
        files[name] = data(INTEGRATIONS / name)
    files["wasm/beforeword.wasm"] = checked(INTEGRATIONS / "wasm/beforeword.wasm", WASM_ID)
    return files


def pack_node():
    buf = BytesIO()
    with gzip.GzipFile(fileobj=buf, filename="", mode="wb", mtime=0, compresslevel=9) as gz:
        with tarfile.open(fileobj=gz, mode="w", format=tarfile.USTAR_FORMAT) as tar:
            for name, content in sorted(node_files().items()):
                info = tarfile.TarInfo("package/" + name)
                info.mode = 0o755 if name == "cli.mjs" else 0o644
                info.size = len(content)
                tar.addfile(info, BytesIO(content))
    return buf.getvalue()


def module_source():
    # Reuse the Python comparison and assertion functions without the checkout
    # launcher, optional MCP process entry point or any path resolution.
    text = data(INTEGRATIONS / "reading212/bridge.py").decode()
    expected = ["MAX_SCALARS", "MAX_WIRE", "result", "evaluate", "decode", "get_assert", "lm_exact_copy"]
    blocks = {}
    for node in ast.parse(text).body:
        if isinstance(node, ast.FunctionDef):
            name = node.name
        elif (isinstance(node, ast.Assign) and len(node.targets) == 1 and
              isinstance(node.targets[0], ast.Name)):
            name = node.targets[0].id
        else:
            continue
        if name in expected:
            if name in blocks:
                raise ValueError("Ambiguous bridge definition")
            blocks[name] = ast.get_source_segment(text, node)
    if list(blocks) != expected:
        raise ValueError("Review the bridge source before building")
    header = ('"""Kirill Shebetov · beforeword.xyz · local 2.13 preview."""\n'
              'import json\nfrom .selector import select\n\n'
              f'__version__ = "{PY_VERSION}"\n'
              '__all__ = ("evaluate", "get_assert", "lm_exact_copy", "select")\n\n')
    return (header + "\n\n".join(blocks.values()) + "\n").encode()


def wheel_files():
    info = f"{MODULE}-{PY_VERSION}.dist-info"
    metadata = (
        f"Metadata-Version: 2.4\nName: {PYTHON}\nVersion: {PY_VERSION}\n"
        f"Summary: {SUMMARY} for bilingual operation selection and exact comparison\nAuthor: {AUTHOR}\nProject-URL: Homepage, {SITE}\n"
        "Classifier: Private :: Do Not Upload\nRequires-Python: >=3.11\n"
        "Description-Content-Type: text/markdown\n\n"
    ).encode() + data(HERE / "README.md")
    entries = {
        MODULE+"/__init__.py": module_source(),
        MODULE+"/__main__.py": data(HERE / "py_main.py"),
        MODULE+"/selector.py": checked(SELECTOR, SELECTOR_ID),
        info+"/README.ru.md": data(HERE / "README.ru.md"),
        info+"/METADATA": metadata,
        info+"/WHEEL": b"Wheel-Version: 1.0\nRoot-Is-Purelib: true\nTag: py3-none-any\n",
        info+"/entry_points.txt": f"[console_scripts]\n{PYTHON} = {MODULE}.__main__:main\n".encode(),
    }
    rows = []
    for name, data_bytes in sorted(entries.items()):
        digest = base64.urlsafe_b64encode(sha256(data_bytes).digest()).rstrip(b"=").decode()
        rows.append(f"{name},sha256={digest},{len(data_bytes)}\n")
    entries[info+"/RECORD"] = ("".join(rows) + info+"/RECORD,,\n").encode()
    return entries


def pack_wheel():
    buf = BytesIO()
    with zipfile.ZipFile(buf, "w") as z:
        for name, content in sorted(wheel_files().items()):
            info = zipfile.ZipInfo(name, (1980, 1, 1, 0, 0, 0))
            info.create_system = 3
            info.external_attr = 0o100644 << 16
            z.writestr(info, content, compress_type=zipfile.ZIP_DEFLATED, compresslevel=9)
    return buf.getvalue()


def archives():
    return {TARBALL:pack_node(), WHEEL:pack_wheel()}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, required=True)
    out = parser.parse_args().out
    out.mkdir(exist_ok=True, parents=True)
    files = archives()
    for name, content in files.items():
        path = out / name
        if path.is_symlink() or path.exists() and (not path.is_file() or path.read_bytes() != content):
            raise ValueError(f"Choose an unused output path for {name}")
    for name, content in files.items():
        path = out / name
        if not path.exists():
            with path.open("xb") as archive:
                archive.write(content)
        print(name, len(content), sha256(content).hexdigest())


if __name__ == "__main__":
    main()
