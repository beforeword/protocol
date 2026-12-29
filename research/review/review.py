"""Prepare or tally two independent reviews of the archived 25-edition comparison."""
from __future__ import annotations

import argparse
from collections import Counter
from dataclasses import dataclass
from hashlib import sha256
import hmac
import json
import os
from pathlib import Path
import re
import secrets
import sys

HERE = Path(__file__).resolve().parent
SOURCE = HERE.parents[1] / "results" / "comparison"
sys.dont_write_bytecode = True
sys.path.insert(0, str(SOURCE))
import aggregate as archive  # Reuse the frozen replay and scoring code.
sys.path.pop(0)

FORMAT = "beforeword-review/1"
SLOTS = ("a", "b")
TRACKS = ("free", "scope")
LANGS = archive.LANGUAGES
MODELS = archive.CLOUD
require = archive.require


@dataclass
class Study:
    digest: str
    scorer: object
    items: dict
    captures: dict
    versions: dict


def load_study() -> Study:
    """Replay from captures, including the older prompts. Never join to revised IDs."""
    files = archive.inventory(SOURCE)
    manifest = (SOURCE / "SHA256SUMS").read_bytes()
    require(archive.signatures(files) == manifest, "comparison checksum mismatch")
    generated = archive.collect(SOURCE)
    for name, data in generated.items():
        require(files[name] == data, f"comparison replay mismatch in {name}")
    _, scorer, _ = archive.suite(SOURCE)
    items = {}
    for lang in LANGS:
        base = "legacy-manual" if lang in archive.FIRST else "expanded"
        def read(part):
            return list(scorer.rows(files[f"{base}/{part}/{lang}.manual.jsonl"]))

        questions = read("prompts")
        keys = archive.index(read("keys"), [q["id"] for q in questions], lang)
        free = [(q, keys[q["id"]]) for q in questions if "session" not in q]
        scope = [(q, keys[q["id"]]) for q in questions if "session" in q]
        require(len(free) == len(scope) == 24 and
                sum("exact" in k for _, k in scope) == 10, f"{lang} track dimensions")
        require(all(isinstance(k.get("criterion"), str) and k["criterion"].strip()
                    for k in keys.values()), f"{lang} missing criterion")
        items[lang] = {"free": free, "scope": scope}

    cases = {q["id"]: (lang, q, k) for lang in LANGS
             for track in TRACKS for q, k in items[lang][track]}
    require(len(cases) == 1200, "expected 1,200 distinct review positions")
    captures = {}
    for tag in MODELS:
        # Use the just-reconstructed rows, not a cached score or a new model call.
        actual = scorer.index(scorer.rows(generated[f"runs/{tag}/ungraded.jsonl"]), cases)
        require(actual.keys() == cases.keys(), f"incomplete replay for {tag}")
        captures[tag] = actual
    return Study(sha256(manifest).hexdigest(), scorer, items, captures,
                 json.loads(generated["versions.json"]))


def token(seed, slot, tag, uid):
    # Independent identifiers across assignments, models and preparations.
    message = json.dumps([FORMAT, slot, tag, uid]).encode()
    return hmac.new(bytes.fromhex(seed), message, "sha256").hexdigest()[:32]


def packet(study, seed, slot, lang):
    """Return shuffled public cards and the private mapping for ONE assignment."""
    cards, mapping = [], {}
    for tag in MODELS:
        for track in TRACKS:
            for q, k in study.items[lang][track]:
                uid = q["id"]
                blind = token(seed, slot, tag, uid)
                require(blind not in mapping, "blind ID collision")
                mapping[blind] = (tag, uid)
                row = study.captures[tag].get(uid, {"status": "missing"})
                if q.get("turn", 1) == 1:
                    history = []
                state = row["status"]
                require(history is not None or state in ("skipped", "missing"),
                        f"unexpected continuation at {uid}")
                card = dict(id=blind, lang=lang, task=track, turn=q.get("turn", 1),
                            history=history if state not in ("skipped", "missing") else None,
                            prompt=q["prompt"], status=state, criterion=k["criterion"],
                            answer=row["answer"] if state == "ok" else None)
                if "exact" in k:
                    card["exact"] = k["exact"]
                if state == "truncated" and "partial" in row:
                    card["partial"] = row["partial"]
                cards.append(card)
                if state == "ok":
                    history = history + [dict(role="user", content=q["prompt"]),
                                         dict(role="assistant", content=row["answer"])]
                else:
                    history = None
    return sorted(cards, key=lambda card: card["id"]), mapping


