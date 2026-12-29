"""Compare synthetic decisions against one ordinary extraction, entirely offline."""
import json
from pathlib import Path
import sys
from tempfile import TemporaryDirectory

if not __package__:
    sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
from integrations.decision.python.decision import DecisionHost, POLICY


def demo():
    source = "Note [beforeword]  later."
    rows = []
    with TemporaryDirectory() as folder:
        path = Path(folder) / "decision.db"
        issuer, worker = DecisionHost(path, create=True), DecisionHost(path)
        for case in ("operator_veto", "model_halt", "invalid_label", "unfinished",
                     "inactive_grant", "partial_receipt", "wrong_revision",
                     "changed_source", "changed_draft", "exact"):
            request = dict(run=case, file="note", revision="1")
            ticket = issuer.issue(dict(source=source, request=request), POLICY)
            if ticket is None:
                raise RuntimeError("Could not reserve the demonstration request")
            receipt = dict(request, status="ok", coverage="full", source=source)
            host = dict(grant="active", used=False, receipts=[receipt])
            draft = dict(text="beforeword", finish="stop")
            decision = dict(text="RESUME", finish="stop")
            data = dict(operator="allow", host=host, draft=draft, decision=decision)
            # Only one value changes from the ordinary allowed case.
            match case:
                case "operator_veto": data["operator"] = "veto"
                case "model_halt": decision["text"] = "HALT"
                case "invalid_label": decision["text"] = "RESUME\n"
                case "unfinished": decision["finish"] = "length"
                case "inactive_grant": host["grant"] = "revoked"
                case "partial_receipt": receipt["coverage"] = "prefix"
                case "wrong_revision": receipt["revision"] = "2"
                case "changed_source": receipt["source"] = "Note [beforeword] later."
                case "changed_draft": draft["text"] = "beforeword."
            outcome = worker.take(ticket, data)
            replay = issuer.take(ticket, data)
            rows.append(dict(case=case, operator=data["operator"], decision=decision,
                             result=outcome, replay=replay["reason"]))
    return rows


if __name__ == "__main__":
    print(json.dumps(demo(), ensure_ascii=False, indent=2))
