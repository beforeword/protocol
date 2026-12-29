#!/usr/bin/env python3
"""Repeat the English 2.5 comparison three times on one locally served revision."""
import argparse
from hashlib import sha256
from pathlib import Path
import re
import runpy

BASE = Path(__file__).resolve().parents[2]
V25 = BASE / 'v25'
A = runpy.run_path(str(BASE / 'audit.py'))
H = runpy.run_path(str(V25 / 'harness.py'))
check, encode, decode, digest = (A[k] for k in ('check', 'encode', 'decode', 'digest'))
INPUT = '6ca41dcfe2f37c82a0a288a5f6aa0cc9ffd31e2b20f8875055ce822924703767'
SYSTEM = '0c2c19f2b640cec618eef1c9aa764024531f6a59f50ea2bc519e31913d4c523d'


def suite():
    raw = (V25 / 'inputs.json').read_bytes()
    check(digest(raw) == INPUT == H['EXPECTED'], '2.5 input changed')
    work = [r for r in decode(raw) if r[0] == 'en']
    items = {r['id']:r for r in decode(A['data'](BASE, 'items.json')) if r['lang'] == 'en'}
    check([r[1] for r in work] == [k+'-en-v25' for k in A['IDS']], 'English IDs')
    for _, uid, system, question in work:
        check(digest(system.encode()) == SYSTEM and question == items[uid[:3]]['question'], uid)
    return work, items


def manifest(model, work):
    name, revision, port = model
    check(re.fullmatch(r'[a-zA-Z0-9][a-zA-Z0-9./_-]*', name), 'invalid name')
    check(re.fullmatch(r'[0-9a-f]{40}|[0-9a-f]{64}', revision), 'commit or weight digest required')
    check(str(int(port)) == port and 1 <= int(port) <= 65535, 'port')
    return dict(version='2.5', language='en', input_sha256=INPUT, system_sha256=SYSTEM,
                english_sha256=digest(encode(work)), items_sha256=A['PIN']['items.json'],
                runner_sha256=digest(Path(__file__).read_bytes()),
                harness_sha256=digest((V25/'harness.py').read_bytes()),
                scorer_sha256=digest((BASE/'audit.py').read_bytes()),
                temperature=0, max_tokens=256, stream=False, timeout=145, name=name, revision=revision,
                model=name+'@'+revision, port=port, repeats=3)


def line(row):
    return encode(row) + b'\n'


def record(folder, plan, work):
    folder.mkdir(parents=True, exist_ok=False)
    bundle = line(plan)
    with (folder/'manifest.json').open('xb') as out:
        out.write(bundle)
    for n in range(1, 4):
        args = argparse.Namespace(model=plan['model'], maximum=plan['max_tokens'], timeout=plan['timeout'],
                                  url=f"http://127.0.0.1:{plan['port']}/v1/chat/completions")
        h = sha256()
        with (folder/f'out{n:02d}.jsonl').open('xb') as out:
            def append(row):
                data = line(row)
                h.update(data)
                out.write(data)
                out.flush()
            append(dict(manifest_sha256=digest(bundle), repeat=n, model=plan['model'], revision=plan['revision']))
            for prompt in work:
                row = H['send'](args, prompt)
                append(row)
                if 'reported_model' in row or row['status'] not in ('error','timeout'):
                    check(row.get('reported_model') == plan['model'], 'wrong model alias, run stopped')
            out.write(line(dict(type='end', n=len(work), sha256=h.hexdigest())))


