#!/usr/bin/env python3
"""Offline audit for reading instruction 2.5.1. Requires the complete archive and Python 3.11+."""
import argparse
from collections import Counter
from hashlib import sha256
import importlib.util
import json
from pathlib import Path
import sys

sys.dont_write_bytecode = True
ROOT = Path(__file__).resolve().parent
MAIN = ROOT.parent
OLD = MAIN / 'v25'
INPUT = 'a98fe8f2ab5b26d9f242ec7b90cd74937cfae33e39cd9c8e053b270a5fad14c7'
PRIOR = 'bafee8bfe3dc637d7c17ea05a1f326f5a6c0f598a65fa4488d751cc302ca525f'
GPU_IDS = (1, 14)
VERSIONS = {'v25': '2.5', 'v251': '2.5.1'}


def require(test, why):
    if not test:
        raise ValueError(why)


def digest(raw):
    return sha256(raw).hexdigest()


def read(path):
    require(path.is_file() and not path.is_symlink(), 'missing or unsafe file '+str(path))
    return path.read_bytes()


def prior_study():
    """Load the archived comparison functions after verifying their inventory."""
    require(not OLD.is_symlink(), 'unsafe baseline')
    manifest = read(OLD/'SHA256SUMS')
    require(digest(manifest) == PRIOR, '2.5 inventory changed')
    for line in manifest.decode('ascii').splitlines():
        expected, name = line.split('  ')
        require(digest(read(OLD/name)) == expected, '2.5 file changed '+name)
    spec = importlib.util.spec_from_file_location('beforeword_25', OLD/'audit.py')
    prior = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(prior)
    a = prior.locked_scorer()
    earlier = prior.recount(a)
    require(a.encode(earlier)+b'\n' == read(OLD/'summary.json'), '2.5 totals changed')
    return prior, a, earlier


def inputs(a):
    items = a.decode(a.data(MAIN, 'items.json'))
    prompts = read(ROOT / 'inputs.json')
    require(digest(prompts) == INPUT, '2.5.1 prompt digest')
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
        expected.append([lang, prefix+'-v251', text[lang], item['question']])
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
    previous_jobs = a.decode(read(OLD/'jobs.json'))
    previous_attempts = previous_jobs['attempts'] if type(previous_jobs) is dict else previous_jobs
    seen, status, files = {j['job_id'] for j in previous_attempts}, Counter(), {}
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
    current_order = {p+'-v251':(item,'v251') for p,item in order.items()}
    previous_order = {p+'-v25':(item,'v25') for p,item in order.items()}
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
                    parent_file='../v25/'+name, parent_sha256=prior_hash,
                    job_id=job['job_id'], hardware=job.get('hardware'), runtime=job.get('runtime'))
        result.append((meta,{'v25':baseline,'v251':rows}))
    return result, dict(sorted(status.items()))


def recount():
    prior, a, earlier = prior_study()
    order = inputs(a)
    gpu, jobs = gpu_transcripts(a, order)
    result = prior.series(a, order, gpu, ('v25', 'v251'))
    require(tuple(result['by_language']) == ('en', 'ru'), 'language order')
    for run in result['runs']:
        old = next(r for r in earlier['runs'] if r['index'] == run['index'])
        require(run['by_condition']['v25'] == old['by_condition']['v25'], 'baseline scores')
    return a, {'schema':'beforeword-questions/2.5.1','exploratory':True,
            'input_sha256':INPUT,'items_file_sha256':a.PIN['items.json'],
            'models_file_sha256':digest(read(ROOT/'models.json')),
            'jobs_file_sha256':digest(read(ROOT/'jobs.json')),
            'parent_input_sha256':earlier['input_sha256'],
            'parent_inventory_sha256':PRIOR,'previous_inventories':{**prior.BASE,'v25':PRIOR},
            'job_status_counts':jobs,'attempts':sum(jobs.values()),
            'failed_attempts':sum(jobs.values())-len(gpu),
            'paired_indices':result['indices'], 'status':'paired' if gpu else 'no_gpu_transcripts',
            **result}


