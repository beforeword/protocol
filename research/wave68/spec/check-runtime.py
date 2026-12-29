"""Optional comparison to the two local Action Gate implementations. No model calls."""
from hashlib import sha256
import json
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory

HERE = Path(__file__).resolve().parent
GATE = Path(sys.argv[1]).resolve() if len(sys.argv) == 2 else HERE.parent / "gate"
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(GATE / "python"))
from beforeword_action_gate import bind_file, bind_reply
from wire import decode, encode

JS = """
import {bindFile,bindReply} from './index.mjs'
const [path,pin] = process.argv.slice(1)
const calls = []
const rows = []
const bytes = Buffer.from('beforeword')
for (const mode of ['file','reply']) {
  for (const result of ['deny','throw','return']) {
    const cb = data => {
      if (!bytes.equals(data)) throw Error()
      calls.push(mode)
      if (result==='throw') throw Error()
    }
    const h = mode==='file' ? bindFile('INSPECT_SNAPSHOT',path,pin,cb)
                             : bindReply('RELEASE_EXACT',bytes,cb)
    const t = h.request()
    const ticket = result==='deny' ? 'PASS' : t
    const args = mode==='file' ? [] : [{status:'ok', finish_reason:'stop', answer:bytes}]
    rows.push(h.run(ticket,...args))
  }
}
console.log(JSON.stringify({calls,rows}))
"""


def exercise(path, pin):
    calls, rows = [], []
    for mode in ("file", "reply"):
        for result in ("deny", "throw", "return"):
            def receive(data):
                if data != b"beforeword":
                    raise ValueError
                calls.append(mode)
                if result == "throw":
                    raise ValueError

            if mode == "file":
                h = bind_file("INSPECT_SNAPSHOT", path, pin, receive)
                args = ()
            else:
                h = bind_reply("RELEASE_EXACT", b"beforeword", receive)
                args = (dict(status="ok", finish_reason="stop", answer=b"beforeword"),)
            t = h.request()
            rows.append(h.run("PASS" if result == "deny" else t, *args))
    return dict(rows=rows, calls=calls)


def main():
    with TemporaryDirectory() as directory:
        file = Path(directory, "sample.txt")
        file.write_bytes(b"beforeword")
        path, pin = str(file.resolve()), sha256(b"beforeword").hexdigest()
        py = exercise(path, pin)
        cmd = ["node", "--input-type=module", "-e", JS, path, pin]
        js = json.loads(subprocess.run(cmd, cwd=GATE / "js", check=True, stdout=subprocess.PIPE).stdout)
    if js != py or py["calls"] != ["file", "file", "reply", "reply"]:
        raise ValueError("runtime mismatch")
    for data in (js, py):
        rows = data["rows"]
        if len(rows) != 6 or len({encode(r) for r in rows}) != 6:
            raise ValueError("missing outcome")
        for i, row in enumerate(rows):
            operation = "INSPECT_SNAPSHOT" if i < 3 else "RELEASE_EXACT"
            decision, invoked = [("HALT", False), ("HALT", True), ("RETURNED", True)][i % 3]
            if (decode(encode(row)) != row or row["operation"] != operation
                    or row["decision"] != decision or row["invoked"] is not invoked):
                raise ValueError("incorrect receipt")
    print("Six local outcomes per runtime agree. All 12 receipts round-tripped.")


if __name__ == "__main__":
    main()
