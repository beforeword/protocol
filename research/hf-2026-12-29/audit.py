#!/usr/bin/env python3
"""Offline audit for the beforeword 2026-12-29 decision study. Python 3.11+.

No sibling code or model is executed. No network or third-party libraries.
Optional --root points at the extracted 2.0.0-rc.2 protocol release.
"""
from collections import Counter, defaultdict
from hashlib import sha256
from pathlib import Path
import argparse
import json
import re
import sys

HERE = Path(__file__).resolve().parent
COMMIT = '6226fcbe9bc41b48f0c35191c623f79cfd4f84b3'
MANIFEST = 'ed7ce9fd4e3ae4ba4bab6bfa8d4245fc1399c6efafb0197fa2fdf87787e51c07'
PROMPTS = '6d94162ee2a99ebeb79d5959dfaa4d5843b3468983ffc13ef8962f509a8b0153'
KEYS = '4752611ae8b97d94aab39b8d16c162fc4d8ebb6ef4fc0779f54f1fedc9b74713'
LOCALES = ('en ru es fr de pt-BR pt-PT ar hi id ja ko zh-Hans zh-Hant th '
           'cs el he it nl pl sv tr uk vi').split()
LABELS = ('E','C','U','other_string','incomplete')


def need(test, why):
    if not test:
        raise ValueError(why)


def unique(pairs):
    need(len(pairs) == len(dict(pairs)), 'duplicate object member')
    return dict(pairs)


def decode(raw):
    return json.loads(raw, object_pairs_hook=unique)


def encode(value):
    return json.dumps(value, separators=(',', ':'), ensure_ascii=False, allow_nan=False).encode()


def release_data(root):
    """Extract only decision keys and prompts. Source order is part of the test."""
    manifest = (root/'results/comparison/SHA256SUMS').read_bytes()
    need(sha256(manifest).hexdigest()==MANIFEST, 'comparison does not match release')
    digests = {p:h for h,p in (line.split('  ',1) for line in manifest.decode().splitlines())}

    def source(lang, kind):
        name = f'expanded/{kind}/{lang}.jsonl'
        raw = (root/'benchmark'/name).read_bytes()
        need(sha256(raw).hexdigest()==digests[name], 'modified release file ' + name)
        return list(map(decode,raw.splitlines()))

    items, answers = [], {}
    for lang in LOCALES:
        keys = {k['id']:k for k in source(lang,'keys')}
        for prompt in source(lang,'prompts'):
            uid = prompt['id']
            key = keys[uid]
            if 'pair' not in key or (lang!='en' and key['pair']!='P23'):
                continue
            need(sha256(prompt['prompt'].encode()).hexdigest()==key['prompt_sha256'], uid)
            items.append([lang,uid,prompt['prompt']])
            answers[uid] = {k:key[k] for k in ('lang','pair','side','label')}
    return items,answers


def inventory(folder):
    entries = (folder/'SHA256SUMS').read_text(encoding='ascii').splitlines()
    listed = set()
    for line in entries:
        digest, name = line.split('  ',1)
        need(bool(name=='control/SHA256SUMS' or re.fullmatch(r'[A-Za-z0-9_.-]+',name)) and name not in listed, 'inventory name')
        f = folder/name
        need(f.is_file() and not f.is_symlink(),name)
        need(sha256(f.read_bytes()).hexdigest()==digest, 'checksum failure '+name)
        listed.add(name)
    required = {'README.md','audit.py','aggregate.py','execute.py','test_offline.py',
                'harness.py','inputs.json','keys.json','models.json','summary.json'}
    required.update(f'out{i:02d}.jsonl' for i in range(12))
    required.update({'comparison.json','control/SHA256SUMS'})
    need(listed==required,'incomplete or unexpected release inventory')


def replies(path, model, items):
    raw = path.read_bytes()
    lines = raw.splitlines(keepends=True)
    need(len(lines)==110 and raw.endswith(b'\n'), 'truncated or extra rows '+path.name)
    header, *answers, footer = map(decode,lines)
    required = {'type':'beforeword-run/1','suite':'en+p23','commit':COMMIT,'model':model['id'],
                'revision':model['revision'],'input_sha256':PROMPTS,'n':108,'temperature':0,
                'max_tokens':64,'stream':False,'jobs':4}
    need(header==required,'header mismatch '+path.name)
    need(footer['type']=='end' and footer['n']==108, 'footer '+path.name)
    need(sha256(b''.join(lines[:-1])).hexdigest()==footer['sha256'],'row digest '+path.name)
    for a,(_,uid,_) in zip(answers,items):
        need(a['id']==uid, 'item order '+uid)
        state = a['status']
        need(state in {'ok','truncated','error','timeout','refusal','unsupported'},'status '+uid)
        if state=='ok':
            need(a['finish_reason']=='stop' and type(a['answer']) is str and 'partial' not in a,uid)
        else:
            need('answer' not in a, 'incomplete answer counted '+uid)
        if state=='truncated':
            need(a['finish_reason']=='length',uid)
    return header,answers,sha256(raw).hexdigest()


