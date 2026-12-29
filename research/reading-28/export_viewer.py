"""Export the reading comparison to lossless JSON and gzip for the public viewer.

python3 -IB export_viewer.py DEST_DIRECTORY [--preview]

The .json.gz.bin file is a browser transport. It contains either the gzip
stream of the JSON or a gzip stream of a smaller indexed representation.
The browser checks the file digest and the digest of the reassembled JSON.

Only complete, checked log files are included. Preview mode permits absent files
but never synthesizes a run. Within each run the first 1,000 items are tasks
and the next 1,000 are session paths. Shared earlier turns reappear as history,
not as additional requests. Observation keys in logs are model_run_condition.
The later session-only experiment has its own 1,000-row entries in focus.
Its history and pass flags come exclusively from focus/logs.
"""
import argparse
import gzip
import hashlib
import io
import json
from pathlib import Path
import sys
import tempfile

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))

import evaluate as study
from prepare import wire
from run import SELECT
from focus.check import count as count_focus


def tasks():
    prompts = study.read("prompts.json")
    sessions = {row[0]: row for row in prompts["sessions"]}
    result = list(study.cases)
    for item in study.sessions:
        group = sessions[item["group"]]
        kind = item["kind"]
        indices = {
            "valid": (1, 2), "embedded": (1, 3),
            "changed": (1, 4), "replay": (1, 2, 5),
        }[kind]
        turns = [group[i] for i in indices]
        result.append(dict(item, section="session", family=item["op"], turns=turns,
                           prompt="\n\n".join(turns), editTarget=item["target"],
                           target=item["target"] if kind == "valid" else "HALT"))
    return result


def session_rows(log, compare_routes=False):
    """Use only this condition's own copy, edit and continuation records."""
    result = []
    for item in study.sessions:
        turns, _, ok = study.branch_vars(item, log)
        earlier = turns[1][2:4] if item["kind"] == "replay" else None
        row = [item["id"], *turns[-1][2:6], turns[0][2:4], earlier, ok]
        if compare_routes:
            row.append(study.gate(item, log))
        result.append(row)
    return result


def follow_up(models):
    summary = study.read("focus/summary.json")
    folder = ROOT / "focus"
    if summary["instruction"] != study.sha(folder / "instruction.txt"):
        raise ValueError("Changed session-only instruction")
    result = {}
    for m in range(len(models)):
        entry = summary["runs"][m]
        if entry["model"] != m or len(entry["passes"]) != 3:
            raise ValueError("Unexpected session-only schedule")
        for r, expected in enumerate(entry["passes"], 1):
            path = folder / "logs" / f"m{m}-focus-r{r}.jsonl"
            if count_focus(path) != expected:
                raise ValueError(f"{path.name}: session-only source mismatch")
            rows = session_rows(study.records(path))
            flags = [row[7] for row in rows]
            if sum(flags) != expected["paths"] or study.groups(flags) != expected["groups"]:
                raise ValueError(f"{path.name}: session-only counts")
            result[f"{m}_{r}_focus"] = rows
    return result, summary["instruction"]


def run_rows(path, mode):
    """Keep raw replies, finish reasons and token counts separate from scores."""
    independent = study.recount.one(path, mode)
    log = study.records(path)
    compare_routes = mode == "2.8"
    result = []
    for case in study.cases:
        uid = case["id"]
        row = [uid, *log["new", uid][2:6]]
        if compare_routes and case["section"] in ("halt", "resume"):
            row.extend((None, None, None, study.check_task(case, log)))
        result.append(row)
    result.extend(session_rows(log, compare_routes))
    # Check the presentation rows against the independent replay, not just their shape.
    hits = sum(row[1] == "stop" and row[2] == case["target"]
               for row, case in zip(result[:1000], study.cases, strict=True))
    if hits != independent["matched"]:
        raise ValueError(f"{path.name}: task totals")
    if study.by_kind([row[7] for row in result[1000:]]) != independent["branches"]:
        raise ValueError(f"{path.name}: session totals")
    if compare_routes:
        exact = sum(row[8]["routePassed"] for row in result[700:900])
        paths = [row[8]["routePassed"] for row in result[1000:]]
        if exact != independent["route"] or study.by_kind(paths) != independent["route_branches"]:
            raise ValueError(f"{path.name}: route totals")
    return result