def form(cards):
    # Escape HTML delimiters, even inside strings. The form uses textContent only.
    data = json.dumps(cards, ensure_ascii=True, separators=(",", ":")).replace("<", r"\u003c")
    template = (HERE / "form.html.in").read_bytes()
    require(template.count(b"__CARDS__") == 1, "invalid review form")
    return template.replace(b"__CARDS__", data.encode())


def prepare(study, directory):
    seed = secrets.token_hex(32)
    directory.mkdir(mode=0o700)
    private = dict(format=FORMAT, comparison_sha256=study.digest, seed=seed)
    (directory / "PRIVATE.json").write_bytes(archive.doc(private))
    used = set()
    for slot in SLOTS:
        for lang in LANGS:
            cards, mapping = packet(study, seed, slot, lang)
            require(not used.intersection(mapping), "blind ID collision across packets")
            used.update(mapping)
            dest = directory / slot / lang
            dest.mkdir(parents=True)
            (dest / "tasks.jsonl").write_bytes(archive.jlines(cards))
            (dest / "review.html").write_bytes(form(cards))
            blank = [{"id": c["id"], "pass": None} for c in cards if c["status"] == "ok"]
            (dest / "ratings.jsonl").write_bytes(archive.jlines(blank))
    require(len(used) == 4800, "unexpected packet size")


def read_ratings(study, path, cards):
    """Null or an omitted line is pending. An abstention is explicit."""
    eligible = {c["id"] for c in cards if c["status"] == "ok"}
    ratings = {}
    for row in study.scorer.rows(path.read_bytes()):
        uid, value = row.get("id"), row.get("pass")
        require(type(uid) is str and uid in eligible and uid not in ratings,
                f"{path}: duplicate, unknown or ineligible id {uid!r}")
        require(set(row) in ({"id", "pass"}, {"id", "pass", "note"}),
                f"{path}: unexpected fields for {uid}")
        require(value is None or value == "abstain" or
                (type(value) is int and value in (0, 1)), f"{path}: invalid pass for {uid}")
        require(type(row.get("note", "")) is str, f"{path}: invalid note for {uid}")
        row.get("note", "").encode("utf8", "strict")
        ratings[uid] = {k: v for k, v in row.items() if k != "id"}
    return ratings


def submissions(study, directory):
    meta = json.loads((directory / "PRIVATE.json").read_bytes())
    require(meta["format"] == FORMAT and meta["comparison_sha256"] == study.digest
            and re.fullmatch("[a-f0-9]{64}", meta["seed"]), "wrong preparation or comparison")
    votes = {tag: {slot: {} for slot in SLOTS} for tag in MODELS}
    seen = set()
    for slot in SLOTS:
        for lang in LANGS:
            dest = directory / slot / lang
            cards, mapping = packet(study, meta["seed"], slot, lang)
            require((dest / "tasks.jsonl").read_bytes() == archive.jlines(cards)
                    and (dest / "review.html").read_bytes() == form(cards),
                    f"changed tasks in {dest}")
            path = dest / "ratings.jsonl"
            info = path.stat()
            identity = (info.st_dev, info.st_ino)
            require(identity not in seen, f"reused rating file {path}")
            seen.add(identity)
            for blind, rating in read_ratings(study, path, cards).items():
                tag, uid = mapping[blind]
                votes[tag][slot][uid] = rating
    return votes