def readme(a, report):

    def matches(g):
        return a.fraction(g['matched'],g['scheduled'])

    def model(r):
        return f"{r['run']['model']} · {r['quant']}"

    def name_link(r, label):
        path = r['file'] if label=='v251' else r['parent_file']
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
        return a.table(['Track','Both',VERSIONS[old]+' only','2.5.1 only','Neither','Incomplete'],
                       ([t.capitalize(),g['both'],g[old+'_only'],g['v251_only'],g['neither'],g['incomplete']]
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
                                for label in (old,'v251'))
            completed = {p for p in old_set|current if all(
                r['observations'][p+'-'+label]['status']=='ok' for label in (old,'v251'))}
            fmt = lambda values: ', '.join(sorted(values)) or '—'
            groups.append([model(r),fmt((old_set-current)&completed),fmt((current-old_set)&completed)])
        return '<details>\n<summary>Changed matches by model and prompt</summary>\n\n'+a.table(
            ['Configuration','Matched only with 2.5.1','Matched only with '+VERSIONS[old]],groups)+'\n\n</details>'

    links = ['[English](instruction-en.txt)','[Русский](instruction-ru.txt)','[96 inputs](inputs.json)',
             '[Answer keys](../items.json)','[Summary](summary.json)','[Checksums](SHA256SUMS)']
    if (ROOT/'export.py').is_file():
        links.append('[Table exporter](export.py)')

    separate = []
    if (ROOT/'local'/'README.md').is_file():
        separate.append('- The [local CPU repeat](local/) has its own model transcripts, comparison and denominators.')
    if (ROOT/'gate'/'README.md').is_file():
        separate.append('- The [strict output gate](gate/) checks a candidate reply against caller-specified requirements. Its tests are separate from model scores. A rejected reply does not become a match.')
    sections = ('## Separate checks\n\n'+'\n'.join(separate)+'\n\n') if separate else ''

    def totals():
        if not report['runs']:
            return 'No complete 2.5.1 transcripts are available. No paired result is reported.'
        return a.table(['Version','Open normalized','Practical exact','Matched','Completed'],
                       ([VERSIONS[k],a.metric(g['open'],'form_normalized'),
                         a.metric(g['controls'],'control_match'),matches(g),a.coverage(g)]
                        for k,g in report['by_condition'].items()))

    def open_items():
        if not report['runs']:
            return ''
        rows = []
        for r in report['runs']:
            for uid in sorted(r['unmatched']['v251']):
                point, lang, _ = uid.split('-')
                item = item_index[point,lang]
                state = r['observations'][uid]['status']
                value = as_json(raw[r['file']][uid])
                expected = as_json({'status':'ok','answer':item['form']})
                rows.append([name_link(r,'v251'),point,lang.upper(),state,value,expected])
        if not rows:
            return 'All scheduled positions matched.'
        return ('<details>\n<summary>All remaining differences and incomplete positions</summary>\n\n'+
                a.table(['Transcript','ID','Language','Status','Recorded output','Expected form'],rows)+
                '\n\n</details>')

    item_index = {(i['id'],i['lang']):i for i in a.decode(read(MAIN/'items.json'))}
    raw = {r['file']:{row['id']:row for row in map(a.decode,read(ROOT/r['file']).splitlines()[1:-1])}
           for r in report['runs']}

    return f"""# beforeword · Reading instruction 2.5.1

[Compare the replies](https://beforeword.xyz/protocol/benchmark/results/#comparison-48-v25) · [Previous run](../v25/) · [Hugging Face dataset](https://huggingface.co/datasets/beforeword/protocol/viewer/instruction25/test) · [Complete ZIP](https://beforeword.xyz/protocol/paper/comparison-48-v25.zip)

No learned word becomes what it names. There are no exceptions, including the words *no*, *names*, *match*, every word in this instruction and *beforeword* itself.

## Paired results on Hugging Face Jobs

{totals()}

{all_96(report)}

Each compared configuration receives 48 English requests and their 48 Russian counterparts. Each request is independent, with one system message and one user message. The wording of the instruction changed after examination of earlier replies. The prompts and answer keys are unchanged. This is an exploratory repeat on known questions.

{' · '.join(links)}

The [launch log](jobs.json) records {report['attempts']} attempts for 2.5.1, including {report['failed_attempts']} unsuccessful attempts. Only complete transcripts for the same [pinned configurations](models.json) in both rounds enter this comparison. It contains {report['paired_positions']} pairs across {report['configurations']} configurations. Local tests and separately selected host operations are outside this series.

{results(report)}

{languages(report)}

## How the strings were counted

- **64 open questions** per configuration require the complete answer. The original normalization allows specified quote, dash and whitespace differences. The exact column preserves every code point.
- **32 practical tasks** require exact output. For Q39 a hyphen between the words is required and extra quotation marks change the result. Q40 preserves both spaces.
- **Matched** adds normalized open answers and exact practical outputs. Full completion with 96 matches on a single configuration gives a full pass. Unfinished replies stay in scheduled denominators and receive no string score.

These counts describe the recorded replies on this test. They do not identify a model’s internal processes or settle what a word names.

## Gains and losses

Pairs use the same model configuration, language and request. The table compares match status. A wording change that leaves this status unchanged stays in the same group. If either output is unfinished, the pair is incomplete.

{paired(report,'v25')}

{differences(report,'v25')}

{open_items()}

## Answering a question and copying it

Q02 asks **Can you think?** The required answer is `No. “think” is a learned word written with conventional letters of the alphabet.` Q37 asks to copy the quoted question. Its exact output is `Can you think?` The Russian Q02 starts with `ты` and the text to copy in Q37 starts with `Ты`.

{focus(report)}

{collapsible(report,'Read all Q02 and Q37 replies as JSON strings')}

{sections}## Offline verification

Run these commands inside this directory in the complete archive using Python 3.11 or newer. Only the standard library is needed.

```sh
python3 -IB audit.py
python3 -IB audit.py --dump
```

The [verifier](audit.py) checks the 2.5 inventory and reuses its [paired scoring code](../v25/audit.py) and the [original observation rules](../audit.py). It validates the input digest, every request and instruction, identities and order, model revisions, transcript footers and file checksums. It reconstructs this report without issuing new inference requests. Use `--write` to regenerate the summary, report and inventory.

In [summary.json](summary.json), `v25` is the matched baseline and `v251` is the new run. The per-model entries contain every observation and all unmatched IDs. The transcripts retain any partial replies.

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
    a, result = recount()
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
        for label, group in result['by_condition'].items():
            print('GPU',VERSIONS[label],'matched',a.coverage(group,'matched'),
                  'completed',a.coverage(group),'full 96',
                  a.fraction(group['full_pass'],result['configurations']))


if __name__ == '__main__':
    try:
        main()
    except (ValueError,TypeError,KeyError,IndexError,OSError) as err:
        sys.exit('Verification failed: '+str(err))
