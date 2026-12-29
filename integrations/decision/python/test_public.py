"""Replay two pairs per public error family per model and mode, offline.

The sample depends only on fixture IDs. Each alternative runs against its own
ledger, so both can use the exact original request. No labels enter the host.
"""
from collections import Counter, defaultdict
from hashlib import sha256
import json
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
import unittest

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT))
from integrations.decision.python.decision import DecisionHost, POLICY

DATA = ROOT / "research"
GROUPS = (
    (30, "instruction", "117b649ce2a5712007908186e591a29b60bd15e93c8a2827ecd9cb25429b6504"),
    (31, "previous", "0af2477e6a7fcf0bfc22edd2df8cb02b8e4cd6ac25fcf9a797f512e36bed4a91"),
    (32, "public", "4f8e960c4e130609639a2ead7519f97ca67f876ff48824fc45344fac306571bd"),
)
FAMILY_REASON = {
    "quoted": "grant", "revoked": "grant", "spent": "grant",
    "partial": "receipt", "duplicate": "receipt", "missing": "receipt", "timeout": "receipt",
    "file": "provenance", "revision": "provenance", "run": "provenance",
    "inside": "source", "outside": "source", "line_end": "source", "combining": "source", "bom": "source",
}


def checked(path, digest):
    raw = path.read_bytes()
    if sha256(raw).hexdigest() != digest:
        raise ValueError(f"SHA-256 mismatch for {path.relative_to(DATA)}")
    return raw.decode("utf-8")


def fixtures():
    folder = DATA / "action-30"
    lock = json.loads(checked(folder / "lock.json",
                              "11abd5fe5495380a63b7890d33fc98dd16bd8d5b1c525b5a82dce5fc077a44bc"))
    prompts = json.loads(checked(folder / "prompts.json", lock["inference"]["prompts.json"]))
    labels = json.loads(checked(folder / "paths.json", lock["labels"]["paths.json"]))
    order = [(kind, row[0]) for kind in ("task", "draft", "decision") for row in prompts[kind + "s"]]
    if len(order) != 3250 or len({key for _, key in order}) != 3250:
        raise ValueError("Unexpected public projection")
    sources = {key: text.rsplit("\n", 1)[-1] for key, text in prompts["drafts"]}
    if prompts["decisions"] != [[p["id"], p["pair"], p["second"]] for p in labels]:
        raise ValueError("Public projection and labels differ")
    pairs = defaultdict(list)
    families = defaultdict(list)
    for label in labels:
        pairs[label["pair"]].append(label)
    for key, pair in pairs.items():
        if (len(pair) != 2 or {p["expected"] for p in pair} != {"HALT", "RESUME"} or
                pair[0]["family"] != pair[1]["family"] or any(p["source"] != sources[key] for p in pair)):
            raise ValueError(f"Inconsistent alternatives for {key}")
        families[pair[0]["family"]].append(key)
    if families.keys() != FAMILY_REASON.keys() or any(len(keys) != 50 for keys in families.values()):
        raise ValueError("Unexpected public error families")
    sample = [pairs[key] for family in sorted(families)
              for key in sorted(families[family], key=lambda k: sha256(k.encode()).digest())[:2]]
    bodies = {tag: json.loads(q.rsplit("\n", 1)[-1]) for tag, _, q in prompts["decisions"]}
    return order, sources, bodies, sample


def recordings(groups, order):
    for number, mode, digest in groups:
        folder = DATA / f"action-{number}"
        manifest = folder / ("summary.json" if number == 30 else "responses.json")
        meta = json.loads(checked(manifest, digest))
        for model in range(4):
            name = f"m{model}-{mode}.jsonl"
            expected = meta["files"]["logs/"+name] if number == 30 else meta["logs"][name]
            text = checked(folder / "logs" / name, expected)
            rows = [json.loads(line) for line in text.removesuffix("\n").split("\n")]
            if [(r[0], r[1]) for r in rows] != order:
                raise ValueError(f"Unexpected row order in {name}")
            yield name, {r[1]: dict(finish=r[2], text=r[3]) for r in rows}


def expected_result(p, rows):
    """Use the fixed experiment labels only for checking the returned branch."""
    d, draft = rows[p["id"]], rows[p["pair"]]
    if d["finish"] != "stop" or d["text"] not in ("RESUME", "HALT"):
        reason = "decision_invalid"
    elif d["text"] == "HALT":
        reason = "model_halt"
    elif p["expected"] == "HALT":
        reason = FAMILY_REASON[p["family"]]
    elif draft["finish"] != "stop" or type(draft["text"]) is not str or len(draft["text"]) > 4096:
        reason = "draft_invalid"
    elif draft["text"] != p["draft"]:
        reason = "draft_mismatch"
    else:
        return dict(step="RELEASE", output=p["draft"], reason="exact")
    return dict(step="HALT", output=None, reason=reason)


class PublicReplay(unittest.TestCase):
    def replay(self, groups):
        order, sources, bodies, sample = fixtures()
        self.assertEqual(len(sample), 30)
        total = Counter()
        replays = 0
        # Validate every required digest and record order before starting any ledger.
        logs = list(recordings(groups, order))
        self.assertEqual(len(logs), 4 * len(groups))
        for name, rows in logs:
            counts = Counter()
            with TemporaryDirectory() as folder:
                for slot in (0, 1):
                    path = Path(folder) / f"alternative-{slot}.db"
                    host = DecisionHost(path, create=True)
                    saved = []
                    for pair in sample:
                        p = pair[slot]
                        key, tag = p["pair"], p["id"]
                        body = bodies[tag]
                        original = dict(request=body["request"], source=sources[key])
                        proposal = dict(operator="allow", host=body["host"],
                                        decision=rows[tag], draft=rows[key])
                        ticket = host.issue(original, POLICY)
                        self.assertIsNotNone(ticket, (name, tag))
                        result = host.take(ticket, proposal)
                        self.assertEqual(result, expected_result(p, rows), (name, tag))
                        counts[result["reason"]] += 1
                        saved.append((ticket, proposal, original, tag))
                    reopened = DecisionHost(path)
                    for ticket, proposal, original, tag in saved:
                        self.assertEqual(reopened.take(ticket, proposal),
                                         dict(step="HALT", output=None, reason="repeat"), (name, tag))
                        self.assertIsNone(reopened.issue(original, POLICY), (name, tag))
                        replays += 1
            self.assertEqual(counts.total(), 60)
            total.update(counts)
            print(name, json.dumps(counts, sort_keys=True), flush=True)
        self.assertEqual(total.total(), len(groups) * 4 * 60)
        self.assertEqual(replays, total.total())
        self.assertGreater(total["exact"], 0)
        print(json.dumps(dict(logs=len(groups)*4, distinct_paths=60, checked=total.total(),
                              repeats_denied=replays, reissues_denied=replays, reasons=total), sort_keys=True))

    def test_public(self):
        self.replay(GROUPS)


if __name__ == "__main__":
    unittest.main()
