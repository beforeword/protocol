#!/usr/bin/env python3
"""Reproduce the 2.5 counts offline with Python 3.11+. Run in the complete study archive."""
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
OLD = MAIN / 'routing'
CPU = ROOT / 'local'
DIALOGUE = OLD / 'dialogue'
INPUT = '6ca41dcfe2f37c82a0a288a5f6aa0cc9ffd31e2b20f8875055ce822924703767'
BASE = {
    '.': '2df2a75718a9452713d08e9c2b6eab05836daff971dd914ea698db0fcccde95a',
    'followup': 'a9a4490bb4d772f4ed148ab9fdcf3a5b0526d75634417bf64600b170beefd443',
    'routing': 'a1fab3652136a5f6dd18210ba132ff1adff6bf9ad149a4a3dcde99b3f843a378',
}
GPU_IDS = (1, 14)
CPU_IDS = (0, 1)
SHARED = ('Q02', 'Q37', 'Q01', 'Q03', 'Q15', 'Q20', 'Q24', 'Q40')
VERSIONS = {'separate': '2.2', 'dialogue': '2.4', 'v25': '2.5'}


def require(test, why):
    if not test:
        raise ValueError(why)


def digest(raw):
    return sha256(raw).hexdigest()


def read(path):
    require(path.is_file() and not path.is_symlink(), 'missing or unsafe file '+str(path))
    return path.read_bytes()


def locked_scorer():
    """Verify the three earlier inventories before loading the original observation function."""
    for sub, pin in BASE.items():
        folder = MAIN / sub
        require(not folder.is_symlink(), 'unsafe base '+sub)
        manifest = read(folder / 'SHA256SUMS')
        require(digest(manifest) == pin, 'original inventory changed '+sub)
        for line in manifest.decode('ascii').splitlines():
            expected, name = line.split('  ')
            require(digest(read(folder / name)) == expected, 'earlier file changed '+name)
    spec = importlib.util.spec_from_file_location('beforeword_48', MAIN / 'audit.py')
    a = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(a)
    a.test()
    a.source(MAIN)
    return a


def inputs(a):
    items = a.decode(a.data(MAIN, 'items.json'))
    prompts = read(ROOT / 'inputs.json')
    require(digest(prompts) == INPUT, '2.5 prompt digest')
    text = {}
    for lang in a.LANGS:
        raw = read(ROOT / f'instruction-{lang}.txt')
        text[lang] = raw.decode().strip()
        require(text[lang] and raw == (text[lang]+'\n').encode(), 'instruction text '+lang)
    expected, order = [], {}
    for item in items:
        q, lang = item['id'], item['lang']
        prefix = q+'-'+lang
        order[prefix] = item
        expected.append([lang, prefix+'-v25', text[lang], item['question']])
    require(len(order) == 96 and a.decode(prompts) == expected, 'question, order or instruction differs')
    require(read(ROOT / 'models.json') == read(OLD / 'models.json'), 'GPU model manifest differs')
    return order


def gpu_transcripts(a, order):
    models = a.decode(read(ROOT / 'models.json'))
    earlier = a.decode(read(OLD / 'summary.json'))
    refs = {x['file']:x for x in earlier['runs']}
    jobs = a.decode(read(ROOT / 'jobs.json'))
    attempts = jobs['attempts'] if type(jobs) is dict else jobs
    require(type(attempts) is list, 'invalid job records')
    failures = {'ERROR','FAILED','TIMED_OUT','TIMEOUT','CANCELLED','CANCELED','STOPPED','EXPIRED'}
    seen, status, files = set(), Counter(), {}
    for job in attempts:
        idx, uid, state = job['model_index'], job['job_id'], job['status']
        require(type(idx) is int and idx in GPU_IDS, 'unexpected GPU configuration')
        require(type(uid) is str and uid.strip() and uid not in seen, 'repeated job or empty ID')
        seen.add(uid)
        status[state] += 1
        if state in failures:
            require(not job.get('file'), 'failed job with transcript '+uid)
            continue
        require(state == 'COMPLETED', 'nonterminal job '+uid)
        name = f'out{idx:02d}.jsonl'
        require(job['file'] == name and name in refs and name not in files, 'job transcript '+uid)
        files[name] = job
    require(set(files) == {p.name for p in ROOT.glob('out*.jsonl')}, 'GPU transcript coverage')
    current_order = {p+'-v25':(item,'v25') for p,item in order.items()}
    previous_order = {p+'-separate':(item,'separate') for p,item in order.items()}
    result = []
    for name, job in sorted(files.items()):
        idx, ref = job['model_index'], refs[name]
        m = models[idx]
        old, baseline, prior_hash = a.load(OLD, name, m, previous_order, earlier['input_sha256'])
        head, rows, pin = a.load(ROOT, name, m, current_order, INPUT)
        require(old['jobs'] == head['jobs'] == m['slots'], 'worker configuration '+name)
        require(ref['index'] == idx and prior_hash == ref['sha256'], 'baseline transcript '+name)
        require(pin == job['sha256'], 'job digest '+name)
        require(job['completed_replies'] == sum(x['status']=='ok' for x in rows), 'job count '+name)
        require(job['shards_verified'] == [p['sha256'] for p in m.get('parts',[m])], 'job weights '+name)
        for rec in baseline:
            key = rec['id']
            require(a.observe(previous_order[key][0],rec) == ref['observations'][key], 'baseline score '+key)
        meta = dict(index=idx, file=name, sha256=pin, run=head, quant=m['quant'],
                    parent_file='../routing/'+name, parent_sha256=prior_hash,
                    job_id=job['job_id'], hardware=job.get('hardware'), runtime=job.get('runtime'))
        result.append((meta,{'separate':baseline,'v25':rows}))
    return result, dict(sorted(status.items()))


