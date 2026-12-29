#!/usr/bin/env python3
"""Offline checks and exact counts for harness.py transcripts. Python 3.10+.

python3 -I -B aggregate.py --root PROTOCOL_RUN_FOLDER MODEL1.jsonl MODEL2.jsonl

The full English / Russian sets already include P23. Its separate table
reuses those rows. Other editions in this test only cover P23. No sum
combining these sets is an accuracy measure. Every label and every word of
this explanation, including beforeword, is subject to the same rule.
"""
import argparse
from collections import Counter, defaultdict
from hashlib import sha256
import json
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import harness

MANIFEST = 'ed7ce9fd4e3ae4ba4bab6bfa8d4245fc1399c6efafb0197fa2fdf87787e51c07'


def require(test, message):
    if not test:
        raise ValueError(message)


def unique(items):
    require(len(dict(items)) == len(items), 'Repeated JSON field')
    return dict(items)


def keys(root, editions):
    raw = (root / 'results/comparison/SHA256SUMS').read_bytes()
    require(sha256(raw).hexdigest()==MANIFEST, 'Wrong comparison manifest')
    hashes = {path:digest for digest,path in [s.split('  ',1) for s in raw.decode().splitlines()]}
    out = {}
    for lang in editions:
        name = f'expanded/keys/{lang}.jsonl'
        blob = (root / 'benchmark' / name).read_bytes()
        require(sha256(blob).hexdigest()==hashes[name], 'Wrong key digest ' + lang)
        for row in map(json.loads, blob.splitlines()):
            require(row['id'] not in out, 'Repeated key')
            out[row['id']] = row
    return out


def read(path, root):
    raw = path.read_bytes()
    lines = raw.splitlines(keepends=True)
    require(len(lines) >= 3 and raw.endswith(b'\n'), 'Missing run or footer')
    rows = [json.loads(line, object_pairs_hook=unique) for line in lines]
    header, footer = rows[0], rows[-1]
    require(header['type']=='beforeword-run/1' and footer['type']=='end', 'Bad framing')
    require(header['commit']==harness.COMMIT and header['input_sha256']==harness.SUITES[header['suite']], 'Input metadata')
    require(header.get('grammar')=='root ::= [ECU]' and header['temperature']==0 and header['max_tokens']==64 and header['stream'] is False, 'Sampling metadata')
    require(footer['sha256']==sha256(b''.join(lines[:-1])).hexdigest(), 'Transcript digest')
    items = harness.plan(header['suite'], root=root)
    require(len(items)==len(lines)-2==header['n']==footer['n'], 'Missing or extra rows')
    archive = keys(root, {item[0] for item in items})
    records = defaultdict(list)
    reported = Counter()
    for (lang, uid, prompt), r in zip(items, rows[1:-1]):
        k = archive[uid]
        require(r['id']==uid and k['lang']==lang and k['label'] in ('E','C','U'), 'Order or key '+uid)
        require(k['prompt_sha256']==sha256(prompt.encode()).hexdigest(), 'Changed prompt '+uid)
        state = r['status']
        require(state in {'ok','truncated','unsupported','refusal','error','timeout'}, 'Invalid state '+uid)
        if state == 'ok':
            require(type(r.get('answer')) is str and r.get('finish_reason')=='stop', 'Invalid completion '+uid)
            require('partial' not in r, 'Unexpected partial '+uid)
        else:
            require('answer' not in r, 'Incomplete answer '+uid)
        if state == 'truncated':
            require(r.get('finish_reason')=='length', 'Truncation status '+uid)
        if r.get('reported_model') is not None:
            reported[r['reported_model']] += 1
        records[lang].append((k,r))
    return header, records, reported, sha256(raw).hexdigest()


def tally(flags):
    flags = list(flags)
    return {'match':sum(flags), 'n':len(flags)}


def summary(cases):
    matrix = defaultdict(Counter)
    pairs = defaultdict(list)
    states = Counter()
    for k, r in cases:
        states[r['status']] += 1
        reply = r.get('answer')
        observed = reply if reply in ('E','C','U') else ('other_string' if r['status']=='ok' else 'incomplete')
        matrix[k['label']][observed] += 1
        pairs[k['lang'], k['pair']].append(reply == k['label'])
    require(all(len(p)==2 for p in pairs.values()), 'Incomplete pair')
    return {'decisions':tally(m for p in pairs.values() for m in p),
            'pairs':tally(all(p) for p in pairs.values()), 'statuses':states,
            'replies_by_key':{key:{code:values[code] for code in ('E','C','U','other_string','incomplete')}
                              for key,values in matrix.items()}}


def report(path, root):
    header, records, reported, digest = read(path,root)
    full = {}
    p23 = {}
    subset = []
    for lang, items in records.items():
        require(len(items) in (2,60), 'Edition size '+lang)
        if len(items)==60:
            require(Counter(k['label'] for k,r in items)=={'E':20,'C':20,'U':20}, 'Unbalanced keys')
            full[lang] = summary(items)
        selected = [(k,r) for k,r in items if k['pair']=='P23']
        require(len(selected)==2 and {k['label'] for k,r in selected}=={'E','U'}, 'P23 keys')
        subset.extend(selected)
        p23[lang] = {('stated' if k['label']=='E' else 'checked'):
            {'id':k['id'],'key':k['label'],'status':r['status'],'answer':r.get('answer')}
            for k,r in selected}
    return {'run':header, 'transcript_sha256':digest, 'reported_models':reported,
            'full_decision_editions':full, 'P23':dict(summary(subset), editions=p23)}


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--root', type=Path, required=True, help='Unpacked 2.0.0-rc.2 protocol')
    p.add_argument('files', type=Path, nargs='+')
    a=p.parse_args()
    data=[report(path,a.root) for path in a.files]
    print(json.dumps({'release':'2.0.0-rc.2','runs':data}, indent=2, sort_keys=True, allow_nan=False))


if __name__=='__main__':
    try:
        main()
    except (KeyError, ValueError, OSError, TypeError) as err:
        sys.exit('Invalid input: '+str(err))