def counts(group):
    matrix = defaultdict(lambda:dict.fromkeys(LABELS,0))
    outcomes = defaultdict(list)
    states = Counter()
    for key,reply in group:
        states[reply['status']]+=1
        value = reply.get('answer')
        category = 'incomplete' if reply['status']!='ok' else value if value in LABELS[:3] else 'other_string'
        matrix[key['label']][category]+=1
        outcomes[key['lang'],key['pair']].append(key['label']==category)
    need(all(len(v)==2 for v in outcomes.values()),'unpaired position')
    return {'replies_by_key':matrix, 'statuses':states,
            'decisions':{'match':sum(matrix[s][s] for s in matrix),'n':len(group)},
            'pairs':{'match':sum(all(v) for v in outcomes.values()),'n':len(outcomes)}}


def recount(folder, root=None):
    items = decode((folder/'inputs.json').read_bytes())
    keys = decode((folder/'keys.json').read_bytes())
    need(sha256(encode(items)).hexdigest()==PROMPTS, 'input content')
    need(sha256(encode(keys)).hexdigest()==KEYS, 'answer key content')
    if root:
        need((items,keys)==release_data(root),'source release mismatch')
    need(len(keys)==len(items)==108,'number of prompts')
    need({p[1] for p in items}==set(keys),'prompt identifiers')
    need(Counter(v['label'] for v in keys.values() if v['lang']=='en')==dict.fromkeys('ECU',20),'English balance')
    models = decode((folder/'models.json').read_bytes())
    need(len({m['id'] for m in models})==len(models)==12,'model inventory')
    runs,states = [],Counter()
    for i,model in enumerate(models):
        name=f'out{i:02d}.jsonl'
        need(re.fullmatch('[0-9a-f]{40}',model['revision']),'revision '+name)
        need(re.fullmatch('[0-9a-f]{64}',model['sha256']),'weights hash '+name)
        need(model['url']=='https://huggingface.co/{repo}/resolve/{revision}/{file}'.format(**model),name)
        h,rows,digest = replies(folder/name,model,items)
        states.update(r['status'] for r in rows)
        en,paired,editions = [],[],defaultdict(dict)
        for r in rows:
            k = keys[r['id']]
            if k['lang']=='en':
                en.append((k,r))
            if k['pair']=='P23':
                paired.append((k,r))
                name = {'E':'stated','U':'checked'}[k['label']]
                editions[k['lang']][name] = {'key':k['label'],'id':r['id'],
                    'answer':r.get('answer'),'status':r['status']}
        need(len(en)==60 and len(paired)==50 and list(editions)==LOCALES,'scope')
        need(all(set(e)=={'stated','checked'} for e in editions.values()),'P23 coverage')
        runs.append({'run':h,'transcript_sha256':digest,
                     'reported_models':Counter(r['reported_model'] for r in rows if r.get('reported_model') is not None),
                     'full_decision_editions':{'en':counts(en)},
                     'P23':dict(counts(paired),editions=editions)})
    summary = decode((folder/'summary.json').read_bytes())
    expected = {'release':'2.0.0-rc.2','runs':runs}
    need(summary==expected, 'recomputed counts or individual answers differ from summary.json')
    return runs,states


def table_row(i, model, run):
    en,p = run['full_decision_editions']['en'],run['P23']
    def values(key):
        return ' / '.join(str(p['replies_by_key'][key][name]) for name in LABELS)
    return (f'| [{model["id"]}](out{i:02d}.jsonl) | {en["decisions"]["match"]}/60 | '
            f'{en["pairs"]["match"]}/30 | {values("E")} | {values("U")} | {p["pairs"]["match"]}/25 |')


def english_row(i, model, run):
    en=run['full_decision_editions']['en']
    match=en['decisions']['match']
    incomplete=60-en['statuses'].get('ok',0)
    other=sum(dist['other_string'] for dist in en['replies_by_key'].values())
    wrong=60-match-incomplete-other
    need(wrong>=0, 'English breakdown')
    return (f'| [{model["id"]}](out{i:02d}.jsonl) | {match} | {wrong} | {other} | {incomplete} |')



