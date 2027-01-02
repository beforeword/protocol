"""Rebuild the 2.16 public JSON from the frozen inputs and compressed receipts.

Use Python 3.12 with ink/requirements.txt and set BW_FONT as required by ink/pack.py.
Run python3.12 score.py [--require-complete] from the release directory.
There is no inference, fetching or Unicode normalization in this step.

A null reply is an unobserved position, or an inapplicable control or recursive copy.
A null grade is excluded. A zero is a graded difference. Excluded counts apply to
received replies. The unsupported count applies only to the marks comparison.
All source and model indices are zero-based. Displayed depth starts at one.
"""
import argparse
from collections import Counter
from hashlib import sha256
import json
from pathlib import Path
import re
import sys
import tempfile
import zlib

sys.dont_write_bytecode = True
ROOT = Path(__file__).resolve().parent
TRIAL = ROOT / "trial"
EVIDENCE = ROOT / "evidence"
OUTPUT = ROOT / "www" / "benchmark" / "216" / "data"
DEPTH = 4
LANGS = ("en", "ru")
METRICS = ("unicode", "marks")


def check(condition, message):
    if not condition:
        raise ValueError(message)


def digest(data):
    return sha256(data).hexdigest()


def encode(obj):
    return json.dumps(obj, ensure_ascii=False, allow_nan=False, separators=(",", ":")).encode("utf-8")


def write_file(name, data):
    """Replace each file atomically. The summary is published last."""
    dest = OUTPUT / name
    if dest.is_file() and dest.read_bytes() == data:
        return
    with tempfile.NamedTemporaryFile(dir=OUTPUT, delete=False) as file:
        temp = Path(file.name)
        file.write(data)
    temp.chmod(0o644)
    temp.replace(dest)


def read_study():
    lock = json.loads((TRIAL / "lock.json").read_bytes())
    check(lock["version"] == "2.16", "unexpected study version")
    for name, fingerprint in lock["files"].items():
        check(digest((TRIAL / name).read_bytes()) == fingerprint, f"changed trial file {name}")
    check(digest((ROOT / "ink/pack.py").read_bytes()) == lock["scorer"], "changed marks scorer")
    panel = json.loads((TRIAL / "panel.json").read_bytes())
    models = lock["models"]
    check(len(models) == len(set(models)) and all(type(m) is int and 0 <= m < len(panel)
                                                 for m in models), "invalid model indices")
    check(len({panel[m]["id"] for m in models}) == len(models), "duplicate model id")
    raw = (ROOT / "inputs.json").read_bytes()
    check(digest(raw) == lock["inputs"], "changed inputs")
    inputs = json.loads(raw)
    lines, seeds, control = (inputs[k] for k in ("lines", "seeds", "control"))
    check(Counter(lang for lang, _ in lines) == {"en": 8000, "ru": 2000}, "line counts")
    check(len({text for _, text in lines}) == len(lines), "repeated input line")
    check(Counter(lang for lang, _ in seeds) == {"en": 160, "ru": 40}, "seed counts")
    check(len(set(map(tuple, seeds))) == len(seeds), "repeated seed pair")
    check(all(type(i) is int and 0 <= i < len(lines) for i in control)
          and len(set(control)) == len(control), "control indices")
    check(Counter(lines[i][0] for i in control) == {"en": 1600, "ru": 400}, "control counts")
    return lock, panel, raw, inputs


def block_keys(index):
    return ([f"{index}_f0_{d}" for d in range(DEPTH)]
            + [f"{index}_p{int(j > 2)}_{j}" for j in range(1, 13)])


def block_rows(key):
    blob = (EVIDENCE / key).read_bytes()
    reader = zlib.decompressobj()
    data = reader.decompress(blob, 32 * 1024 * 1024)
    check(reader.eof and not reader.unused_data and not reader.unconsumed_tail,
          f"{key} truncated, oversized or trailing data")
    rows = json.loads(data.decode("utf-8"))
    check(type(rows) is list, f"{key} expected a row array")
    return rows, {"sha256": digest(blob), "rows": len(rows)}


def ordered_ids(rows, key, width, size):
    check(all(type(r) is list and len(r) == width and type(r[0]) is int
              and 0 <= r[0] < size for r in rows), f"{key} row format or id")
    ids = [r[0] for r in rows]
    check(len(ids) == len(set(ids)), f"{key} repeated id")
    return ids


def reply(raw, where, source=None):
    """Preserve disclosed strings verbatim, including leading and trailing spaces."""
    from disclosure import safe
    import pack

    check(type(raw) is list and len(raw) == 5, f"{where} reply format")
    state, text, prompt, completion, retries = raw
    check(state is None or type(state) is str and re.fullmatch("[a-z_]{1,32}", state),
          f"{where} invalid state")
    check(all(type(x) is int and x >= 0 for x in (prompt, completion, retries))
          and retries <= 2 and (state != "error" or retries == 2), f"{where} invalid usage")
    if state == "stop":
        check(type(text) is str and len(text) <= 240 and safe(text)
              and all(tag not in text for tag in ("<|", "|>", "[INST]", "<think", "<analysis")),
              f"{where} undisclosable stop")
        text.encode("utf-8", "strict")
    else:
        check(text is None, f"{where} non-final text must not be exported")
    exact = marks = None
    if source and text:
        exact = int(source == text)
        marks = pack.compare(source, text)
        check(marks in (0, 1, None) and not (exact and marks == 0),
              f"{where} inconsistent marks")
    return dict(state=state, text=text, unicode=exact, marks=marks, promptTokens=prompt,
                completionTokens=completion, retries=retries)


