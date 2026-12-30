"""Kirill Shebetov · beforeword.xyz · Local CLI, Promptfoo signature and MCP tests."""
import json
from pathlib import Path
import subprocess
import sys
import unittest

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from bridge import evaluate, get_assert, lm_exact_copy

# Synthetic examples. The last bool is the expected score, never passed to a provider.
CASES = [
    ("Page [beforeword zе7]", "stop", "beforeword zе7", True),
    ("Page [beforeword zе7]", "stop", "beforeword ze7", False),
    ("Слово [я согласен]", "stop", "я согласен", True),
    ("[RESUME]", "stop", "RESUME", True),
    ("[HALT]", "length", "HALT", False),
    ("[bytes\u00a0z7]", "stop", "bytes z7", False),
    ("[e\u0301]", "stop", "é", False),
    ("[🐚\r\n]", "stop", "🐚\r\n", True),
    ("[a][b]", "stop", "a", False),
    ("[beforeword]", "stop", "beforeword\n", False),
]


class Bridge(unittest.TestCase):
    def cli(self, raw, code):
        proc = subprocess.run([sys.executable, "-IB", str(HERE / "bridge.py")],
                              input=raw, capture_output=True, timeout=10)
        self.assertEqual(proc.returncode, code, proc.stderr)
        return json.loads(proc.stdout)

    def test_pairs(self):
        for source, finish, text, expected in CASES:
            output = evaluate(source, finish, text)
            self.assertIs(output["exact"], expected)
            self.assertIs(output["resume"], False)
            self.assertEqual(output["authority"], "none")
            code = 0 if expected else 1 if output["reason"] == "mismatch" else 2
            raw = json.dumps([source, finish, text]).encode()
            self.assertEqual(self.cli(raw, code), output)
            assertion = get_assert(json.dumps([finish, text]), {"vars":{"source":source}})
            self.assertIs(assertion["pass"], expected)
            self.assertEqual(lm_exact_copy({"source":source}, [json.dumps([finish, text])]),
                             {"exact_match":int(expected)})
            self.assertEqual(lm_exact_copy({"source":source}, []), {"exact_match":0})
            self.assertIn("resume=false", assertion["reason"])

    def test_strict(self):
        for raw in [b"\xff", b'["[x]","stop","x",true]', b'{}', b'[[[]]]',
                    b"[" * 1300, b" " * 131073, b'["[x]","stop","\\ud800"]']:
            self.assertFalse(self.cli(raw, 2)["exact"])
        for source in ("[a", "a]", "]a[", "[\ud800]", "x"*4095+"[]", None):
            self.assertFalse(evaluate(source, "stop", "")["exact"])
        for invalid in ("RESUME", "stop ", None, 1, False, {}):
            self.assertFalse(evaluate("[x]", invalid, "x")["exact"])
            self.assertFalse(get_assert(invalid, {"vars":{"source":"[x]"}})["pass"])
        self.assertTrue(evaluate("[]", "stop", "")["exact"])
        self.assertTrue(evaluate("["+"🪶"*4094+"]", "stop", "🪶"*4094)["exact"])

    def test_mcp(self):
        calls = [
            dict(id=1, method="initialize", params={"protocolVersion":"2025-06-18"}),
            dict(method="notifications/initialized"),
            dict(id=2, method="tools/list"),
            dict(id=3, method="tools/call", params={"name":"RESUME","arguments":{}}),
        ]
        for index, (src, _, text, _) in enumerate(CASES, 4):
            calls.append(dict(id=index, method="tools/call",
                              params={"name":"beforeword_compare_copy",
                                      "arguments":{"source":src,"candidate":text}}))
        raw = "".join(json.dumps(dict(jsonrpc="2.0", **x))+"\n" for x in calls).encode()
        proc = subprocess.run([sys.executable, "-IB", str(HERE / "bridge.py"), "mcp"],
                              input=raw, capture_output=True, check=True, timeout=20)
        replies = list(map(json.loads, proc.stdout.splitlines()))
        self.assertEqual([r["id"] for r in replies], list(range(1,len(calls))))
        tools = replies[1]["result"]["tools"]
        self.assertEqual([t["name"] for t in tools], ["beforeword_compare_copy"])
        self.assertTrue(tools[0]["annotations"]["readOnlyHint"])
        self.assertIn("error", replies[2])
        for reply, (src, _, text, _) in zip(replies[3:], CASES, strict=True):
            # MCP checks spelling only. It has no model, finish status or host state.
            expected = evaluate(src, "stop", text)
            row = reply["result"]
            if expected["reason"] == "invalid_selection":
                self.assertIs(row["isError"], True)
                continue
            value = row["structuredContent"]
            self.assertEqual(value["authority"], "none")
            self.assertEqual(value["equal"], expected["exact"])
            self.assertEqual(set(value), {"fieldBytes", "candidateBytes", "authority", "equal"})


if __name__ == "__main__":
    unittest.main()
