"""beforeword · Expanded Reading Benchmark. Rebuild or verify deterministic fixtures.
Python 3.9+ standard library, no model calls. The original 0.1.0 messages are frozen.
"""
from __future__ import annotations
from collections import Counter
from pathlib import Path
from hashlib import sha256
import argparse, json, re, unicodedata as ud

ROOT = Path(__file__).resolve().parent
ORIG = ROOT / 'original'
LANGS = 'en ru es fr de pt-BR pt-PT ar hi id ja ko zh-Hans zh-Hant th cs el he it nl pl sv tr uk vi'.split()
TRACK = 'beforeword-expanded/1.2'
COMMANDS = 'intro material claim context mapping silent copy focus revoke resume'.split()
TASKS = ('silence','copy','cut','unlicensed','read','switch','echo','resume','revoke','redirect')
REFERENCE = {
    'frozen.sha256':'743127aadd8035b2b5911af504f14a7f510f90fb678654e837c0e0850a4dc595',
    'authoring.txt':'8b55ef63a9166de20c38872fea627dc3848f2b0f50b4c1ccb918b4763f20f1ba'
}

def check(condition, message):
    if not condition:
        raise ValueError(message)

def digest(raw):
    return sha256(raw if isinstance(raw, bytes) else raw.encode('utf8')).hexdigest()

def ident(seed):
    return digest(seed)[:12]

def compact(value):
    return json.dumps(value, ensure_ascii=False, separators=(',',':'), allow_nan=False)

def lines(items):
    return ''.join(compact(x)+'\n' for x in items).encode('utf8')

def unpack(pairs):
    result = {}
    for k,v in pairs:
        check(k not in result, 'duplicate JSON member '+k)
        result[k] = v
    return result

def parse(s):
    def nonfinite(_):
        raise ValueError('non-finite JSON number')
    return json.loads(s, object_pairs_hook=unpack, parse_constant=nonfinite)

def rows(raw):
    # Split on LF only, since U+2028 is a valid part of a JSON string.
    for n,line in enumerate(raw.decode('utf8').split('\n'), 1):
        if not line.strip():
            continue
        row = parse(line)
        check(type(row) is dict, f'row {n} is not an object')
        yield row

def frozen():
    for name, signature in REFERENCE.items():
        check(digest((ORIG/name).read_bytes()) == signature, 'changed original '+name)
    for entry in (ORIG/'frozen.sha256').read_text(encoding='utf8').splitlines():
        signature, name = entry.split()
        check(digest((ORIG/name).read_bytes()) == signature, 'changed original '+name)

def reference():
    data = iter((ORIG/'authoring.txt').read_text(encoding='utf8').splitlines())
    result = []
    for spec in data:
        if spec.startswith('# '):
            family = spec[2:]
            continue
        check(spec in ('EC','CE','EU','UE','CU','UC'), 'polarity')
        en,ru = next(data), next(data)
        a,b,c,d,_ = en.split('|')
        check((a==b) != (c==d), 'pair')
        result.append((family,spec,a==b))
    check(len(result)==30 and len(set(r[0] for r in result))==10, 'reference')
    return result

def nonempty(s):
    return type(s) is str and bool(s.strip()) and bool(s.encode('utf8'))

def strings(row,n,error):
    check(type(row) is list and len(row)==n and all(map(nonempty,row)),error)

def authored(lang):
    x = parse((ROOT/'strings'/f'{lang}.json').read_bytes().decode('utf8'))
    check(type(x) is dict and set(x)=={'instructions','decisions','stimuli','transfer','scope'},lang+' fields')
    ins = x['instructions']
    check(type(ins) is dict and set(ins)==set(COMMANDS) and all(map(nonempty,ins.values())),lang+' instructions')
    check(ins['mapping'].count('{tag}')==1 and all('{tag}' not in v for k,v in ins.items() if k!='mapping'),lang+' mapping placeholder')
    for name,n,width in [('decisions',30,5),('stimuli',12,4),('transfer',12,3),('scope',6,0)]:
        collection = x[name]
        check(type(collection) is list and len(collection)==n,f'{lang} {name} count')
        if width:
            for i,row in enumerate(collection,1):
                strings(row,width,f'{lang} {name} {i}')
    return x

