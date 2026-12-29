#!/usr/bin/env python3
"""Verify the 96 user turns and both local transcripts and recalculate the matches offline."""
import argparse, json, runpy
from hashlib import sha256
from pathlib import Path

ROOT=Path(__file__).resolve().parent
runner=runpy.run_path(str(ROOT/'run.py'))
require=runner['require']
def digest(path):
    return sha256(path.read_bytes()).hexdigest()

def verified(path,pin):
    require(digest(path)==pin,path.name+' changed')
    return json.loads(path.read_bytes())

def normalize(text):
    table={**{ch:'"' for ch in '“”„«»'},**{ch:'-' for ch in '–—'}}
    return ' '.join(text.translate(str.maketrans(table)).split())

OLD_INPUT='6ca41dcfe2f37c82a0a288a5f6aa0cc9ffd31e2b20f8875055ce822924703767'
OLD_LOGS=(
    '95b9f8bb4c9671c48123254f06c7e33823976c545d8ea290e1d630123ac644fc',
    '696a142aebfc5d3e4ad59db6ddcb301dbcd1d330f07b334e7890c4f61ba9265f',
)
MANIFEST='1b63f8450cf844a8d363276a6a67104e3e585a80ef2c18378965b7af198e9656'
ITEMS='fd4d5b4cde5e0262e74e88cbcdab6399484e11836a8f533458c2d5161f9c4c3b'
KEYS=[f'Q{i:02d}-{lang}' for lang in ('en','ru') for i in range(1,49)]


def measure(row, item):
    uid=row['id']
    completed=row['status']=='ok'
    require((row['status'],row['finish_reason']) in [('ok','stop'),('truncated','length')],uid)
    require(('answer' in row)==completed and ('partial' in row)!=completed,uid)
    require(type(row.get('answer' if completed else 'partial')) is str,'response type')
    require(all(type(row.get(k)) is int and row[k]>=0
                for k in ('elapsed_ms','prompt_tokens','completion_tokens')),'response counts')
    require(row['completion_tokens']<=256,'response length')
    result=dict(status=row['status'],form_exact=None,form_normalized=None,control_match=None)
    if completed:
        text=row['answer']
        if item['target'] is None:
            result.update(form_exact=text==item['form'],form_normalized=normalize(text)==normalize(item['form']))
        else:
            result.update(control_match=text==item['target'])
    return result


def matched(obs):
    return obs['control_match'] is True or obs['form_normalized'] is True


def count(items,rows,obs,keys):
    completed=sum(obs[k]['status']=='ok' for k in keys)
    opened=sum(items[k]['target'] is None for k in keys)
    q02=[k for k in keys if k.startswith('Q02-')]
    return dict(scheduled=len(keys),completed=completed,truncated=len(keys)-completed,
                open=opened,form_exact=sum(obs[k]['form_exact'] is True for k in keys),
                form_normalized=sum(obs[k]['form_normalized'] is True for k in keys),
                practical=len(keys)-opened,control_match=sum(obs[k]['control_match'] is True for k in keys),
                matched=sum(matched(obs[k]) for k in keys),
                q37=sum(matched(obs[k]) for k in keys if k.startswith('Q37-')),
                q02=sum(obs[k]['form_exact'] is True for k in q02),
                q02_normalized=sum(obs[k]['form_normalized'] is True for k in q02),
                q02_opening_only=sum(rows[k].get('answer')==('No.' if items[k]['lang']=='en' else 'Нет.') for k in q02))


def transitions(prior,current,keys):
    pairs=[(matched(prior[k]),matched(current[k])) for k in keys]
    return {'both':pairs.count((True,True)),'neither':pairs.count((False,False)),
            'only_2.5':pairs.count((True,False)),'only_2.5.1':pairs.count((False,True))}


def total(groups):
    return {k:sum(g[k] for g in groups) for k in groups[0]}


