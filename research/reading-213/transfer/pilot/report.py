"""Kirill Shebetov · beforeword.xyz · two historical development runs only."""
from collections import defaultdict
from pathlib import Path as P
import sys
folder=P(__file__).resolve().parent
study=folder.parent
sys.path.insert(0,str(study))
import decode,double

def sample(previous):
    assert decode.sha(previous.read_bytes())==decode.load(study/'lock.json')['historical']
    clusters=defaultdict(set)
    rows=[]
    for r in decode.load(previous)['rows']:
        if r['kind']!='read':continue
        selected=clusters[r['lang'],r['family']]
        if len(selected)<5 or r['cluster'] in selected:
            selected.add(r['cluster'])
            rows.append(r)
    assert len(rows)==600
    return rows

def report(previous):
    subjects=sample(previous)
    by_text={r['text']:r['id']for r in subjects}
    outcomes=[]
    for i in range(2):
        blocks=decode.blocks(folder/f'pilot{i}.txt')
        for mode in ('plain','focus','short','exact','form'):
            for lang in ('en','ru'):
                if mode=='form' and lang=='en': continue
                group=[r for r in subjects if r['lang']==lang]
                entries=decode.rows(blocks,f'{i}_{mode}_{lang}',[[r['id'],r['text']]for r in group])
                def get(k):
                    why,data=entries[k]
                    return data if why=='stop' else None
                def check(r):
                    first=get(r['id'])
                    second=get(by_text[double.reverse_order(r['text'])])
                    return [v==r['expected']for v in [double.parse(first)[0],double.choose(first,second)]]
                direct,both=map(sum,zip(*(check(r)for r in group)))
                outcomes.append([i,mode,lang,len(group),direct,both])
        assert not blocks
    assert sum(x[3]for x in outcomes)==5400
    return outcomes
if __name__=='__main__':
    for row in report(P(sys.argv[1])):print(*row)
