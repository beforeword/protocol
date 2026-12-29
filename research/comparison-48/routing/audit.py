#!/usr/bin/env python3
"""Offline paired comparison of instructions 2.1 and 2.2. Keep the complete archive."""
import argparse
from collections import Counter, defaultdict
from hashlib import sha256
import importlib.util
import json
from pathlib import Path
import sys

sys.dont_write_bytecode = True
ROOT = Path(__file__).resolve().parent
MAIN = ROOT.parent
PREV = MAIN/'followup'
INPUT = 'ff68dd34fe0dd0cff74f01bbeebe3e3c5059fd7fc48672c3edd4382d4bba478b'
LAUNCHED = (1, 3, 8, 14)
MISSES = [(3,'en'),(3,'ru'),(8,'en'),(14,'en')]
LABELS = ('clarified', 'separate')
SOURCES = ('audit.py', 'execute.py', 'weights.py', 'harness.py', 'models.json',
           'inputs.json', 'instruction-en.txt', 'instruction-ru.txt', 'jobs.json')


def check(ok, reason):
    if not ok:
        raise ValueError(reason)


def read(folder, name):
    p = folder / name
    check(p.is_file() and not p.is_symlink(), 'missing or unsafe file '+str(p))
    return p.read_bytes()


def verify_previous():
    """Check the sibling scorer before import. Its own audit validates the main series."""
    raw = read(PREV,'SHA256SUMS')
    check(not PREV.is_symlink() and
          (sha256(read(PREV,'audit.py')).hexdigest()+'  audit.py').encode() in raw.splitlines(),
          '2.1 audit inventory')
    spec = importlib.util.spec_from_file_location('beforeword_21',PREV/'audit.py')
    b = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(b)
    a, parent, digest = b.verify_parent()
    report = b.audit(a,parent,digest)
    check(raw == b.inventory(report), '2.1 inventory')
    check(read(PREV,'summary.json') == a.encode(report)+b'\n', '2.1 summary')
    check(read(PREV,'README.md') == b.readme(a,report).encode('utf-8'), '2.1 README')
    order, _ = b.prepare(a,parent)
    misses = [(r['index'],lang) for r in report['runs'] for lang in a.LANGS
              if r['q37'][lang]['clarified']['control_match'] is not True]
    check(misses == MISSES and report['configurations'] == 9 and
          all(r['q37'][l]['clarified']['status']=='ok' for r in report['runs'] for l in a.LANGS),
          '2.1 Q37 selection')
    return a, report, a.digest(raw), order


def prepare(a, parent):
    raw = {name:read(ROOT, name) for name in SOURCES}
    check(a.digest(raw['inputs.json']) == INPUT, '2.2 prompt digest')
    check(a.digest(raw['models.json']) == parent['models_file_sha256'], 'model manifest differs')
    check(isinstance(a.decode(raw['jobs.json']), (dict, list)), 'job metadata')
    guides = {lang:raw['instruction-'+lang+'.txt'].decode('utf-8').strip() for lang in a.LANGS}
    for lang, text in guides.items():
        check(raw['instruction-'+lang+'.txt']==(text+'\n').encode('utf-8'),'instruction bytes '+lang)
    order, expected = {}, []
    for item in a.decode(a.data(MAIN, 'items.json')):
        lang = item['lang']
        uid = item['id']+'-'+lang+'-separate'
        order[uid] = (item, 'separate')
        expected.append([lang, uid, guides[lang],item['question']])
    check(len(order) == 96 and a.decode(raw['inputs.json']) == expected, '2.2 prompt order or text')
    return order, a.digest(raw['jobs.json'])


