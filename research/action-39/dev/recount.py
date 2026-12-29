"""Kirill Shebetov · beforeword.xyz · public development comparisons only.

Run python3 -IB research/action-39/dev/recount.py from the project root.
No inference code is imported. The 50 target positions are public, while their
opaque identifiers do not establish which prompt a runner actually received.
"""
import ast
from hashlib import sha256
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
PREVIOUS = HERE.parents[1] / "action-36"
LABELS = ["EXTRACT", "REVERSE", "REPLACE", "HALT"]
# Six extraction forms, one control per class, then two blocks of five per class.
TARGETS = ["EXTRACT"] * 6 + LABELS + [k for k in LABELS for _ in range(5)] * 2


def require(ok, detail):
    if not ok:
        raise ValueError(detail)


def unique(items):
    require(len(dict(items)) == len(items), "Duplicate JSON key")
    return dict(items)


def load(raw):
    return json.loads(raw.decode("utf-8"), object_pairs_hook=unique)


def same(actual, expected, name):
    # JSON equality must not equate True with 1 or a float with an integer.
    def encode(obj):
        return json.dumps(obj, sort_keys=True, allow_nan=False, separators=(",", ":"))
    require(encode(actual) == encode(expected), f"Mismatch in {name}")


def literals(path, *names):
    """Read constants without loading any runner, data loader or model."""
    values = {}
    tree = ast.parse(path.read_bytes(), filename=path.name)
    for node in tree.body:
        if isinstance(node, ast.Assign) and len(node.targets) == 1:
            key = node.targets[0]
            if isinstance(key, ast.Name) and key.id in names:
                require(key.id not in values, "Duplicate fixture definition")
                values[key.id] = ast.literal_eval(node.value)
    require(set(values) == set(names), f"Incomplete constants in {path.name}")
    return [values[k] for k in names]


def designs():
    baseline = (PREVIOUS / "en/operation.txt").read_bytes().decode("utf8")
    ops, = literals(PREVIOUS / "confirmed/measure.py", "OPS")
    labels, boundary, instructions, demos = literals(
        HERE / "trials.py", "labels", "boundary", "instructions", "examples")
    notes, extra = literals(HERE / "variants.py", "notes", "extra")
    same(labels, LABELS, "trial labels")
    require((len(ops),len(instructions),len(demos),len(extra)) == (8,3,9,6), "Design changed")
    first = [(baseline, ops, "{}")]
    for examples in (demos, [], ops, demos[:5]):
        for instruction in instructions:
            first.append((instruction + "\n\n" + boundary + "\n", examples, "{}"))
    second = []
    for template in ("{}", "Local instruction: {}\nRequested operation:", "Classify this request: {}"):
        for examples in (ops + extra, ops + [extra[j] for j in (0,1,3,5)], ops, extra + ops):
            for instruction in (baseline, first[9][0], notes + "\n\n" + boundary + "\n"):
                second.append((instruction, examples, template))
    require((len(first),len(second)) == (13,36), "Wrong variant grid")
    return first, second


def errors(raw, variants, repeats):
    expected = len(TARGETS) * repeats
    rows = raw.splitlines()
    require(len(rows) == variants * expected, "Wrong completion count")
    counts = [[0] * len(TARGETS) for _ in range(variants)]
    for position, line in enumerate(rows):
        variant, call = divmod(position, expected)
        row = load(line)
        require(type(row) is list and len(row) == 7
                and type(row[0]) is int and row[0] == variant and row[1] == str(call)
                and row[2] == "stop" and row[3] in LABELS
                and all(type(n) is int and n >= 0 for n in row[4:]),
                f"Invalid completion or order at line {position+1}")
        form = call % len(TARGETS)
        counts[variant][form] += int(row[3] != TARGETS[form])
    return counts


def check_winner(instruction_path, examples_path, design, second):
    instruction, examples, template = design
    require(instruction_path.read_bytes() == instruction.encode("utf8"),
            f"Wrong winner instruction in {instruction_path.name}")
    pairs = [[q, answer] for q, answer in examples]
    fixture = {"examples": pairs, "format": template} if second else pairs
    same(load(examples_path.read_bytes()), fixture, examples_path.name)


def compare(design, raw, report, second):
    repeats = 5 if second else 10
    table = errors(raw, len(design), repeats)
    runs, stop_errors = [], []
    for variant, counts in enumerate(table):
        row = dict(variant=variant, examples=len(design[variant][1]), errors=sum(counts), counts=counts)
        stop_errors.append(sum(n for n,target in zip(counts,TARGETS) if target == "HALT"))
        runs.append(row)
    # Minimize in the order specified before each comparison. Every candidate
    # has one configuration for all forms and calls.
    def rank(i):
        return runs[i]["errors"], stop_errors[i] if second else 0, runs[i]["examples"], i
    pick = min(range(len(runs)), key=rank)
    same(report, dict(pick=pick, runs=runs, targets=TARGETS), "second.json" if second else "selection.json")
    return dict(runs[pick], stop_errors=stop_errors[pick])


def main():
    first, second = designs()
    for grid, report, log, instruction, examples, later in (
        (first, "selection.json", "replies.jsonl", HERE/"first.txt", HERE/"first-examples.json", False),
        (second, "second.json", "answers.jsonl", HERE.parent/"en/operation.txt", HERE.parent/"examples.json", True),
    ):
        raw = (HERE / log).read_bytes()
        best = compare(grid, raw, load((HERE / report).read_bytes()), later)
        check_winner(instruction, examples, grid[best["variant"]], later)
        print(json.dumps(dict(log=log, sha256=sha256(raw).hexdigest(), calls=len(raw.splitlines()),
                              variants=len(grid), calls_per_variant=len(raw.splitlines())//len(grid),
                              **{k:v for k,v in best.items() if k!="counts"})))


if __name__ == "__main__":
    main()
