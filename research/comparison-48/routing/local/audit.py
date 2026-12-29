#!/usr/bin/env python3
"""Verify local messages against both archived input bundles and recount results offline."""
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

def recount(root,routing):
    items=verified(root/'items.json','fd4d5b4cde5e0262e74e88cbcdab6399484e11836a8f533458c2d5161f9c4c3b')
    items={i['id']+'-'+i['lang']:i for i in items}
    earlier=verified(root/'followup/inputs.json','8e1b68ed938b7a58efde8e0233e8ee6191a68ca498bc105b7df6f0c2f32b0b9c')
    later=verified(routing,'ff68dd34fe0dd0cff74f01bbeebe3e3c5059fd7fc48672c3edd4382d4bba478b')
    messages={uid:(lg,[dict(role='user',content=p)]) for lg,uid,p in earlier}
    messages.update({uid:(lg,[dict(role='system',content=s),dict(role='user',content=p)])
                     for lg,uid,s,p in later})
    source=runner['inputs']()
    require(len(messages)==len(source)==192,'message count')
    for lg,uid,turns in source:
        require((lg,turns)==messages.pop(uid),'message mismatch '+uid)
    models=verified(ROOT/'models.json','1b63f8450cf844a8d363276a6a67104e3e585a80ef2c18378965b7af198e9656')
    result={'type':'beforeword-local-summary/1','input_sha256':runner['PIN'],'runs':[]}
    for n,m in enumerate(models):
        path=ROOT/f'out{n:02d}.jsonl'
        head,records=runner['read'](path)
        require(len(records) in (8,192),'incomplete log')
        require(head['type']=='beforeword-local/1' and head['model']==m['id'] and
          head['revision']==m['revision'] and head['sha256']==m['sha256'] and head['temperature']==0 and
          head['max_tokens']==256 and head['input_sha256']==runner['PIN'],'run header')
        run=dict(model=m['id'],file=path.name,sha256=digest(path),n=len(records),by_condition={},observations={})
        for r in records:
            uid=r['id']
            key,condition=uid.rsplit('-',1)
            item=items[key]
            counts=run['by_condition'].setdefault(condition,dict(scheduled=0,completed=0,truncated=0,
              open=0,form_exact=0,form_normalized=0,practical=0,control_match=0,q37=0,q02=0,q02_normalized=0))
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
            run['observations'][uid]=dict(status=r['status'],**metrics)
        result['runs'].append(run)
    return result

if __name__=='__main__':
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('--source',type=Path,default=ROOT.parent.parent)
    cli.add_argument('--routing',type=Path,default=ROOT.parent/'inputs.json')
    cli.add_argument('--write',action='store_true')
    args=cli.parse_args()
    output=recount(args.source,args.routing)
    summary=ROOT/'summary.json'
    if args.write:
        summary.write_text(json.dumps(output,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    require(json.loads(summary.read_bytes())==output,'summary mismatch')
    for run in output['runs']:
        print(run['model'],run['by_condition'])