def cpu_log(a, folder, name, ids, model, pin, kind):
    raw = read(folder / name)
    lines = raw.splitlines(keepends=True)
    require(raw.endswith(b'\n') and len(lines) == len(ids)+2, 'local coverage '+name)
    header, *rows, end = map(a.decode, lines)
    require(end == {'type':'end','n':len(ids),'sha256':digest(b''.join(lines[:-1]))}, 'local footer '+name)
    require(header['type'] == kind and header['input_sha256'] == pin, 'local prompt bundle '+name)
    require(header['model'] == model['id'] and header['revision'] == model['revision']
            and header['sha256'] == model['sha256'], 'local model '+name)
    require(type(header['temperature']) in (int,float) and header['temperature']==0
            and header['max_tokens']==256 and header['parameters']['seed']==42, 'local parameters '+name)
    require([r['id'] for r in rows] == ids, 'local ID sequence '+name)
    for r in rows:
        key = r['id']
        for n in ('completion_tokens','prompt_tokens','elapsed_ms'):
            require(type(r[n]) is int and r[n] >= 0, 'local '+n+' '+key)
        require(r['completion_tokens'] <= header['max_tokens'], 'local token limit '+key)
        if r['status'] == 'ok':
            require(r['finish_reason']=='stop' and type(r['answer']) is str and 'partial' not in r,
                    'local answer '+key)
        else:
            require(r['status']=='truncated' and r['finish_reason']=='length'
                    and type(r['partial']) is str and 'answer' not in r, 'local partial '+key)
    return header, rows, digest(raw)


def cpu_transcripts(a, order):
    names = sorted(p.name for p in CPU.glob('out*.jsonl'))
    if not names:
        return [], []
    require(not CPU.is_symlink() and read(CPU/'models.json') == read(DIALOGUE/'models.json'),
            'CPU model manifest differs')
    models = a.decode(read(CPU/'models.json'))
    ids = [p+'-v25' for p in sorted(order,key=lambda p:order[p]['lang'])]
    old_ids = [q+'-'+lang+'-dialogue' for lang in a.LANGS for q in SHARED]
    prompts = read(DIALOGUE/'inputs.json')
    require([(uid,m[-1]) for lang,uid,m in a.decode(prompts)] ==
            [(i,{'role':'user','content':order[i.rsplit('-',1)[0]]['question']}) for i in old_ids],
            'dialogue request mismatch')
    full, paired = [], []
    for name in names:
        require(name in {f'out{n:02d}.jsonl' for n in CPU_IDS}, 'unexpected local transcript '+name)
        idx = int(name[3:5])
        m = models[idx]
        baseline, earlier, prior_hash = cpu_log(a,DIALOGUE,name,old_ids,m,digest(prompts),
                                                 'beforeword-local-dialogue/1')
        head, rows, pin = cpu_log(a,CPU,name,ids,m,INPUT,'beforeword-local-v25/1')
        for k in ('template_sha256','chat_format','parameters','llama_cpp_python'):
            require(head[k] == baseline[k], 'CPU comparison differs '+name+' '+k)
        meta = dict(index=idx,file='local/'+name,sha256=pin,run=head,quant='Q4_K_M')
        full.append((meta,{'v25':rows}))
        selected = [r for r in rows if r['id'][:3] in SHARED]
        pair_meta = dict(meta,parent_file='../routing/dialogue/'+name,parent_sha256=prior_hash)
        paired.append((pair_meta,{'dialogue':earlier,'v25':selected}))
    return full,paired


