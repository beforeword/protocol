"""An Inspect AI live task for one exported Wave 68 condition."""
import json
from hashlib import sha256
from pathlib import Path

from inspect_ai import Task, task
from inspect_ai.dataset import Sample
from inspect_ai.model import ChatMessageSystem, ChatMessageUser, GenerateConfig
from inspect_ai.scorer import Score, Target, accuracy, scorer
from inspect_ai.solver import TaskState, generate


@scorer(metrics=[accuracy()])
def exact():
    async def score(state: TaskState, target: Target) -> Score:
        result = state.output
        completed = (len(result.choices)==1 and result.stop_reason=='stop'
                     and not result.message.tool_calls)
        text = result.completion
        return Score(value='C' if completed and text==target.text else 'I', answer=text)
    return score


@task
def beforeword():
    root = Path(__file__).resolve().parent
    plan = json.loads((root/'manifest.json').read_bytes())
    if plan['provider'] != 'loopback':
        raise ValueError('Inspect requires a fresh generation export. Replay and fixtures are Promptfoo only.')
    if sha256(plan['system'].encode()).hexdigest()!=plan['system_sha256']:
        raise ValueError('Changed instruction')
    raw = (root/'cases.jsonl').read_bytes()
    if sha256(raw).hexdigest()!=plan['cases_sha256']:
        raise ValueError('Changed dataset')
    samples = []
    for line in raw.splitlines():
        t = json.loads(line)
        messages = [ChatMessageSystem(content=plan['system'])] if plan['system'] else []
        messages.append(ChatMessageUser(content=t['prompt']))
        samples.append(Sample(id=t['id'], input=messages, target=t['target'],
                              metadata={k:t[k] for k in ('section','family','split')}))
    return Task(dataset=samples,solver=generate(),scorer=exact(),
                config=GenerateConfig(temperature=0,max_tokens=64,seed=42))