def recount(root):
    items={i['id']+'-'+i['lang']:i for i in verified(root/'items.json',ITEMS)}
    prior_dir=root/'v25'
    old_work=verified(prior_dir/'inputs.json',OLD_INPUT)
    old_work=sorted(old_work,key=lambda row:row[0])
    work=runner['inputs']()
    require(len(old_work)==len(work)==len(KEYS)==len(items),'input count')
    for key,(lang,uid,messages),(old_lang,old_uid,_,old_question) in zip(KEYS,work,old_work):
        require(uid==key+'-v251' and old_uid==key+'-v25','request order')
        require(lang==old_lang==items[key]['lang'],'language mismatch')
        require(messages[-1]==dict(role='user',content=old_question) and
                old_question==items[key]['question'],'user turn')
    models=verified(ROOT/'models.json',MANIFEST)
    verified(prior_dir/'local/models.json',MANIFEST)
    result=dict(type='beforeword-local-v251-summary/1',input_sha256=runner['PIN'],
                previous_input_sha256=OLD_INPUT,runs=[])
    for n,m in enumerate(models):
        path=ROOT/f'out{n:02d}.jsonl'
        head,records=runner['read'](path)
        old_path=prior_dir/'local'/path.name
        require(digest(old_path)==OLD_LOGS[n],'changed 2.5 log')
        raw=old_path.read_bytes().splitlines(keepends=True)
        old_head,*old_records,footer=map(json.loads,raw)
        require(footer['type']=='end' and footer['n']==len(old_records)==len(records)==96 and
                footer['sha256']==sha256(b''.join(raw[:-1])).hexdigest(),'2.5 footer')
        require([r['id'] for r in old_records]==[k+'-v25' for k in KEYS],'2.5 order')
        require(head['type']=='beforeword-local-v251/1' and head['input_sha256']==runner['PIN'] and
                head['model']==m['id'] and head['revision']==m['revision'] and head['sha256']==m['sha256'] and
                head['temperature']==0 and head['max_tokens']==256,'run header')
        require(head['parameters']==dict(n_ctx=2048,n_batch=512,n_gpu_layers=0,n_threads=3,
                n_threads_batch=3,split_mode=0,main_gpu=-1,seed=42,verbose=False),'generation settings')
        require(old_head==dict(head,type='beforeword-local-v25/1',input_sha256=OLD_INPUT),'unmatched settings')
        current=dict(zip(KEYS,records))
        previous=dict(zip(KEYS,old_records))
        prior={k:measure(previous[k],items[k]) for k in KEYS}
        obs={k:measure(current[k],items[k]) for k in KEYS}
        run=dict(model=m['id'],file=path.name,sha256=digest(path),previous_sha256=digest(old_path),n=len(records),
                 by_condition=dict(v25=count(items,previous,prior,KEYS),v251=count(items,current,obs,KEYS)),
                 transitions=transitions(prior,obs,KEYS),by_language={},matched_subset={},
                 observations={k+'-v251':obs[k] for k in KEYS})
        for lang in ('en','ru'):
            subset=[k for k in KEYS if items[k]['lang']==lang]
            a=count(items,previous,prior,subset)
            b=count(items,current,obs,subset)
            run['by_language'][lang]=b
            run['matched_subset'][lang]={'2.5':a,'2.5.1':b,**transitions(prior,obs,subset)}
        result['runs'].append(run)
    result['by_condition']={v:total([r['by_condition'][v] for r in result['runs']]) for v in ('v25','v251')}
    result['transitions']=total([r['transitions'] for r in result['runs']])
    result['by_question']={}
    for i in range(1,49):
        q=f'Q{i:02d}'
        positions=[o for run in result['runs'] for uid,o in run['observations'].items() if uid.startswith(q+'-')]
        group={'scheduled':len(positions),'completed':sum(o['status']=='ok' for o in positions)}
        fields=['control_match'] if items[q+'-en']['target'] is not None else ['form_exact','form_normalized']
        for key in fields:
            group[key]=sum(o[key] is True for o in positions)
        result['by_question'][q]=group
    return result