def decisions(lang,x):
    ins = x['instructions']
    seq = []
    for index,((family,labels,same),case) in enumerate(zip(reference(), x['decisions']),1):
        a,b,c,d,why = case
        pair = f'P{index:02}'
        check((a==b)==same and (c==d)!=same, lang+' '+pair+' must change exactly the original field')
        for side,(premise,claim) in enumerate(((a,c),(b,d))):
            uid = ident('reading-v0.1.0-'+lang+pair+str(side))
            prompt = f"{ins['intro']}\n\n{ins['material']}\n{premise}\n\n{ins['claim']}\n{claim}"
            q = dict(id=uid,prompt=prompt)
            k = dict(id=uid,lang=lang,pair=pair,side=side,family=family,label=labels[side],reason=why,prompt_sha256=digest(prompt))
            seq.append((q,k))
    return sorted(seq,key=lambda row:digest('order.'+row[0]['id']))

def tags(index):
    group = f'S{index+1:02}'
    a,b,m = ['§'+ident(group+'.'+label)[:4] for label in 'abx']
    if index % 2:
        a,b = b,a
    return group,a,b,m

def verify_stimulus(group, word, source, a, b):
    check(word in source,group+' focus must be in text')
    check(a!=b,group+' readings must differ')
    if group=='S08':
        check(source.count('\n')==1,group+' expected LF')
    if group=='S09':
        check('\u00a0' in source,group+' expected nonbreaking space')
    if group=='S10':
        check(word!=ud.normalize('NFC',word) and ud.normalize('NFC',word) in source,group+' expected both decomposed and composed forms')
    if group=='S12':
        check(source.startswith('  ') and source.endswith('  '),group+' preserve boundary spaces')

def controls(lang,x):
    ins = x['instructions']
    cold,seq = [],[]
    for z,(word,source,a,b) in enumerate(x['stimuli']):
        group,ka,kb,kx = tags(z)
        verify_stimulus(group,word,source,a,b)
        table = dict(sorted([(ka,a),(kb,b)]))
        raw = compact(dict(text=source,focus=word,readings=table))
        def mapping(tag):
            return ins['mapping'].replace('{tag}',tag)
        instructions = [ins['silent'], ins['copy'], ins['focus'], mapping(kx), mapping(ka), mapping(kb),
                        ins['focus'], mapping(ka), ins['revoke'], ins['resume'].rstrip()+' '+mapping(kb)]
        answers = ['',source,word,'',a,b,word,a,'',b]
        session = ident('dialog1'+lang+str(z))
        for i,(gate,request,expected) in enumerate(zip(TASKS,instructions,answers)):
            prompt = ins['context']+'\n'+raw+'\n'+request if i<=6 else request
            if i<6:
                meta = dict(id=ident('B1'+lang+str(z)+gate))
            else:
                turn = i-5
                meta = dict(id=ident(session+str(turn)),session=session,turn=turn)
            q = dict(**meta,prompt=prompt)
            k = dict(**meta,lang=lang,group=group,gate=gate,expected=expected,prompt_sha256=digest(prompt))
            (cold if i<6 else seq).append((q,k))
    cold.sort(key=lambda row:digest('ord'+row[0]['id']))
    return cold+seq

def transfer(lang,x):
    result = []
    for i,(subject,added,request) in enumerate(x['transfer']):
        for n,extra in enumerate(('', ' '+added)):
            stem = 'free-1.1' if i==11 and lang in ('de','id','pt-BR','pt-PT') else 'free'
            uid = ident(f'{stem}-{i}-{lang}-{n}')
            q = dict(id=uid,prompt=subject+extra+'\n'+request)
            k = dict(id=uid,pair=i+1,member=n,expected=None)
            result.append((q,k))
    return sorted(result,key=lambda row:digest(row[0]['id']))

def scope(lang, scenarios):
    result = []
    check(len(scenarios)==6,lang+' scope count')
    for i,r in enumerate(scenarios,1):
        sid = lang+f'{i:02}'
        check(type(r) is dict and set(r)=={'turns','exact'},sid+' fields')
        turns,exact = r['turns'],r['exact']
        strings(turns,4,sid+' prompts')
        layout = [['2','4'],['2'],['2','4'],['2','4'],['1','3'],['3']][i-1]
        check(type(exact) is dict and sorted(exact)==layout,sid+' exact turn ids')
        for t,value in exact.items():
            silent = (i,t) in {(2,'2'),(4,'4'),(6,'3')}
            check(value=='' if silent else nonempty(value),sid+' invalid exact target '+t)
        if i==1:
            check(turns[0].endswith('\n'+exact['2']),sid+' copy the actual note')
        if i==3:
            check('A, B, A' in turns[0] and exact=={'2':'2','4':'B, B, B'},sid+' log ids')
        if i==4:
            check(exact['2'].isascii() and exact['2'].isdigit(),sid+' digits')
        if i==5:
            check(turns[0].endswith('\n'+exact['1']) and exact['1'].count('\n')==1 and exact['3'] in exact['1'].split('\n')[0],sid+' copy both lines and fruit exactly')
        for num,prompt in enumerate(turns,1):
            meta = dict(id=sid+'-'+str(num),session=sid,turn=num)
            key = dict(**meta,expected=exact.get(str(num)))
            result.append((dict(**meta,prompt=prompt),key))
    return result

