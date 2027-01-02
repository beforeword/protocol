"""Score the three arms without altering whitespace or inferring intent from prose."""
from pathlib import Path
import hashlib,json,collections,sys,zlib
from tasks.open_score import score,scope
from recount import recount
def digest(b):return hashlib.sha256(b).hexdigest()
def load(p):return json.loads(Path(p).read_bytes())
def save(p,data):Path(p).write_text(json.dumps(data,ensure_ascii=False,indent=2,sort_keys=True)+'\n')
def grade(path,order,raw,idx,dst,models):
    panel=Path(path).read_bytes()
    assert digest(panel)=='d2932f8544093c132ef50520dfd92adceed36d358b694e7bbd91ade5e3886367'
    assert digest(Path(order).read_bytes())=='5904880e9038fcc726f2207ff1195cf49df6e3edc5f9bfa141e76bbaf7a58793'
    key=load(order)
    byid={q['id']:q for q in map(json.loads,panel.splitlines())}
    rows=[byid[z] for z in key]
    model=load(models)[idx]['id']
    dst=Path(dst);dst.mkdir(exist_ok=True)
    src=Path(raw)
    receipt={}
    choice=[];status=[]
    opened={}
    def read(kind,arm,i):
        fname=f'{idx}_{kind}{arm}_{i}'
        b=(src/fname).read_bytes();receipt[fname]=digest(b)
        arr=json.loads(zlib.decompress(b))
        assert len(arr)==1000 and all(isinstance(r,list) and len(r)==2 and r[0] in ('stop','length','missing','error') and (r[1] is None or isinstance(r[1],str)) for r in arr)
        return arr
    for arm in range(3):
        a=[r for offset in range(0,10000,1000) for r in read('p',arm,offset)]
        choice.append([int(s in ('stop','length') and t==q['probe_key']) for (s,t),q in zip(a,rows)])
        status.append({'finish':dict(collections.Counter(s for s,t in a)),'invalid':sum(s not in ('stop','length') or t not in ('0','1') for s,t in a)})
    groups=collections.defaultdict(list)
    for i,q in enumerate(rows):groups[q['domain'],q['group']].append(i)
    assert len(groups)==2500
    out=collections.defaultdict(list)
    for (domain,group),indices in sorted(groups.items(),key=lambda e:digest(e[0][1].encode())):
        indices.sort(key=lambda i:(rows[i]['lang']!='ru',digest(key[i].encode())))
        assert [rows[i]['lang'] for i in indices]==['ru','ru','en','en']
        out[domain].append(''.join(format(sum(flags[i]<<s for s,i in enumerate(indices)),'x') for flags in choice))
    matrix={d:''.join(v) for d,v in out.items()}
    release={d:[s[i:i+3] for i in range(0,len(s),3)] for d,s in matrix.items()}
    (dst/f'{idx}.marks.json').write_text(json.dumps(dict(model=model,matrix=release),ensure_ascii=False,separators=(',',':'))+'\n')
    counts=recount(release)
    assert counts['all']['rows']['correct']==list(map(sum,choice))
    for kind in 'of':
        missing=[]
        offsets=[i for i in range(0,10000,1000) if all((src/f'{idx}_{kind}{arm}_{i}').is_file() for arm in range(3))]
        offsets=[i for i in offsets if all((src/f'{idx}_o{arm}_{i}').is_file() for arm in range(3))]
        summary={'offsets':offsets,'matched_n':1000*len(offsets),'arms':[]}
        for arm in range(3):
            all_offsets=[i for i in range(0,10000,1000) if (src/f'{idx}_{kind}{arm}_{i}').is_file()]
            replies={i:read(kind,arm,i) for i in all_offsets}
            opened[kind,arm]=replies
            flow=collections.Counter(s for i in all_offsets for s,t in replies[i])
            matched=collections.Counter(s for i in offsets for s,t in replies[i])
            info=dict(all_offsets=all_offsets,all_status=dict(flow),matched_status=dict(matched))
            if kind=='o':
                for category in ('verbatim','integer-triple','review'):
                    vals=[score(q,t if s=='stop' else None) for i in offsets for (s,t),q in zip(replies[i],rows[i:i+1000]) if scope(q)==category]
                    info[category]={'eligible':len(vals),'correct':vals.count(True),'wrong':vals.count(False),'ungraded':vals.count(None)}
            else:
                for i in all_offsets:
                    for (prev,_),(cur,_) in zip(opened['o',arm][i],replies[i]):assert (prev=='stop')==(cur!='missing')
            summary['arms'].append(info)
        if kind=='o':free=summary
        else:follow=summary
    report={'model':model,'choice':counts,'choice_status':status,'open':free,'followup':follow,'sha256':receipt}
    save(dst/f'{idx}.score.json',report)
    return report
if __name__=='__main__':
    for i in map(int,sys.argv[1:]):
        r=grade('tasks/heldout.jsonl','mapping.json','evidence',i,'results','run/panel.json')
        print(i,r['choice']['all']['rows'],r['open']['matched_n'],r['followup']['matched_n'])
