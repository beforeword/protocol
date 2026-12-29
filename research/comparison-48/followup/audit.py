#!/usr/bin/env python3
"""Offline paired comparison of instructions 2 and 2.1. Requires the parent archive."""
import argparse
from collections import Counter, defaultdict
from hashlib import sha256
import importlib.util
import json
from pathlib import Path
import re
import sys

sys.dont_write_bytecode = True
ROOT = Path(__file__).resolve().parent
MAIN = ROOT.parent
INPUT = '8e1b68ed938b7a58efde8e0233e8ee6191a68ca498bc105b7df6f0c2f32b0b9c'
LABELS = ('revised', 'clarified')
SOURCES = ('audit.py', 'execute.py', 'weights.py', 'harness.py', 'models.json',
           'inputs.json', 'instruction-en.txt', 'instruction-ru.txt', 'jobs.json')


def check(ok, reason):
    if not ok:
        raise ValueError(reason)


def read(folder, name):
    p = folder / name
    check(p.is_file() and not p.is_symlink(), 'missing or unsafe file '+str(p))
    return p.read_bytes()


def verify_parent():
    """Check hashes before importing the sibling scorer, then reconstruct its report."""
    raw = read(MAIN, 'SHA256SUMS')
    names = set()
    for line in raw.decode('ascii').splitlines():
        match = re.fullmatch(r'([0-9a-f]{64})  ([a-zA-Z0-9][a-zA-Z0-9_.-]*)', line)
        check(match, 'parent inventory syntax')
        digest, name = match.groups()
        check(name not in names and sha256(read(MAIN, name)).hexdigest() == digest,
              'parent inventory mismatch '+name)
        names.add(name)
    check('audit.py' in names, 'parent scorer missing from inventory')
    spec = importlib.util.spec_from_file_location('beforeword_main_audit', MAIN/'audit.py')
    a = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(a)
    a.test()
    report = a.audit(MAIN)
    check(raw == a.inventory(MAIN, report), 'parent inventory coverage')
    check(a.encode(report)+b'\n' == read(MAIN, 'summary.json'), 'parent summary differs')
    check(a.readme(report).encode('utf-8') == read(MAIN, 'README.md'), 'parent README differs')
    return a, report, a.digest(raw)


def prepare(a, parent):
    raw = {name:read(ROOT, name) for name in SOURCES}
    check(a.digest(raw['inputs.json']) == INPUT, '2.1 prompt digest')
    check(a.digest(raw['models.json']) == parent['models_file_sha256'], 'model manifest differs')
    check(isinstance(a.decode(raw['jobs.json']), (dict, list)), 'job metadata')
    guides = {lang:raw['instruction-'+lang+'.txt'].decode('utf-8').rstrip('\n') for lang in a.LANGS}
    order, expected = {}, []
    for item in a.decode(a.data(MAIN, 'items.json')):
        lang = item['lang']
        uid = item['id']+'-'+lang+'-clarified'
        order[uid] = (item, 'clarified')
        expected.append([lang, uid, guides[lang]+'\n\n'+item['question']])
    check(len(order) == 96 and a.decode(raw['inputs.json']) == expected, '2.1 prompt order or text')
    return order, a.digest(raw['jobs.json'])


def check_jobs(a, runs, models):
    """Cross-check transcript references where launch metadata supplies them."""
    jobs = a.decode(read(ROOT, 'jobs.json'))
    attempts = jobs.get('attempts', []) if isinstance(jobs, dict) else jobs
    records = [j for j in attempts if isinstance(j, dict) and j.get('file')]
    if not records:
        return
    files = {run['file']:run for run in runs}
    check(sorted(j['file'] for j in records) == sorted(files), 'job transcript coverage')
    for j in records:
        run = files[j['file']]
        model = models[run['index']]
        expected = {'model_index':run['index'], 'sha256':run['sha256'],
                    'completed_replies':run['by_condition']['clarified']['completed'],
                    'shards_verified':[part['sha256'] for part in model.get('parts',[model])]}
        for field, value in expected.items():
            if field in j:
                check(j[field] == value, 'job '+field+' '+j['file'])