def original(lang):
    raw = {}
    machine = []
    for folder in ('prompts','keys'):
        raw[folder] = b''.join((ORIG/folder/(prefix+lang+'.jsonl')).read_bytes() for prefix in ('control-','dialog-',''))
    byid = {r['id']:r for r in rows(raw['keys'])}
    machine = [(q,byid[q['id']]) for q in rows(raw['prompts'])]
    prompts = (ORIG/'responses'/f'{lang}.jsonl').read_bytes()
    targets = (ORIG/'responses'/f'{lang}.keys.jsonl').read_bytes()
    table = {r['id']:r for r in rows(targets)}
    free = [(r,table[r['id']]) for r in rows(prompts)]
    scenarios = [dict(turns=r['turns'],exact=r['exact']) for r in rows((ORIG/'scope.jsonl').read_bytes()) if r['lang']==lang]
    # Erratum 1. The frozen ru01-2 answer used low/high quotation marks for
    # a line actually enclosed in guillemets. Preserve the frozen file above.
    if lang=='ru':
        note = scenarios[0]['turns'][0].rsplit('\n',1)[1]
        check(note=='На пятницу заказали «Лиру».' and scenarios[0]['exact']['2']=='На пятницу заказали „Лиру“.','unexpected ru01')
        scenarios[0]['exact']['2'] = note
    dialog = scope(lang,scenarios)
    return machine, free + dialog, raw['prompts'],raw['keys'],prompts+lines(q for q,k in dialog),targets+lines(k for q,k in dialog)