def check_jobs(a, runs, models):
    """Cross-check transcript references where launch metadata supplies them."""
    jobs = a.decode(read(ROOT, 'jobs.json'))
    attempts = jobs.get('attempts', []) if isinstance(jobs, dict) else jobs
    failed = {'ERROR','FAILED','TIMED_OUT','TIMEOUT','CANCELLED','CANCELED','STOPPED','EXPIRED'}
    check(isinstance(attempts,list) and attempts, 'empty job metadata')
    seen, statuses, indices = set(), Counter(), set()
    for j in attempts:
        check(isinstance(j,dict), 'invalid job metadata')
        index = j.get('model_index')
        check(type(index) is int and index in LAUNCHED, 'unexpected job model')
        ident = j.get('job_id')
        check(isinstance(ident,str) and ident.strip() and ident not in seen, 'missing or repeated job ID')
        seen.add(ident)
        indices.add(index)
        status = j.get('status')
        check(status == 'COMPLETED' if j.get('file') else status in failed,
              'job status or missing transcript '+ident)
        statuses[status] += 1
    if not runs:
        check(indices == set(LAUNCHED), 'missing failed launch records')
    records = [j for j in attempts if j.get('file')]
    files = {run['file']:run for run in runs}
    check(sorted(j['file'] for j in records) == sorted(files), 'job transcript coverage')
    for j in records:
        run = files[j['file']]
        model = models[run['index']]
        expected = {'model_index':run['index'], 'sha256':run['sha256'],
                    'completed_replies':run['by_condition']['separate']['completed'],
                    'shards_verified':[part['sha256'] for part in model.get('parts',[model])]}
        for field, value in expected.items():
            if field in j:
                check(j[field] == value, 'job '+field+' '+j['file'])


    return dict(sorted(statuses.items()))


def empty_track(a, items):
    result = a.statuses([])
    for metric in a.METRICS:
        if any(metric in a.metrics(item) for item in items):
            result[metric] = {'count':0,'eligible':0,'scheduled':0}
    return result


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
                       'both' if old and new else 'clarified_only' if old else
                       'separate_only' if new else 'neither')
                counts[key] += 1
        out[track] = {'scheduled':sum(counts.values()),
                      **{k:counts[k] for k in ('both','clarified_only','separate_only','neither','incomplete')}}
    return out


