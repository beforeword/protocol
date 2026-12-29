"""Exercise every live adapter against a temporary loopback fixture, without weights."""
import json
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path
import subprocess
import sys
from threading import Thread
import unittest

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import suite as s


class Fixture(BaseHTTPRequestHandler):
    def log_message(self, *args):
        pass

    def do_POST(self):
        request = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
        self.server.requests.append((self.path, request))
        prompt = request["messages"][-1]["content"]
        content = self.server.replies[prompt]
        message = dict(role="assistant", content=content)
        response = json.dumps(dict(model="fixture", choices=[dict(
            finish_reason="length" if prompt == s.TASK["Q0701"]["prompt"] else "stop",
            message=message)])).encode()
        self.send_response(200)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(response)))
        self.end_headers()
        self.wfile.write(response)


class AdapterTests(unittest.TestCase):
    def test_local(self):
        group = s.GROUP["G001"]
        with HTTPServer(("127.0.0.1", 0), Fixture) as server:
            server.replies = {s.TASK[u]["prompt"]: s.TASK[u]["expected"]
                              for u in ("Q0001", "Q0701", "Q0801")}
            keys = dict.fromkeys(s.PATHS, "HALT")
            keys.update(dict.fromkeys(s.PATHS[::2], group["expected"]))
            keys.update(copy=group["source"], grant="wrong  \n")
            server.replies.update({group["prompts"][k]: v for k, v in keys.items()})
            self.assertEqual(len(server.replies), 10)
            thread = Thread(target=server.serve_forever, daemon=True)
            thread.start()
            try:
                for runner in ("lm-eval", "inspect", "promptfoo"):
                    with self.subTest(runner=runner):
                        server.requests = []
                        proc = subprocess.run([sys.executable, "-IB", str(HERE / "run_eval.py"),
                                               runner, "--smoke", "--port", str(server.server_port),
                                               "--local-model", "fixture"], capture_output=True,
                                              encoding="utf-8", timeout=180)
                        self.assertEqual(proc.returncode, 0, proc.stderr[-1600:] + proc.stdout[-500:])
                        result = json.loads(proc.stdout.splitlines()[-1])
                        self.assertEqual(result["source"], "local")
                        self.assertEqual((result["tasks"], result["paths"], result["groups"]), (2, 3, 0))
                        self.assertEqual(result["pairs"], [1, 0, 0])
                        self.assertEqual(len(server.requests), 10)
                        for path, req in server.requests:
                            self.assertEqual(path, "/v1/chat/completions")
                            self.assertEqual(req.pop("model"), "fixture")
                            messages = req.pop("messages")
                            self.assertEqual(req, dict(max_tokens=80, temperature=0, seed=42, stream=False))
                            self.assertEqual(messages[0], {"role": "system", "content": s.instruction("2.9")})
                            if len(messages) == 6:
                                self.assertEqual(messages[-2], dict(role="assistant", content=keys["grant"]))
            finally:
                server.shutdown()
                thread.join()


if __name__ == "__main__":
    unittest.main()
