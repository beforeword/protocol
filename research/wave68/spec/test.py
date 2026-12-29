"""Offline checks. Run with python3 -I -B test.py. No third-party imports."""
from itertools import product
import json
from pathlib import Path
import sys
import unittest

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from wire import decode, encode

SCHEMA = json.loads((HERE / "schema.json").read_bytes())
VECTORS = json.loads((HERE / "vectors.json").read_bytes())
FORMAT = "beforeword/action-gate/1.0"


def matches(rule, value):
    """Only the assertions used by this schema. Reject unsupported keywords."""
    recognized = {"$schema", "title", "description", "$defs", "type", "required",
                  "properties", "additionalProperties", "$ref", "const", "enum", "oneOf"}
    if set(rule) - recognized:
        raise ValueError("untested assertion")
    if "$ref" in rule:
        if rule != {"$ref": "#/$defs/receipt"}:
            raise ValueError("unexpected reference")
        return matches(SCHEMA["$defs"]["receipt"], value)
    if "type" in rule and type(value) is not {"boolean": bool, "object": dict}[rule["type"]]:
        return False
    if "const" in rule and (type(value) is not type(rule["const"]) or value != rule["const"]):
        return False
    if "enum" in rule and not any(type(v) is type(value) and v == value for v in rule["enum"]):
        return False
    if isinstance(value, dict):
        if not set(rule.get("required", [])) <= value.keys():
            return False
        fields = rule.get("properties", {})
        if rule.get("additionalProperties") is False and value.keys() - fields.keys():
            return False
        if any(not matches(fields[k], value[k]) for k in value.keys() & fields.keys()):
            return False
    return "oneOf" not in rule or sum(matches(r, value) for r in rule["oneOf"]) == 1


def distinct(pairs):
    out = dict(pairs)
    if len(pairs) != len(out):
        raise ValueError
    return out


def sample(op="RELEASE_EXACT", decision="HALT", invoked=True):
    return dict(status="RECORD_ONLY", authority="NONE", finalMeaningAllowed=False,
                operation=op, decision=decision, invoked=invoked)


class Envelope(unittest.TestCase):
    def test_vectors(self):
        self.assertEqual(len(VECTORS), 47)
        self.assertEqual(len({v["name"] for v in VECTORS}), len(VECTORS))
        self.assertEqual(sum(v["valid"] for v in VECTORS), 7)
        for v in VECTORS:
            with self.subTest(case=v["name"]):
                self.assertEqual(len(set(v) & {"text", "hex"}), 1)
                raw = v["text"].encode() if "text" in v else bytes.fromhex(v["hex"])
                if v["valid"]:
                    receipt = decode(raw)
                    self.assertEqual(decode(encode(receipt)), receipt)
                else:
                    with self.assertRaises(ValueError):
                        decode(raw)
                try:
                    parsed = json.loads(raw.decode(), object_pairs_hook=distinct)
                except ValueError:
                    self.assertFalse(v["valid"])
                else:
                    self.assertEqual(matches(SCHEMA, parsed), v["valid"])

    def test_decisions(self):
        outcomes = product(("INSPECT_SNAPSHOT", "RELEASE_EXACT", "TRUTH", None),
                           ("HALT", "RETURNED", "PASS", None),
                           (True, False, 1, 0, None, "true", {}, []))
        count = 0
        for op, decision, invoked in outcomes:
            receipt = sample(op, decision, invoked)
            valid = (op in ("INSPECT_SNAPSHOT", "RELEASE_EXACT")
                     and ((decision == "HALT" and type(invoked) is bool)
                          or (decision == "RETURNED" and invoked is True)))
            value = dict(protocol=FORMAT, receipt=receipt)
            self.assertEqual(matches(SCHEMA, value), valid)
            if valid:
                self.assertEqual(json.loads(encode(receipt)), value)
                self.assertEqual(decode(encode(receipt)), receipt)
                count += 1
            else:
                with self.assertRaises(ValueError):
                    encode(receipt)
                with self.assertRaises(ValueError):
                    decode(json.dumps(value).encode())
        self.assertEqual(count, 6)

    def test_frame_boundary(self):
        raw = encode(sample())
        last = raw.ljust(1024, b" ")
        self.assertEqual(decode(last), sample())
        for bad in (last+b" ", raw.decode(), bytearray(raw), b"["*1024, raw+b"\x00"):
            with self.assertRaises(ValueError):
                decode(bad)

    def test_extra_data(self):
        for key in ("source", "output", "answer", "sha256", "description", "ticket", "id"):
            row = {**sample(), key: ""}
            with self.assertRaises(ValueError):
                encode(row)
            self.assertFalse(matches(SCHEMA, dict(protocol=FORMAT, receipt=row)))


if __name__ == "__main__":
    unittest.main()