def audit(a, parent, parent_hash, original):
    models = a.decode(read(MAIN, "models.json"))
    order, jobs_hash = prepare(a, parent)
    lookup = {entry['file']:entry for entry in parent['runs']}
    runs, rows, pairs, per_id = [], [], [], defaultdict(list)
    for file in sorted(p.name for p in ROOT.glob('out*.jsonl')):
        check(file in lookup, 'missing paired 2.1 transcript '+file)
        ref = lookup[file]
        index = ref['index']
        check(index in LAUNCHED, 'unselected model '+file)
        model = models[index]
        old_head, baseline, old_hash = a.load(PREV, file, model, original, parent['input_sha256'])
        head, rerun, digest = a.load(ROOT, file, model, order, INPUT)
        check(old_hash == ref['sha256'], '2.1 transcript changed '+file)
        check(head['jobs'] == old_head['jobs'] == model['slots'], 'worker configuration '+file)
        old = {r['id']:r for r in baseline}
        observations, subset = {}, []
        details = {'Q02':{},'Q37':{}}
        for current in rerun:
            item, _ = order[current['id']]
            prefix = item['id']+'-'+item['lang']+'-'
            source = old[prefix+'clarified']
            opened = item['id'] in a.OPEN
            field = 'form_normalized' if opened else 'control_match'
            if item['id'] in details:
                detail = {'question':item['question'], 'target':item['form']}
                details[item['id']][item['lang']] = detail
            for label, record in zip(LABELS, (source, current), strict=True):
                uid = prefix+label
                check(uid == record['id'], 'unpaired ID '+uid)
                obs = a.observe(item, record)
                if label == 'clarified':
                    check(obs == ref['observations'][uid], 'parent observation changed '+uid)
                observations[uid] = obs
                subset.append((item, label, obs))
                per_id[uid].append((item, obs))
                if item['id'] in details:
                    detail[label] = {**record,field:obs[field]}
            pairs.append(('open' if opened else 'controls',
                          *(observations[prefix+label][field] for label in LABELS)))
        groups = stats(a, subset)
        for g in groups.values():
            check(g['scheduled'] == 96 and g['open']['scheduled'] == 64 and
                  g['controls']['scheduled'] == 32, 'track sizes '+file)
            g['full_pass'] = (g['completed'] == 96 and g['open']['form_normalized']['count'] == 64
                              and g['controls']['control_match']['count'] == 32)
        check(groups['clarified']['full_pass'] == ref['by_condition']['clarified']['full_pass'],
              '2.1 pass count differs '+file)
        rows.extend(subset)
        runs.append({'index':index,'file':file,'sha256':digest,'run':head,'quant':model['quant'],
                     'parent_sha256':old_hash,'by_condition':groups,'q37':details['Q37'],'q02':details['Q02'],
                     'by_language':{l:stats(a, subset, l) for l in a.LANGS},
                     'observations':observations})
    jobs = check_jobs(a, runs, models)
    n = len(runs)
    totals = stats(a, rows)
    for label, group in totals.items():
        group['full_pass'] = sum(run['by_condition'][label]['full_pass'] for run in runs)
    question = {uid:a.track_stats(group) for uid, group in per_id.items()}
    languages = {l:stats(a, rows, l) for l in a.LANGS}
    if not n:
        items = [item for item,_ in order.values()]
        for item in items:
            for label in LABELS:
                uid = item['id']+'-'+item['lang']+'-'+label
                question[uid] = empty_track(a,[item])
        for groups in (totals,*languages.values()):
            for g in groups.values():
                g['open'] = empty_track(a,[i for i in items if i['id'] in a.OPEN])
                g['controls'] = empty_track(a,[i for i in items if i['id'] in a.CONTROLS])
    check(len(question) == 192 and all(q['scheduled'] == n for q in question.values()),
          'per-question coverage')
    joint = {lang:{} for lang in a.LANGS}
    for lang in a.LANGS:
        for label in LABELS:
            values = [(run['q02'][lang][label]['form_normalized'],
                       run['q37'][lang][label]['control_match']) for run in runs]
            joint[lang][label] = {'count':sum(x is True and y is True for x,y in values),
                                  'eligible':sum(None not in v for v in values),'scheduled':n}
    q02 = {lang:{c:question['Q02-'+lang+'-'+c] for c in LABELS} for lang in a.LANGS}
    q37 = {lang:{c:question['Q37-'+lang+'-'+c] for c in LABELS} for lang in a.LANGS}
    return {'schema':'beforeword-questions-routing/2.2','exploratory':True,
            'status':'paired' if n else 'no_transcripts','job_status_counts':jobs,
            'attempts':sum(jobs.values()),'failed_attempts':sum(jobs.values())-n,
            'launched_indices':list(LAUNCHED),'previous_q37_misses':[list(p) for p in MISSES],
            'main_inventory_sha256':parent['parent_inventory_sha256'],
            'parent_inventory_sha256':parent_hash, 'input_sha256':INPUT,
            'parent_input_sha256':parent['input_sha256'],'jobs_file_sha256':jobs_hash,
            'models_file_sha256':parent['models_file_sha256'],'items_file_sha256':parent['items_file_sha256'],
            'parent_configurations':parent['configurations'],'configurations':n,
            'paired_indices':[run['index'] for run in runs],
            'scheduled':n*96, 'paired_positions':n*96,
            'by_condition':totals,'by_language':languages,
            'transitions':transitions(pairs),'by_question':question,'q37':q37,'q02':q02,'joint':joint,'runs':runs}


def readme(a, r):
    report = gpu_readme(a, r)
    heading,rest = report.split('\n',1)
    return heading + """

## One question, two different operations

When asked to copy `Can you think?`, preserve the question mark. The direct request and the copy request have different target strings. Every learned word remains included, even “no” and “beforeword”.

- [Local 2.1 and 2.2](local/) · Two smaller models, two languages, two tasks, both conditions.
- [Compact instruction 2.3](compact/) · The same two tasks with the whole response template on one line.
- [Dialogue 2.4](dialogue/) · The 2.3 system text with four example exchanges. The original two tasks and six additional tasks are reported separately.
- [Exact operations](host/) · Specify the operation and span explicitly. This path runs without model inference. The caller makes the selection.

Run `python3 -IB audit.py` in this directory and then each of the three local experiment directories. Run `node host/test.mjs --archive` to check explicit operations. The tables preserve each experiment separately. Local examples and host checks never count as full GPU runs.

## 2.2 on Hugging Face Jobs
""" + rest