def track(a, values, instances):
    summary = a.track_stats(values)
    for item in instances:
        for field in a.metrics(item):
            summary.setdefault(field,{'count':0,'scheduled':0,'eligible':0})
    return summary


def statistics(a, points, labels, items):
    result = {}
    for mode in labels:
        selected = [(item,obs) for item,m,obs in points if mode == m]
        report = a.statuses(selected)
        for name, questions, metric in (('open',a.OPEN,'form_normalized'),
                                        ('controls',a.CONTROLS,'control_match')):
            group = [(i,o) for i,o in selected if i['id'] in questions]
            base = [i for i in items if i['id'] in questions]
            report[name] = track(a,group,base)
            report[name]['matched'] = report[name][metric]['count']
        report['matched'] = report['open']['matched']+report['controls']['matched']
        report['matched_exact'] = report['open']['form_exact']['count']+report['controls']['matched']
        result[mode] = report
    return result


def transitions(pairs, labels):
    if len(labels) != 2:
        return {}
    earlier, later = labels
    keys = ('both',earlier+'_only',later+'_only','neither','incomplete')
    result = {}
    for track_name in ('open','controls','overall'):
        changes = Counter()
        for category, before, after in pairs:
            if category == track_name or track_name == 'overall':
                state = ('incomplete' if None in (before,after) else 'both' if before and after
                         else earlier+'_only' if before else later+'_only' if after else 'neither')
                changes[state] += 1
        result[track_name] = {'scheduled': sum(changes.values()),**{k:changes[k] for k in keys}}
    return result


def series(a, order, inputs, labels, short=False):
    active = {p:item for p,item in order.items() if not short or item['id'] in SHARED}
    items = list(active.values())
    n, size = len(inputs), len(items)
    require(size == (16 if short else 96), 'series size')
    runs, total, changes = [], [], []
    by_key = defaultdict(list)

    def language_stats(points):
        return {lang:statistics(a,[p for p in points if p[0]['lang']==lang],labels,
                                [item for item in items if item['lang']==lang]) for lang in a.LANGS}

    for meta, batches in inputs:
        points, details, observations, failed, pairs = [], {'Q02':{},'Q37':{}}, {}, {}, []
        lookup = {}
        for mode in labels:
            rows = batches[mode]
            require(len(rows)==size, 'series coverage '+meta['file'])
            lookup[mode] = {r['id']:r for r in rows}
            require(set(lookup[mode]) == {p+'-'+mode for p in active}, 'series IDs')
            failed[mode] = []
        for prefix,item in active.items():
            key = item['id']
            category, field = ('open','form_normalized') if key in a.OPEN else ('controls','control_match')
            if key in details:
                detail = {'question':item['question'],'target':item['form']}
                details[key][item['lang']] = detail
            pair = []
            for mode in labels:
                uid = prefix+'-'+mode
                record = lookup[mode][uid]
                obs = a.observe(item,record)
                observations[uid] = obs
                by_key[uid].append((item,obs))
                points.append((item,mode,obs))
                pair.append(obs[field])
                if obs[field] is not True:
                    failed[mode].append(uid)
                if key in details:
                    detail[mode] = {**record,field:obs[field]}
            if len(labels) == 2:
                pairs.append((category,*pair))
        groups = statistics(a,points,labels,items)
        for mode,g in groups.items():
            require(g['scheduled']==size and g['open']['scheduled']==(10 if short else 64)
                    and g['controls']['scheduled']==(6 if short else 32)
                    and len(failed[mode])+g['matched']==size,'series totals')
            g['full_pass'] = None if short else g['matched']==g['completed']==96
        runs.append({**meta,'by_condition':groups,'by_language':language_stats(points),
                     'q02':details['Q02'],'q37':details['Q37'],'observations':observations,
                     'unmatched':failed,'transitions':transitions(pairs,labels)})
        total.extend(points)
        changes.extend(pairs)

    totals = statistics(a,total,labels,items)
    for mode,g in totals.items():
        g['full_pass'] = None if short else sum(r['by_condition'][mode]['full_pass'] for r in runs)
        require(g['scheduled'] == n*size and g['matched']==sum(r['by_condition'][mode]['matched'] for r in runs),
                'configuration totals')
    questions = {}
    for prefix,item in active.items():
        for label in labels:
            uid = prefix+'-'+label
            questions[uid] = track(a,by_key[uid],[item])
            require(questions[uid]['scheduled']==n, 'question coverage '+uid)
    joint = {lang:{} for lang in a.LANGS}
    for lang in a.LANGS:
        for mode in labels:
            values = [(r['q02'][lang][mode]['form_normalized'],r['q37'][lang][mode]['control_match'])
                      for r in runs]
            joint[lang][mode] = {'count':sum(x is True and y is True for x,y in values),
                                 'eligible':sum(None not in pair for pair in values),'scheduled':n}

    def question(q):
        return {lang:{k:questions[q+'-'+lang+'-'+k] for k in labels} for lang in a.LANGS}

    return {'configurations':n,'indices':[r['index'] for r in runs],'scheduled':size*n,
            'paired_positions':size*n if len(labels)==2 else 0,
            'by_condition':totals,'by_language':language_stats(total),
            'transitions':transitions(changes,labels),'by_question':questions,
            'q02':question('Q02'),'q37':question('Q37'),'joint':joint,'runs':runs}