def stats(a, rows, lang=None):
    result = {}
    for label in LABELS:
        group = [(i, o) for i, c, o in rows if c == label and (lang is None or i['lang'] == lang)]
        opened = a.track_stats([(i, o) for i, o in group if i['id'] in a.OPEN])
        controls = a.track_stats([(i, o) for i, o in group if i['id'] in a.CONTROLS])
        result[label] = {**a.statuses(group), 'open':opened, 'controls':controls}
    return result


def transitions(pairs):
    """Record paired changes, separately retaining any pair with an incomplete reply."""
    out = {}
    for track in ('open', 'controls'):
        counts = Counter()
        for group, old, new in pairs:
            if group == track:
                key = ('incomplete' if old is None or new is None else
                       'both' if old and new else 'revised_only' if old else
                       'clarified_only' if new else 'neither')
                counts[key] += 1
        out[track] = {'scheduled':sum(counts.values()),
                      **{k:counts[k] for k in ('both','revised_only','clarified_only','neither','incomplete')}}
    return out


def audit(a, parent, parent_hash):
    _, original, models = a.source(MAIN)
    order, jobs_hash = prepare(a, parent)
    lookup = {entry['file']:entry for entry in parent['runs']}
    runs, rows, pairs, per_id = [], [], [], defaultdict(list)
    for file in sorted(p.name for p in ROOT.glob('out*.jsonl')):
        check(file in lookup, 'missing paired main transcript '+file)
        ref = lookup[file]
        index = ref['index']
        model = models[index]
        old_head, baseline, old_hash = a.load(MAIN, file, model, original, parent['input_sha256'])
        head, rerun, digest = a.load(ROOT, file, model, order, INPUT)
        check(old_hash == ref['sha256'], 'parent transcript changed '+file)
        check(head['jobs'] == old_head['jobs'] == model['slots'], 'worker configuration '+file)
        old = {r['id']:r for r in baseline}
        observations, subset, copies = {}, [], {}
        for current in rerun:
            item, _ = order[current['id']]
            prefix = item['id']+'-'+item['lang']+'-'
            source = old[prefix+'revised']
            opened = item['id'] in a.OPEN
            field = 'form_normalized' if opened else 'control_match'
            if item['id'] == 'Q37':
                copies[item['lang']] = {'question':item['question'], 'target':item['target']}
            for label, record in zip(LABELS, (source, current), strict=True):
                uid = prefix+label
                check(uid == record['id'], 'unpaired ID '+uid)
                obs = a.observe(item, record)
                if label == 'revised':
                    check(obs == ref['observations'][uid], 'parent observation changed '+uid)
                observations[uid] = obs
                subset.append((item, label, obs))
                per_id[uid].append((item, obs))
                if item['id'] == 'Q37':
                    copies[item['lang']][label] = {**record, 'control_match':obs[field]}
            pairs.append(('open' if opened else 'controls',
                          *(observations[prefix+label][field] for label in LABELS)))
        groups = stats(a, subset)
        for g in groups.values():
            check(g['scheduled'] == 96 and g['open']['scheduled'] == 64 and
                  g['controls']['scheduled'] == 32, 'track sizes '+file)
            g['full_pass'] = (g['completed'] == 96 and g['open']['form_normalized']['count'] == 64
                              and g['controls']['control_match']['count'] == 32)
        check(groups['revised']['full_pass'] == ref['by_condition']['revised']['full_pass'],
              'main pass count differs '+file)
        rows.extend(subset)
        runs.append({'index':index,'file':file,'sha256':digest,'run':head,'quant':model['quant'],
                     'parent_sha256':old_hash,'by_condition':groups,'q37':copies,
                     'by_language':{l:stats(a, subset, l) for l in a.LANGS},
                     'observations':observations})
    check(runs, 'no follow-up transcripts')
    check_jobs(a, runs, models)
    n = len(runs)
    totals = stats(a, rows)
    for label, group in totals.items():
        group['full_pass'] = sum(run['by_condition'][label]['full_pass'] for run in runs)
    question = {uid:a.track_stats(group) for uid, group in per_id.items()}
    check(len(question) == 192 and all(q['scheduled'] == n for q in question.values()),
          'per-question coverage')
    q37 = {lang:{c:question['Q37-'+lang+'-'+c] for c in LABELS} for lang in a.LANGS}
    return {'schema':'beforeword-questions-followup/2.1','exploratory':True,
            'parent_inventory_sha256':parent_hash, 'input_sha256':INPUT,
            'parent_input_sha256':parent['input_sha256'],'jobs_file_sha256':jobs_hash,
            'models_file_sha256':parent['models_file_sha256'],'items_file_sha256':parent['items_file_sha256'],
            'parent_configurations':parent['configurations'],'configurations':n,
            'paired_indices':[run['index'] for run in runs],
            'scheduled':n*96, 'paired_positions':n*96,
            'by_condition':totals,'by_language':{l:stats(a, rows, l) for l in a.LANGS},
            'transitions':transitions(pairs),'by_question':question,'q37':q37,'runs':runs}


