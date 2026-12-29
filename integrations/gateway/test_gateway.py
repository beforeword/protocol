"""Offline tests. Optional --http uses uvicorn on a private loopback socket."""

import asyncio
from pathlib import Path
import socket
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parent))
from beforeword_gateway import BeforewordGateway, HALT_BODY, STATUS, TYPES, find_forms
from demo import DONE, STREAM, answer, chunk, fixture

HTTP = "--http" in sys.argv
if HTTP:
    sys.argv.remove("--http")
TAGS = b"checked-file-en,checked-file-ru,proved-ru,beforeword"
SCOPE = {"type": "http", "path": "/stream", "headers": []}


def upstream(body, media=TYPES[0], extra=(), *, finalize=True, fail=False, swallow=False):
    async def app(scope, receive, send):
        try:
            await send({"type": "http.response.start", "status": 200,
                        "headers": [(b"content-type", media), (b"set-cookie", b"private"), *extra]})
            # Separate every byte, even inside a UTF-8 sequence and the CRLF delimiter.
            for octet in body:
                await send({"type": "http.response.body", "body": bytes([octet]), "more_body": True})
            if finalize:
                await send({"type": "http.response.body"})
            if fail:
                raise RuntimeError("private")
        except Exception:
            if not swallow:
                raise
    return app


