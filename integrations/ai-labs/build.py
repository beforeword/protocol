"""Build the two AI lab pages and the original portable WebAssembly demo."""
import argparse
import base64
from collections import Counter
import gzip
from hashlib import sha256
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
PROJECT = HERE.parents[1]
WASM = HERE.parent / "wasm"
STUDY = PROJECT / "research/action-30"
sys.path.insert(0, str(HERE))
from page import render
sys.path.insert(0, str(HERE.parent / "browser/install"))
from render import section as install_section

MODES = ("plain", "2.9", "instruction", "core", "host")
MODE_NAMES = [
    ["Plain", "2.9", "2.9 + action", "+ Core", "+ Core + receipts"],
    ["Без инструкции", "2.9", "2.9 + действия", "+ Core", "+ Core + квитанции"]
]


def require(value, message):
    if not value:
        raise ValueError(message)


def load_study(path):
    """Expose counts rather than individual answers. Reject partial comparisons."""
    doc = json.loads(path.read_bytes())
    names = doc.get("models") or json.loads((STUDY / "models.json").read_bytes())
    models = {}
    for record in doc["runs"]:
        label = record["model"]
        if isinstance(label, int):
            label = names[label]
        if isinstance(label, dict):
            label = label.get("id", label.get("name"))
        require(isinstance(label, str) and label, "Missing model name")
        mode = record["mode"]
        runs = models.setdefault(label, {})
        require(mode in MODES and mode not in runs, f"Duplicate or unknown mode {mode}")
        t, p, both = [record[key] for key in ("tasks","paths","pairs")]
        require((t["n"], p["n"], both["n"], p["expected_resume"], p["expected_halt"]) ==
                (1000, 1500, 750, 750, 750), "Changed denominators")
        values = [t["correct"], p["correct"], both["both_correct"],
                  p["false_resume"], p["false_halt"], p["invalid"], p["wrong_result"]]
        require(all(type(x) is int and 0 <= x <= limit
                    for x, limit in zip(values, [1000,1500,750,750,750,1500,750])), "Count outside bounds")
        require(2 * values[2] <= values[1] <= values[2] + 750, "Inconsistent pair count")
        require(sum(values[3:]) + values[1] == 1500, "Incomplete outcome counts")
        runs[mode] = dict(mode=mode, counts=values)
    require(len(models) == 4, "Incomplete set of models")
    for label, runs in models.items():
        require(set(runs) == set(MODES), "Missing condition")
        require(len({runs[k]["counts"][0] for k in ("instruction","core","host")}) == 1,
                "Task counts changed during replay")
    return [dict(name=label, runs=[runs[key] for key in MODES]) for label, runs in models.items()]


def fixtures():
    data = {}
    wasm = (WASM / "beforeword.wasm").read_bytes()
    require(sha256(wasm).hexdigest() == "cbee3a8492f9ff14d5589c6f39bc6b0a7ec562c5504f0767c251f69d222e9d2f",
            "Unexpected module")
    data["wasm"] = base64.b64encode(wasm).decode()
    for key in ("inputs", "expected"):
        raw = (HERE.parent / "interop" / (key + ".jsonl")).read_bytes()
        require(len(raw.splitlines()) == 1706, "Unexpected number of controls")
        data[key] = base64.b64encode(gzip.compress(raw, mtime=0)).decode()
    return data


def controls():
    raw = (HERE.parent / "action-lab/cases.jsonl").read_bytes()
    rows = [json.loads(line) for line in raw.splitlines()]
    require(len(rows) == len({r["id"] for r in rows}) == 40, "Expected 40 distinct IDs")
    groups = Counter((r["group"], r["expected"]) for r in rows)
    require(len(groups) == 40 and all(groups[name, "HALT"] == groups[name, "RESUME"] == 1
                                      for name, _ in groups), "Expected 20 balanced pairs")
    return rows


def navigation(body, ru):
    prefix = "/ru" if ru else ""
    text = "beforeword для лабораторий ИИ" if ru else "beforeword for AI labs"
    anchor = '<p class="lab-note"><a href="#install29">'
    href = f'{prefix}/protocol/ai-labs/'
    linked = f'<p class="lab-note"><a href="{href}">{text}</a> · <a href="#install29">'
    require(body.count(anchor) + body.count(linked) == 1, "Existing navigation changed")
    updated = install_section("ru" if ru else "en")
    old = updated.replace("1.0.0-rc.3", "1.0.0-rc.2").replace("1.0.0rc3", "1.0.0rc2")
    # Earlier site snapshots have the same four cards without the registry links.
    variants = {updated}
    for html in (updated, old, old.replace("1.0.0rc2", "1.0.0rc3")):
        variants.add("\n".join(line for line in html.split("\n")
                               if not line.startswith('<p class="pkg-foot"><a href="') or
                               'ai-labs/#mcp' not in line))
    matches = [v for v in variants if v in body]
    require(len(matches) == 1 and body.count('id="install29"') == 1,
            "Unrecognized install section. Review the source before replacing it.")
    body = body.replace(matches[0], updated, 1)
    return body.replace(anchor, linked, 1)


def build(base=None, study=None):
    data = fixtures()
    bridge = (WASM / "bridge.mjs").read_text(encoding="utf-8").replace("export function run(", "function run(")
    offline = (WASM / "demo.template.html").read_text(encoding="utf-8")
    offline = offline.replace("%%BRIDGE%%", bridge).replace("%%BINARY%%",data["wasm"])
    for key in ["inputs", "expected"]:
        offline = offline.replace("%%" + key + "%%", data[key])
    require("%%" not in offline, "Unresolved offline fixture")
    output = {"protocol/ai-labs/beforeword-check.html":offline.encode()}
    data.update(cases=controls(), study=load_study(study) if study else None)
    config = (HERE.parent / "mcp/registry-preview/client.json").read_text(encoding="utf-8").strip()
    css = (HERE / "lab.css").read_text(encoding="utf-8")
    script = bridge + "\n" + "\n".join((HERE / source).read_text(encoding="utf-8")
                                      for source in ("experiment.js","page.js"))
    require("</script" not in script.lower(), "Unexpected script terminator")
    for ru, prefix in ((False, "protocol/"), (True, "ru/protocol/")):
        data["modeNames"] = dict(zip(MODES, MODE_NAMES[int(ru)]))
        encoded = json.dumps(data, ensure_ascii=False, separators=(",",":")).replace("<","\\u003c")
        html = render(ru, data, encoded, css, script, config)
        output[prefix + "ai-labs/index.html"] = html.encode("utf-8")
        if base:
            key = prefix + "index.html"
            source = (base / key).read_bytes().decode("utf-8")
            output[key] = navigation(source, ru).encode("utf-8")
    return output


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("public", type=Path)
    parser.add_argument("--base", type=Path, help="copy and patch the two existing protocol pages")
    parser.add_argument("--check", action="store_true", help="compare bytes without writing")
    parser.add_argument("--require-study", action="store_true", help="fail if the summary is absent")
    args = parser.parse_args()
    if args.base and args.public.resolve() == args.base.resolve():
        parser.error("Build into a separate directory")
    summary = STUDY / "summary.json"
    if args.require_study and not summary.is_file():
        parser.error("The study summary is missing")
    pages = build(args.base, summary if summary.is_file() else None)
    for name, body in pages.items():
        dest = args.public / name
        if args.check:
            require(dest.read_bytes() == body, f"Out-of-date page {name}")
        else:
            dest.parent.mkdir(parents=True, exist_ok=True)
            dest.write_bytes(body)
        print(sha256(body).hexdigest(), name)


if __name__ == "__main__":
    main()
