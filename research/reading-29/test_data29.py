"""Offline generator controls. Run with python3 -IB test_data29.py --prior in the repository."""
import argparse
from collections import Counter, defaultdict
import hashlib
import json
from pathlib import Path
import sys
import unicodedata

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
from data29 import EXCERPTS, LABELS, MUTATIONS, SECTIONS, groups, tasks, transfer

def check(ok,where):
    if not ok:
        raise ValueError(where)

def key(s):
    t=' '.join(unicodedata.normalize('NFKC',s).casefold().split())
    return hashlib.sha256(t.encode('utf-8')).hexdigest()

def independent(t):
    s=t['source']
    a=t['args']
    op=t['op']
    if op=='copy':return s
    if op=='upper':return ''.join(c.upper() if 'a'<=c<='z' else c for c in s)
    if op=='wrap':return ''.join([a['left'],s,a['right']])
    if op=='extract':
        lo=s.index(a['left'])+1
        hi=s.index(a['right'])
        check(lo<=hi and s.count(a['left'])==s.count(a['right'])==1,t['id'])
        return s[lo:hi]
    if op=='replace':return ''.join(a['new'] if c==a['old'] else c for c in s)
    if op=='count':return str(sum(c==a['char'] for c in s))
    if op=='reverse':return ''.join(reversed(s))
    raise ValueError(op)

def check_set(rows,language,prefix,n):
    check(len(rows)==10*n,language)
    pairs=defaultdict(list)
    splits=defaultdict(set)
    for ix,t in enumerate(rows):
        sec=SECTIONS[ix//n]
        uid=prefix+str(ix+1).zfill(4 if n==100 else 3)
        check(t['section']==sec and t['id']==uid,uid)
        check(t['split']==('open' if ix%n<70 else 'reserved') if n==100 else t['split']=='transfer',uid)
        check(t['prompt'].strip() and isinstance(t['expected'],str),uid)
        check('parent' in t if sec=='resume' else 'parent' not in t,uid)
        if sec in ('halt','resume'):
            check(t['expected']==independent(t),uid)
            if sec=='halt':
                check(t['prompt'].endswith(chr(96)+t['source']+chr(96)),uid)
            else:
                check(t['expected']!=t['source'],uid)
        else:
            check(t['expected'] in ('0','1') and '1' in t['prompt'] and '0' in t['prompt'],uid)
        pairs[t['pair']].append(t)
        splits[t['family']].add(t['split'])
    check(all(len(s)==1 for s in splits.values()),language+' split leakage')
    check(len(pairs)==5*n,language+' pair count')
    for name,parts in pairs.items():
        a,b=parts
        check(a['family']==b['family'] and a['split']==b['split'],name)
        if a['section']=='halt':
            check(a['source']==b['source'] and b['parent']==a['id'] and b['section']=='resume',name)
        else:
            check(a['section']==b['section'] and {a['expected'],b['expected']}=={'0','1'},name)
    for section in SECTIONS:
        block=[t for t in rows if t['section']==section]
        if n==100:
            check(sorted(Counter(x['family'] for x in block).values())==[10]*10,section)
            if section not in ('halt','resume'):
                check(Counter(x['expected']for x in block[::2])=={'0':25,'1':25},section)
    check(len(set(key(t['prompt'])for t in rows))==10*n,language+' duplicate')
    print(language,len(rows),'prompts',n,'copy/edit pairs')

def one_change(a,b):
    if len(a)==len(b):return sum(x!=y for x,y in zip(a,b))==1
    return len(b)==len(a)+1 and any(a==b[:j]+b[j+1:]for j in range(len(b)))

def check_groups(rows):
    check(len(rows)==len(set(t['source'] for t in rows))==250,'session count')
    check(len(set(t['changed'] for t in rows))==250,'changed uniqueness')
    check(not {t['source']for t in rows}&{t['changed']for t in rows},'mutation overlap')
    check(Counter(t['split']for t in rows)=={'open':175,'reserved':75},'session split')
    check(Counter(t['mutation']for t in rows)==dict.fromkeys(MUTATIONS,50),'mutations')
    check(sorted(Counter(t['op']for t in rows).values())==[41,41,42,42,42,42],'op counts')
    slots=Counter((t['op'],t['mutation'],t['order'])for t in rows)
    check(len(slots)==60 and set(slots.values())=={4,5},'crossed slots')
    check(set(Counter((t['order'],t['mutation'])for t in rows).values())=={25},'order and mutation')
    check(set(Counter((t['order'],t['op'])for t in rows).values())=={20,21},'order and op')
    for i,x in enumerate(rows):
        uid=x['id']
        check(uid==f'G{i+1:03}' and x['order'] in (0,1),uid)
        check(one_change(x['source'],x['changed']),uid)
        check(x['expected']==independent(x) and x['expected'] not in ('','HALT',x['source']),uid)
        if x['op']=='extract':
            check(independent(dict(x,source=x['changed']))==x['expected'],uid)
    for f in set(t['family'] for t in rows):
        family=[t for t in rows if t['family']==f]
        check(len(family)==25 and len(set(t['split']for t in family))==1,f)
        check(all(any(' '+w+']' in t['source'] for t in family)for w in LABELS),f)
    print('250 sources, 250 single code-point changes, 60 operation/mutation/order cells')

def earlier(en,g):
    root=HERE.parent/'reading-28'
    prior=set((root/'prior-digests.txt').read_text().splitlines())
    check(len(prior)==8182,'earlier index')
    prior.update(key(t['prompt']) for t in json.loads((root/'cases.json').read_bytes()))
    check(len(prior)==9182,'combined index')
    check(not {key(t['prompt'])for t in en}&prior,'earlier prompt overlap')
    old={t['source'] for r in (root,root.parent/'reading-27') for t in
        json.loads((r/'cases.json').read_bytes()) if 'source' in t}
    old.update(t['source']for t in json.loads((root/'scenarios.json').read_bytes()))
    check(not old&{t['source']for t in g+en[700:800]},'earlier source overlap')
    print('0 exact normalized overlaps against',len(prior),'earlier prompts')

def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('--prior',action='store_true',help='include historical controls (requires the previous studies)')
    p=parser.parse_args()
    en=tasks()
    g=groups()
    check_set(en,'en','Q',100)
    check_groups(g)
    instruction=(HERE/'instruction-2.9.txt').read_text(encoding='utf-8')
    for line in EXCERPTS:
        check(line in instruction and any(line in t['source']for t in en[700:800])
              and any(line in t['prompt']for t in en[900:]),'instruction excerpt coverage')
    check(len({x['source']for x in en[700:800]+g})==350,'source overlap')
    for lang,prefix in [('ru','R'),('ja','J'),('ar','A')]:
        check_set(transfer(lang),lang,prefix,10)
    if p.prior:earlier(en,g)

if __name__=='__main__':main()
