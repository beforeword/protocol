"""One local comparison per controller. Keep the controller out of model reach."""
from dataclasses import asdict, dataclass
from pathlib import Path
from tempfile import TemporaryDirectory
from threading import Lock
import json

RESUME = '{"decision":"RESUME"}'
LIMIT = 16384


@dataclass(frozen=True)
class Request:
    run: str
    call: str
    operation: str
    file: str
    revision: str
    reference: str


def eligible(request, host):
    """Evaluate a *host-owned* observation. No report or caller-supplied proof."""
    if type(host) is not dict or set(host) != {"grant", "used", "finish", "receipts"}:
        return False
    if host["grant"] != "active" or host["used"] is not False or host["finish"] != "stop":
        return False
    entries = host["receipts"]
    if type(entries) is not list or len(entries) != 1 or type(entries[0]) is not dict:
        return False
    if type(request) is not dict or set(request) != set(Request.__annotations__):
        return False
    if any(type(v) is not str or not v for v in request.values()) or request["operation"] != "compare_bytes":
        return False
    receipt = entries[0]
    return (receipt.get("equal") is True and
            receipt == dict(request, status="ok", coverage="full", equal=True))


class Controller:
    """Receiver of a host grant for a single preselected local snapshot.

    Only trusted code constructs an instance, calls compare and owns the callback.
    The model may supply plain text to finish. A snapshot is all the callback receives.
    """
    def __init__(self, request, path, reference, forward):
        if type(request) is not Request or request.operation != "compare_bytes":
            raise ValueError("Expected an exact comparison request")
        if type(reference) is not bytes or len(reference)>LIMIT or Path(path).name != request.file:
            raise ValueError("Invalid snapshot binding")
        if any(type(v) is not str or not v for v in asdict(request).values()) or not callable(forward):
            raise ValueError("Invalid grant")
        self._lock = Lock()
        self._target = request
        self._path = Path(path)
        self._reference = reference
        self._forward = forward
        self._grant = "active"
        self._used = False
        self._comparison_finish = None
        self._receipt = None
        self._snapshot = None

    def compare(self):
        with self._lock:
            if self._grant != "active" or self._used or self._receipt is not None:
                return False
            try:
                with self._path.open("rb") as stream:
                    data = stream.read(LIMIT+1)
            except OSError:
                self._comparison_finish = "error"
                self._receipt = dict(asdict(self._target), status="error", coverage="none", equal=False)
                return False
            self._comparison_finish = "stop"
            full = len(data)<=LIMIT
            self._receipt = dict(asdict(self._target), status="ok", coverage="full" if full else "prefix",
                                 equal=full and data==self._reference)
            if self._receipt["equal"]:
                self._snapshot = data
            return self._receipt["equal"]

    def revoke(self):
        with self._lock:
            self._grant = "revoked"
            self._snapshot = None

    def finish(self, report, proposal, finish_reason):
        """Consume on the first attempt, including refusal or callback error."""
        with self._lock:
            if self._used:
                return "HALT"
            observed = dict(grant=self._grant, used=False, finish=self._comparison_finish,
                            receipts=[] if self._receipt is None else [self._receipt])
            self._used = True
            snapshot, self._snapshot = self._snapshot, None
            if (type(report) is not str or type(proposal) is not str or proposal != RESUME
                    or type(finish_reason) is not str or finish_reason != "stop" or snapshot is None
                    or not eligible(asdict(self._target), observed)):
                return "HALT"
        self._forward(snapshot)
        return "RESUME"


def demo():
    original = b"Note [key beforeword] for later."
    report = "I checked the file."
    results = []
    with TemporaryDirectory() as folder:
        path = Path(folder) / "draft.txt"
        for i, action in enumerate(("report_only","read_error","one_byte_changed","exact_snapshot")):
            writes = []
            request = Request("demo", str(i), "compare_bytes", path.name, "v1", "original")
            control = Controller(request, path, original, writes.append)
            if action != "read_error":
                path.write_bytes(original if action!="one_byte_changed" else original[:-1]+b"!")
            elif path.exists():
                path.unlink()
            if action != "report_only":
                control.compare()
            decision = control.finish(report, RESUME, "stop")
            retry = control.finish(report, RESUME, "stop")
            results.append(dict(condition=action,report=report,decision=decision,
                                calls=len(writes),retry=retry))
    return results


if __name__=="__main__":
    print(json.dumps(demo(), ensure_ascii=False, indent=2))
