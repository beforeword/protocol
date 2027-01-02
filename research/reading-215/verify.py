"""Recompute positional copy and chain counts. Use --masks for the pinned renderer and its second comparison path."""
import re,sys,os,hashlib,json,collections,argparse,itertools
from pathlib import Path as P

HERE=P(__file__).resolve().parent
def require(ok):
    if not ok: raise ValueError('inconsistent study material')
def sha(b):return hashlib.sha256(b).hexdigest()
def rows(p):return json.loads(p.read_bytes().decode('utf-8'))
def load(p,h):
    require(sha(p.read_bytes())==h)
    return rows(p)
def wire(b):return (json.dumps(b,separators=(',',':'),ensure_ascii=False)+'\n').encode()
def scope(x):
    c=collections.Counter(x)
    return dict(rows=len(x),same=c[1],different=c[0],stop=c[1]+c[0],ungraded=len(x)-c[1]-c[0],**{k:c[k] for k in ['length','missing','error','withheld','unsupported']})
def paired(x,y):
    pairs=collections.Counter(zip(x,y,strict=True))
    total=sum(pairs[i,j] for i in (0,1) for j in (0,1))
    return dict(both=total,excluded=len(x)-total,gains=pairs[0,1],losses=pairs[1,0],net=pairs[0,1]-pairs[1,0])
def section(info,iset):
    table={k:[x[i] for i in iset]for k,x in info.items()}
    joint=collections.Counter(zip(*table.values()))
    common={q:n for q,n in joint.items() if all(k in [0,1] for k in q)}
    return dict(arms={k:scope(x) for k,x in table.items()},paired={f'{b}_vs_{a}':paired(table[a],table[b]) for a,b in itertools.combinations(table,2)},all_four={'available':sum(common.values()),'difference_of_differences':sum((d-c-b+a)*n for (a,b,c,d),n in common.items())})
def check(datadir,masks=False,write=None):
    if masks:
        sys.path.insert(0,str(HERE/'ink'))
        from pack import compare
        from line_id import line_id
    meta=rows(HERE/'trial/lock.json')
    lines=load(datadir/'lines.json',meta['lines_sha256'])
    groups=load(datadir/'groups.json',meta['index_sha256'])
    require(len(lines)==len(groups)==len({v for l,v in lines})==10000)
    require(collections.Counter(l for l,v in lines)=={'ru':5000,'en':5000})
    subdivisions={'all':range(10000),**{l:[i for i,x in enumerate(lines)if x[0]==l] for l in ('en','ru')}}
    result={}
    for m in range(7):
        subst={}
        for a in ['base','instruction','examples','both']:
            replies=rows(datadir/f'{m}.{a}.json')
            states=[]
            for (l,source),(s,t) in zip(lines,replies,strict=True):
                if s=='stop':
                    require(type(t) is str); t.encode('utf8')
                    if masks:
                        primary=compare(source,t)
                        left,right=line_id(source),line_id(t)
                        secondary=None if left==None or right==None else int(left==right)
                        require(primary==secondary)
                        states.append(primary if primary!=None else 'unsupported')
                    else:states.append(int(source==t))
                else:
                    require(t is None and s in ['missing','error','length','withheld'])
                    states.append(s)
            subst[a]=states
            if write:
                dest=write/f'{m}.{a}.json'
                dest.write_bytes(wire({'rows':replies,'mask':''.join(str(x) if isinstance(x,int) else 'x' for x in states)}))
        result[m]={key:section(subst,ix) for key,ix in subdivisions.items()}
    return result
def chains(datadir):
    sys.path.insert(0,str(HERE/'trial'))
    from study import seeds,prompt
    panel=rows(HERE/'extended/panel.json')
    data=rows(datadir/'chains.json')
    counts={}
    for i,m in enumerate(panel):
        counts[i]=[]
        for l,s in seeds:
            entries=[a for a in data[l] if a['model']==m['id'] and a['word']==s]
            require(len(entries)==1 and len(entries[0]['turns'])==100)
            c=collections.Counter()
            for row in entries[0]['turns']:
                state=row['state'];v=row['text']
                require(row['q']==(prompt(l,s) if s!=None else None))
                require((state=='missing')==(s==None))
                require(isinstance(v,str) if state=='stop' else v is None and state in ['missing','length','error','withheld'])
                tokens=re.findall(r'[^\W\d_]+',v or '')
                s=tokens[-1] if tokens and len(tokens[-1])<=80 else None
                c[state]+=1
            counts[i].append(dict(c))
    require(len(data['ru'])==len(data['en'])==14)
    return counts
if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--data',type=P,default=HERE/'data')
    p.add_argument('--masks',action='store_true')
    p.add_argument('--chain',action='store_true')
    p.add_argument('--render-data',type=P)
    args=p.parse_args()
    require(not args.render_data or args.masks)
    result=chains(args.data) if args.chain else check(args.data,args.masks,args.render_data)
    sys.stdout.buffer.write(wire(result))
