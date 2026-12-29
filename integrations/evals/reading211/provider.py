"""Promptfoo Python provider and assertion entry points."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from study211 import passed, run, score


def call_api(prompt, options, context):
    if prompt != context["vars"]["case_id"]:
        raise ValueError("Unexpected case ID")
    return {"output": run(prompt, **options["config"]["study"])}


def get_assert(output, context):
    counts = score(context["vars"]["case_id"], output)
    ok = passed(counts)
    return {"pass": ok, "score": int(ok), "reason": str(counts)}
