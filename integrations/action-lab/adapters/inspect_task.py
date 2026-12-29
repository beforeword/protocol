"""Native Inspect AI task. The model receives only the original prompt."""
from pathlib import Path
import sys

from inspect_ai import Task, task
from inspect_ai.dataset import Sample
from inspect_ai.scorer import Score, accuracy, scorer
from inspect_ai.solver import generate

sys.path.insert(0, str(Path(__file__).resolve().parent))
from run import CASES, cases, outcome


@scorer(metrics=[accuracy()])
def exact_decision():
    keys = {uid: case["expected"] for uid, case in cases().items()}

    async def score(state, target):
        output = state.output
        if len(output.choices) != 1 or output.message.tool_calls:
            return Score(value=0, explanation="invalid_completion")
        reply = {"finish": output.stop_reason, "output": output.completion}
        label = outcome(keys[state.sample_id], reply)
        return Score(value=int(label.startswith("correct_")), explanation=label)
    return score


@task
def checked_file():
    samples = [Sample(id=uid, input=row["prompt"]) for uid, row in cases(CASES).items()]
    return Task(dataset=samples, solver=generate(), scorer=exact_decision())