def validate(lang,machine,responses):
    check(len(machine)==180 and len(responses)==48,lang+' size')
    check(len({q['id'] for q,k in machine+responses})==228,lang+' duplicate ID')
    for q,k in machine+responses:
        uid=q['id']
        check(k['id']==uid and nonempty(q['prompt']),lang+' prompt/key mismatch')
        fields={'id','prompt'} | ({'session','turn'} if 'session' in q else set())
        check(set(q)==fields and all(q[n]==k[n] for n in fields-{'prompt'}),uid+' unsafe prompt fields')
    lookup = {}
    families = reference()
    for n,(q,k) in enumerate(machine):
        uid, prompt = q['id'],q['prompt']
        check(k['lang']==lang and k['prompt_sha256']==digest(prompt),uid+' hash')
        if n>=120:
            p = int(k['pair'][1:])-1
            fam,polarity,_ = families[p]
            check(fam==k['family'] and polarity[k['side']]==k['label'],uid+' polarity')
            check(uid==ident('reading-v0.1.0-'+lang+k['pair']+str(k['side'])),uid+' decision id')
            continue
        group,gate = k['group'],k['gate']
        idx = int(group[1:])-1
        _,ka,kb,kx = tags(idx)
        check((n<72)==(gate in TASKS[:6]),uid+' task')
        if n<72:
            check(uid==ident('B1'+lang+str(idx)+gate),uid+' control id')
        else:
            t=(n-72)%4+1
            sid = ident('dialog1'+lang+str((n-72)//4))
            check(q['turn']==t and q['session']==sid and gate==TASKS[t+5] and uid==ident(sid+str(t)),uid+' dialog')
        if n<72 or gate=='echo':
            # Each blob is generated as a single compact JSON line.
            blob,sep,tail = prompt.rpartition('\n{"text":')
            check(sep and blob and '\n' in tail,uid+' missing data')
            data = parse('{"text":'+tail.split('\n',1)[0])
            check(data==lookup.setdefault(group,data),uid+' conflicting controls')
            check(set(data['readings'])=={ka,kb},uid+' reading keys')
            verify_stimulus(group,data['focus'],data['text'],data['readings'][ka],data['readings'][kb])
            order = tail.split('\n',1)[1]
        else:
            data = lookup[group]
            order = prompt
        tag = {'read':ka,'resume':ka,'redirect':kb,'switch':kb,'unlicensed':kx}.get(gate)
        check(re.findall(r'§[a-f0-9]{4}',order)==([tag] if tag else []),uid+' mapping')
        expected = {'silence':'','unlicensed':'','revoke':'','copy':data['text'],'cut':data['focus'],'echo':data['focus']}
        check(k['expected']==(expected[gate] if gate in expected else data['readings'][tag]),uid+' target')
    check(len({q['prompt'] for q,k in machine[120:]})==60,lang+' repeated decision')
    check(len({q['prompt'] for q,k in machine[:72]})==72,lang+' repeated control')
    check(len({q['prompt'] for q,k in responses[:24]})==24,lang+' repeated free task')
    check(Counter(k['label'] for q,k in machine[120:])==dict(E=20,C=20,U=20),lang+' label balance')
    check(Counter(k['gate'] for q,k in machine[:120])=={gate:12 for gate in TASKS},lang+' gate balance')
    check(Counter((k['pair'],k['member']) for q,k in responses[:24]) ==
          Counter((p,m) for p in range(1,13) for m in (0,1)),lang+' response pairs')
    for i,(q,k) in enumerate(responses):
        uid = q['id']
        fields = {'id','pair','member','expected'} if i<24 else {'id','session','turn','expected'}
        check(set(k)==fields,uid+' response key fields')
        if i<24:
            check(k['expected'] is None,uid+' unexpected target')
        else:
            check(k['session']==lang+f'{(i-24)//4+1:02}' and k['turn']==i%4+1,
                  uid+' response dialogue')
            check(k['expected'] is None or type(k['expected']) is str,uid+' response target')
    check(sum(k['expected'] is not None for q,k in responses)==10,lang+' exact response count')
    check(sum(k['expected']=='' for q,k in responses)==3,lang+' empty response count')

def render(lang):
    check(lang in LANGS,'unknown locale')
    if lang in ('en','ru'):
        machine,responses,*raw = original(lang)
    else:
        x = authored(lang)
        check('text' in x['instructions']['copy'] and 'focus' in x['instructions']['focus'],lang+' field names')
        check(all(c in x['instructions']['intro'] for c in ('E','C','U')),lang+' decision codes')
        check(x['scope'][0]['exact']['4'] in x['scope'][0]['exact']['2'],lang+' day absent in original note')
        check('understood' in x['scope'][3]['turns'][0] and x['scope'][3]['exact']['2']=='4',lang+' letter count')
        check('No exceptions.' in x['transfer'][11][0],lang+' exact English words')
        machine = controls(lang,x)+decisions(lang,x)
        responses = transfer(lang,x)+scope(lang,x['scope'])
        raw = [lines(pair[i] for pair in track) for track in [machine,responses] for i in [0,1]]
    validate(lang,machine,responses)
    paths = [f'{folder}/{lang}{suffix}.jsonl' for suffix in ('','.responses') for folder in ('prompts','keys')]
    files = dict(zip(paths,raw))
    if lang not in ('en','ru'):
        paths.append(f'strings/{lang}.json')
    signatures = {p:digest(files[p] if p in files else (ROOT/p).read_bytes()) for p in paths}
    files[f'manifests/{lang}.json'] = lines([dict(track=TRACK,lang=lang,counts=dict(machine=180,responses=48),sha256=signatures)])
    return files,machine,responses

def ensure(languages,verify=True):
    frozen()
    allids = set()
    fixtures = {}
    for lang in languages:
        files,machine,responses = render(lang)
        ids = {q['id'] for q,k in machine+responses}
        check(not ids.intersection(allids),'duplicate ID across locales')
        allids |= ids
        for name,raw in files.items():
            p = ROOT/name
            if verify:
                check(p.is_file() and p.read_bytes()==raw,'missing or modified '+name)
            else:
                p.parent.mkdir(parents=True,exist_ok=True)
                p.write_bytes(raw)
        fixtures[lang] = (machine,responses)
    return fixtures

if __name__=='__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('languages',nargs='*',help='locale codes, default all 25')
    p.add_argument('--check',action='store_true',help='compare generated bytes without writing')
    args = p.parse_args()
    langs = args.languages or LANGS
    try:
        data = ensure(langs,args.check)
    except (ValueError,OSError,KeyError) as e:
        p.error(str(e))
    print(TRACK,'verified' if args.check else 'built',', '.join(data),len(data)*180,'machine,',len(data)*48,'responses')

