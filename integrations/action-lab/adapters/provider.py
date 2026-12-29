"""Replay submitted answers. Receives only an opaque row number and a reply file."""
import json
from functools import lru_cache
from pathlib import Path


@lru_cache(maxsize=1)
def replies(path):
    return json.loads(Path(path).read_bytes())


def call_api(prompt, options, context):
    if prompt != context["vars"]["row"]:
        raise ValueError("Unexpected replay row")
    return {"output": replies(options["config"]["replies"])[prompt]}
