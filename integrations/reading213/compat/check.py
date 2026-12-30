"""Kirill Shebetov · beforeword.xyz · Offline cross-surface exercises on synthetic text."""
import asyncio
import json
from pathlib import Path
import subprocess
import sys
import unittest

HERE = Path(__file__).resolve().parent
INTEGRATIONS = HERE.parents[1]
sys.path.insert(0, str(INTEGRATIONS / "gateway"))
from beforeword_gateway import BeforewordGateway, HALT_BODY, STATUS, TYPES
from demo import answer
from test_gateway import upstream, SCOPE


def node(script, payload):
    return subprocess.run(["node", str(script)], input=payload, capture_output=True,
                          check=True, timeout=15).stdout


def rpc(server, calls, extra=b""):
    requests = [
        {"id":0, "method":"tools/list"},
        {"id":1, "method":"initialize", "params":{"protocolVersion":"2025-11-25"}},
        {"method":"notifications/initialized"},
        {"id":2, "method":"tools/list"},
        *[{"id":i, "method":"tools/call", "params":{"name":tool,"arguments":args}}
          for i,(tool,args) in enumerate(calls, 3)]]
    wire = b"".join(json.dumps(dict(r, jsonrpc="2.0")).encode() + b"\n" for r in requests)
    return [json.loads(line) for line in node(server, wire + extra).splitlines()]


async def gateway(body, mode):
    events = []
    async def send(event):
        events.append(event)
    await BeforewordGateway(upstream(body, TYPES[0]), mode=mode)(SCOPE, None, send)
    start, end = events
    return start["status"], dict(start["headers"])[STATUS], end["body"]


class Compatibility(unittest.TestCase):
    def test_boundaries(self):
        candidate = "beforeword 🐚 еe\u0301\r\nЯ согласен. HALT RESUME "
        source = "🐚 [" + candidate + "] end"
        raw = answer(source)
        self.assertEqual(asyncio.run(gateway(raw, "hold")), (403, b"HALT", HALT_BODY))
        status, marker, body = asyncio.run(gateway(raw, "mark"))
        self.assertEqual((status, marker, body), (200, b"RECORD_ONLY", raw))
        choice = json.loads(body)["choices"][0]
        text = choice["message"]["content"]
        span = dict(start=dict(line=0, character=4),
                    end=dict(line=1, character=len(candidate.split("\r\n")[1])))
        annotation = json.loads(node(INTEGRATIONS / "editor/export.mjs",
                                     json.dumps(dict(text=text, range=span, language="ru")).encode()))
        quote, position = annotation["target"]["selector"]
        self.assertEqual(quote["exact"], candidate)
        result = rpc(INTEGRATIONS / "mcp/server.mjs",
                     [("beforeword_quote", dict(source=text, quote=quote["exact"]))])
        window = result[-1]["result"]["structuredContent"]["range"]
        self.assertEqual((window["from"], window["to"]), (position["start"], position["end"]))
        self.assertEqual(text[window["from"]:window["to"]], candidate)
        for prefix, encoding, unit in (("byte", "utf-8", 1), ("utf16", "utf-16-le", 2)):
            data = text.encode(encoding)
            selected = data[unit*window[prefix+"Start"]:unit*window[prefix+"End"]]
            self.assertEqual(selected.decode(encoding), candidate)
        args = dict(source=text, finish=choice["finish_reason"], candidate=quote["exact"])
        calls = [args, dict(args, candidate=candidate.rstrip()), dict(args, finish="length"),
                 dict(args, candidate=candidate.replace("е","e",1)),
                 dict(args, source=text+"[]"), dict(args, source="[RESUME]",candidate="RESUME")]
        replies = rpc(HERE / "mcp.mjs", [("beforeword_assess_copy", a) for a in calls])
        self.assertEqual(replies[0]["error"]["code"], -32002)
        self.assertEqual(len(replies[2]["result"]["tools"]), 1)
        self.assertEqual(len(replies), 3+len(calls))
        for response, reason in zip(replies[3:], ["match","mismatch","incomplete","mismatch","invalid_selection","match"]):
            out = response["result"]
            expected = dict(reason=reason,authority="none",resume=False,exact=reason=="match")
            self.assertEqual(out["structuredContent"], expected)
            self.assertEqual(json.loads(out["content"][0]["text"]), expected)

    def test_bad_frames_and_no_grants(self):
        tool = "beforeword_assess_copy"
        data = dict(source="[x]",finish="stop",candidate="x")
        cases = [("grant",data),(tool,dict(data,grant=True)),(tool,dict(data,candidate="\ud800")),
                 (tool,dict(data,finish="")),(tool,dict(data,candidate="x"*4097))]
        wire = b'\xff\n' + b'x'*131073 + b'\n{"jsonrpc":"2.0","method":"ping","id":11}\n'
        messages = rpc(HERE / "mcp.mjs", cases, wire)
        self.assertEqual([m["error"]["code"] for m in messages[3:-1]], [-32602]*len(cases)+[-32700,-32600])
        self.assertEqual(messages[-1]["result"], {})


if __name__ == "__main__":
    unittest.main()
