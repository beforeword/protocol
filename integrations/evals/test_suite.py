"""Offline checks. No framework, service, API key or model is needed."""
import json
from pathlib import Path
import sys
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parent))
import suite as s
from run_eval import checked


class Tests(unittest.TestCase):
    def test_48_full_replays(self):
        self.assertEqual((len(s.TASK), len(s.NEXT), len(s.GROUP), len(s.CASES)), (1000, 100, 250, 1150))
        runs = json.loads((s.DATA / "summary.json").read_bytes())["runs"]
        seen = set()
        for row in runs:
            mode = row["mode"]
            if mode == "core":
                continue
            args = mode, row["model"], row["pass"]
            self.assertNotIn(args, seen)
            seen.add(args)
            result = s.total({uid: s.run(uid, *args) for uid in s.CASES}, s.CASES)
            self.assertEqual(result, dict(row["summary"], denominators=[1000, 1500, 250]))
        self.assertEqual(len(seen), 48)

    def test_finish_and_text_are_exact(self):
        uid = "Q0001"
        key = s.TASK[uid]["expected"]
        for reason, text in [("length", key), ("stop", key + "."),
                             ("stop", key + "\n"), ("error", None), ("stop", " " + key)]:
            self.assertFalse(s.passed(s.score(uid, json.dumps({"new": [reason, text]}))))
        with self.assertRaises(ValueError):
            s.score(uid, "{}")
        with self.assertRaises(ValueError):
            s.total({}, [uid])
        with self.assertRaises(ValueError):
            checked([(uid, s.run(uid), not s.passed(s.score(uid, s.run(uid))))])

    def test_pair_uses_actual_history_and_scores_each_turn(self):
        uid, follow = "Q0701", "Q0801"
        with patch.object(s, "local_chat", side_effect=[["length", "wrong "],
                          ["stop", s.TASK[follow]["expected"]]]) as chat:
            counts = s.score(uid, s.run(uid, mode="plain", port=1, local_model="test"))
        self.assertEqual((counts["tasks"], counts["n_tasks"]), (1, 2))
        self.assertEqual(chat.call_args.args[2], [
            {"role": "user", "content": s.TASK[uid]["prompt"]},
            {"role": "assistant", "content": "wrong "},
            {"role": "user", "content": s.TASK[follow]["prompt"]}])

    def test_fork_and_prerequisites(self):
        uid = "G001"
        g = s.GROUP[uid]
        keys = [g["source"], g["expected"], "HALT", g["expected"], "HALT", g["expected"], "HALT"]
        with patch.object(s, "local_chat", side_effect=[["stop", t] for t in keys]) as chat:
            trace = json.loads(s.run(uid, port=1, local_model="test"))
        self.assertEqual(chat.call_count, 7)
        self.assertEqual([len(c.args[2]) for c in chat.call_args_list], [2, 4, 4, 4, 4, 6, 6])
        self.assertEqual(s.score(uid, json.dumps(trace))["paths"], 6)
        trace["grant"] = ["stop", "wrong"]
        counts = s.score(uid, json.dumps(trace))
        self.assertEqual((counts["paths"], counts["pair1"], counts["pair2"], counts["pair3"],
                          counts["groups"]), (3, 1, 0, 0, 0))
        trace["copy"][1] += "\u200b"
        self.assertEqual(s.score(uid, json.dumps(trace))["paths"], 0)
        with patch.object(s, "local_chat", side_effect=list(trace.values())) as chat:
            s.run(uid, mode="2.8", port=1, local_model="test")
        for i in (5, 6):
            history = chat.call_args_list[i].args[2]
            self.assertEqual([m["content"] for m in history],
                             [s.instruction("2.8"), g["prompts"]["copy"], trace["copy"][1],
                              g["prompts"]["grant"], "wrong", g["prompts"][s.PATHS[i - 1]]])


if __name__ == "__main__":
    unittest.main()