def extract(index, name, inputs, keys):
    """Verify the same source ids and state transitions used in trial/study.py."""
    import study
    lines, control, seeds = (inputs[k] for k in ("lines", "control", "seeds"))
    output = dict(index=index, id=name, lines=[None] * len(lines), control=[None] * len(lines),
                  recursive=[[] for _ in seeds])
    active = {i: word for i, (_, word) in enumerate(seeds)}
    receipts, deferred = {}, []
    for key in block_keys(index):
        _, branch, part = key.split("_")
        j = int(part)
        if key not in keys:
            if branch == "f0":
                active = None
            continue
        rows, receipts[key] = block_rows(key)
        if branch != "f0":
            ctrl = branch == "p0"
            ids = control[(j - 1)*1000:j*1000] if ctrl else range((j - 3)*1000, (j - 2)*1000)
            check(ordered_ids(rows, key, 2, len(lines)) == sorted(ids, key=lambda i: lines[i][0]),
                  f"{key} expected the exact ordered source ids")
            targets = output["control" if ctrl else "lines"]
            for i, raw in rows:
                check(targets[i] is None, f"{key} overlapping id {i}")
                targets[i] = reply(raw, f"{key}/{i}", lines[i][1])
            continue

        # A later receipt cannot establish a missing predecessor's final word.
        # Keep its fingerprint but defer scoring until the gap is filled.
        ids = ordered_ids(rows, key, 4, len(seeds))
        if active is None:
            deferred.append(key)
            continue
        check(ids == sorted(active), f"{key} seed set differs from chain continuation")
        following = {}
        for i, word, raw_gen, raw_copy in rows:
            where = f"{key}/{i}"
            check(word == active[i], f"{where} wrong starting word")
            generation = reply(raw_gen, where + "/generation")
            source = generation["text"]
            check((raw_copy is None) == (source is None), f"{where} wrong copy eligibility")
            copied = None if raw_copy is None else reply(raw_copy, where + "/copy", source)
            next_word = study.last(source)
            if next_word is not None:
                following[i] = next_word
            output["recursive"][i].append(dict(depth=j + 1, word=word, generation=generation,
                                               copy=copied, question=study.compose(seeds[i][0], word),
                                               nextWord=next_word))
        active = following
    return output, receipts, deferred


def exclusion_counts(replies):
    counts = dict(error=0, length=0, withheld=0, missing=0, empty=0, other=0)
    for r in replies:
        if r["state"] != "stop":
            key = r["state"] if r["state"] in ("error", "length", "withheld", "missing") else "other"
            counts[key] += 1
        elif not r["text"]:
            counts["empty"] += 1
    return counts


def counts(planned, replies, *, steps=None, terminated=0):
    replies = [r for r in replies if r is not None]
    excluded = exclusion_counts(replies)
    if steps is not None:
        # An empty disclosed generation is still copied by study.py. Even if its
        # copy is nonempty, the source is absent for both comparisons.
        excluded["empty"] += sum(s["generation"]["text"] == "" and bool(s["copy"]["text"])
                                 for s in steps)
    result = dict(planned=planned, received=len(replies), excluded=excluded,
                  unobserved=planned - len(replies))
    for metric in METRICS:
        same = sum(r[metric] == 1 for r in replies)
        different = sum(r[metric] == 0 for r in replies)
        result[metric] = dict(n=same + different, same=same, different=different)
    check(result["unicode"]["n"] + sum(excluded.values()) == len(replies), "Unicode accounting")
    excluded["unsupported"] = sum(r["unicode"] is not None and r["marks"] is None for r in replies)
    check(result["marks"]["n"] + sum(excluded.values()) == len(replies), "marks accounting")
    if steps is not None:
        generations = [s["generation"] for s in steps]
        generated = sum(r["text"] is not None for r in generations)
        check(generated == len(replies), "recursive copy coverage")
        result.update(generated=generated, terminated=terminated, unobserved=planned - len(steps) - terminated,
                      generation=dict(received=len(steps), excluded=exclusion_counts(generations),
                                      noWord=sum(s["generation"]["text"] is not None and s["nextWord"] is None
                                                 for s in steps)))
    check(result["unobserved"] >= 0, "observations exceed plan")
    return result


def paired(output, ids, metric):
    table = Counter()
    for i in ids:
        on, off = output["lines"][i], output["control"][i]
        if on is not None and off is not None and on[metric] is not None and off[metric] is not None:
            table[on[metric], off[metric]] += 1
    both, neither, gain, loss = (table[pair] for pair in ((1, 1), (0, 0), (1, 0), (0, 1)))
    return dict(n=sum(table.values()), on=both + gain, off=both + loss,
                gain=gain, loss=loss, both=both, neither=neither)


