#!/usr/bin/env python3
"""Check the sixteen dialogue requests and both local transcripts without inference."""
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

def recount(root):
    items=verified(root/'items.json','fd4d5b4cde5e0262e74e88cbcdab6399484e11836a8f533458c2d5161f9c4c3b')
    items={i['id']+'-'+i['lang']:i for i in items}
    work=runner['inputs']()
    examples=verified(ROOT/'examples.json','260c83fa9a06e92b0d869f0a488a07b364bf2054d32a060831b111fc3335a5dc')
    expected=[]
    for lang in ('en','ru'):
        system=(ROOT/f'instruction-{lang}.txt').read_text(encoding='utf-8').strip()
        prefix=[dict(role='system',content=system)]
        require(len(examples[lang])==4,'example count')
        for user,reply in examples[lang]:
            prefix.extend([dict(role='user',content=user),dict(role='assistant',content=reply)])
        for q in ('Q02','Q37','Q01','Q03','Q15','Q20','Q24','Q40'):
            prompt=items[f'{q}-{lang}']['question']
            expected.append([lang,f'{q}-{lang}-dialogue',prefix+[dict(role='user',content=prompt)]])
    require(work==expected,'message mismatch')
    models=verified(ROOT/'models.json','1b63f8450cf844a8d363276a6a67104e3e585a80ef2c18378965b7af198e9656')
    result={'type':'beforeword-local-dialogue-summary/1','input_sha256':runner['PIN'],'runs':[]}
    for n,m in enumerate(models):
        path=ROOT/f'out{n:02d}.jsonl'
        head,records=runner['read'](path)
        require(len(records)==16,'incomplete log')
        require(head['type']=='beforeword-local-dialogue/1' and head['model']==m['id'] and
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
        result['runs'].append(run)
    result['by_question']={}
    for q in ('Q02','Q37','Q01','Q03','Q15','Q20','Q24','Q40'):
        positions=[o for run in result['runs'] for uid,o in run['observations'].items() if uid.startswith(q+'-')]
        group={'scheduled':len(positions),'completed':sum(o['status']=='ok' for o in positions)}
        fields=['control_match'] if items[q+'-en']['target'] is not None else ['form_exact','form_normalized']
        for key in fields:
            group[key]=sum(o[key] is True for o in positions)
        result['by_question'][q]=group
    return result

if __name__=='__main__':
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('--source',type=Path,default=ROOT.parent.parent)
    cli.add_argument('--write',action='store_true')
    args=cli.parse_args()
    output=recount(args.source)
    summary=ROOT/'summary.json'
    if args.write:
        summary.write_text(json.dumps(output,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    require(json.loads(summary.read_bytes())==output,'summary mismatch')
    for run in output['runs']:
        print(run['model'],run['by_condition'])
