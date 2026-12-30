"""Kirill Shebetov · beforeword.xyz · verify two-order choices without the scoring key."""
import argparse
from itertools import islice
import json
from pathlib import Path
import re
import subprocess
import sys

HERE = Path(__file__).resolve().parent
SCORE = re.compile(r'[AB](?:[?!]|-?(?:0|[1-9][0-9]{0,3}))')


def require(condition, message):
    if not condition:
        raise ValueError(message)


def invoke(batch, *, allow_invalid=False, checked=False):
    """Only the display, the two observations and any short check replies go to Node."""
    wire = ''.join(json.dumps(v, ensure_ascii=True, separators=(',', ':')) + '\n' for v in batch)
    command = ['node', str(HERE/'cli.mjs')]
    if checked:
        command.append('--checked')
    proc = subprocess.run(command, input=wire.encode('ascii'),
                          capture_output=True, timeout=90)
    require(proc.returncode == 0 or (allow_invalid and proc.returncode == 2),
            'Node rejected the batch or exited unexpectedly')
    lines = proc.stdout.split(b'\n')
    require(len(lines) == len(batch)+1 and lines[-1] == b'', 'Incomplete CLI output')
    return [json.loads(line.decode('utf-8')) for line in lines[:-1]]


def inspect(rows, width):
    index = {}
    displays = set()
    for entry in rows:
        require(isinstance(entry, dict), 'Expected a row object')
        key = entry.get('id')
        require(isinstance(key, str) and key.strip() and key not in index, 'Invalid or duplicate ID')
        text = entry.get('text')
        require(isinstance(text, str) and text not in displays, 'Missing or duplicate display')
        displays.add(text)
        require(isinstance(entry.get('mirror'), str), 'Missing reverse ID')
        scores, answers = entry.get('scores'), entry.get('answers')
        require(isinstance(scores, list) and len(scores) == width, 'Wrong number of observations')
        require(isinstance(answers, list) and len(answers) == width, 'Wrong number of answer sets')
        for obs, triple in zip(scores, answers, strict=True):
            require(obs is None or (isinstance(obs, str) and SCORE.fullmatch(obs)),
                    'Malformed compact observation')
            require(isinstance(triple, list) and len(triple) == 3 and
                    all(v in ('A','B',None) for v in triple), 'Malformed answer triple')
            require(triple[0] == (obs[0] if obs is not None else None),
                    'Plain answer differs from its recorded observation')
        index[key] = entry
    for entry in rows:
        other = index.get(entry['mirror'])
        require(other is not None and entry is not other and other['mirror'] == entry['id'],
                'Missing or asymmetric reverse pair')
        for i in range(width):
            inputs = [entry['text'], entry['scores'][i], other['scores'][i]]
            target = [other['text'], entry['answers'][i][2]]
            yield inputs, target, entry['id'], i


def replay(document, *, complete=False):
    require(isinstance(document, dict), 'Expected an object')
    models, modes = document.get('models'), document.get('modes')
    require(isinstance(models, list) and models and all(isinstance(m, str) and m.strip() for m in models)
            and len(set(models)) == len(models), 'Invalid model list')
    require(isinstance(modes, list) and len(modes) == 3 and all(isinstance(m, str) and m.strip() for m in modes)
            and len(set(modes)) == 3, 'Expected three distinct modes')
    if complete:
        require(len(models) == 4, 'Expected four models')
        require(modes == ['plain', 'v213', 'paired'], 'Unexpected study mode order')
    counts = {}
    if 'blind' in document:
        require('historical' not in document and 'unseen' not in document, 'Keep the control separate')
        sizes = {'blind': 1200}
    else:
        sizes = {'historical': 6000, 'unseen': 6000}
    for split, size in sizes.items():
        rows = document.get(split)
        require(isinstance(rows,list) and rows, f'Missing {split} rows')
        if complete:
            require(len(rows) == size, f'Expected {size:,} rows for {split}')
        n = 0
        cases = inspect(rows, len(models))
        while group := list(islice(cases, 4096)):
            received = invoke([inputs for inputs, *_ in group])
            for (_, target, key, i), result in zip(group, received, strict=True):
                require(result == target,
                        f'{split} row {key!r}, model {i} differs in the mirror display or third mode')
                n += 1
        require(n == len(rows)*len(models), 'Incomplete replay')
        counts[split] = n
    return counts


def unique_keys(pairs):
    record = dict(pairs)
    require(len(record) == len(pairs), 'Ambiguous JSON object')
    return record


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('input', type=Path, help='Path to reading.json or blind.json')
    p.add_argument('--complete', action='store_true', help='Require four models and the full size of each cohort')
    args = p.parse_args()
    try:
        document = json.loads(args.input.read_text(encoding='utf-8'), object_pairs_hook=unique_keys)
        counts = replay(document, complete=args.complete)
    except (ValueError, OSError, RecursionError, subprocess.SubprocessError) as exc:
        print(f'FAIL {exc}', file=sys.stderr)
        return 1
    print('PASS',json.dumps(counts, sort_keys=True))
    return 0


if __name__=='__main__':
    sys.exit(main())
