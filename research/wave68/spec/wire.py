"""Candidate JSON receipt codec. No permission, callback, network or file access."""
import json

PROTOCOL = "beforeword/action-gate/1.0"
MAX_BYTES = 1024


def _reject(*_):
    raise ValueError("Invalid receipt envelope")


def _object(pairs):
    result = dict(pairs)
    if len(result) != len(pairs):
        _reject()
    return result


def _fields(data, keys):
    if (type(data) is not dict or len(data) != len(keys)
            or any(type(k) is not str for k in data) or set(data) != set(keys)):
        _reject()


def _receipt(data):
    _fields(data, ("status", "authority", "finalMeaningAllowed", "operation", "decision", "invoked"))
    if any(type(data[k]) is not str for k in ("status", "authority", "operation", "decision")):
        _reject()
    if (data["status"] != "RECORD_ONLY" or data["authority"] != "NONE"
            or data["finalMeaningAllowed"] is not False
            or data["operation"] not in ("INSPECT_SNAPSHOT", "RELEASE_EXACT")
            or data["decision"] not in ("HALT", "RETURNED")
            or type(data["invoked"]) is not bool
            or (data["decision"] == "RETURNED" and not data["invoked"])):
        _reject()
    return dict(data)


def decode(frame):
    """Validate one bounded bytes frame and return the six decoded fields."""
    if type(frame) is not bytes or not 0 < len(frame) <= MAX_BYTES:
        _reject()
    try:
        envelope = json.loads(frame.decode("utf-8", "strict"), object_pairs_hook=_object,
                              parse_constant=_reject, parse_int=_reject, parse_float=_reject)
    except (ValueError, RecursionError):
        raise ValueError("Invalid receipt envelope") from None
    _fields(envelope, ("protocol", "receipt"))
    if envelope["protocol"] != PROTOCOL:
        _reject()
    return _receipt(envelope["receipt"])


def encode(receipt):
    """Wrap one runtime-shaped dict. No provenance can be inferred from the shape."""
    if type(receipt) is not dict or len(receipt) != 6:
        _reject()
    value = {"protocol": PROTOCOL, "receipt": _receipt(receipt.copy())}
    return json.dumps(value, separators=(",", ":"), allow_nan=False).encode("utf-8")