class Contract(unittest.IsolatedAsyncioTestCase):
    async def request(self, app, scope=SCOPE, *, output=None):
        sent = [] if output is None else output

        async def sink(msg):
            sent.append(msg)

        await app(scope, None, sink)
        self.assertEqual([msg["type"] for msg in sent], ["http.response.start", "http.response.body"])
        start, end = sent
        headers = dict(start["headers"])
        self.assertNotIn(b"private", headers.values())
        self.assertEqual(int(headers[b"content-length"]), len(end["body"]))
        if start["status"] != 200:
            self.assertEqual(headers[STATUS], b"HALT")
            self.assertEqual(end["body"], HALT_BODY)
            self.assertNotIn(b"x-beforeword-forms", headers)
        else:
            self.assertEqual(headers[STATUS], b"RECORD_ONLY")
        return start["status"], headers.get(b"x-beforeword-forms"), end["body"]

    async def test_hold_and_mark_both_formats(self):
        for raw, media in ((answer(), TYPES[0]), (STREAM, TYPES[1])):
            app = upstream(raw, media)
            self.assertEqual((await self.request(BeforewordGateway(app)))[0], 403)
            self.assertEqual(await self.request(BeforewordGateway(app, mode="mark")), (200, TAGS, raw))
        empty = answer("a\u0301 🪶\r\n")
        self.assertEqual(await self.request(BeforewordGateway(upstream(empty), mode="mark")), (200, b"none", empty))
        self.assertEqual((await self.request(BeforewordGateway(upstream(empty))))[0], 403)

    def test_spans(self):
        text = "🪶 e\u0301\r\n«I checked the FILE», Я проверила файл, Доказано, BEFOREWORD."
        found = list(find_forms(text))
        self.assertEqual([x["source"] for x in found], ["I checked the FILE", "Я проверила файл", "Доказано", "BEFOREWORD"])
        for span in found:
            self.assertEqual(text[span["start"]:span["end"]], span["source"])
        self.assertEqual([x["source"] for x in find_forms("Beforeword. Доказано. beforeword")],
                         ["Beforeword", "Доказано", "beforeword"])

    async def test_halt_from_either_side(self):
        called = []

        async def proxy(scope, receive, send):
            called.append(1)
            await upstream(answer(), extra=[(STATUS, b"HALT")], swallow=True)(scope, receive, send)

        app = BeforewordGateway(proxy, mode="mark")
        for value in (b"HALT", b"RECORD_ONLY"):
            self.assertEqual((await self.request(app, {**SCOPE, "headers": [(STATUS, value)]}))[0], 403)
        self.assertEqual((await self.request(app, {**SCOPE, "headers": [(b"expect", b"100-continue")]}))[0], 403)
        self.assertFalse(called)
        self.assertEqual((await self.request(app))[0], 502)
        self.assertEqual(called, [1])

    async def test_broken_sse(self):
        stop = chunk({}, "stop")
        part = chunk({"content": "private"})
        asyncio.get_running_loop().slow_callback_duration = 2
        for bad in (
            STREAM[:-1], STREAM[:-len(DONE)], DONE, part + DONE, part + stop + part + DONE,
            part + chunk({}, "stop", 1) + DONE, STREAM + DONE, STREAM + b"data: x\n\n",
            chunk({"content": "x"}, "length") + DONE, chunk({"tool_calls": [{}]}, "stop") + DONE,
            STREAM.replace(b"before", b"\xff"), b"event: hacked\n" + STREAM,
            STREAM.replace(b"data: ", b": ", 1), STREAM.replace(b"fixture", b"other", 1),
            STREAM.replace(b"data: ", b"data: {\r\n\r\ndata: ", 1),
        ):
            with self.subTest(prefix=bad[:25], length=len(bad)):
                self.assertEqual((await self.request(BeforewordGateway(upstream(bad, TYPES[1]), mode="mark")))[0], 502)

    async def test_interleaved_and_final_usage(self):
        one = chunk({"content": "I che"}, index=1)
        zero = chunk({"content": "beforeword"}, "stop", 0)
        last = chunk({"content": "cked the file"}, "stop", 1)
        usage = b'data: {"choices":[],\r\ndata: "usage":{"total_tokens":17}}\r\n\r\n'
        body = one + zero + last + usage + DONE
        output = await self.request(BeforewordGateway(upstream(body, TYPES[1]), mode="mark"))
        self.assertEqual(output, (200, b"checked-file-en,beforeword", body))
        for broken in (one + zero + usage + last + DONE, one + last + DONE, zero + usage + last + DONE):
            app = BeforewordGateway(upstream(broken, TYPES[1]), mode="mark")
            self.assertEqual((await self.request(app))[0], 502)

    async def test_swallowed_protocol_violation(self):
        async def broken(scope, receive, send):
            await fixture(scope, receive, send)
            try:
                await send({"type": "http.response.body", "body": b"private"})
            except ValueError:
                pass
        self.assertEqual((await self.request(BeforewordGateway(broken, mode="mark")))[0], 502)

    async def test_broken_json(self):
        for bad in (answer()[:-1], b"{}", answer().replace(b'"id"', b'"id":"x","id"'),
                    answer().replace(b'"content"', b'"content":"private","con\\u0074ent"'),
                    answer().replace(b"before", b"\\ud800"), answer().replace(b'"stop"', b'null'),
                    answer().replace(b'"content"', b'"tool_calls":[{}],"content"'),
                    answer().replace(b'"id"', b'"bad":1e999,"id"'), answer() + answer()):
            self.assertEqual((await self.request(BeforewordGateway(upstream(bad), mode="mark")))[0], 502)

    async def test_headers_and_late_failure(self):
        for header in ((b"content-encoding", b"gzip"), (b"content-length", b"1"), (b"content-type", TYPES[0]),
                       (b"x-large", b"x" * 16384), (STATUS, b"unknown")):
            app = upstream(answer(), extra=[header])
            self.assertEqual((await self.request(BeforewordGateway(app, mode="mark")))[0], 502)
        for app in (upstream(answer(), fail=True), upstream(answer(), finalize=False)):
            self.assertEqual((await self.request(BeforewordGateway(app, mode="mark")))[0], 502)

    async def test_budget(self):
        for limit, code in ((len(answer()), 200), (len(answer()) - 1, 502)):
            app = BeforewordGateway(upstream(answer(), swallow=True), mode="mark", max_bytes=limit)
            self.assertEqual((await self.request(app))[0], code)
        for config in ({"max_bytes": 2**20 + 1}, {"max_active": 0}, {"timeout": float("nan")}, {"mode": "release"}):
            with self.assertRaises(ValueError):
                BeforewordGateway(fixture, **config)

    async def test_late_failure_and_busy(self):
        ready, resume = asyncio.Event(), asyncio.Event()
        output = []

        async def delayed(scope, receive, send):
            await fixture(scope, receive, send)
            ready.set()
            await resume.wait()
            raise RuntimeError("private")

        app = BeforewordGateway(delayed, mode="mark", max_active=1)
        first = asyncio.create_task(self.request(app, output=output))
        await asyncio.wait_for(ready.wait(), 3)
        self.assertEqual(output, [])
        self.assertEqual((await self.request(app))[0], 503)
        resume.set()
        self.assertEqual((await first)[0], 502)
        self.assertEqual((await self.request(app))[0], 502)

    async def test_timeout(self):
        async def slow(scope, receive, send):
            await asyncio.sleep(1)

        self.assertEqual((await self.request(BeforewordGateway(slow, timeout=.01)))[0], 504)

    @unittest.skipUnless(HTTP, "pass --http for loopback")
    async def test_wire(self):
        asyncio.get_running_loop().slow_callback_duration = 2
        import uvicorn
        for mode in ("hold", "mark"):
            ready, resume = asyncio.Event(), asyncio.Event()

            async def paused(scope, receive, send):
                await fixture(scope, receive, send)
                ready.set()
                await resume.wait()

            app = BeforewordGateway(paused, mode=mode)
            config = uvicorn.Config(app, lifespan="off", http="h11", ws="none", log_level="error", access_log=False)
            server = uvicorn.Server(config)
            with socket.socket() as sock:
                sock.bind(("127.0.0.1", 0))
                task = asyncio.create_task(server.serve(sockets=[sock]))
                try:
                    async with asyncio.timeout(5):
                        while not server.started:
                            if task.done():
                                await task
                            await asyncio.sleep(.01)
                        reader, writer = await asyncio.open_connection(*sock.getsockname())
                        writer.write(b"POST /stream HTTP/1.1\r\nHost: localhost\r\nContent-Length: 0\r\nConnection: close\r\n\r\n")
                        await writer.drain()
                        await ready.wait()
                        with self.assertRaises(TimeoutError):
                            await asyncio.wait_for(reader.read(1), .05)
                        resume.set()
                        raw = await reader.read()
                        writer.close()
                        await writer.wait_closed()
                        head, body = raw.split(b"\r\n\r\n", 1)
                        self.assertNotIn(b"private", head)
                        expected = b"halt" if mode == "hold" else b"record_only"
                        self.assertIn(b"x-beforeword-status: " + expected, head.lower())
                        self.assertEqual(body, HALT_BODY if mode == "hold" else STREAM)
                finally:
                    resume.set()
                    server.should_exit = True
                    await task


if __name__ == "__main__":
    unittest.main()
