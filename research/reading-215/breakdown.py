"""Descriptive counts for specified, related form groups. No inference or scoring beyond equality."""
import argparse,json
from pathlib import Path
from collections import Counter
ROOT=Path(__file__).resolve().parent
def read(path):return json.loads(path.read_bytes())
def breakdown(data):
 lines=read(data/'lines.json')
 groups=read(data/'groups.json')
 if len(lines)!=10000 or len(groups)!=10000:raise ValueError('bad row count')
 ix={'outside_period':[7,8,9,10],'inside_period':[11],'no_period':[12],'space':[32,33,34,35],'double_period':[49]}
 # Exact strings for the pairs below are reproduced and checked independently of this summary.
 results={}
 for m in range(7):
    results[m]={}
    for arm in ['base','instruction','examples','both']:
        replies=read(data/(str(m)+'.'+arm+'.json'))
        form={}
        for k,ids in ix.items():
            c=Counter()
            for (_,s),(_,idx),(state,r) in zip(lines,groups,replies,strict=True):
                if idx not in ids:continue
                c['assigned']+=1
                if state!='stop':c['ungraded']+=1;continue
                c['compared']+=1
                if s==r:c['same']+=1;continue
                c['different']+=1
                if k=='outside_period' and r==s[:-1]:c['last_period_dropped']+=1
                if k=='no_period' and r==s+'.':c['last_period_added']+=1
            if c['assigned']!=200*len(ids):raise ValueError(k)
            form[k]={key:c[key] for key in ['assigned','compared','ungraded','same','different']+(['last_period_dropped']if k=='outside_period' else ['last_period_added'] if k=='no_period'else [])}
        results[m][arm]=form
 return {'basis':'Unicode, descriptive form groups chosen after the lock, overlapping stems','form_ids':ix,'counts':results}
if __name__=='__main__':
 p=argparse.ArgumentParser()
 p.add_argument('--data',type=Path,default=ROOT/'data')
 args=p.parse_args()
 print(json.dumps(breakdown(args.data),separators=(',',':')))
