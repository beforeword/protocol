"""Kirill Shebetov · beforeword.xyz · Optional Inspect AI task."""
import json
from pathlib import Path
import runpy

from inspect_ai import Task, task
from inspect_ai.dataset import Sample
from inspect_ai.scorer import Score, accuracy, scorer
from inspect_ai.solver import generate

lab = runpy.run_path(str(Path(__file__).resolve().with_name("lab.py")))


@scorer(metrics=[accuracy()])
def exact213():
    async def score(state, target):
        output = state.output
        ok = bool(output and len(output.choices) == 1 and not output.message.tool_calls and
                  lab["exact"](target.text, output.stop_reason, output.message.content))
        return Score(value=int(ok), metadata={"authority": "none"})
    return score


def samples(rows):
    return [Sample(id=r["id"], input=lab["prompt"](r), target=r["expected"],
                   metadata={"kind": r["kind"], "lang": r["lang"]}) for r in rows]


@task
def beforeword213(subjects: str):
    _, rows = lab["load"](json.loads(Path(subjects).read_bytes()))
    return Task(dataset=samples(rows), solver=generate(), scorer=exact213())
