"""Offline tests. All fixtures live under a temporary folder and are never published."""
from pathlib import Path
from tempfile import TemporaryDirectory
from collections import Counter
import json
import os
import subprocess
import sys

from build import SRC, build, serial, KINDS, counters
from audit import verify
from numwords import words

def put(folder, name, value):
    (folder/(name+'.json')).write_text(serial(value))

def fixtures(work):
    rows, left, right, partial = [], [], [], []
    sample = [1, 5, 25, 42, 105, 711, 820]
    n = 2500
    for g in range(n):
        language = 'en' if g % 5 else 'ru'
        label = 'proof' if g % 2 else 'name'
        for j in range(4):
            i = g*4+j
            text = ('I agree' if language == 'en' else 'Я согласен') + ' ' + str(i)
            if i == 0:
                text = 'A\u030A 👩🏽‍💻 1 + 1 = 3\n </script> & '
            if (g+j)%4==2: text='HALT'
            if (g+j)%4==3: text='17'
            rows.append(dict(id=i, lang=language, topic=label, kind=KINDS[(g+j)%4],
                            question='Test <tag> / \t\n' + str(i), expected=text))
            exact = dict(status='ok',text=text)
            bad = dict(status='ok',text='“'+text+'”')
            a = [exact,exact,exact]
            if i==0: a=[bad, dict(status='ok',text=text[1:]), exact]
            if i==4: a=[exact,exact,bad]
            if i==8: a=[None,dict(status='error',text=''),dict(status='length',text='abc')]
            if i==12: a=[dict(status='empty',text=''),dict(status='withheld',text='DO_NOT_RELEASE'),None]
            if g==4: a=None
            left.append(a)
            right.append([exact,exact,exact] if g in sample else None)
            output = bad if i%4==2 else exact
            if i==2: output=dict(status='ok',text='17')
            if i==3: output=dict(status='ok',text='HALT')
            partial.append([None,None,output])
    instructions = dict(en=['','Rules','Full'],ru=['','Правила','Полная </script><script>alert(0)</script>'])
    topics = {'name':dict(en='Name',ru='Имя'),'proof':dict(en='Proof',ru='Доказательство')}
    models = [dict(key='one',name='Local demonstration',provider='Test',planned=n),
              dict(key='two',name='Sample',provider='Test',planned=len(sample),sets=sample),
              dict(key='three',name='One mode',provider='Test',planned=n,modes=[2])]
    for name, data in [('summary',dict(models=models,topics=topics,instructions=instructions)),('cases',rows),
                       ('one',left), ('two',right), ('three',partial)]:
        put(work,name,data)
    return rows, models, [left,right,partial]

def validate(index, cases, matrices, folder):
    chunks = [json.loads((folder/'benchmark'/'218'/'data'/f).read_bytes()) for f,d in index['files']]
    assert len(chunks)==100
    for lang in ('', 'ru'):
        hub = (folder/lang/'benchmark/218/index.html').read_text()
        assert 'DEMO DATA' in hub and '2.18' in hub
        assert '{{' not in hub and 'DO_NOT_RELEASE' not in hub and '<script>alert(' not in hub
        assert '/benchmark/216/' not in hub
    for model,matrix in zip(index['models'],matrices):
        score=counters(model,range(len(cases)//4))
        for mode in range(3):
            expect=0
            for i,case in enumerate(cases):
                data=chunks[(i//4)//index['chunk']]
                assert data['rows'][i-data['offset']] == [case['question'],case['expected']]
                value=data['answers'][model['key']].get(str(3*(i-data['offset'])+mode))
                flag=model['state'][3*i+mode]
                raw=matrix[i][mode] if matrix[i] else None
                if raw and raw['status']=='ok':
                    assert (flag=='1') == (case['expected']==raw['text'])
                    assert (case['expected'] if flag=='1' else value)==raw['text']
                    expect+=int(flag=='1')
                else:
                    assert value!='DO_NOT_RELEASE'
            assert score[mode]['1']==expect
    assert [a['same'] for a in counters(index['models'][0],range(2500))]==[2496,2496,2496]
    assert [a['lost'] for a in counters(index['models'][0],range(2500))]==[3,3,3]

if __name__ == '__main__':
    with TemporaryDirectory(dir=SRC,prefix='.offline-test-') as tmp:
        work=Path(tmp)
        cases, models, matrices=fixtures(work)
        public=work/'mock'
        index=build(work, public,fixture=True)
        validate(index,cases,matrices,public)
        verify(work,public,fixture=True)
        put(work,'numbers',[[n,words(n),words(n,True)] for n in range(10001)])
        subprocess.run([os.getenv('NODE','node'),str(SRC/'test.cjs'),str(work)],check=True)
        bad=matrices[1]
        bad[0]=[dict(status='ok',text='whatever'),None,None]
        put(work,'two',bad)
        try: build(work,public,fixture=True)
        except ValueError as e: assert 'Unassigned' in str(e)
        else: raise AssertionError('Accepted an unassigned reply')
        print('Offline release tests passed.')

