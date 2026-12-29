"""Render both installation sections to stdout or compare them to a local site."""
import argparse
from pathlib import Path

HERE = Path(__file__).resolve().parent


def section(language):
    source = (HERE / (language + ".html")).read_text(encoding="utf-8").rstrip("\n")
    for token, file in (("{{STYLE}}", "design.css"), ("{{SCRIPT}}", "controls.js")):
        if source.count(token) != 1:
            raise ValueError(f"Expected one {token} in {language}")
        source = source.replace(token, (HERE / file).read_text(encoding="utf-8"))
    return source


def check(root):
    for lang, name in [("en", "protocol/index.html"), ("ru", "ru/protocol/index.html")]:
        html = (root / name).read_text(encoding="utf-8")
        if html.count('id="install29"') != 1 or html.count(section(lang)) != 1:
            raise ValueError(f"Expected one matching installation section in {name}")
        print("OK", name)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument("--check", type=Path, metavar="PUBLIC")
    group.add_argument("--lang", choices=("en", "ru"))
    args = parser.parse_args()
    if args.check:
        check(args.check)
    else:
        print(section(args.lang))