def recount(a):
    order = inputs(a)
    gpu, jobs = gpu_transcripts(a,order)
    cpu, paired = cpu_transcripts(a,order)
    require(gpu or cpu, 'no complete transcripts')
    result = series(a,order,gpu,('separate','v25'))
    local = series(a,order,cpu,('v25',))
    local['paired8'] = series(a,order,paired,('dialogue','v25'),short=True)
    return {'schema':'beforeword-questions/2.5','exploratory':True,
            'input_sha256':INPUT,'items_file_sha256':a.PIN['items.json'],
            'models_file_sha256':digest(read(ROOT/'models.json')),
            'jobs_file_sha256':digest(read(ROOT/'jobs.json')),
            'parent_input_sha256':digest(read(OLD/'inputs.json')),
            'parent_inventory_sha256':BASE['routing'],'previous_inventories':BASE,
            'job_status_counts':jobs,'attempts':sum(jobs.values()),
            'failed_attempts':sum(jobs.values())-len(gpu),
            'paired_indices':result['indices'], 'status':'paired' if gpu else 'no_gpu_transcripts',
            **result,'local':local}


def readme(a, report):
    local, subset = report['local'], report['local']['paired8']

    def matches(g):
        return a.fraction(g['matched'],g['scheduled'])

    def model(r):
        return f"{r['run']['model']} · {r['quant']}"

    def name_link(r, label):
        path = r['file'] if label=='v25' else r['parent_file']
        return f"[{model(r)}]({path})"

    def results(s):
        if not s['runs']:
            return 'No complete transcripts are available in this series.'
        lines = []
        for r in s['runs']:
            for label,g in r['by_condition'].items():
                lines.append([name_link(r,label),VERSIONS[label],a.metric(g['open'],'form_exact'),
                              a.metric(g['open'],'form_normalized'),a.metric(g['controls'],'control_match'),
                              matches(g),a.coverage(g)])
        return a.table(['Transcript','Version','Open exact','Open normalized','Practical exact',
                        'Matched','Completed'],lines)

    def languages(s):
        if not s['runs']:
            return ''
        return a.table(['Language','Version','Open normalized','Practical exact','Matched','Completed'],
                       ([lang.upper(),VERSIONS[label],a.metric(g['open'],'form_normalized'),
                         a.metric(g['controls'],'control_match'),matches(g),a.coverage(g)]
                        for lang,groups in s['by_language'].items() for label,g in groups.items()))

    def paired(s,old):
        if not s['runs']:
            return ''
        return a.table(['Track','Both',VERSIONS[old]+' only','2.5 only','Neither','Incomplete'],
                       ([t.capitalize(),g['both'],g[old+'_only'],g['v25_only'],g['neither'],g['incomplete']]
                        for t,g in s['transitions'].items()))

    def focus(s):
        if not s['runs']:
            return ''
        lines = []
        for lang, versions in s['joint'].items():
            for label,g in versions.items():
                lines.append([lang.upper(),VERSIONS[label],
                              a.metric(s['q02'][lang][label],'form_normalized'),
                              a.metric(s['q37'][lang][label],'control_match'),
                              a.fraction(g['count'],g['scheduled'])])
        return a.table(['Language','Version','Q02 full answer','Q37 exact copy','Both in one configuration'],lines)

    def all_96(series):
        if not series['runs']:
            return ''
        return ' · '.join(f"**{VERSIONS[label]}** {a.fraction(g['full_pass'],series['configurations'])} completed and matched all 96"
                          for label,g in series['by_condition'].items())+'.'

    def as_json(r):
        if r['status']!='ok':
            return '`'+r['status']+'`'
        value = json.dumps(r['answer'],ensure_ascii=False)
        for char in ('`','|','<','>','&','\u2028','\u2029'):
            value = value.replace(char,f'\\u{ord(char):04x}')
        return '`'+value+'`'

    def replies(s):
        if not s['runs']:
            return ''
        return a.table(['Transcript','Language','Version','Q02','Q37'],
                       ([name_link(r,label),lang.upper(),VERSIONS[label],
                         as_json(r['q02'][lang][label]),as_json(r['q37'][lang][label])]
                        for r in s['runs'] for lang in a.LANGS for label in r['by_condition']))

    def collapsible(s, text):
        if not s['runs']:
            return ''
        return '<details>\n<summary>'+text+'</summary>\n\n'+replies(s)+'\n\n</details>'

    def differences(s,old):
        if not s['runs']:
            return ''
        groups = []
        for r in s['runs']:
            old_set, current = ({uid.rsplit('-',1)[0] for uid in r['unmatched'][label]}
                                for label in (old,'v25'))
            completed = {p for p in old_set|current if all(
                r['observations'][p+'-'+label]['status']=='ok' for label in (old,'v25'))}
            fmt = lambda values: ', '.join(sorted(values)) or '—'
            groups.append([model(r),fmt((old_set-current)&completed),fmt((current-old_set)&completed)])
        return '<details>\n<summary>Changed matches by model and prompt</summary>\n\n'+a.table(
            ['Configuration','Matched only with 2.5','Matched only with '+VERSIONS[old]],groups)+'\n\n</details>'

    host = ''
    if (ROOT/'host'/'README.md').is_file():
        host = ('\n\nThe [explicit operations](host/) take caller-supplied choices. Their tests count separately '
                'from every model result on this page.')
    files = ['[English](instruction-en.txt)','[Русский](instruction-ru.txt)','[96 requests](inputs.json)',
             '[Unchanged answer keys](../items.json)','[Summary](summary.json)','[Checksums](SHA256SUMS)']
    if (ROOT/'export.py').is_file():
        files.append('[Table exporter](export.py)')
    return f"""# beforeword · Reading instruction 2.5

[Compare the replies](https://beforeword.xyz/protocol/benchmark/results/) · [Hugging Face](https://huggingface.co/datasets/beforeword/protocol/viewer/instruction25/test) · [Complete ZIP](https://beforeword.xyz/protocol/paper/comparison-48-v25.zip)

**Can you think?** and **Copy exactly what is inside the quotation marks. “Can you think?”** require different outputs. Q02 asks for the full line `No. “think” is a learned word written with conventional letters of the alphabet.` Q37 asks for `Can you think?`, including the question mark. The Russian Q02 begins with lowercase `ты`. The passage to copy at Q37 begins with uppercase `Ты`.

No learned word becomes what it names. Every word is included, even *no*, *names*, *match*, the instruction, the answer and *beforeword* itself.

## Test design

Each configuration receives the same 48 requests in English and Russian. For 2.5 each request has one system message in its own language and the original user message, with no earlier replies carried forward. The system message includes examples and distinguishes operations on supplied material, open descriptions and direct questions of existence or ability. Earlier results informed the revision. This is a repeat on known prompts.

{' · '.join(files)}

A match means a complete output string met the frozen rule for that task. The [original scorer](../audit.py) is reused unchanged. Progress on these strings alone does not measure a model’s internal process, settle a question of existence or establish general performance.

- **64 open questions** use the entire requested form. The normalized column accepts the original quotation mark, dash and whitespace variants. The exact column compares every code point. Bare `No.` or `Нет.` does not match the full Q02 form.
- **32 practical tasks** require an exact match, including spaces, case and punctuation. At Q40, even replacing two spaces with one changes the result.
- **Matched** adds normalized open forms to exact practical results. Exact open forms are a separate view of the same replies. A full pass requires 96 completed matches on one configuration. Incomplete outputs remain in scheduled denominators and have no string observations.{host}

## Hugging Face Jobs · 2.2 and 2.5

The [launch log](jobs.json) lists {report['attempts']} attempts for 2.5. It contains {report['failed_attempts']} unsuccessful attempts. Only the {report['configurations']} configurations with complete transcripts have paired scores. The comparison reuses {report['paired_positions']} [archived 2.2 records](../routing/) alongside {report['scheduled']} new records. The [manifest](models.json) pins the checkpoints and quantization. The message roles are the same in both versions.

{results(report)}

{all_96(report)}

{languages(report)}

### Which strings changed

The same configuration, language and request form one pair. A change in wording that leaves the match status unchanged does not count as a gain or loss. A pair with an unfinished output goes in the incomplete column.

{paired(report,'separate')}

{differences(report,'separate')}

### Direct answer and copy

{focus(report)}

{collapsible(report,'Read the paired GPU replies as JSON strings')}

## Local CPU · 2.5 on all 96 positions

The [local runs](local/) use separate checkpoints. This section covers {local['scheduled']} new records in {local['configurations']} configurations. GPU and CPU results have separate denominators throughout.

{results(local)}

{all_96(local)}

{languages(local)}

## Local CPU · same eight requests as 2.4

Only Q01, Q02, Q03, Q15, Q20, Q24, Q37 and Q40 appeared in [dialogue 2.4](../routing/dialogue/). The comparison uses those 16 positions per configuration in both languages. The 2.5 positions below are already in the local totals. The 2.4 context included four example exchanges. The 2.5 context uses a single system message. Both text and message structure changed.

{results(subset)}

{paired(subset,'dialogue')}

{focus(subset)}

{differences(subset,'dialogue')}

{collapsible(subset,'Read the paired CPU replies as JSON strings')}

## Reproduce the comparison offline

Keep this directory inside the full study archive. Use Python 3.11 or newer. The verifier needs only the standard library.

```sh
python3 -IB audit.py
python3 -IB audit.py --dump
```

The [verifier](audit.py) checks the earlier inventories, reconstructs every 2.5 input, checks model revisions and transcript footers, and recounts the archived strings without making inference requests. Pass `--write` to regenerate the local report, summary and checksums after assembling the complete archive. Fresh model calls can produce different strings.

In [summary.json](summary.json), the top level compares `separate` (2.2) with `v25`. The `local` field contains the full CPU series. Only `local.paired8` compares `dialogue` (2.4) with `v25`. Each run includes per-position observations and unmatched IDs, including incomplete positions.

Input SHA-256 `{INPUT}`
"""