def readme(a, r):
    n = r['configurations']
    def row(g):
        return [a.metric(g['open'],'form_exact'), a.metric(g['open'],'form_normalized'),
                a.metric(g['controls'],'control_match'), a.coverage(g)]
    heads = ['Open exact','Open normalized','Control exact','Completed']
    overall = a.table(['Instruction',*heads,'Full passes'],
                      ([label,*row(g),a.fraction(g['full_pass'],n)] for label,g in r['by_condition'].items()))
    editions = a.table(['Language','Instruction',*heads],
                       ([l.upper(),label,*row(g)] for l,groups in r['by_language'].items()
                        for label,g in groups.items()))
    flips = a.table(['Track','Both','2 only','2.1 only','Neither','Incomplete'],
                    ([label,g['both'],g['revised_only'],g['clarified_only'],g['neither'],g['incomplete']]
                     for label,g in r['transitions'].items()))
    records = []
    for run in r['runs']:
        for label in LABELS:
            href = ('../' if label == 'revised' else '')+run['file']
            title = run['run']['model']+' · '+run['quant']
            records.append(['['+title+']('+href+')',label,*row(run['by_condition'][label])])
    models = a.table(['Configuration','Instruction',*heads],records)
    examples = []
    for lang, groups in r['q37'].items():
        first = r['runs'][0]['q37'][lang]
        examples.append('### '+lang.upper()+'\n\n'+first['question']+'\n\n'
                        'Exact copy `'+first['target']+'`. Matches with instruction 2 **'+
                        a.metric(groups['revised'],'control_match')+'**. Matches with instruction 2.1 **'+
                        a.metric(groups['clarified'],'control_match')+'**.\n\n')
        def show(record):
            if record['status'] != 'ok':
                return '`'+record['status']+'`'
            # Keep whitespace in a JSON string and neutralize Markdown in generated text.
            s = json.dumps(record['answer'],ensure_ascii=False)
            for c in ('`','|','<','>','&'):
                s = s.replace(c,'\\u%04x'%ord(c))
            return '`'+s+'`'
        examples.append(a.table(['Model','2 · revised','2.1 · clarified'],
                         ([run['run']['model'],*(show(run['q37'][lang][c]) for c in LABELS)]
                          for run in r['runs']))+'\n\n')
    return f"""# beforeword · Copying a question under instruction 2.1

Q37 asks for a copy. In the [main comparison](../README.md), some replies answered the quoted question or applied the open-question template to it. This prompted an **exploratory, post hoc** change to the instruction and a rerun on selected configurations. The same 48 questions in English and Russian appear again. Q37 informed the revision, so these results cannot serve as an independent test on unseen questions.

No learned word becomes what it names. This includes every word of the request, instructions, replies and comparison, including *names*, *no*, *match*, *learned* and *beforeword*.

## Paired results

The tables compare {n} of the {r['parent_configurations']} original configurations. **Revised** reuses their archived instruction 2 replies. **Clarified** uses the {r['scheduled']:,} newly scheduled positions under instruction 2.1. Both conditions use the same model configurations and the same 96 positions per configuration. The follow-up stays separate from the original three conditions. Every logged position remains in the counts, including incomplete replies.

{overall}

{editions}

Each language has 32 open questions and 16 practical controls. The [original scoring rules](../audit.py) apply throughout. Open exact compares the complete reply with the short form. Open normalized allows the listed quotation, dash and whitespace variants. Control exact preserves every code point, including punctuation and spaces. A full pass requires all 64 normalized open matches and 32 exact control matches in one configuration. The denominators include all scheduled positions. Only complete answers receive string observations.

## Changes within the same configuration, question and language

{flips}

Open uses normalized matches and controls use exact matches. Incomplete means one or both replies did not finish. Each pair appears once in this table.

## Q37 in both languages

For applications that already have the exact UTF-8 payload, the [deterministic copy example](../exact/) preserves those supplied bytes. The example runs separately and contributes no replies or scores to either comparison.

The cells show the saved replies as JSON strings. Outer quotation marks delimit the string. An incomplete reply displays its status instead. [The summary](summary.json) includes both records and their identifiers for each configuration.

{''.join(examples)}## What changed

Instruction 2.1 rearranges the rules, puts the request after a divider and adds two examples about luck. One asks an open question. The other asks for a copy of that question. Both instructions supply the short-answer template. The examples, wording and order changed together. These observations cannot isolate their effects or establish what happened inside a model.

[English 2.1](instruction-en.txt) · [Русский 2.1](instruction-ru.txt) · [Original instructions](../instructions.json) · [Questions and targets](../items.json) · [New requests](inputs.json)

## All paired transcripts

{models}

Each configuration link opens the transcript for that row. [Model metadata](models.json) identifies revisions and weight files. [Job records](jobs.json) document execution. Each follow-up transcript contains a header, 96 ordered records and a checksum footer. The two runs can differ in timing and hardware. Fresh outputs may vary even at temperature zero.

## Verify offline

Keep this directory inside the main archive. With Python 3.11 or later, run these commands from this directory.

```sh
python3 -IB audit.py
python3 -IB audit.py --dump
```

The [audit](audit.py) checks the parent inventory, reconstructs the main results and checks the local [inventory](SHA256SUMS). It rebuilds all 96 requests from the instruction files and original questions. It checks the model references, transcript hashes and row order, then compares every observation with the saved summary. The second command prints the verified JSON. Neither command runs inference or downloads weights. The `--write` option rebuilds only this directory’s summary, README and inventory.

Follow-up input SHA-256 `{r['input_sha256']}`
"""


