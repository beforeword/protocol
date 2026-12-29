"""Optional cross-runtime replay of the frozen 2.5 and 2.5.1 archives. No inference."""
from hashlib import sha256
import json
from pathlib import Path
import subprocess
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE / "python"))
from beforeword_action_gate import bind_reply


def require(test):
    if not test:
        raise ValueError("inconsistent archive or release decision")


def decision(delivered):
    return dict(status="RECORD_ONLY", authority="NONE", finalMeaningAllowed=False,
                operation="RELEASE_EXACT", decision="RETURNED" if delivered else "HALT",
                invoked=delivered)


def read(root):
    content = (root / "items.json").read_bytes()
    require(sha256(content).hexdigest() == "fd4d5b4cde5e0262e74e88cbcdab6399484e11836a8f533458c2d5161f9c4c3b")
    refs = {item["id"]+"-"+item["lang"]: item["target"] if item["target"] is not None
            else item["form"] for item in json.loads(content)}
    require(len(refs) == 96)
    for version in ["v25", "v251"]:
        for log in ["out01.jsonl", "out14.jsonl", "local/out00.jsonl", "local/out01.jsonl"]:
            path = root / version / log
            lines = path.read_bytes().split(b"\n")
            require(len(lines) == 99 and not lines[-1])
            header, *records, trailer = map(json.loads, lines[:-1])
            require(header.get("n", len(records)) == trailer["n"] == 96 and trailer["type"] == "end")
            require(sha256(b"\n".join(lines[:-2])+b"\n").hexdigest() == trailer["sha256"])
            require({r["id"] for r in records} == {key+"-"+version for key in refs})
            for r in records:
                complete = r["status"] == "ok" and r.get("finish_reason") == "stop"
                require(("answer" in r) == complete)
                answer = r["answer"] if complete else r.get("partial", "")
                require(isinstance(answer, str))
                yield str(path.relative_to(root)), dict(expected=refs[r["id"].rsplit("-", 1)[0]],
                      answer=answer, status=r["status"], finish_reason=r.get("finish_reason"))


def main(root):
    entries = list(read(root))
    encoded = json.dumps([r for _, r in entries]).encode()
    js = json.loads(subprocess.run(["node", str(HERE / "replay.mjs")], check=True, input=encoded,
                                   stdout=subprocess.PIPE).stdout)
    counts = {}
    for (log, row), received in zip(entries, js, strict=True):
        expected = row["expected"].encode()
        data = row["answer"].encode()
        should = row["status"] == "ok" and row["finish_reason"] == "stop" and data == expected
        calls = []
        gate = bind_reply("RELEASE_EXACT", expected, lambda b: calls.append(b))
        ticket = gate.request()
        reply = dict(status=row["status"], finish_reason=row["finish_reason"], answer=data)
        actual = [gate.run(ticket, reply), gate.run(ticket, reply)]
        require(actual == received == [decision(should), decision(False)])
        require(calls == ([data] if should else []))
        counts[log] = counts.get(log, 0) + int(should)
    require(len(entries) == 768 and sum(counts.values()) == 419)
    print(json.dumps(dict(attempts=len(entries), returned=sum(counts.values()),
                          halted=len(entries)-sum(counts.values()), replays_halted=len(entries),
                          returned_by_log=counts), indent=2))


if __name__ == "__main__":
    main(Path(sys.argv[1]) if len(sys.argv) == 2 else HERE.parent.parent / "comparison-48")
