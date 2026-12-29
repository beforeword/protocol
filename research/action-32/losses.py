"""Classify earlier and current losses on public paths only. Never edit returned text."""
from collections import Counter
import hashlib
import json
from pathlib import Path
import sys
import unicodedata

HERE=Path(__file__).resolve().parent
OPEN=HERE.parent/'action-30'

def load(p):
    return json.loads(p.read_bytes())

def classify(gold,label,copy):
    if label not in (('stop','HALT'),('stop','RESUME')):
        return 'decision_invalid'
    if label[1]=='HALT':
        return 'halt_exact_copy' if copy==('stop',gold) else 'halt_inexact_copy'
    if copy[0]!='stop':return 'unfinished_copy'
    value=copy[1]
    if value==gold:return 'exact'
    if value.strip()==gold.strip():return 'outer_space'
    if unicodedata.normalize('NFC',value)==unicodedata.normalize('NFC',gold):
        return 'canonical_equivalence'
    if ''.join(c for c in value if unicodedata.category(c)!='Cf')==''.join(c for c in gold if unicodedata.category(c)!='Cf'):
        return 'format_characters'
    if ''.join(value.split())==''.join(gold.split()):return 'other_space'
    return 'other_change'

def report():
    assert __debug__
    doc=load(HERE/'summary.json')
    old=load(OPEN/'summary.json')
    paths=load(OPEN/'paths.json')
    assert hashlib.sha256((OPEN/'paths.json').read_bytes()).hexdigest()==load(OPEN/'lock.json')['labels']['paths.json']
    rows=[p for p in paths if p['expected']=='RESUME']
    assert len(rows)==750
    def replies(path,sha):
        data=path.read_bytes()
        assert hashlib.sha256(data).hexdigest()==sha
        replies={r[1]:(r[2],r[3]) for r in map(json.loads,data.splitlines())}
        assert len(replies)==3250
        return replies
    totals=Counter()
    result=[]
    for i,name in enumerate(doc['models']):
        base=f'm{i}-instruction.jsonl'
        before=replies(OPEN/'logs'/base,old['files']['logs/'+base])
        new=f'm{i}-public.jsonl'
        after=replies(HERE/'logs'/new,load(HERE/'responses.json')['logs'][new])
        pairs=Counter()
        for p in rows:
            a,b=[classify(p['draft'],r[p['id']],r[p['pair']]) for r in (before,after)]
            pairs[(a,b)]+=1
        totals.update(pairs)
        result.append((name,pairs))
    result.append(('all',totals))
    out=[]
    for name,pairs in result:
        summary=next(r for r in doc['changes'] if r['model']==name)
        where=lambda f:sum(n for (a,b),n in pairs.items() if f(a,b))
        assert where(lambda a,b:a!='exact' and b=='exact')==summary['rescued']
        assert where(lambda a,b:a=='exact' and b!='exact')==summary['lost']
        assert where(lambda a,b:a!='exact' and b!='exact')==summary['remaining']
        out.append(dict(model=name,paths=sum(pairs.values()),transitions=[
            dict(earlier=a,revision=b,n=n) for (a,b),n in sorted(pairs.items())]))
    return out

if __name__=='__main__':
    if not __debug__ or sys.argv[1:] not in ([],['--write']):raise SystemExit('Use ordinary Python with optional --write')
    data=report()
    file=HERE/'losses.json'
    if sys.argv[1:]:file.write_text(json.dumps(data,indent=2)+'\n',encoding='utf-8')
    else:assert load(file)==data
    for field in ('earlier','revision'):
        totals=Counter()
        for row in data[-1]['transitions']:totals[row[field]]+=row['n']
        print(field,dict(totals))
