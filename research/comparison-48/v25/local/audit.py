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

DIALOGUE=[
    "25acdb6162155da799e35a2f4b9ad1f8d6eaae8d1ceb6093cc58f663e8ac1cd1",
    "492a6e61e98404b5f32be5e8eed8899563c2e60d203ef6545808d89412d0bc77"
]
def paired(root, run, head, records, index, items):
    """Compare the same eight tasks for the same pinned model and language."""
    folder=root/'routing'/'dialogue'
    path=folder/run['file']
    require(digest(path)==DIALOGUE[index], 'changed dialogue log')
    old,*previous,footer=map(json.loads,path.read_bytes().splitlines())
    require(len(previous)==footer['n']==16,'previous size')
    for key in ('model','revision','sha256','temperature','max_tokens','python','system','machine',
                'llama_cpp_python','parameters','template_sha256','chat_format'):
        require(head[key]==old[key], 'unmatched generation setting '+key)
    prior={r['id'].removesuffix('-dialogue'):r for r in previous}
    current={r['id'].removesuffix('-v25'):r for r in records}
    expected={f'{q}-{l}' for q in ('Q01','Q02','Q03','Q15','Q20','Q24','Q37','Q40') for l in ('en','ru')}
    require(prior.keys()==expected and expected<=current.keys(),'dialogue keys')
    def match(uid,record):
        if record['status']!='ok':
            return False
        item=items[uid]
        text=record['answer']
        if item['target'] is not None:
            return text==item['target']
        return normalize(text)==normalize(item['form'])
    def scores(rows,keys):
        opened=[k for k in keys if items[k]['target'] is None]
        checks=[k for k in keys if items[k]['target'] is not None]
        return dict(open=len(opened),form_normalized=sum(match(k,rows[k])for k in opened),
                    practical=len(checks),control_match=sum(match(k,rows[k])for k in checks),
                    completed=sum(rows[k]['status']=='ok'for k in keys))
    run['dialogue_sha256']=DIALOGUE[index]
    run['by_language']={}
    run['matched_subset']={}
    for l in ('en','ru'):
        subset=sorted(k for k in prior if k.endswith('-'+l))
        all_keys=sorted(k for k in current if k.endswith('-'+l))
        require(len(subset)==8 and len(all_keys)==48,'language size')
        run['by_language'][l]=scores(current,all_keys)
        both=[(match(k,prior[k]),match(k,current[k]))for k in subset]
        run['matched_subset'][l]={'2.4':scores(prior,subset),'2.5':scores(current,subset),
                                 'both':both.count((True,True)),'neither':both.count((False,False)),
                                 'only_2.4':both.count((True,False)),'only_2.5':both.count((False,True))}
    return run


def recount(root):
    items=verified(root/'items.json','fd4d5b4cde5e0262e74e88cbcdab6399484e11836a8f533458c2d5161f9c4c3b')
    items={i['id']+'-'+i['lang']:i for i in items}
    work=runner['inputs']()
    for lang,uid,messages in work:
        key,condition=uid.rsplit('-',1)
        require(condition=='v25' and items[key]['lang']==lang,'ID or language')
        require(messages[-1]==dict(role='user',content=items[key]['question']),'user turn')
    models=verified(ROOT/'models.json','1b63f8450cf844a8d363276a6a67104e3e585a80ef2c18378965b7af198e9656')
    result={'type':'beforeword-local-v25-summary/1','input_sha256':runner['PIN'],'runs':[]}
    for n,m in enumerate(models):
        path=ROOT/f'out{n:02d}.jsonl'
        head,records=runner['read'](path)
        require(len(records)==96,'incomplete log')
        require(head['type']=='beforeword-local-v25/1' and head['model']==m['id'] and
          head['revision']==m['revision'] and head['sha256']==m['sha256'] and head['temperature']==0 and
          head['max_tokens']==256 and head['input_sha256']==runner['PIN'],'run header')
        require(head['parameters']==dict(n_ctx=2048,n_batch=512,n_gpu_layers=0,n_threads=3,
          n_threads_batch=3,split_mode=0,main_gpu=-1,seed=42,verbose=False),'generation settings')
        run=dict(model=m['id'],file=path.name,sha256=digest(path),n=len(records),by_condition={},observations={})
        for r in records:
            uid=r['id']
            key,condition=uid.rsplit('-',1)
            item=items[key]
            counts=run['by_condition'].setdefault(condition,dict(scheduled=0,completed=0,truncated=0,
              open=0,form_exact=0,form_normalized=0,practical=0,control_match=0,q37=0,q02=0,q02_normalized=0,q02_opening_only=0))
            completed=r['status']=='ok'
            require((r['status'],r['finish_reason']) in [('ok','stop'),('truncated','length')],uid)
            require(('answer' in r)==completed and ('partial' in r)!=completed,uid)
            require(type(r.get('answer' if completed else 'partial')) is str,'response type')
            require(all(type(r.get(k)) is int and r[k]>=0 for k in ('elapsed_ms','prompt_tokens','completion_tokens')),'response counts')
            require(r['completion_tokens']<=256,'response length')
            text=r.get('answer')
            counts['scheduled']+=1
            counts['completed']+=completed
            counts['truncated']+=not completed
            is_open=item['target'] is None
            counts['open' if is_open else 'practical']+=1
            metrics={'form_exact':None,'form_normalized':None,'control_match':None}
            if completed:
                if is_open:
                    metrics.update(form_exact=text==item['form'],
                                   form_normalized=normalize(text)==normalize(item['form']))
                else:
                    metrics['control_match']=text==item['target']
                for k,v in metrics.items():
                    counts[k]+=v is True
                if item['id']=='Q37':counts['q37']+=metrics['control_match']
                if item['id']=='Q02':
                    counts['q02']+=metrics['form_exact']
                    counts['q02_normalized']+=metrics['form_normalized']
                    counts['q02_opening_only']+=(text==('Нет.' if item['lang']=='ru' else 'No.'))
            run['observations'][uid]=dict(status=r['status'],**metrics)
        result['runs'].append(paired(root,run,head,records,n,items))
    result['by_question']={}
    for q in [f'Q{i:02d}' for i in range(1,49)]:
        positions=[o for run in result['runs'] for uid,o in run['observations'].items() if uid.startswith(q+'-')]
        group={'scheduled':len(positions),'completed':sum(o['status']=='ok' for o in positions)}
        fields=['control_match'] if items[q+'-en']['target'] is not None else ['form_exact','form_normalized']
        for key in fields:
            group[key]=sum(o[key] is True for o in positions)
        result['by_question'][q]=group
    return result