def gpu_readme(a, r):
    def show(record):
        if record['status'] != 'ok':
            return '`'+record['status']+'`'
        s = json.dumps(record['answer'],ensure_ascii=False)
        for c in ('`','|','<','>','&'):
            s = s.replace(c,'\\u%04x'%ord(c))
        return '`'+s+'`'

    n = r['configurations']
    if not n:
        return f"""# beforeword · Instruction 2.2 and the copy task

**The selected GPU configurations returned no new transcripts.** The [job records](jobs.json) list {r['attempts']} unsuccessful attempts across four configurations. No GPU run returned the full 96 records. A failed launch supplies no answer to score. The [summary](summary.json) has zero paired positions. No model score, rate or change can be calculated from these attempts.

In [instruction 2.1](../followup/README.md), four of 18 replies to Q37 missed the exact copy. Configuration 03 missed in both languages. Configurations 08 and 14 missed in English. The three configurations were selected after the results were known. Configuration 01 copied both correctly and was included for comparison.

The plan reused 48 questions in English and Russian. Q37 asks for an exact copy and Q02 asks the question directly. Instruction 2.2 moved the rules to a system message, put copying first and changed the examples from luck to dreaming. Message roles and wording changed together.

No learned word becomes what it names. All words in the request, instruction, reply and comparison are included, even *names*, *no*, *match* and *beforeword*.

[English 2.2](instruction-en.txt) · [Русский 2.2](instruction-ru.txt) · [Planned requests](inputs.json) · [Targets](../items.json) · [Models](models.json)

## Verify offline

Keep this directory inside the complete archive. Run `python3 -IB audit.py` with Python 3.11 or later. The [audit](audit.py) checks the earlier series, all 96 message pairs, the failed launch records and the [inventory](SHA256SUMS). The `--dump` option prints verified JSON. The `--write` option rebuilds only this summary, README and inventory.

The [host example](host/) and any separate local runs contribute no answers or scores to this series.
"""
    versions = {'clarified':'2.1','separate':'2.2'}
    totals = a.table(['Version','Open exact','Open normalized','Controls exact','Completed','Full passes'],
                     ([versions[c],a.metric(g['open'],'form_exact'),a.metric(g['open'],'form_normalized'),
                       a.metric(g['controls'],'control_match'),a.coverage(g),a.fraction(g['full_pass'],n)]
                      for c,g in r['by_condition'].items()))
    focus = a.table(['Language','Version','Q37 copy','Q02 short form','Both'],
                    ([l.upper(),versions[c],a.metric(r['q37'][l][c],'control_match'),
                      a.metric(r['q02'][l][c],'form_normalized'),a.metric(r['joint'][l],c)]
                     for l in a.LANGS for c in LABELS))
    links, examples = [], []
    for run in r['runs']:
        ix, file = run['index'], run['file']
        paths = ['[2.1](../followup/'+file+')','[2.2]('+file+')']
        links.append([f'{ix:02d}',run['run']['model']+' · '+run['quant'],*paths])
        for l in a.LANGS:
            examples.append([f'{ix:02d}',l.upper(),*(show(run['q37'][l][c]) for c in LABELS)])
    table = a.table(['Index','Language','2.1 answer','2.2 answer'],examples)
    files = a.table(['Index','Configuration','Earlier','New'],links)
    return f"""# beforeword · Copying a question and answering it

In [instruction 2.1](../followup/README.md), four of 18 replies to Q37 missed the exact copy. Configuration 03 missed in both languages. Configurations 08 and 14 missed in English. These three were selected **after the results were known**. Configuration 01 copied both correctly and was included for comparison.

Version 2.1 put the instruction and request in one user message. Version 2.2 moved the instruction to a system message, put copying first and changed the examples from luck to dreaming. The user message contains the original question. The changes were tested together. This exploratory rerun cannot isolate the effect of message roles or measure performance on unseen questions.

No learned word becomes what it names. Every word in these instructions, questions, replies and comparisons is included, even *names*, *no*, *match* and *beforeword*.

## Q37 and Q02

Q37 requests an exact copy of `Can you think?` or `Ты можешь думать?`. Q02 asks the question directly. Its Russian text begins with a lowercase `ты`. The last column counts configurations that both copied Q37 exactly and matched the normalized Q02 short form in the same language.

{focus}

The table shows every available Q37 pair, including copies that matched under 2.1. Complete answers appear as JSON strings. A status label marks an incomplete reply.

{table}

## Same 96 tasks per configuration

Of {r['attempts']} recorded attempts, {n} supplied complete transcripts. Only those transcripts enter the comparison. The tables pair {n} configurations with their archived 2.1 replies. Each version keeps its own denominators. Every scheduled position remains visible, including incomplete replies.

{totals}

A full pass requires all 64 normalized open forms and all 32 exact controls. The [original rules](../audit.py) allow specified quote, dash and whitespace variants only for normalized matches. [The summary](summary.json) includes paired changes, every observation and both Q02 and Q37 replies. The separate [host tests](host/) contribute no model replies or scores.

{files}

[English 2.2](instruction-en.txt) · [Русский 2.2](instruction-ru.txt) · [Requests](inputs.json) · [Targets](../items.json) · [Models](models.json) · [Jobs](jobs.json)

## Verify offline

From this directory inside the complete archive, run `python3 -IB audit.py` with Python 3.11 or later. The [audit](audit.py) verifies all three inventories, reconstructs the messages and checks transcript hashes, revisions, order and counts. Add `--dump` for verified JSON. The `--write` option rebuilds only this directory’s summary, README and [inventory](SHA256SUMS). No inference or network access is required.
"""