def tally_track(study, tag, lang, track, votes):
    # The English and Russian free and scope captures have distinct run IDs.
    # Each track has its own full groups. Never discard a run ID to merge them.
    items = study.items[lang][track]
    actual = study.captures[tag]
    judges = []
    for slot in SLOTS:
        supplied = {q["id"]: votes[slot].get(q["id"], {}).get("pass") for q, _ in items}
        judges.append({uid: value for uid, value in supplied.items() if type(value) is int})
    result = study.scorer.grade_locale(items, actual, judges)
    failures = {row["id"]: row["kind"] for row in result["issues"]}
    records = []
    for q, key in items:
        uid = q["id"]
        state = actual.get(uid, {}).get("status", "missing")
        pair = {slot: votes[slot].get(uid, {"pass": None}) for slot in SLOTS}
        a, b = (pair[slot]["pass"] for slot in SLOTS)
        if state != "ok":
            review = "unavailable"
        elif "abstain" in (a, b):
            review = "abstained"
        elif None in (a, b):
            review = "pending"
        else:
            review = f"{a}{b}"
        records.append(dict(id=uid, track=track, group=q.get("session", key.get("pair")),
                            status=state, ratings=pair if state == "ok" else None,
                            review=review, issue=failures.get(uid)))
    return result["metrics"], records


def summarize(parts, track):
    rows = [r for _, records in parts for r in records]
    count = Counter(r["review"] for r in rows)
    paired = sum(count[k] for k in ("00", "01", "10", "11"))
    eligible = len(rows) - count["unavailable"]
    slots = {}
    for slot in SLOTS:
        values = Counter(r["ratings"][slot]["pass"] for r in rows if r["ratings"])
        slots[slot] = dict(pending=values[None], abstain=values["abstain"],
                           passed=values[1], failed=values[0])
    # Suppress numerical pass counts when there are no paired decisions.
    def metric(name):
        n = sum(metrics[name]["n"] for metrics, _ in parts)
        confirmed = sum(metrics[name]["correct"] for metrics, _ in parts)
        return dict(confirmed=confirmed if paired else None, n=n)

    return dict(n=len(rows), completion=dict(Counter(r["status"] for r in rows)),
                eligible=eligible, slots=slots, paired=paired,
                all_eligible_paired=paired == eligible and eligible > 0,
                abstained=count["abstained"], pending=count["pending"],
                matrix={key: count[key] for key in ("00", "01", "10", "11")},
                agreement=dict(agree=count["00"] + count["11"], n=paired),
                disagreements=count["01"] + count["10"],
                positions=metric(track), groups=metric(track + "_complete"))


def report(study, directory):
    votes = submissions(study, directory)
    models = {}
    for tag in MODELS:
        parts = {(lang, track): tally_track(study, tag, lang, track, votes[tag])
                 for lang in LANGS for track in TRACKS}
        def group(languages):
            return {track: summarize([parts[lang, track] for lang in languages], track)
                    for track in TRACKS}

        models[tag] = dict(
            configuration=study.versions["models"][tag], all=group(LANGS),
            by_cohort={"first15": group(archive.FIRST), "added10": group(archive.ADDED)},
            by_language={lang: group([lang]) for lang in LANGS},
            records={lang: [row for track in TRACKS for row in parts[lang, track][1]]
                     for lang in LANGS})
    return dict(format=FORMAT, comparison_sha256=study.digest,
                scope="Archived review positions only. Independence is not verified.",
                cohorts=study.versions["series"], models=models)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    prepare_cmd = commands.add_parser("prepare", help="make two private, shuffled sets")
    prepare_cmd.add_argument("directory", type=Path, help="new private directory")
    score_cmd = commands.add_parser("score", help="validate returned files and tally paired decisions")
    score_cmd.add_argument("directory", type=Path)
    score_cmd.add_argument("--out", type=Path, required=True, help="new private JSON report")
    args = parser.parse_args()
    try:
        study = load_study()
        if args.command == "prepare":
            prepare(study, args.directory)
            print("Prepared 2 slots × 25 editions × 96 positions. No ratings assigned.")
            print("Keep PRIVATE.json private. Share only each assigned language folder.")
        else:
            result = report(study, args.directory)
            with open(args.out, "xb", opener=lambda path, flags: os.open(path, flags, 0o600)) as out:
                out.write(archive.doc(result))
            for tag, body in result["models"].items():
                for track, totals in body["all"].items():
                    print(tag, track, "paired", totals["paired"], "eligible", totals["eligible"],
                          "positions", totals["n"], "disagreements", totals["disagreements"])
    except (ValueError, TypeError, KeyError, OSError) as error:
        parser.error(str(error))


if __name__ == "__main__":
    main()