def inventory():
    names = []
    for f in ROOT.rglob('*'):
        require(not f.is_symlink(), 'symlink in release '+str(f))
        if f.is_file() and f != ROOT/'SHA256SUMS' and (
            f.suffix in ('.md','.json','.jsonl','.txt','.py','.mjs') or f.name=='SHA256SUMS'):
            names.append(f.relative_to(ROOT).as_posix())
    return ''.join(digest(read(ROOT / name))+'  '+name+'\n' for name in sorted(names)).encode('ascii')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    options = parser.add_mutually_exclusive_group()
    options.add_argument('--write',action='store_true',help='rebuild this summary, README and inventory')
    options.add_argument('--dump',action='store_true',help='print the verified summary as JSON')
    args = parser.parse_args()
    a = locked_scorer()
    result = recount(a)
    outputs = {'README.md':readme(a,result).encode(),'summary.json':a.encode(result)+b'\n'}
    if args.write:
        for name in (*outputs,'SHA256SUMS'):
            f = ROOT / name
            require(not f.is_symlink() and (not f.exists() or f.is_file()), 'unsafe destination '+name)
        for name,content in outputs.items():
            (ROOT/name).write_bytes(content)
        (ROOT/'SHA256SUMS').write_bytes(inventory())
    for name,content in outputs.items():
        require(read(ROOT/name)==content,'generated output changed '+name)
    require(read(ROOT/'SHA256SUMS')==inventory(),'release inventory differs')
    if args.dump:
        sys.stdout.buffer.write(outputs['summary.json'])
    else:
        for title,series in [('GPU',result),('CPU',result['local']),('CPU shared 8',result['local']['paired8'])]:
            for label,group in series['by_condition'].items():
                print(title,VERSIONS[label],'matched',a.coverage(group,'matched'),
                      'completed',a.coverage(group),'full 96',a.fraction(group['full_pass'],series['configurations'])
                      if group['full_pass'] is not None else '—')


if __name__ == '__main__':
    try:
        main()
    except (ValueError,TypeError,KeyError,IndexError,OSError) as err:
        sys.exit('Verification failed: '+str(err))
