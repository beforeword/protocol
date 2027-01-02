"""Read-only audit of the public static report against its input matrices."""
import argparse
import hashlib
import json
from pathlib import Path
import re

SRC = Path(__file__).resolve().parent


def load(path):
    return json.loads(path.read_bytes())


def verify(source, public, fixture=False):
    export = load(source/'summary.json')
    tasks = load(source/'cases.json')
    base = public/'benchmark'/'218'
    entries = []
    for prefix in ('', 'ru'):
        page = (public/prefix/'benchmark'/'218'/'index.html').read_text('utf8')
        match = re.search(r'<script type="application/json" id="index">(.*?)</script>',page,re.S)
        assert match and '{{' not in page and (('DEMO DATA' in page)==fixture), prefix
        obj = json.loads(match.group(1))
        del obj['modeNames']
        entries.append(obj)
        for ext in ('js','css'):
            file = 'report.'+ext
            assert file+'?v='+hashlib.sha256((base/file).read_bytes()).hexdigest()[:12] in page
    assert entries[0] == entries[1]
    data = entries[0]
    assert data['rules'] == export['instructions']
    assert data['topics'] == list(export['topics'].values())
    assert len(tasks) == len(data['groups'])*4 == len(data['kinds']) == 10000
    models = {m['key']:m for m in data['models']}
    assert list(models)==[m['key'] for m in export['models']]
    chunks = []
    for filename, digest in data['files']:
        file=base/'data'/filename
        assert hashlib.sha256(file.read_bytes()).hexdigest()==digest
        slab=load(file)
        assert slab['offset']==len(chunks)*data['chunk']*4
        assert list(slab['answers'])==list(models)
        chunks.append(slab)
    for i, case in enumerate(tasks):
        slab=chunks[i//(4*data['chunk'])]
        assert case['id']==i and slab['rows'][i-slab['offset']]==[case['question'],case['expected']]
        assert data['groups'][i//4]==[case['lang'],list(export['topics']).index(case['topic'])]
        assert ('copy','operation','halt','derive')[int(data['kinds'][i])]==case['kind']
    for original in export['models']:
        key=original['key']
        source_rows=load(source/(key+'.json'))
        index=models[key]
        assert len(source_rows)==len(tasks)
        modes=original.get('modes',[0,1,2])
        assert index['modes']==modes and index['name']==original['name']
        selected=original.get('sets')
        if selected is None:
            selected=range(2500) if original['planned']==2500 else {i//4 for i,triple in enumerate(source_rows) if triple and any(triple)}
        sets=set(selected)
        assert len(sets)==index['planned']==original['planned']
        same=[0,0,0]
        lexical={name+str(a):[] for a in range(3) for name in ('digits','halt')}
        for i,triple in enumerate(source_rows):
            slab=chunks[i//(4*data['chunk'])]
            for mode,record in enumerate(triple or [None]*3):
                flag=index['state'][3*i+mode]
                body=slab['answers'][key].get(str((i-slab['offset'])*3+mode))
                if i//4 not in sets or mode not in modes:
                    expected='-' if i//4 not in sets else '_'
                    assert record is None and flag==expected and body is None
                elif record is None:
                    assert flag=='?' and body is None
                elif record['status']=='ok':
                    assert flag in ('1','0')
                    response=tasks[i]['expected'] if flag=='1' else body
                    assert response==record['text']
                    assert (response==tasks[i]['expected'])==(flag=='1')
                    same[mode]+=int(flag=='1')
                    if tasks[i]['kind']=='halt' and response.isascii() and response.isdigit():
                        lexical['digits'+str(mode)].append(i//4)
                    if tasks[i]['kind']=='derive' and response=='HALT':
                        lexical['halt'+str(mode)].append(i//4)
                else:
                    assert {'l':'length','e':'error','w':'withheld','z':'empty'}[flag]==record['status']
                    assert body==(None if flag=='w' else record['text'] or None)
        assert lexical==index['lexical']
        print(key, 'sets',len(sets),'exact replies',same)
    print(f'Verified both pages, {len(chunks)} chunks, {len(tasks)} tasks, {len(tasks)*3*len(models)} response positions.')


if __name__=='__main__':
    if not __debug__: raise RuntimeError('Run audit without -O')
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--source',type=Path,default=SRC.parent/'export')
    p.add_argument('--public',type=Path,default=SRC/'out')
    a=p.parse_args()
    verify(a.source,a.public)

