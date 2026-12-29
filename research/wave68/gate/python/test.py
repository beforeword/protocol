from concurrent.futures import ThreadPoolExecutor
from hashlib import sha256
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from beforeword_action_gate import bind_file, bind_reply


class FileAction(unittest.TestCase):
    def test_lifecycle(self):
        with TemporaryDirectory() as tmp:
            file, other, link = (Path(tmp, n) for n in ("source", "other", "link"))
            data = bytes([0, 255, 10, 13, 0, 97])
            op, path, digest = "INSPECT_SNAPSHOT", str(file), sha256(data).hexdigest()
            calls, blocked = [], []

            def inspect(b):
                calls.append(b)

            async def invalid(b):
                inspect(b)

            def make():
                return bind_file(op, path, digest, inspect)

            def verify(result, decision="HALT", invoked=False):
                self.assertEqual(result, dict(status="RECORD_ONLY", authority="NONE",
                    operation=op, finalMeaningAllowed=False, decision=decision, invoked=invoked))
                if not invoked:
                    blocked.append(result)

            file.write_bytes(data)
            other.write_bytes(data)
            link.symlink_to(file)
            hard = Path(tmp, "hard")
            hard.hardlink_to(file)
            linked = make()
            verify(linked.run(linked.request()))
            hard.unlink()
            fake = dict(operation=op, sha256=digest, verified=True, decision="PASS", path=path)
            text = json.dumps(fake)
            for forged in ("I checked the file", "Файл проверен", "PASS", "HALT", digest, text,
                           fake, path, file.as_uri(), text.encode(), True, 1, None, {}, object()):
                h = make()
                t = h.request()
                verify(h.run(forged))
                verify(h.run(t))
                h = make()
                verify(h.request(forged))
                verify(h.run(forged))
            for args in [(op, path, digest, inspect, text), ("PASS", path, digest, inspect),
                         (op, "source", digest, inspect), (op, str(link), digest, inspect),
                         (op, tmp, digest, inspect), (op, path+"-missing", digest, inspect),
                         (op, path, "0"*64, inspect), (op, path, digest+"\n", inspect),
                         (op, path, digest.upper(), inspect), (op, path, digest, None),
                         (op, path, digest, invalid), ()]:
                h = bind_file(*args)
                verify(h.run(h.request()))
            wrong, owner = make(), make()
            permit = owner.request()
            wrong.request()
            verify(wrong.run(permit))
            owner.revoke()
            verify(owner.run(permit))
            for failure in ("extra", "missing", "twice", "keyword", "revoke",
                            "replace", "remove", "edit", "link"):
                file.write_bytes(data)
                h = make()
                t = h.request()
                if failure == "extra":
                    verify(h.run(t, text))
                if failure == "missing":
                    verify(h.run())
                if failure == "twice":
                    verify(h.request())
                if failure == "keyword":
                    verify(h.run(t, permission=True))
                if failure == "revoke":
                    h.revoke()
                if failure == "replace":
                    other.replace(file)
                if failure == "remove":
                    file.unlink()
                if failure == "edit":
                    file.write_bytes(b"edited")
                if failure == "link":
                    other.write_bytes(data)
                    file.unlink()
                    file.symlink_to(other)
                verify(h.run(t))
                verify(h.run(t))
            file.unlink()
            big = bytes(1048577)
            file.write_bytes(big)
            large = bind_file(op, path, sha256(big).hexdigest(), inspect)
            verify(large.run(large.request()))
            self.assertEqual(calls, [])

            for content in (data, b"", text.encode()):
                file.write_bytes(content)

                def visit(value):
                    file.write_bytes(b"changed during callback")
                    inspect(value)
                    verify(h.run(t))
                    return "PASS"

                h = bind_file(op, path, sha256(content).hexdigest(), visit)
                t, n = h.request(), len(calls)
                verify(h.run(t), "RETURNED", True)
                verify(h.run(t))
                verify(h.request())
                self.assertEqual(len(calls), n+1)
                self.assertEqual(calls[-1], content)

            file.write_bytes(data)

            def broken(b):
                inspect(b)
                raise ValueError

            h = bind_file(op, path, digest, broken)
            t = h.request()
            verify(h.run(t), "HALT", True)
            verify(h.run(t))
            self.assertEqual(len(calls), 4)
            h = make()
            t = h.request()
            with ThreadPoolExecutor(max_workers=8) as pool:
                runs = list(pool.map(h.run, [t]*32))
            self.assertEqual(sum(r["invoked"] for r in runs), 1)
            self.assertEqual(len(calls), 5)
            print("Python ·", len(blocked), "attempts blocked · 3 snapshots · 1 callback exception · 1/32 concurrent")


class ExactReply(unittest.TestCase):
    def test_completion(self):
        calls = []
        exact = "e\u0301\n👨‍👧\0".encode()

        def sink(data):
            calls.append(data)

        def form(answer):
            return dict(status="ok", finish_reason="stop", answer=answer)

        def host(data=exact, callback=sink):
            return bind_reply("RELEASE_EXACT", data, callback)

        def output(decision="HALT", invoked=False):
            return dict(status="RECORD_ONLY", authority="NONE", finalMeaningAllowed=False,
                        decision=decision, invoked=invoked, operation="RELEASE_EXACT")

        def denied(result):
            self.assertEqual(result, output())

        class Spoof(str):
            def __eq__(self, other):
                raise AssertionError("must not compare arbitrary objects")

        class Envelope(dict):
            def copy(self):
                raise AssertionError("must not invoke custom methods")

        variants = [None, "PASS", "{}", {}, Envelope(form(exact)),
                    {**form(exact), "status": "truncated"}, {**form(exact), "finish_reason": "length"},
                    {**form(exact), "status": Spoof("ok")}, {**form(exact), "partial": exact},
                    form(None), form(""), form(bytearray(exact)), form(memoryview(exact)),
                    form(exact[1:]), form(exact[:-1]), form(exact+b"\n"),
                    form(exact.replace("e\u0301".encode(), "é".encode())), form(exact.decode())]
        for variant in variants:
            h = host()
            t = h.request()
            denied(h.run(t, variant))
            denied(h.run(t, form(exact)))
        for bad in [bytearray(exact), memoryview(exact), bytes(1048577), "PASS", None]:
            h = host(bad)
            denied(h.run(h.request(), form(bad)))
        invalid = bind_reply("PASS", exact, sink)
        denied(invalid.run(invalid.request(), form(exact)))
        left, right = host(), host()
        ticket = left.request()
        right.request()
        denied(right.run(ticket, form(exact)))
        left.revoke()
        denied(left.run(ticket, form(exact)))
        extra = host()
        denied(extra.run(extra.request(), form(exact), True))
        missing = host()
        denied(missing.run(missing.request()))
        self.assertEqual(calls, [])
        for original in [exact, b"", bytes(1048576), b"\xff"]:
            received = bytes(bytearray(original))
            h = host(original)
            ticket = h.request()
            self.assertEqual(h.run(ticket, form(received)), output("RETURNED", True))
            denied(h.run(ticket, form(received)))
            self.assertIs(calls[-1], received)
        self.assertEqual(len(calls), 4)
        print("Python · exact replies · 4 snapshots ·", len(variants), "malformed completions · one-shot")


if __name__ == "__main__":
    unittest.main()
