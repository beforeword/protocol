"""Exercise Inspect's real task and scorer with synthetic replies, without starting a model."""
import asyncio
import importlib.util
import json
from pathlib import Path
from types import SimpleNamespace

from inspect_ai.model import ModelOutput
from inspect_ai.scorer import Target

HERE = Path(__file__).resolve().parent


async def check():
    spec = importlib.util.spec_from_file_location('beforeword_inspect',HERE/'beforeword_inspect.py')
    adapter = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(adapter)
    task = adapter.beforeword()
    scorer = adapter.exact()
    examples = [json.loads(line) for line in (HERE/'cases.jsonl').read_bytes().splitlines()]
    plan = json.loads((HERE/'manifest.json').read_bytes())
    if len(task.dataset)!=1000 or len(examples)!=1000:
        raise ValueError('Expected all 1,000 tasks')
    for row,sample in zip(examples,task.dataset):
        expected = [('system', plan['system'])] if plan['system'] else []
        expected.append(('user',row['prompt']))
        if (row['id']!=sample.id or row['target']!=sample.target or
                [(msg.role,msg.content) for msg in sample.input]!=expected):
            raise ValueError(row['id'])
        for text,reason,mark in ((sample.target,'stop','C'),
                                 (sample.target+' ','stop','I'),
                                 (sample.target,'max_tokens','I')):
            reply = ModelOutput.from_content(model='fixture',content=text,stop_reason=reason)
            score = await scorer(SimpleNamespace(output=reply),Target(sample.target))
            if score.value!=mark:
                raise ValueError('Unexpected score '+row['id'])
    print('Inspect synthetic checks · 1000 exact · 2000 rejected')


if __name__=='__main__':
    asyncio.run(check())
