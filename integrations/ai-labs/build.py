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
    # Accept only exact bilingual installation sections from earlier site snapshots.
    previous = (
        {
            "08d3aba352af0812850681ff012e81c98801ce14b54d1c2d940adadf9bd72c63",
            "0d24f49f0a5fdc6783f6b5bbc54bd784d25a6bf76f3203fba9deae1dcbe7bbac",
            "3cc16af3086793c7853abcc9bf89bb2df55ef7acc0f0af029d99628dddf50af0",
            "5a239966c1add0817078f63175bfb2d68fc80dd23ea9a9260f9b591a47aa8f0d",
            "7008608cd87338d2b6397f368c3edd513aefedc6e3c50b19b7a43cc28bb39571",
            "b9c786afbcda1ac1e1c36192e75bb9db14b68687f1d83b1434a3e22020021960",
            "be2750ae14f15ceb6ad77672d553c6b69aa64ad1cbdf1e85ce511a73e3aec1b1",
            "be7061fc5b5b0fa9d352847a3b7025332e78cbbf0069e1dacd493af21cb9e833",
        },
        {
            "7cae396b011569a0db2eecc10938321966a3f521d63588f7dc466911b395926d",
            "8490f97466dd571a562715fe78b09a6ae62488fb67d21038f59f7ae1802db3ce",
            "9b5d50a95d8aa0b08b103ee72b1d09924cbee9b85b079f68076097a2b762183e",
            "af4f8aec0fc7650db3255b8e9ec45da64c3748037d42f66c9829ffeed9f3f277",
            "cd080f2772a6f514ac6a3b90a1e94e5fc5707262e5319977fd0230adcfa9aa47",
            "d88a37071773d22b152c76af749832d05014f25f55c12fe5cd9a5e2aa4496715",
            "ddda7c24739ad7678a2a101c1a1ba1d09e228f52fc47c117a0eef4980a797a6f",
            "f8d926703e39a4991b3b75c372ebf916deaec11c4795422193d02d8b148cbccb",
        },
    )
    start = body.index('<section id="install29"')
    end = body.index('</section>', start) + len('</section>')
    existing = body[start:end]
    require(body.count('id="install29"') == 1 and
            (existing == updated or sha256(existing.encode()).hexdigest() in previous[int(ru)]),
            "Unrecognized install section. Review the source before replacing it.")
    body = body[:start] + updated + body[end:]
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
