"""Kirill Shebetov · beforeword.xyz · Inspect AI scorer for a single text answer."""
from pathlib import Path
import runpy

from inspect_ai.scorer import Score, accuracy, scorer


_bridge = runpy.run_path(str(Path(__file__).resolve().with_name("bridge.py")))


@scorer(metrics=[accuracy()])
def exact_copy_212():
    """Sample metadata must contain the authoritative original in 'source'."""
    async def score(state, target):
        output = state.output
        if not output or len(output.choices) != 1 or output.message.tool_calls:
            result = _bridge["result"]("invalid_completion")
        else:
            source = (state.metadata or {}).get("source")
            result = _bridge["evaluate"](source, output.stop_reason, output.message.content)
        return Score(value=int(result["exact"]), explanation=result["reason"], metadata=result)
    return score
