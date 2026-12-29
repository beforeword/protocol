"""Build beforeword-lab.zip in a full checkout and test a fresh extraction."""
import argparse
from hashlib import sha256
from io import BytesIO
import os
from pathlib import Path
import posixpath
import re
import subprocess
import sys
from tempfile import TemporaryDirectory
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
SITE = "https://github.com/beforeword/protocol/tree/3.0.0-rc.5/"
PREFIX = "beforeword-lab/"
PACKAGES = ("beforeword-1.0.0-rc.3.tgz", "beforeword-transform-1.0.0-rc.3.tgz",
            "beforeword-mcp-1.0.0-rc.3.tgz", "beforeword_reading-1.0.0rc3-py3-none-any.whl",
            "beforeword_reading-1.0.0rc3.tar.gz")


def require(test, reason):
    if not test:
        raise ValueError(reason)


def source_files():
    files = {}
    for directory in ("integrations/wasm", "integrations/action-lab", "integrations/mcp/registry-preview",
                      "integrations/standards", "research/action-30"):
        for item in (ROOT / directory).rglob("*"):
            if item in (HERE/"KIT.md", HERE/"build_kit.py", HERE/"check_kit.py"):
                continue
            if "__pycache__" in item.parts or item.name == ".DS_Store":
                continue
            if item.is_file():
                require(not item.is_symlink(), "Unexpected link " + item.name)
                require(item.suffix in {".md",".txt",".mjs",".cjs",".py",".go",".mod",".sum",".c",".wasm",
                                        ".sh",".html",".xml",".jsonl",".json"} or
                        item.name in {"LICENSE", "SHA256SUMS"}, "Unexpected source " + item.name)
                files[item.relative_to(ROOT).as_posix()] = item.read_bytes()
    require("research/action-30/README.md" in files, "Missing study guide")
    for name in ("core/LICENSE","core/dist/index.js","core/dist/record.js","integrations/mcp/server.mjs",
                 "integrations/mcp/tools.mjs","specification/en-spec.md","specification/ru-spec.md"):
        files[name] = (ROOT/name).read_bytes()
    for parent, selected in (
            ("core/reading", ("index.mjs", "beforeword_reading.py", "DURABLE.md", "DURABLE.ru.md",
                              "durable.py", "test_durable.py", "replay_durable.py")),
            ("integrations/interop", ("README.md", "README.ru.md", "inputs.jsonl", "expected.jsonl",
                                       "verify.py", "reference.py", "reference.mjs", "SHA256SUMS"))):
        for name in selected:
            files[parent + "/" + name] = (ROOT/parent/name).read_bytes()
    files["core/package.json"] = b'{"type":"module"}\n'
    files["check.py"] = (HERE / "check_kit.py").read_bytes()

    def local_link(match):
        link = match[1]
        if link.startswith(("https://", "#")):
            return match[0]
        return "](" + posixpath.normpath("integrations/action-lab/" + link) + ")"

    readme = re.sub(r"\]\(([^)]+)\)", local_link, (HERE / "KIT.md").read_text(encoding="utf-8"))
    readme = readme.replace("https://beforeword.xyz/protocol/ai-labs/beforeword-check.html", "beforeword-check.html")
    files["README.md"] = readme.encode()
    notice = (ROOT/"LICENSE.md").read_text(encoding="utf-8")
    files["NOTICE.md"] = re.sub(r"\]\((?!https:|core/LICENSE)([^)]+)\)", r"](" + SITE + r"\1)", notice).encode()
    return files


def prepare(options, stage):
    files = source_files()
    demo = stage / "beforeword-check.html"
    packages = stage / "packages"
    subprocess.run([sys.executable, "-IB", ROOT/"integrations/wasm/demo.py", demo], check=True)
    subprocess.run([sys.executable, "-IB", ROOT/"integrations/packages/release.py", "--out", packages], check=True)
    original = options.demo or demo
    require(original.read_bytes() == demo.read_bytes(), "Browser demo differs from the checkout")
    files[demo.name] = original.read_bytes()
    for name in PACKAGES:
        data = ((options.packages or packages) / name).read_bytes()
        require(data == (packages / name).read_bytes(), "Archive differs from checkout " + name)
        files["packages/" + name] = data
    for name, data in files.items():
        require(not name.startswith("/") and ".." not in Path(name).parts and
                not name.endswith((".sig",".asc",".p7s")), "Unsafe path " + name)
        require(not any(term in data for term in (b"/Users/", b"/tmp/bw-", b"PRIVATE KEY", b"github_pat_")),
                "Private marker in " + name)
        if name.endswith(".md"):
            for ref in re.findall(r"\]\(([^)]+)\)", data.decode("utf-8")):
                if ref.startswith(("https://","http://","#","mailto:")):
                    continue
                dest = posixpath.normpath(posixpath.join(posixpath.dirname(name), ref.split("#")[0]))
                require(dest in files or any(n.startswith(dest+"/") for n in files), name+" -> "+ref)
    files["SHA256SUMS"] = "".join(f"{sha256(v).hexdigest()}  {k}\n" for k,v in sorted(files.items())).encode()
    return files


def build(files):
    data = BytesIO()
    with ZipFile(data, "w") as archive:
        for name, payload in sorted(files.items()):
            info = ZipInfo(PREFIX+name, (2026,12,30,0,0,0))
            info.create_system = 3
            info.external_attr = (0o100755 if name.endswith((".sh", "/server.mjs")) else 0o100644) << 16
            archive.writestr(info, payload, compress_type=ZIP_DEFLATED, compresslevel=9)
    return data.getvalue()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", required=True, type=Path, help="Destination ZIP outside the checkout")
    parser.add_argument("--packages", type=Path, help="Compare and include a prepared directory of packages")
    parser.add_argument("--demo", type=Path, help="Compare and include a prepared offline browser file")
    parser.add_argument("--wasmtime", action="store_true", help="Extend extracted tests with Wasmtime 51.0.0")
    args = parser.parse_args()
    dest = args.out.resolve()
    require(not dest.is_relative_to(ROOT) and dest.suffix == ".zip", "Use an external .zip destination")
    with TemporaryDirectory() as tmp:
        stage = Path(tmp)
        files = prepare(args, stage)
        data = build(files)
        require(data == build(files), "Non-reproducible container")
        with ZipFile(BytesIO(data)) as archive:
            require(archive.testzip() is None and not archive.comment, "ZIP integrity failure")
            require(all(not item.extra and not item.comment for item in archive.infolist()), "ZIP metadata")
            archive.extractall(stage)
        command = [sys.executable, "-IB", "check.py"]
        if args.wasmtime:
            command.append("--wasmtime")
        subprocess.run(command, cwd=stage/PREFIX, check=True)
        for n, v in source_files().items():
            require(v == files[n], "Input changed during packaging " + n)
        dest.parent.mkdir(parents=True, exist_ok=True)
        if dest.exists():
            require(dest.read_bytes() == data, "Destination already contains another build")
        else:
            with dest.open("xb") as stream:
                stream.write(data)
        print(f"{len(files)} files, {len(data)} bytes, SHA-256 {sha256(data).hexdigest()}")


if __name__ == "__main__":
    main()