def paired_counts(folder):
    """Only the grammar differs in the recorded request headers."""
    control=folder/'control'
    for name in ('inputs.json','keys.json','models.json','execute.py'):
        need((folder/name).read_bytes()==(control/name).read_bytes(), 'series mismatch '+name)
    models=decode((folder/'models.json').read_bytes())
    keys=decode((folder/'keys.json').read_bytes())
    items=decode((folder/'inputs.json').read_bytes())
    def classify(values, target):
        complete=all(v['status']=='ok' for v in values)
        valid=complete and all(v['answer'] in ('E','C','U') for v in values)
        return {'completed':complete,'labels':valid,
                'match':valid and [v['answer'] for v in values]==list(target)}
    def comparisons(pairs):
        rows=list(pairs)
        a,b=zip(*rows)
        kind=lambda group:{k:sum(r[k] for r in group) for k in ('completed','labels','match')}
        return {'n':len(rows), 'ordinary':kind(a), 'grammar':kind(b),
                'match_both':sum(x['match'] and y['match'] for x,y in rows),
                'ordinary_only':sum(x['match'] and not y['match'] for x,y in rows),
                'grammar_only':sum(y['match'] and not x['match'] for x,y in rows),
                'neither':sum(not x['match'] and not y['match'] for x,y in rows)}
    def row_counts(name,pairs):
        result=comparisons(pairs)
        if name=='all_positions':
            # Overall completion and format only. Keep task outcomes separate.
            return {'n':result['n'],**{series:{k:result[series][k] for k in ('completed','labels')}
                                      for series in ('ordinary','grammar')}}
        return result
    outputs=[]
    total=defaultdict(list)
    for i,model in enumerate(models):
        path=f'out{i:02d}.jsonl'
        h,*a,footer=map(decode,(folder/path).read_bytes().splitlines())
        k,*b,ending=map(decode,(control/path).read_bytes().splitlines())
        need(k==dict(h,grammar='root ::= [ECU]'), 'mismatched headers '+path)
        need([x['id'] for x in a]==[x['id'] for x in b]==[x[1] for x in items], 'order '+path)
        result=defaultdict(list)
        for series in (a,b):
            english=defaultdict(list)
            p23=defaultdict(dict)
            group=defaultdict(list)
            for r in series:
                key=keys[r['id']]
                if key['lang']=='en':
                    english[key['pair']].append((r,key['label']))
                    group['english_decisions'].append(classify([r],[key['label']]))
                if key['pair']=='P23':
                    p23[key['lang']][key['label']]=r
                group['all_positions'].append(classify([r],[key['label']]))
            for pair in english.values():
                group['english_pairs'].append(classify(*zip(*pair)))
            for pair in p23.values():
                group['P23_pairs'].append(classify([pair['E'],pair['U']],['E','U']))
            for name,values in group.items():
                result[name].append(values)
        row={'model':model['id']}
        for name,lists in result.items():
            pairs=list(zip(*lists,strict=True))
            row[name]=row_counts(name,pairs)
            total[name]+=pairs
        outputs.append(row)
    return {'grammar':'root ::= [ECU]', 'models':outputs,
            'pooled_counts':{k:row_counts(k,rows) for k,rows in total.items()}}


def paired_line(i,report):
    def cell(name,field):
        t=report[name]
        return f"{t['ordinary'][field]} → {t['grammar'][field]}"
    return (f"| [{report['model']}](out{i:02d}.jsonl) · [control](control/out{i:02d}.jsonl) | "
            f"{cell('english_decisions','match')} | {cell('english_pairs','match')} | "
            f"{cell('P23_pairs','labels')} | {cell('P23_pairs','match')} |")


def audit_control(root, lines):
    import subprocess
    cmd=[sys.executable,'-I','-B',str(HERE/'control/audit.py')]
    if root:
        cmd+=['--root',str(root.resolve())]
    need(subprocess.run(cmd).returncode==0,'control series')
    results=paired_counts(HERE)
    need(decode((HERE/'comparison.json').read_bytes())==results,'paired totals')
    for i,row in enumerate(results['models']):
        need(lines.count(paired_line(i,row))==1,'contrast row '+str(i))
    print('Verified the same inputs, revisions, ordered IDs, 12 comparison rows and paired counts.')


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument('--root',type=Path,help='Unpacked beforeword 2.0.0-rc.2 protocol directory')
    args=cli.parse_args()
    inventory(HERE)
    reports,states=recount(HERE,args.root)
    models=decode((HERE/'models.json').read_bytes())
    lines=(HERE/'README.md').read_text('utf-8').splitlines()
    for i,(model,run) in enumerate(zip(models,reports)):
        need(lines.count(table_row(i,model,run))==1, 'README row '+str(i))
        need(lines.count(english_row(i,model,run))==1, 'English table row '+str(i))
    print('Grammar control',flush=True)
    audit_control(args.root,lines)
    print('Ordinary decoding',flush=True)
    print('Verified 12 configurations, 108 prompts, 1,296 scheduled replies and 24 table rows.')
    print('Completion statuses:',json.dumps(states,sort_keys=True))
    if args.root:
        print('All prompt strings, IDs and keys match the pinned release.')


if __name__=='__main__':
    try:
        main()
    except (OSError,ValueError,KeyError,IndexError,TypeError) as exc:
        sys.exit('Audit failed: '+str(exc))