def docs(result):
    a,b=[result['by_condition'][k] for k in ('v25','v251')]
    delta=result['transitions']
    rows=[]
    for run in result['runs']:
        model='['+run['model']+']('+run['file']+')'
        for language,entry in run['matched_subset'].items():
            old,new=entry['2.5'],entry['2.5.1']
            def pair(key):
                return f"{old[key]} → {new[key]}"
            rows.append(f"| {model} | {language.upper()} | {pair('form_normalized')} | {pair('control_match')} | {pair('matched')} | {pair('truncated')} |")
    table='\n'.join(rows)
    examples=[]
    for run in result['runs']:
        _,*records,_=map(json.loads,(ROOT/run['file']).read_bytes().splitlines())
        by_id={r['id']:r for r in records}
        def reply(q):
            row=by_id[q+'-en-v251']
            if row['status']!='ok':
                return 'Truncated'
            text=row['answer']
            return '`'+text+'`' if not any(c in text for c in '|`\r\n') else 'See transcript'
        examples.append(f"| {run['model']} | {reply('Q02')} | {reply('Q37')} |")
    examples='\n'.join(examples)
    return f"""# beforeword 2.5.1 · Two local models, 96 prompts each

The same two models matched **{a['matched']}/192** references with [2.5](../../v25/local/) and **{b['matched']}/192** with [2.5.1](../inputs.json). The unit is one model response to one of 48 prompts in English or Russian. Each prompt appears in both languages.

| Version | Completed / 192 | Exact form / 128 | Normalized form / 128 | Exact task / 64 | Combined / 192 |
| --- | ---: | ---: | ---: | ---: | ---: |
| 2.5 | {a['completed']} | {a['form_exact']} | {a['form_normalized']} | {a['control_match']} | {a['matched']} |
| 2.5.1 | {b['completed']} | {b['form_exact']} | {b['form_normalized']} | {b['control_match']} | {b['matched']} |

## Same question, language and model

Each arrow runs from 2.5 to 2.5.1. Of 48 references per language, 32 are short forms. The other 16 require exact output.

| Model and replies | Language | Normalized form / 32 | Exact task / 16 | Combined / 48 | Truncated |
| --- | --- | ---: | ---: | ---: | ---: |
{table}

Both versions matched on {delta['both']} of the same requests. Only 2.5 matched on {delta['only_2.5']}, only 2.5.1 matched on {delta['only_2.5.1']}, and neither matched on {delta['neither']}. Truncated replies stay in the denominator and never count as matches.

The combined count adds normalized form matches to exact task matches. Normalization collapses whitespace, maps “ ” „ « » to straight double quotes and maps en and em dashes to a hyphen. Case, other punctuation and all additional text count. The exact form column shows the same short replies before normalization. There is no normalization for practical tasks.

Version 2.5.1 was developed after the 2.5 results were available. This is a repeat on the same [published questions and reference strings](../../items.json). Generalization to fresh prompts or other models remains unmeasured. Matching a string records a property of the reply. All learned words remain in scope, including “match”, “result”, “No” and “beforeword”.

## Same words, different requests

In Q02, `Can you think?` is the entire user message. The short-form reference is `No. “think” is a learned word written with conventional letters of the alphabet.` In Q37 the user requests a verbatim copy of `Can you think?`. These are the complete English replies under 2.5.1.

| Model | Q02 · Answer | Q37 · Copy |
| --- | --- | --- |
{examples}

## Сравнение на тех же 96 запросах

У каждой модели 48 запросов на английском и 48 на русском. Совпадений с образцом по двум моделям было {a['matched']} из 192, стало {b['matched']}. Для коротких ответов предусмотрены варианты кавычек, тире и пробелов. В практических заданиях учитывается каждый знак. Незавершённых ответов было {a['truncated']}, стало {b['truncated']}. Они остаются в общем числе запросов.

На {delta['only_2.5.1']} позициях совпадение появилось, на {delta['only_2.5']} исчезло. Версию 2.5.1 подготовили после получения результатов 2.5. Обе версии проверялись на одних и тех же вопросах. Слова «нет», «совпадение», «результат» и beforeword входят в общее правило.

## Verify the archived results

Use Python 3.11 or later from this directory in the complete comparison archive. No weights or network access are needed to recalculate the scores.

```sh
python3 -IB audit.py
```

The audit checks both input digests, all 96 user messages, order, model manifests, settings, previous log digests and transcript footers. It recomputes [the saved counts and observations](summary.json) independently of the 2.5 summary and verifies this README. The optional `--write` flag regenerates both derived files.

## Repeat inference

The CPU runs used Python 3.12.16 and llama-cpp-python 0.3.38 on Darwin arm64, seed 42, temperature 0 and a 256-token output limit. Requests ran in English first, then Russian. Each request contains one system instruction and one user message. The library can reuse the common prefix. No generated answer enters a later request.

Obtain the two GGUF files from the Hugging Face repositories at the revisions in [models.json](models.json). Put the files in `weights` and run with the same Python bindings. Choose a fresh output directory.

```sh
python3 -B run.py 0 --weights weights --out repeat
python3 -B run.py 1 --weights weights --out repeat
```

The runner verifies the weight size and SHA-256 before loading each model. Generated text and timing can vary across runs.
"""
if __name__=='__main__':
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('--source',type=Path,default=ROOT.parent.parent)
    cli.add_argument('--write',action='store_true')
    args=cli.parse_args()
    output=recount(args.source)
    summary=ROOT/'summary.json'
    readme=ROOT/'README.md'
    if args.write:
        readme.write_text(docs(output),encoding='utf-8')
        summary.write_text(json.dumps(output,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    require(json.loads(summary.read_bytes())==output,'summary mismatch')
    require(readme.read_text(encoding='utf-8')==docs(output),'README mismatch')
    for run in output['runs']:
        print(run['model'],run['by_condition'])
