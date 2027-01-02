"""Recalculate all public mask tables. All input positions stay in the counts."""
import json, sys
from pathlib import Path
from pack import compare
from line_id import line_id

def check(root, second=False):
    result={}
    for name in ['original','fresh']:
        p=root/name
        lines=json.loads((p/'lines.json').read_bytes())
        if len(lines)!=10000:raise ValueError("row count")
        data=result[name]={}
        for model in range(6 if name=='original' else 1):
            arms=['base','v213']
            if name=='original':arms+=['v214']
            if model in [0,1,2,4]:arms+=['v2141']
            label=str(model)
            entry=data[label]={key:{} for key in ('all','ru','en')}
            for arm in arms:
                pairs=json.loads((p/(label+'.'+arm+'.json')).read_bytes())
                if len(pairs)!=len(lines):raise ValueError("reply count")
                marks={'ru':[],'en':[],'all':[]}
                for (lang,source),(status,reply) in zip(lines,pairs):
                    if status=='stop':
                        value=compare(source,reply)
                        if second:
                            a,b=line_id(source),line_id(reply)
                            other=None if a is None or b is None else int(a==b)
                            if other!=value:raise ValueError("rasterization disagreement")
                    else:
                        if status not in ['length','error','missing','withheld'] or reply!=None:raise ValueError("format")
                        value=None
                    marks[lang].append(value)
                    marks['all'].append(value)
                for group,ls in marks.items():
                    entry[group][arm]=dict(same=ls.count(1),different=ls.count(0),ungraded=ls.count(None))
    return result
if __name__=='__main__':
    if len(sys.argv) not in (2,3) or (len(sys.argv)==3 and sys.argv[2]!='--crosscheck'):
        sys.exit('published.py data [--crosscheck]')
    print(json.dumps(check(Path(sys.argv[1]),len(sys.argv)==3),sort_keys=True,separators=(',',':')))
