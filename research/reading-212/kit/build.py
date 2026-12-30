"""Kirill Shebetov · beforeword.xyz · build the offline Beforeword 2.12 kit."""
import argparse
import hashlib
import io
import json
from pathlib import Path
import posixpath
import re
import zipfile

NAME = "beforeword-212"
ROOT = Path(__file__).resolve().parents[3]
STUDY = "research/reading-212"
KIT = STUDY + "/kit"
LAB = "integrations/reading212"
HOST = "integrations/decision"
REPO = "https://github.com/beforeword/protocol/"
# Keep this list explicit. Do not include credentials, model logs, weights,
# previous ledgers, build folders, cached dependencies or hidden files.
SECTIONS = {
    "core": "LICENSE",
    "integrations/wasm": "beforeword.c beforeword.wasm bridge.mjs run.mjs run_python.py test.mjs",
    "integrations/interop": "inputs.jsonl expected.jsonl",
    HOST+"/operation": "index.mjs index.d.mts scope.mjs scope.d.mts test.mjs test_scope.mjs",
    HOST+"/bound": "index.mjs index.d.mts test.mjs README.md",
    HOST+"/durable": "index.mjs index.d.mts test.mjs worker.mjs stress.mjs README.md README.ru.md",
    HOST+"/local211": "inspect.mjs mcp.mjs",
    HOST+"/literal211": "index.mjs index.d.mts test.mjs",
    HOST+"/literal212": (
        "index.mjs index.d.mts demo.mjs fixtures.mjs worker.mjs test.mjs "
        "parity.py README.md README.ru.md"
    ),
    LAB: "bridge.py test_bridge.py inspect212.py smoke.py README.md README.ru.md",
    "integrations/evals": "requirements.txt",
    "integrations/action-lab/adapters": "provider.py",
    # The earlier generator is loaded only by the regression test.
    "research/action-41/operations": "closed.py",
    "research/action-41/literal/ops": "review.py draw.py",
    STUDY: "replay.mjs",
    STUDY+"/instruction": "en.md ru.md",
    STUDY+"/operations": "select_operation.py test_selection.py README.md",
    KIT: "build.py verify.py README.md README.ru.md",
}


def require(condition, message):
    if not condition:
        raise ValueError(message)


def digest(data):
    return hashlib.sha256(data).hexdigest()


def source(key):
    file = ROOT / key
    require(file.is_file() and file.resolve() == file, "Missing file or symbolic link: "+key)
    return file.read_bytes()


def collect():
    files = {}
    for folder, names in SECTIONS.items():
        for name in names.split():
            key = folder + "/" + name
            require(key not in files, "Duplicate path: "+key)
            raw = source(key)
            require(raw, "Unexpected empty file: "+key)
            files[key] = raw

    # Keep the published licensing text and point out-of-kit references at
    # the repository. Preserve the local link to the included core license.
    license_text = source("LICENSE.md").decode()
    for path in ("core/rust/Cargo.toml", "datasets/signs/", "results/comparison/", "CITATION.cff"):
        remote = REPO + ("tree" if path.endswith("/") else "blob") + "/main/" + path
        license_text = license_text.replace("]("+path+")", "]("+remote+")")
    files["LICENSE.md"] = license_text.encode()

    # No historical responses ship here. The original replay and its full
    # results remain available separately. Repacking is byte-idempotent.
    op = STUDY+"/operations/README.md"
    section = "## Reproduce the earlier comparison"
    head, _, _ = files[op].decode().partition(section)
    files[op] = (head + section + "\n\n"
        "The offline check runs from the root of this kit.\n\n"
        "```sh\npython3 -IB research/reading-212/operations/test_selection.py\n```\n\n"
        "For the earlier model logs and the separate replay, use the "
        "[full repository]("+REPO+"tree/main/"+STUDY+"/operations/).\n").encode()
    files["metadata.json"] = (json.dumps(
        dict(author="Kirill Shebetov", homepage="https://beforeword.xyz/"), indent=2)+"\n").encode()
    for filename in ("README.md", "README.ru.md"):
        guide = files[KIT+"/"+filename].decode()
        files[filename] = guide.replace("](../../../", "](").encode()
    for key, raw in files.items():
        if key.endswith(".md"):
            for dest in re.findall(r"\]\(([^)]+)\)",raw.decode()):
                target = dest.split("#",1)[0]
                if not target or target.startswith("https://"):
                    continue
                rel = posixpath.normpath(posixpath.join(posixpath.dirname(key),target))
                require(rel in files, f"Missing link in {key}: {dest}")
    files["SHA256SUMS"] = "".join(
        digest(files[k])+"  "+k+"\n" for k in sorted(files)).encode()
    return files


def archive(files):
    """Store bytes unchanged so the result is independent of zlib and file mtimes."""
    buffer = io.BytesIO()
    with zipfile.ZipFile(buffer, "w", compression=zipfile.ZIP_STORED, allowZip64=False) as z:
        for key in sorted(files):
            require(not key.startswith("/") and all(
                part not in ("", ".", "..") for part in key.split("/")), "Invalid ZIP path")
            item = zipfile.ZipInfo(f"{NAME}/{key}", (1980,1,1,0,0,0))
            item.create_system = 3
            item.external_attr = 0o100644 << 16
            z.writestr(item,files[key])
    data = buffer.getvalue()
    with zipfile.ZipFile(io.BytesIO(data)) as z:
        require(not z.comment and z.testzip() is None, "Invalid ZIP")
        require(z.namelist() == [NAME+"/"+k for k in sorted(files)], "Unexpected ZIP members")
        require(all(not f.comment and not f.extra and not f.flag_bits for f in z.infolist()),
                "Unexpected ZIP metadata")
    return data


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("output", type=Path, help="Unused ZIP path")
    dest = cli.parse_args().output
    require(dest.suffix.lower() == ".zip" and not dest.is_symlink(), "Choose a regular ZIP path")
    files = collect()
    data = archive(files)
    dest.parent.mkdir(parents=True,exist_ok=True)
    if dest.exists():
        require(dest.is_file() and dest.read_bytes() == data, "Choose an unused ZIP path")
    else:
        with dest.open("xb") as out:
            out.write(data)
    print(f"{len(files)} files · {len(data)} bytes · SHA-256 {digest(data)}")


if __name__ == "__main__":
    main()
