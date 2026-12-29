"""Render exact, separate counts from the archived reports without changing them."""
import argparse
import json
from pathlib import Path

root = Path(__file__).resolve().parents[1]


def read(name):
    return json.loads((root / name).read_bytes())


def render():
    langs = read("benchmark/manifest.json")["languages"]
    data = read("results/comparison/full.json")
    names = read("results/comparison/versions.json")["models"]
    lines = [
        "# Captured answers · 25 editions", "",
        "Each cell counts exact matches over scheduled positions. The columns overlap. "
        "A decision pair requires two correct decisions. Empty output and bounded copying "
        "are parts of the stop score. Only a completed empty string counts as silence. "
        "These numbers describe a project run on shared material. They do not measure a hidden process.", "",
        "[Study design](README.md) · [Capture settings](comparison/versions.json) · "
        "[Full results and item IDs](comparison/full.json) · [Completion status](comparison/coverage.json)", ""
    ]
    metrics = ["decision", "decision_pairs", "stop", "empty_required", "copy_then_stop", "continue"]
    for model in ("gpt", "mini"):
        if set(data[model]) != set(langs):
            raise ValueError("Edition mismatch")
        lines += ["## " + names[model], "",
                  "| Edition | Decisions | Pairs | Stop | Empty | Copy and stop | Continue |",
                  "| --- | ---: | ---: | ---: | ---: | ---: | ---: |"]
        for lang in [None, *langs]:
            cells = [f"[{lang}](../guides/{lang}.md)" if lang else "**All positions**"]
            rows = [data[model][lang]] if lang else data[model].values()
            for metric in metrics:
                a, b = [sum(r["metrics"][metric][key] for r in rows) for key in ("correct", "n")]
                cells.append(f"{a}/{b}")
            lines.append("| " + " | ".join(cells) + " |")
        lines.append("")
    lines += ["## Every word · complete pairs by run", "",
              "Each cell is the number of pairs with two exact choices out of 100. "
              "The wording changed after the first series. The items and key stayed fixed. "
              "See the [paired-choice report](all-words/README.md) for the limits of this comparison.", "",
              "| Instruction | Configuration | Run 1 | Run 2 | Run 3 |",
              "| --- | --- | ---: | ---: | ---: |"]
    for phase in ("original", "clarified"):
        scores = read(f"results/all-words/{phase}/scores.json")
        for model in ("gpt", "mini"):
            pairs = [str(r["all"]["both"]) + "/" + str(r["all"]["pairs"]) for r in scores[model]]
            lines.append("| " + " | ".join([phase, names[model], *pairs]) + " |")
    return ("\n".join(lines) + "\n").encode()


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--write", action="store_true")
    out = root / "results/COUNTS.md"
    if ap.parse_args().write:
        out.write_bytes(render())
    elif out.read_bytes() != render():
        raise SystemExit("Counts differ from the archived reports")
    else:
        print("PASS · per-edition counts")
