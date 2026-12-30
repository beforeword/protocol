"""Kirill Shebetov · beforeword.xyz · historical operation replay."""
import json
from pathlib import Path
import runpy
import sys
from collections import Counter
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from selector import select
OLD = HERE.parents[1] / 'action-41'
PRIOR = HERE.parents[1] / 'reading-212'


def expanded(path):
    draw = runpy.run_path(str(path))
    commands = {}
    for lang in ('EN', 'RU'):
        objects, values, patterns = draw[lang]
        for label, forms in patterns.items():
            for form in forms:
                for noun in objects:
                    for value in values:
                        user = form.format(x=noun, v=value)
                        if commands.setdefault(user, label) != label:
                            raise ValueError(user)
    return commands


def disclosed():
    for name in ('operations/history.json', 'public/commands.json', 'literal/public/commands.json'):
        yield name, {q:a for _, q, a in json.loads((OLD/name).read_bytes())}
    old = runpy.run_path(str(PRIOR / 'public/commands_builder.py'))
    seed = (PRIOR / 'public/draw.key').read_text().strip()
    yield '2.12', {item['command']: item['expected'] for item in old['make'](seed)}
    yield 'expanded-2.11', expanded(OLD / 'literal/ops/draw.py')
    yield 'expanded-2.12', expanded(PRIOR / 'public/commands_builder.py')


if __name__ == '__main__':
    groups = list(disclosed())
    if [len(rows) for _,rows in groups] != [270,400,400,1000,3500,12050]:
        raise ValueError('Unexpected development corpus size')
    failures = Counter()
    for name, records in groups:
        for q, expected in records.items():
            pred = select(q)
            if pred != expected:
                if failures[name] < 12:
                    print(expected, pred, q)
                failures[name] += 1
        print(name, len(records)-failures[name], '/', len(records), flush=True)
    if sum(failures.values()):
        raise SystemExit(1)