def docs(result):
    rows=[]
    paired=[]
    for r in result['runs']:
        model='['+r['model']+']('+r['file']+')'
        for lang,entry in r['by_language'].items():
            def rate(row):
                return f"{row['form_normalized']}/{row['open']}",f"{row['control_match']}/{row['practical']}"
            a,b=rate(entry)
            rows.append(f"| {model} | {lang.upper()} | {a} | {b} | {entry['completed']}/48 |")
            pair=r['matched_subset'][lang]
            c,d=rate(pair['2.4'])
            e,f=rate(pair['2.5'])
            paired.append(f"| {model} | {lang.upper()} | {c} | {e} | {d} | {f} |")
    full='\n'.join(rows)
    shared='\n'.join(paired)
    return f"""# beforeword · 2.5 · Local CPU runs

[96 messages](../inputs.json) · [Targets](../../items.json) · [Weight revisions](models.json) · [Counts by question](summary.json) · [Audit](audit.py)

## Full set · 96 requests per model

Each pinned Q4_K_M model received all 48 prompts in English and all 48 in Russian. One request contains the 2.5 system instruction and the original user message. There are no assistant examples in the message history. The two local models are reported separately from GPU runs.

| Model | Language | Short form | Exact task | Completed |
| --- | --- | ---: | ---: | ---: |
{full}

The short form permits the same quotation mark, dash and whitespace variants as in the [original comparison](../../audit.py). The exact tasks preserve every character. All scheduled positions count. Only completed replies can match. Every word is included, even “match”, “word”, “names” and “beforeword”.

## Same eight tasks as 2.4

[Version 2.4](../../routing/dialogue/) used four demonstration exchanges. The following comparison pairs each saved 2.4 reply with its corresponding 2.5 reply for the same weights, runtime, prompt and language. The demonstrations, instruction and order of prompts changed. Their effects cannot be separated here.

| Model | Language | Form 2.4 | Form 2.5 | Task 2.4 | Task 2.5 |
| --- | --- | ---: | ---: | ---: | ---: |
{shared}

Q01, Q02, Q03, Q15 and Q20 are short forms. Q24, Q37 and Q40 are exact tasks. The 2.5 entries are a subset of the full table above. No extra generations were needed for these rows.

## Проверка на двух локальных моделях

В первой таблице у каждой модели 48 запросов на английском и 48 на русском. Для короткой формы учитываются предусмотренные варианты кавычек, тире и пробелов. В практических заданиях сравнивается каждый знак. Незавершённые ответы остаются в общем числе запросов.

Во второй таблице с версией 2.4 сопоставлены только восемь общих заданий на каждом языке. Веса, параметры и исходные вопросы совпадают. Изменились текст инструкции, наличие примеров в истории диалога и порядок заданий. Вклад каждого изменения по отдельности здесь не измерялся. Слова «совпадает», «результат» и beforeword тоже включены.

## Verify saved replies offline

Use Python 3.11 or later from this directory inside the complete comparison archive.

```sh
python3 -IB audit.py
```

The check binds the input file to its SHA-256, verifies the user turns against the original prompts and checks the pinned manifests, generation settings, order, raw transcript footers and 2.4 log digests. It then compares the recalculated counts with the saved summary. The optional `--write` flag regenerates this summary and README locally.

## Run inference again

The recorded CPU runs used Python 3.12.16 and llama-cpp-python 0.3.38 on Darwin arm64, temperature 0, seed 42 and up to 256 generated tokens. The prompts run in English first, then Russian, in the original order within each language. The inference library can reuse the common prefix. No preceding generated reply is appended to the next request.

Obtain the exact public GGUF files listed in `models.json` from their respective Hugging Face repositories at the listed revisions. Put both files in `weights`. With the same Python bindings available, write to a fresh output directory.

```sh
python3 -B run.py 0 --weights weights --out repeat
python3 -B run.py 1 --weights weights --out repeat
```

The runner verifies the size and SHA-256 of each selected weight file before loading it. The recorded wall times include generation and prompt processing. Timing and generated strings can vary on another run.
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