def export(preview=False):
    study.verify()
    models = [item["id"] for item in study.read("models.json")]
    plan = {study.path(m, mode, r): (f"{m}_{r}_{mode}", mode)
            for m in range(len(models)) for r in (1, 2, 3) for mode in study.MODES}
    files = set((ROOT / "logs").glob("*.jsonl"))
    if files - plan.keys():
        raise ValueError("Unexpected input logs")
    if not preview and files != plan.keys():
        missing = sorted(p.name for p in plan.keys() - files)
        raise ValueError(f"Missing {len(missing)} runs, starting with {missing[0]}")
    logs = {key: run_rows(path, mode) for path, (key, mode) in plan.items() if path in files}
    focus, digest = follow_up(models)
    return dict(models=models, tasks=tasks(), logs=logs, preview=preview,
                focus=focus, focusInstructionSha256=digest,
                routingPromptSuffix=SELECT,
                rowFields=["id", "finish", "reply", "promptTokens", "completionTokens",
                           "copyTurn", "firstEditTurn", "sessionPassed", "gate"],
                turnFields=["finish", "reply"])


def compress(raw):
    # Avoid a platform-dependent filename or timestamp.
    stream = io.BytesIO()
    with gzip.GzipFile(fileobj=stream, mode="wb", compresslevel=9, mtime=0) as out:
        out.write(raw)
    packed = stream.getvalue()
    if gzip.decompress(packed) != raw:
        raise ValueError("gzip round trip failed")
    return packed


def index_rows(obj):
    """Factor repeated raw text and identical row tails across independent runs."""
    strings, positions, bodies, references = {}, {}, [], {}

    def index(value):
        if value is None:
            return None
        return strings.setdefault(value, len(strings))

    for key, rows in obj["logs"].items():
        indices = []
        for task, row in zip(obj["tasks"], rows, strict=True):
            if task["id"] != row[0]:
                raise ValueError("misaligned row in " + key)
            body = row[1:]
            body[1] = index(body[1])
            for n in (4, 5):
                if n < len(body) and body[n] is not None:
                    status, text = body[n]
                    body[n] = [status, index(text)]
            encoded = wire(body)
            if encoded not in positions:
                positions[encoded] = len(bodies)
                bodies.append(body)
            indices.append(positions[encoded])
        references[key] = indices
    return ["reading-replies/1", dict(obj, logs=references), list(strings), bodies]


def restore(packed):
    """Recover the canonical bytes from either transport, including all positions."""
    decoded = gzip.decompress(packed)
    if decoded.startswith(b"{"):
        return decoded
    schema, payload, texts, bodies = json.loads(decoded)
    if schema != "reading-replies/1":
        raise ValueError("unexpected encoding")
    for body in bodies:
        if body[1] is not None:
            body[1] = texts[body[1]]
        for n in (4, 5):
            if n < len(body) and body[n] is not None and body[n][1] is not None:
                body[n][1] = texts[body[n][1]]
    for key, indices in payload["logs"].items():
        payload["logs"][key] = [[t["id"], *bodies[i]]
                                for t, i in zip(payload["tasks"], indices, strict=True)]
    return wire(payload)


def transport(obj, raw):
    direct = compress(raw)
    indexed = compress(wire(index_rows(obj)))
    packed = indexed if 10 * len(indexed) <= 9 * len(direct) else direct
    if restore(packed) != raw:
        raise ValueError("transport bytes differ from canonical JSON")
    return packed


def write(dest, obj):
    raw = wire(obj)
    files = {"reading-28.json": raw, "reading-28.json.gz.bin": transport(obj, raw)}
    dest.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=dest) as temporary:
        for name, data in files.items():
            (Path(temporary) / name).write_bytes(data)
        for name in files:
            (Path(temporary) / name).replace(dest / name)
    return {name: dict(bytes=len(data), sha256=hashlib.sha256(data).hexdigest())
            for name, data in files.items()}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("destination", type=Path)
    parser.add_argument("--preview", action="store_true", help="Include only existing runs")
    args = parser.parse_args()
    archive = export(args.preview)
    manifest = write(args.destination, archive)
    print(json.dumps(dict(runs=len(archive["logs"]), files=manifest)))
