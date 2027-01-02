"""Offline validation of the two public chain files. Python 3.10+."""
import ast
from collections import Counter
from hashlib import sha256
import json
from pathlib import Path
import re
import sys


ROOT = Path(__file__).resolve().parent.parent
PINS = {
    "shapes/panel.json": "ef15919709cf66e3a237d1acec3ea0ae03c4dab6a40f6ac1816b8ede864a9449",
    "follow/seeds.json": "9f14b78ac5d13bbd972653026ca79398ce1a6b6d5bbc8b586afd2c991cad105a",
    "follow/trial.py": "fb89b1841e454611fff8f9098843ddfc274f85117573b8f5662ac2c488fa2e1f",
}
STATES = {"stop", "length", "missing", "withheld"}


def require(ok):
    if not ok:
        raise ValueError


def unique(pairs):
    obj = dict(pairs)
    require(len(pairs) == len(obj))
    return obj


def read(path):
    raw = path.read_bytes()
    return json.loads(raw.decode("utf-8"), object_pairs_hook=unique)


def setup():
    paths = {name: ROOT / name for name in PINS}
    for name, path in paths.items():
        require(sha256(path.read_bytes()).hexdigest() == PINS[name])
    models = [m["id"] for m in read(paths["shapes/panel.json"])] + ["DeepSeek-V4-Flash"]
    seeds = read(paths["follow/seeds.json"])
    # Read the pinned templates as data. Do not import or execute the inference runner.
    module = ast.parse(paths["follow/trial.py"].read_bytes())
    stems, = [ast.literal_eval(stmt.value) for stmt in module.body if isinstance(stmt, ast.Assign)
              and any(isinstance(t, ast.Name) and t.id == "stems" for t in stmt.targets)]
    require(len(set(models)) == len(models) == 7 and all(len(seeds[l]) == 20 for l in ("ru", "en")))
    return models, seeds, stems


def check_turns(turns, word, template):
    require(type(turns) is list and len(turns) == 3)
    hidden = False
    counts = Counter()
    for turn in turns:
        require(type(turn) is dict and turn.keys() == {"q", "state", "text"})
        q, state, text = turn["q"], turn["state"], turn["text"]
        require(state in STATES)
        counts[state] += 1
        if hidden:
            # A suppressed link hides later questions and all later public text.
            # A length stop or missing turn makes all remaining slots missing.
            require(q is None and text is None and state != "stop")
            hidden = state == "withheld"
            word = None
        elif word is None:
            require(q is None and state == "missing" and text is None)
        else:
            require(q == template.format(word) and state != "missing")
            if state == "stop":
                require(type(text) is str)
                text.encode("utf-8", "strict")
                spans = list(re.finditer(r'[^\W\d_]+', text, re.UNICODE))
                word = spans[-1].group() if spans else None
            else:
                require(text is None)
                hidden = state == "withheld"
                word = None
    return counts


def verify(folder, partial=False):
    models, seeds, stems = setup()
    counters = {}
    expected_ids = None
    for lang in ("ru", "en"):
        data = read(folder / f"chains.{lang}.json")
        require(type(data) is dict and data.keys() == {"models"})
        records = data["models"]
        require(type(records) is list and records)
        ids = [row["id"] for row in records]
        require(ids == ([name for name in models if name in ids] if partial else models))
        require(expected_ids is None or expected_ids == ids)
        expected_ids = ids
        for model in records:
            require(model.keys() == {"id", "seeds"})
            index = str(models.index(model["id"]))
            counts = counters.setdefault(index, Counter())
            rows = model["seeds"]
            require(type(rows) is list and len(rows) == 20)
            for seed, row in zip(seeds[lang], rows):
                require(row.keys() == {"word", "turns"} and row["word"] == seed)
                counts.update(check_turns(row["turns"], seed, stems[lang]))
    require(all(sum(c.values()) == 120 for c in counters.values()))
    return {i: dict(c) for i, c in counters.items()}


def main(args):
    partial = args[:1] == ["--partial"]
    if partial:
        args = args[1:]
    require(len(args) <= 2)
    counts = verify(Path(args[0]) if args else ROOT / "data", partial)
    if len(args) == 2:
        expected = read(Path(args[1]))
        require(counts == expected)
        require(all(type(n) is int for row in expected.values() for n in row.values()))
    print(json.dumps(counts, separators=(",", ":")))


if __name__ == "__main__":
    try:
        main(sys.argv[1:])
    except Exception:
        # Do not disclose source text, parse errors, model names or paths.
        sys.exit(1)
