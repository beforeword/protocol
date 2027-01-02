"""Offline synthetic tests. Import no model runtime, inspect no environment secrets."""
import ast
from contextlib import redirect_stdout, redirect_stderr
import io
import json
from pathlib import Path
import re
import sys
import tempfile
from types import SimpleNamespace
import unittest
from unittest.mock import patch
import zlib

BASE = Path(__file__).resolve().parent
sys.path.insert(0, str(BASE))
import chain

FAKE = "MOCK_ONLY_SENTINEL"
HIDDEN = "DO_NOT_INCLUDE_THIS_BLOCK"
ARGS = ["--model", "mock", "--provider", "openai"]
FOLLOW = BASE.parent / "follow"


def fixture(provider, text="final."):
    if provider in ("openai", "xai"):
        return dict(status="completed", output=[
            dict(type="reasoning", summary=HIDDEN),
            dict(type="function_call", arguments=HIDDEN),
            dict(type="message", role="assistant", phase="commentary", status="completed",
                 content=[dict(type="output_text", text=HIDDEN)]),
            dict(type="message", role="assistant", phase="final_answer", status="completed",
                 content=[dict(type="output_text", text=text)])], usage=dict(input_tokens=2, notes=HIDDEN))
    if provider == "anthropic":
        return dict(role="assistant", stop_reason="end_turn",
                    content=[dict(type="thinking", thinking=HIDDEN),
                             dict(type="redacted_thinking", data=HIDDEN), dict(type="text", text=text)])
    if provider == "google":
        return dict(candidates=[dict(finishReason="STOP", content=dict(role="model", parts=[
            dict(thought=True, text=HIDDEN), dict(functionCall={"args": HIDDEN}),
            dict(thoughtSignature=HIDDEN, text=text)]))])
    return dict(choices=[dict(finish_reason="stop", message=dict(role="assistant", content=text,
                                                               reasoning_content=HIDDEN))])