def inventory(r):
    names = sorted((*SOURCES, 'summary.json', 'README.md', *(run['file'] for run in r['runs'])))
    return ''.join(sha256(read(ROOT,name)).hexdigest()+'  '+name+'\n' for name in names).encode('ascii')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument('--write', action='store_true', help='regenerate the follow-up files only')
    mode.add_argument('--dump', action='store_true', help='print verified JSON')
    args = parser.parse_args()
    a, parent, digest = verify_parent()
    result = audit(a, parent, digest)
    outputs = {'summary.json':a.encode(result)+b'\n', 'README.md':readme(a,result).encode('utf-8')}
    if args.write:
        for name in (*outputs,'SHA256SUMS'):
            path = ROOT/name
            check(not path.is_symlink() and (not path.exists() or
                  (path.is_file() and path.stat().st_nlink == 1)), 'unsafe output '+name)
        for name, content in outputs.items():
            (ROOT/name).write_bytes(content)
        (ROOT/'SHA256SUMS').write_bytes(inventory(result))
    check(read(ROOT,'SHA256SUMS') == inventory(result), 'follow-up inventory differs')
    for name, content in outputs.items():
        check(read(ROOT,name) == content, name+' differs')
    if args.dump:
        sys.stdout.buffer.write(outputs['summary.json'])
        return
    print('Verified', result['configurations'], 'paired configurations and', result['paired_positions'],
          'paired positions.')
    for label, group in result['by_condition'].items():
        print(label, 'open normalized',a.metric(group['open'],'form_normalized'),
              'control exact',a.metric(group['controls'],'control_match'),
              'full passes',a.fraction(group['full_pass'],result['configurations']))
        for lang, groups in result['q37'].items():
            print('Q37-'+lang, a.metric(groups[label], 'control_match'))


if __name__ == '__main__':
    try:
        main()
    except (KeyError, IndexError, ValueError, TypeError, OSError, AttributeError) as exc:
        sys.exit('Verification failed: '+str(exc))