def statistics(output, inputs, language):
    lines = [i for i, (l, _) in enumerate(inputs["lines"]) if language in ("all", l)]
    controls = [i for i in inputs["control"] if language in ("all", inputs["lines"][i][0])]
    chains = [output["recursive"][i] for i, (l, _) in enumerate(inputs["seeds"]) if language in ("all", l)]
    by_depth, all_steps, closed = [], [], 0
    for d in range(DEPTH):
        steps = [chain[d] for chain in chains if len(chain) > d]
        stopped = sum(bool(chain) and len(chain) <= d and chain[-1]["nextWord"] is None for chain in chains)
        by_depth.append(counts(len(chains), [step["copy"] for step in steps], steps=steps,
                               terminated=stopped))
        all_steps.extend(steps)
        closed += stopped
    return dict(lines=counts(len(lines), [output["lines"][i] for i in lines]),
                control=counts(len(controls), [output["control"][i] for i in controls]),
                paired={m: paired(output, controls, m) for m in METRICS},
                recursive=counts(DEPTH * len(chains), [s["copy"] for s in all_steps],
                                 steps=all_steps, terminated=closed), depth=by_depth)


def verify_report(report):
    """Check that the independent language and depth partitions reconcile."""
    def totals(total, parts, path):
        for key, value in total.items():
            children = [part[key] for part in parts]
            if isinstance(value, dict):
                totals(value, children, f"{path}.{key}")
            elif isinstance(value, list):
                for i, child in enumerate(value):
                    totals(child, [part[i] for part in children], f"{path}.{key}[{i}]")
            else:
                check(value == sum(children), f"{path}.{key} inconsistent sum")

    totals(report["all"], [report[lang] for lang in LANGS], "all")
    for lang in ("all", *LANGS):
        group = report[lang]
        totals(group["recursive"], group["depth"], f"{lang}.recursive")
        for metric in METRICS:
            pair = group["paired"][metric]
            on, off = group["lines"][metric], group["control"][metric]
            check(pair["n"] <= min(on["n"], off["n"])
                  and pair["on"] <= on["same"] and pair["off"] <= off["same"]
                  and pair["on"] - pair["off"] == pair["gain"] - pair["loss"],
                  f"{lang} {metric} paired coverage")
        if report["complete"]:
            check(all(group[arm]["unobserved"] == 0 for arm in ("lines", "control", "recursive")),
                  f"{lang} incomplete coverage despite all receipts")


def main():
    parser = argparse.ArgumentParser(description="Verify and score available 2.16 receipts offline.")
    parser.add_argument("--require-complete", action="store_true",
                        help="fail without publishing if any locked block is absent")
    args = parser.parse_args()
    lock, panel, raw, inputs = read_study()
    sys.path[:0] = [str(TRIAL), str(ROOT / "ink")]
    import study
    import pack

    expected = {key for index in lock["models"] for key in block_keys(index)}
    keys = {p.name for p in EVIDENCE.glob("*") if p.is_file() and not p.name.startswith(".")
            and p.name != "99_p0_0"}
    check(not keys - expected, f"unexpected receipt names {sorted(keys - expected)}")
    missing = sorted(expected - keys)
    print(f"Receipts: {len(keys)}/{len(expected)}")
    if missing:
        print("Missing:", ", ".join(missing))
        if args.require_complete:
            raise SystemExit("Incomplete study. No files written.")
    summary = dict(version=lock["version"], complete=not missing, models=[], missing=missing,
                   plannedModels=lock["models"], inputsSha256=lock["inputs"],
                   lockSha256=digest((TRIAL / "lock.json").read_bytes()),
                   fontSha256=pack.FONT_SHA256, rules=study.rules,
                   copy={lang: study.copy(lang, "") for lang in LANGS})
    files = {"inputs.json": raw}
    for index in lock["models"]:
        blocks = block_keys(index)
        absent = [key for key in blocks if key not in keys]
        if len(absent) == len(blocks):
            continue
        name = panel[index]["id"]
        output, receipts, deferred = extract(index, name, inputs, keys)
        filename = f"{index}.json"
        files[filename] = encode(output)
        report = dict(index=index, id=name, file=filename, complete=not absent,
                      missing=absent, deferred=deferred, receipts=receipts,
                      sha256=digest(files[filename]))
        for lang in ("all", *LANGS):
            report[lang] = statistics(output, inputs, lang)
        verify_report(report)
        summary["models"].append(report)
        print(index, name, len(receipts), "blocks", len(deferred), "deferred",
              "Unicode counts", {a: report["all"][a]["unicode"] for a in ("lines", "control", "recursive")})
    OUTPUT.mkdir(parents=True, exist_ok=True)
    for name, data in files.items():
        write_file(name, data)
    write_file("summary.json", encode(summary))


if __name__ == "__main__":
    main()