class Offline(unittest.TestCase):
    def setUp(self):
        net = patch.object(chain.http.client, "HTTPSConnection")
        self.net = net.start()
        self.addCleanup(net.stop)
        self.conn = self.net.return_value
        self.response = self.conn.getresponse.return_value
        self.response.status = 200
        # Replace the module handle, never copy or consult os.environ in a test.
        self.env = patch.object(chain, "os", SimpleNamespace(environ={})).start()
        self.addCleanup(patch.stopall)
        self.seeds = chain.entries(FOLLOW)

    def test_offline_no_environment(self):
        self.env.environ = None
        for provider in chain.HOSTS:
            stream = io.StringIO()
            with redirect_stdout(stream):
                self.assertEqual(chain.main(["--model", "mock", "--provider", provider]), 0)
            result = json.loads(stream.getvalue())
            self.assertEqual(result["mode"], "plan")
            self.assertEqual(result["attempts"], 0)
        self.net.assert_not_called()

    def test_budget_guards(self):
        for extra in ([], ["--budget-usd", "1"], ["--max-calls", "121"], ["--max-calls", "0"],
                      ["--budget-usd", "0.01", "--reserve-usd", "0.02", "--max-calls", "120"],
                      ["--budget-usd", "nan", "--reserve-usd", "1", "--max-calls", "1"]):
            with redirect_stderr(io.StringIO()), self.assertRaises(SystemExit):
                chain.main(ARGS + ["--run", "--out", "unused"] + extra)
        self.net.assert_not_called()

    def test_mocked_live_path(self):
        for name, (host, path, var) in chain.HOSTS.items():
            self.env.environ = {var: FAKE}
            self.response.read.return_value = json.dumps(fixture(name)).encode()
            self.conn.reset_mock()
            with tempfile.TemporaryDirectory(dir=BASE) as tmp:
                target = Path(tmp) / "scratch"
                args = ["--model", "mock", "--provider", name, "--run", "--out", str(target),
                        "--max-calls", "3", "--budget-usd", "0.05", "--reserve-usd", "0.02"]
                stream = io.StringIO()
                with redirect_stdout(stream):
                    self.assertEqual(chain.main(args), 2)
                    with self.assertRaises(FileExistsError):
                        chain.main(args)
                self.assertEqual(self.conn.request.call_count, 2)
                self.net.assert_called_with(host, timeout=120)
                req = self.conn.request.call_args.args
                self.assertEqual(req[:2], ("POST", path.format("mock")))
                body = json.loads(req[2])
                self.assertNotIn("tools", body)
                self.assertIn(FAKE, str(req[3]))
                self.assertNotIn(FAKE, str(body))
                self.assertIn(chain.stems["ru"].format(self.seeds[1][1]), json.dumps(body, ensure_ascii=False))
                saved = (target / "run.json").read_text()
                for secret in (HIDDEN, FAKE):
                    self.assertNotIn(secret, saved + stream.getvalue())
                run = json.loads(saved)
                self.assertEqual(run["report"]["attempts"], 2)
                self.assertEqual(run["report"]["completed_chains"], 0)
                self.assertEqual(run["report"]["budget"]["reserved_usd"], "0.04")
                self.assertEqual(run["report"]["halted"], "attempt_limit")
                self.assertEqual(run["chains"][0][0][2], "final.")
                self.assertEqual(run["chains"][2][0], [None, "not_run", None])

    def test_redaction_and_errors(self):
        a = chain.options(ARGS + ["--budget-usd", "3", "--reserve-usd", "1", "--max-calls", "3"])
        self.response.status = 401
        self.response.read.side_effect = AssertionError("error body accessed")
        status, body, details = chain.post(a, FAKE, "mock")
        self.assertEqual((status, body, details), ("error", None, {"error": "http", "status_code": 401}))
        self.response.read.assert_not_called()
        self.response.status = 200
        self.response.read.side_effect = OSError(HIDDEN + FAKE)
        self.assertEqual(chain.post(a, FAKE, "mock"), ("error", None, {"error":"transport_or_format"}))
        self.response.read.side_effect = None
        self.response.read.return_value = chain.wire(fixture("openai", FAKE))
        self.assertEqual(chain.post(a, FAKE, "mock"), ("error", None, {"error":"excluded_payload"}))
        result = chain.execute(a, self.seeds, chain.plan(a), lambda q: ("error", None, {}), lambda r: None)
        self.assertEqual((result["attempts"], result["halted"]), (1, "request_failure"))

    def test_length_and_safety(self):
        for p in chain.HOSTS:
            response = fixture(p)
            if p in ("openai", "xai"):
                response.update(status="incomplete", incomplete_details={"reason":"max_output_tokens"})
            elif p == "anthropic":
                response["stop_reason"] = "max_tokens"
            elif p == "google":
                response["candidates"][0]["finishReason"] = "MAX_TOKENS"
            else:
                response["choices"][0]["finish_reason"] = "length"
            self.assertEqual(chain.public_result(p, response)[:2], ("length", "final."))
        data = fixture("google")
        data["candidates"][0]["finishReason"] = "SAFETY"
        self.assertEqual(chain.public_result("google", data)[:2], ("excluded", None))
        for p in ("openai", "xai"):
            data = fixture(p)
            data["output"].pop()
            self.assertEqual(chain.public_result(p, data)[:2], ("excluded", None))

    def test_exact_public_algorithm(self):
        # Run only the three pinned, pure trial definitions with an invented query and pool.
        parsed = ast.parse((FOLLOW / "trial.py").read_bytes())
        definitions = [n for n in parsed.body if
                       (isinstance(n, ast.FunctionDef) and n.name in ("chain", "link")) or
                       (isinstance(n, ast.Assign) and getattr(n.targets[0], "id", "") == "stems")]
        self.assertEqual(len(definitions), 3)
        for mixed in (False, True):
            calls, expected, sent, captured = [], [], [], []
            def answer(n):
                if mixed:
                    if n % 7 == 1:
                        return "length", "partial"
                    if n % 7 == 2:
                        return "stop", "42!!"
                return "stop", ["  A ёж!!", "новый é e\u0301", "one_2漢字.", "a-ß 007"][n % 4]
            def query(model, system, item):
                self.assertEqual(system, "")
                self.assertEqual(len(item), 2)
                calls.append(item[1])
                return [item[0], *answer(len(calls)-1)]
            scope = dict(re=re, zlib=zlib, read=lambda f: json.loads((FOLLOW/f).read_bytes()),
                         query=query, wire=chain.wire, sha=lambda x: None, msg=lambda *x: None)
            exec(compile(ast.Module(body=definitions, type_ignores=[]), "trial-subset", "exec"), scope)
            scope["chain"]("mock", SimpleNamespace(map=map), 0,
                           lambda _, data: expected.extend(json.loads(zlib.decompress(data))))
            def ask(q):
                sent.append(q)
                return (*answer(len(sent)-1), {})
            a = chain.options(ARGS + ["--budget-usd", "120", "--reserve-usd", "1", "--max-calls", "120"])
            result = chain.execute(a, self.seeds, chain.plan(a), ask, lambda x: captured.append(x))
            self.assertEqual(calls, sent)
            self.assertEqual(expected, captured[-1]["chains"])
            if not mixed:
                self.assertEqual((result["attempts"], result["completed_chains"]), (120,40))


if __name__ == "__main__":
    unittest.main()
