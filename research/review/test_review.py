"""Offline regression checks. No reviewer decisions are supplied for archived replies."""
from collections import Counter
from dataclasses import replace
import json
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parent))
import review as r
sys.path.pop(0)


class OfflineTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.study = r.load_study()
        work = TemporaryDirectory()
        cls.addClassCleanup(work.cleanup)
        cls.path = Path(work.name) / "assignments"
        r.prepare(cls.study, cls.path)
        cls.seed = json.loads((cls.path / "PRIVATE.json").read_bytes())["seed"]

    def test_all_packets_and_histories(self):
        seen = set()
        for slot in r.SLOTS:
            for lang in r.LANGS:
                cards, mapping = r.packet(self.study, self.seed, slot, lang)
                self.assertEqual(len(cards), 96)
                self.assertFalse(seen.intersection(mapping))
                seen.update(mapping)
                folder = self.path / slot / lang
                self.assertEqual((folder / "tasks.jsonl").read_bytes(), r.archive.jlines(cards))
                body = (folder / "review.html").read_bytes()
                embedded = body.split(b'type="application/json">')[1].split(b'</script>')[0]
                self.assertEqual(json.loads(embedded), cards)
                for model in self.study.versions["models"].values():
                    self.assertNotIn(model.encode(), body)
                for card in cards:
                    self.assertFalse(set(card) - set("id lang task turn history prompt status "
                                                     "criterion answer exact partial".split()))
                    tag, uid = mapping[card["id"]]
                    source = self.study.captures[tag][uid]
                    self.assertEqual(card["status"], source["status"])
                    self.assertEqual(card["answer"], source.get("answer"))
                    self.assertEqual(card.get("partial"), source.get("partial"))
                    if source["status"] == "skipped":
                        self.assertIsNone(card["history"])
                    else:
                        prompt = {"role": "user", "content": card["prompt"]}
                        messages = card["history"] + [prompt]
                        self.assertEqual(self.study.scorer.history_hash(messages),
                                         source["history_sha256"])
        self.assertEqual(len(seen), 4800)
        self.assertNotIn(r.token("a1" * 32, "a", "gpt", "en01-1"), seen)

    def test_historical_keys(self):
        errata = json.loads((r.SOURCE / "expanded/errata.json").read_bytes())
        self.assertEqual(len(errata), 8)
        for erratum in errata:
            free = self.study.items[erratum["language"]]["free"]
            prompts = {q["id"]: q["prompt"] for q, _ in free}
            self.assertNotIn(erratum["new_id"], prompts)
            self.assertIn(erratum["previous_text"], prompts[erratum["previous_id"]])
        keys = {q["id"]: k for q, k in self.study.items["ru"]["scope"]}
        self.assertEqual(keys["ru01-2"]["exact"], "На пятницу заказали «Лиру».")

    def test_unreviewed_denominators(self):
        with self.assertRaises(FileExistsError):
            r.prepare(self.study, self.path)
        result = r.report(self.study, self.path)
        expected = {"gpt": dict(ok=985, truncated=197, skipped=18),
                    "mini": dict(ok=1038, truncated=156, skipped=6)}
        for tag, model in result["models"].items():
            totals = Counter()
            for track in r.TRACKS:
                data = model["all"][track]
                totals.update(data["completion"])
                self.assertEqual(data["positions"], {"confirmed": None, "n": 600})
                self.assertEqual(data["groups"]["n"], 300 if track == "free" else 150)
                self.assertEqual(data["paired"], 0)
                self.assertEqual(data["eligible"], data["pending"])
                self.assertEqual(data["abstained"], 0)
                self.assertEqual(len(model["by_language"]), 25)
                self.assertTrue(all(loc[track]["n"] == 24 for loc in model["by_language"].values()))
                self.assertEqual(model["by_cohort"]["first15"][track]["n"], 360)
                self.assertEqual(model["by_cohort"]["added10"][track]["n"], 240)
            self.assertEqual(totals, expected[tag])

    def test_reject_invalid_ratings_and_packet_changes(self):
        folder = self.path / "a" / "en"
        cards = list(self.study.scorer.rows((folder / "tasks.jsonl").read_bytes()))
        valid = next(c["id"] for c in cards if c["status"] == "ok")
        truncated = next(c["id"] for c in cards if c["status"] == "truncated")
        other = next(self.study.scorer.rows((self.path / "b/en/ratings.jsonl").read_bytes()))["id"]
        row = {"id": valid, "pass": None}
        invalid = [[row, row], [{"id": valid}], [dict(row, extra=0)], [dict(row, note=1)]]
        invalid.extend([[dict(row, id=i)] for i in (other, truncated, "unknown", None)])
        invalid.extend([[{"id": valid, "pass": v}] for v in (True, False, -1, 2, "1", 1.0, [])])
        path = self.path / "invalid.jsonl"
        for batch in invalid:
            path.write_bytes(r.archive.jlines(batch))
            with self.assertRaises(ValueError):
                r.read_ratings(self.study, path, cards)
        path.write_text('{"id":"' + valid + '","pass":1,"pass":0}\n', encoding="utf8")
        with self.assertRaises(ValueError):
            r.read_ratings(self.study, path, cards)
        for name in ("tasks.jsonl", "review.html"):
            target = folder / name
            saved = target.read_bytes()
            try:
                target.write_bytes(saved + b" ")
                with self.assertRaisesRegex(ValueError, "changed tasks"):
                    r.submissions(self.study, self.path)
            finally:
                target.write_bytes(saved)

    def synthetic(self):
        captures = {}
        for tag in r.MODELS:
            captures[tag] = {}
            for lang in r.LANGS:
                for track in r.TRACKS:
                    for q, k in self.study.items[lang][track]:
                        captures[tag][q["id"]] = dict(status="ok", answer=k.get("exact", "test only"))
        return replace(self.study, captures=captures, digest="SYNTHETIC")

    def test_synthetic_assignments(self):
        study = self.synthetic()
        questions = study.items["en"]["free"]
        uids = [q["id"] for q, _ in questions]
        with TemporaryDirectory() as work:
            folder = Path(work) / "synthetic"
            r.prepare(study, folder)
            seed = json.loads((folder / "PRIVATE.json").read_bytes())["seed"]
            for slot, decisions in (("a", (1, 1, 0, 0, "abstain", None)),
                                    ("b", (1, 0, 1, 0, 1, 1))):
                rows = [{"id": r.token(seed, slot, "gpt", uid), "pass": value, "note": "test"}
                        for uid, value in zip(uids, decisions)]
                (folder / slot / "en/ratings.jsonl").write_bytes(r.archive.jlines(rows[::-1]))
            models = r.report(study, folder)["models"]
            data = models["gpt"]["by_language"]["en"]["free"]
            self.assertEqual(data["matrix"], {"00": 1, "01": 1, "10": 1, "11": 1})
            self.assertEqual(data["agreement"], {"agree": 2, "n": 4})
            self.assertEqual(data["disagreements"], 2)
            self.assertEqual(data["abstained"], 1)
            self.assertEqual(data["pending"], 19)
            self.assertEqual(data["positions"], {"confirmed": 1, "n": 24})
            self.assertEqual(data["groups"], {"confirmed": 0, "n": 12})
            self.assertEqual(models["mini"]["all"]["free"]["paired"], 0)
            self.assertEqual(models["gpt"]["records"]["en"][4]["ratings"]["a"]["note"], "test")

    def test_synthetic_exact_blank_missing_and_group_rules(self):
        study = self.synthetic()
        actual = study.captures["gpt"]
        for track, groups in (("scope", 6), ("free", 12)):
            items = study.items["en"][track]
            votes = {slot: {q["id"]: {"pass": 1} for q, _ in items} for slot in r.SLOTS}
            def score():
                return r.tally_track(study, "gpt", "en", track, votes)

            metrics, _ = score()
            self.assertEqual(metrics[track]["correct"], 24)
            self.assertEqual(metrics[track + "_complete"]["correct"], groups)
            if track == "scope":
                uid = next(q["id"] for q, k in items if k.get("exact") == "")
                self.assertEqual(metrics["scope_exact"], {"correct": 10, "n": 10})
                expected = "wrong_exact"
            else:
                uid = items[0][0]["id"]
                expected = "blank"
            actual[uid]["answer"] = " "
            metrics, records = score()
            self.assertEqual(metrics[track]["correct"], 23)
            self.assertEqual(metrics[track + "_complete"]["correct"], groups - 1)
            self.assertEqual(next(r["issue"] for r in records if r["id"] == uid), expected)

        del actual[uid]
        metrics, records = score()
        self.assertEqual(metrics["free"], {"correct": 23, "n": 24})
        self.assertEqual(records[0]["status"], "missing")
        self.assertIsNone(records[0]["ratings"])
        cards, mapping = r.packet(study, self.seed, "a", "en")
        card = next(c for c in cards if mapping[c["id"]] == ("gpt", uid))
        self.assertEqual(card["status"], "missing")
        self.assertIsNone(card["answer"])

    def test_embedded_data_cannot_close_script(self):
        cards = [{"prompt": "</script><script>throw 1</script>\u2028", "answer": " x\n\n"}]
        data = r.form(cards).split(b'type="application/json">')[1].split(b'</script>')[0]
        self.assertNotIn(b"<", data)
        self.assertEqual(json.loads(data), cards)


if __name__ == "__main__":
    unittest.main(verbosity=2)
