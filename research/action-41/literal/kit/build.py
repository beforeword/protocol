"""Kirill Shebetov · beforeword.xyz · reproducible literal copy supplement."""
import argparse
from importlib.util import module_from_spec, spec_from_file_location
from pathlib import Path
import posixpath
import re

HERE = Path(__file__).resolve().parent
spec = spec_from_file_location("beforeword211_base", HERE.parents[1]/"kit/build.py")
base = module_from_spec(spec)
spec.loader.exec_module(base)
ROOT, require, digest = base.ROOT, base.require, base.digest
NAME = "beforeword-211-literal"
LITERAL = "research/action-41/literal"
HOST = "integrations/decision/literal211"
FILES = {
    LITERAL+"/kit": "build.py verify.py README.md README.ru.md",
    LITERAL+"/ops": "README.md draw.py lesson.json review.py test_draw.py test_review.py",
    LITERAL: "transcribe.py",
    LITERAL+"/echo": "echo.py plan.md",
    LITERAL+"/script": "literal.py plan.md",
    LITERAL+"/reading": "en.md ru.md",
    "research/action-41/follow": "summary-extra.json",
    HOST: "index.mjs index.d.mts demo.mjs test.mjs trial.mjs README.md README.ru.md",
}


def collect():
    # Keep the base manifest and both base landing pages byte-for-byte intact.
    files = base.collect()
    for folder,names in FILES.items():
        for name in names.split():
            path = folder+"/"+name
            raw = base.source(path)
            require(raw and path not in files, path)
            files[path] = raw
    for suffix in [".md",".ru.md"]:
        guide = files[LITERAL+"/kit/README"+suffix]
        guide = guide.replace(b"](../../../../",b"](")
        guide = guide.replace(b"](README",b"](LITERAL")
        files["LITERAL"+suffix] = guide
    for path,raw in files.items():
        if path.endswith(".md"):
            for link in re.findall(r"\]\(([^)]+)\)",raw.decode("utf-8")):
                dest = link.split("#",1)[0]
                if not dest or dest.startswith("https://"):
                    continue
                target = posixpath.normpath(posixpath.join(posixpath.dirname(path),dest))
                require(target in files, f"Broken link in {path}: {link}")
    files["SHA256SUMS.literal"] = "".join(
        digest(files[key])+"  "+key+"\n" for key in sorted(files)).encode()
    return files


def archive(files):
    # This private import reuses the original deterministic ZIP writer.
    base.NAME = NAME
    return base.archive(files)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output",type=Path)
    dest = parser.parse_args().output
    require(dest.suffix.lower()==".zip" and not dest.is_symlink(), "Use a regular ZIP path")
    files = collect()
    raw = archive(files)
    dest.parent.mkdir(parents=True,exist_ok=True)
    if dest.exists():
        require(dest.is_file() and dest.read_bytes()==raw,"Choose an unused ZIP path")
    else:
        with dest.open("xb") as out:
            out.write(raw)
    print(f"{len(files)} files · {len(raw)} bytes · SHA-256 {digest(raw)}")


if __name__=="__main__":
    main()