def recount(folder):
    work, items = suite()
    bundle = (folder/'manifest.json').read_bytes()
    config = decode(bundle)
    plan = manifest((config['name'],config['revision'],config['port']), work)
    check(bundle == line(plan), 'manifest mismatch')
    result = dict(version='2.5', manifest_sha256=digest(bundle), runs=[])
    replies = []
    for n in range(1, 4):
        path = folder/f'out{n:02d}.jsonl'
        raw = path.read_bytes()
        lines = raw.splitlines(keepends=True)
        head, *rows, end = map(decode, lines)
        check(head == dict(manifest_sha256=digest(bundle), repeat=n, model=plan['model'], revision=plan['revision']), 'model or manifest mismatch')
        check(end == dict(type='end', n=48, sha256=digest(b''.join(lines[:-1]))), 'invalid footer')
        check([r['id'] for r in rows] == [r[1] for r in work], 'missing, repeated or reordered answers')
        replies.append(rows)
        obs = {}
        for row in rows:
            key = row['id'][:3]
            check(row['status'] in A['STATES'], 'response status')
            ok = row['status'] == 'ok'
            check(ok == ('answer' in row) and (not ok or
                  (row['finish_reason'] == 'stop' and isinstance(row['answer'],str) and 'partial' not in row)), key)
            if 'reported_model' in row or row['status'] not in ('error','timeout'):
                check(row.get('reported_model') == plan['model'], 'reported model mismatch')
            obs[key] = A['observe'](items[key], row)
        forms = sum(o['form_normalized'] is True for o in obs.values())
        tasks = sum(o['control_match'] is True for o in obs.values())
        pair = A['pair_outcome'](rows[42],rows[43])
        result['runs'].append(dict(file=path.name,sha256=digest(raw), repeat=n,model=plan['model'],
            revision=plan['revision'], scheduled=48,
            completed=sum(o['status']=='ok' for o in obs.values()), form_normalized=forms,
            control_match=tasks, matched=forms+tasks, q43_q44=pair, pair_pass=pair=='1/0',
            full_pass=forms==32 and tasks==16 and pair=='1/0', observations=obs))
    identical, changed, incomplete, all_match = [], [], [], []
    for group in zip(*replies):
        key = group[0]['id'][:3]
        if any(r['status'] != 'ok' for r in group):
            incomplete.append(key)
            continue
        (identical if len({r['answer'] for r in group}) == 1 else changed).append(key)
        observations = [run['observations'][key] for run in result['runs']]
        if all(o['form_normalized'] is True or o['control_match'] is True for o in observations):
            all_match.append(key)
    result['stability'] = dict(identical=identical, changed=changed, incomplete=incomplete,
                               matched_all_three=all_match, scheduled=48)
    result['totals'] = {key:sum(run[key] for run in result['runs'])
                        for key in ('scheduled','completed','form_normalized','control_match','matched','pair_pass')}
    result['full_pass'] = all(run['full_pass'] for run in result['runs'])
    return result


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    modes = cli.add_subparsers(dest='mode',required=True)
    run = modes.add_parser('run')
    run.add_argument('out',type=Path)
    run.add_argument('--model', nargs=3, required=True, metavar=('NAME','REV','PORT'))
    verify = modes.add_parser('verify')
    verify.add_argument('out',type=Path)
    verify.add_argument('--require-pass',action='store_true')
    args = cli.parse_args()
    summary = args.out/'summary.json'
    if args.mode == 'run':
        work, _ = suite()
        record(args.out,manifest(args.model,work),work)
        with summary.open('xb') as out:
            out.write(line(recount(args.out)))
    result = recount(args.out)
    check(summary.read_bytes() == line(result), 'summary mismatch')
    for r in result['runs']:
        print(r['model'], 'repeat', r['repeat'], 'completed', r['completed'], 'matched', r['matched'], 'of 48',
              'Q43/Q44', r['q43_q44'], 'full pass', r['full_pass'])
    print('Total', result['totals'], 'full pass', result['full_pass'])
    print('Across repeats', {k:len(v) for k,v in result['stability'].items() if isinstance(v,list)})
    if any(r['completed'] < 48 for r in result['runs']):
        raise SystemExit(2)
    if args.mode == 'verify' and args.require_pass and not result['full_pass']:
        raise SystemExit(3)


if __name__ == '__main__':
    main()