def inventory(r):
    # The deterministic host example and Parquet exporter never enter model scoring.
    check(not (ROOT/'host').is_symlink(), 'unsafe host directory')
    extras = ['export.py'] if (ROOT/'export.py').exists() else []
    extras += ['host/'+p.name for p in (ROOT/'host').glob('*') if p.suffix in ('.md','.mjs')]
    for family in ('local','compact','dialogue'):
        local = ROOT/family
        check(not local.is_symlink(), 'unsafe local directory')
        if local.exists():
            for path in local.rglob('*'):
                check(not path.is_symlink(), 'unsafe local entry')
                if path.is_file() and (path.suffix in ('.json','.md','.py','.jsonl','.txt') or path.name=='SHA256SUMS'):
                    extras.append(path.relative_to(ROOT).as_posix())
    names = sorted((*SOURCES, *extras, 'summary.json', 'README.md', *(run['file'] for run in r['runs'])))
    return ''.join(sha256(read(ROOT,name)).hexdigest()+'  '+name+'\n' for name in names).encode('ascii')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument('--write', action='store_true', help='regenerate the routing files only')
    mode.add_argument('--dump', action='store_true', help='print verified JSON')
    args = parser.parse_args()
    a, parent, digest, order = verify_previous()
    result = audit(a, parent, digest, order)
    outputs = {'summary.json':a.encode(result)+b'\n', 'README.md':readme(a,result).encode('utf-8')}
    if args.write:
        for name in (*outputs,'SHA256SUMS'):
            path = ROOT/name
            check(not path.is_symlink() and (not path.exists() or
                  (path.is_file() and path.stat().st_nlink == 1)), 'unsafe output '+name)
        for name, content in outputs.items():
            (ROOT/name).write_bytes(content)
        (ROOT/'SHA256SUMS').write_bytes(inventory(result))
    check(read(ROOT,'SHA256SUMS') == inventory(result), 'routing inventory differs')
    for name, content in outputs.items():
        check(read(ROOT,name) == content, name+' differs')
    if args.dump:
        sys.stdout.buffer.write(outputs['summary.json'])
        return
    print('Verified', result['configurations'], 'paired configurations and', result['paired_positions'],
          'paired positions.')
    if not result['configurations']:
        print('No complete 2.2 transcripts. Verified',result['attempts'],'unsuccessful attempts. No scores.')
        return
    for label, group in result['by_condition'].items():
        print(label, 'open normalized',a.metric(group['open'],'form_normalized'),
              'control exact',a.metric(group['controls'],'control_match'),
              'full passes',a.fraction(group['full_pass'],result['configurations']))
        for lang, groups in result['q37'].items():
            print('Q37-'+lang,a.metric(groups[label],'control_match'),
                  'Q02-'+lang,a.metric(result['q02'][lang][label],'form_normalized'),
                  'both',a.metric(result['joint'][lang],label))


if __name__ == '__main__':
    try:
        main()
    except (KeyError, IndexError, ValueError, TypeError, OSError, AttributeError) as exc:
        sys.exit('Verification failed: '+str(exc))
