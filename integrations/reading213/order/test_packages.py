"""Kirill Shebetov · beforeword.xyz · offline checks of installed research previews."""
from copy import deepcopy
from email.parser import BytesParser
import importlib.util
from io import BytesIO
from itertools import product
import json
import math
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tarfile
from tempfile import TemporaryDirectory
from types import SimpleNamespace
from unittest.mock import patch
import zipfile

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
import packages as pkg


def check_archives(out):
    archives=pkg.archives()
    for name,expected in archives.items():
        assert (out/name).read_bytes()==expected
    node=pkg.node_files()
    assert set(node)=={'README.md','README.ru.md','index.mjs','index.d.mts','cli.mjs','package.json'}
    manifest=json.loads(node['package.json'])
    assert manifest['private'] is True and manifest['author']==pkg.AUTHOR and manifest['homepage']==pkg.SITE
    assert not {'scripts','dependencies','devDependencies','optionalDependencies'} & set(manifest)
    with tarfile.open(fileobj=BytesIO(archives[pkg.TGZ]),mode='r:gz') as tar:
        assert tar.getnames()==sorted('package/'+n for n in node)
        for member in tar:
            assert member.isfile() and member.mtime==member.uid==member.gid==0
            assert not member.uname and not member.gname and not member.pax_headers
            assert tar.extractfile(member).read()==node[member.name.removeprefix('package/')]
    wheel=pkg.python_files()
    with zipfile.ZipFile(BytesIO(archives[pkg.WHL])) as z:
        assert not z.comment and z.namelist()==sorted(wheel) and z.testzip() is None
        for row in z.infolist():
            assert row.date_time==(1980,1,1,0,0,0) and not row.extra and not row.comment
            assert z.read(row)==wheel[row.filename]
            assert row.filename.endswith(('.py','/METADATA','/WHEEL','/RECORD','/entry_points.txt','/README.ru.md'))
    meta=BytesParser().parsebytes(wheel[pkg.DIST+'/METADATA'])
    assert meta['Author']==pkg.AUTHOR and meta['Project-URL']=='Homepage, '+pkg.SITE
    assert meta['Classifier']=='Private :: Do Not Upload' and not meta.get('Requires-Dist')
    assert wheel[pkg.MODULE+'/double.py']==(pkg.STUDY/'double.py').read_bytes()
    checked=(pkg.STUDY/'confirm/reader.py').read_bytes()
    assert wheel[pkg.MODULE+'/checked.py'].endswith(checked[checked.index(b'def decide('):])
    print('PASS deterministic bytes, original reader and package metadata',flush=True)


def choice(letter,a,b):
    return {'finish_reason':'stop','message':{'role':'assistant','content':letter},
            'logprobs':{'content':[{'token':letter,'top_logprobs':[
                 {'token':'B','logprob':b},{'token':'other','logprob':-3},{'token':'A','logprob':a}]}]}}


def reference():
    # Supply an inert transport. No network, model, credential or evaluation corpus is needed.
    path=pkg.STUDY/'engine'/'margin.py'
    spec=importlib.util.spec_from_file_location('study_measurement',path)
    margin=importlib.util.module_from_spec(spec)
    trial=SimpleNamespace(run=SimpleNamespace(wire=json.dumps))
    with patch.dict(sys.modules,{'trial':trial}), patch.object(sys,'path',sys.path.copy()):
        spec.loader.exec_module(margin)
    body=json.dumps({'messages':[{'role':'system','content':'Answer with A or B.'}]})
    def run(value):
        trial.transport=lambda *_:{'choices':[deepcopy(value)]}
        return margin.measure('v1/chat/completions',body)['choices'][0]['message']['content']
    return run


def fixtures():
    measure=reference()
    scores=[]
    expected=[]
    def add(v, result):
        scores.append(v)
        expected.append(result)

    for letter in ('A','B'):
        for n in (-9999,-1000,-999,-81,-2,-1,0,1,2,81,998,999,1000,9999):
            for fraction in (0,0.25,0.5,0.75):
                gap=(n+fraction)/32
                item=choice(letter,min(0,gap),min(0,-gap))
                add(item,measure(item))
        # A completed one-letter message may have another logged position.
        base=choice(letter,-1,-0.25)
        complete=base['logprobs']['content'][0]
        eos={'token':'<|eot_id|>','logprob':-0.01,'top_logprobs':[
             {'token':'<|eot_id|>','logprob':-0.01}]}
        alternate=choice(letter,-0.5,-2)['logprobs']['content'][0]
        for logs,want in (
            ([complete,eos],letter+'-24'),
            ([complete,alternate,eos],letter+'-24'),
            ([complete,None],letter+'-24'),
            ([eos,complete],letter+'?'),
            ([{**complete,'token':'B' if letter=='A' else 'A'},complete],letter+'?'),
            ([{'token':letter,'top_logprobs':complete['top_logprobs'][:1]},complete],letter+'?'),
            ([{'token':letter,'top_logprobs':complete['top_logprobs'][2:]},complete],letter+'?'),
        ):
            item={**base,'logprobs':{'content':logs}}
            assert measure(item)==want
            add(item,want)
        two={**base,'logprobs':{'content':[complete,eos]}}
        for content in (letter+' ',letter+'\n',letter+letter):
            add({**two,'message':{**two['message'],'content':content}},None)
        add({**two,'finish_reason':'length'},None)
        for info in (None,{}, {'content':[]},{'content':[{},{}]},
                     {'content':[{'token':letter}]},
                     {'content':[{'token':letter,'top_logprobs':[{'token':'A','logprob':-1}]}]}):
            item={**base,'logprobs':info}
            add(item,measure(item))
        item=deepcopy(base)
        item['logprobs']['content'][0]['token']='X'
        add(item,measure(item))
        for bad in (None,True,'-2',[],{}):
            item=choice(letter,bad,-0.25)
            add(item,measure(item))
        item=deepcopy(base)
        top=item['logprobs']['content'][0]['top_logprobs']
        top.append(top[0])
        add(item,measure(item))
        for bad in ([[None]],'invalid',False,[None]):
            item={**base,'logprobs':{'content':bad}}
            add(item,letter+'?')
        for field in ({'role':'user'},{'role':None},{'tool_calls':[{}]},{'refusal':'refused'},
                      {'function_call':{}},{'content':None},{'content':'A\n'},{'content':'RESUME'}):
            add({**base,'message':{**base['message'],**field}},None)
        for finish in ('length','content_filter','tool_calls','error',None):
            add({**base,'finish_reason':finish},None)
    for malformed in (None,[],{},False,'A',{'finish_reason':'stop','message':[]}):
        add(malformed,None)

    # Signed compact observations include both directions of disagreement.
    compact=[None,'A?','A!','A0','A1','A2','A999','A1000','A-2','B?','B!','B0','B-1','B-2','B-999','B-1000',
             'B2','A01','A0\n','RESUME']
    pairs=list(product(compact,repeat=2))
    forms=['Q\nA. beforeword\nB. exception','⟵ טקסט\nA. שלום\nB. العربية','Какое?\nA. е́\nB. é',
           'Q\nA.  👩🏽‍💻\t\nB. \u2067ب\u2069','Q\nA. HALT\nB. RESUME']
    return dict(choices=scores,pairs=pairs,forms=forms),expected


NODE="""
import {choose, reverseOrder, read, encodeChoice, chooseChecked, readChecked} from 'beforeword-order-local';
import {readFileSync} from 'node:fs';
import assert from 'node:assert/strict';
const x=JSON.parse(readFileSync(0,'utf8')), seen=[];
const decision=await read(x.forms[0],async display=>{
  seen.push(display);
  return seen.length===1?'A2':'A3';
});
assert.equal(decision,'B');
assert.deepEqual(seen,[x.forms[0],reverseOrder(x.forms[0])]);
const inspected = [];
assert.equal(await readChecked(x.forms[0], ()=> 'B?', display => {
  inspected.push(display);
  return inspected.length===1 ? 'A' : 'B';
}), 'A');
assert.deepEqual(inspected,seen);
const agree=['A1','B-1'];
assert.equal(await readChecked(x.forms[0],()=>agree.shift(),assert.fail),'A');
assert.equal(chooseChecked('A0','A63','A','A'),'A');
assert.equal(chooseChecked('A0','A64','A','A'),'B');
assert.throws(()=>reverseOrder('Q'));
for (const val of [Infinity,NaN,-Infinity]) {
  const item=structuredClone(x.choices[0]);
  item.logprobs.content[0].top_logprobs[0].logprob=val;
  assert.equal(encodeChoice(item),'A?');
}
console.log(JSON.stringify([x.choices.map(encodeChoice),x.pairs.map(([a,b])=>choose(a,b)),x.forms.map(reverseOrder)]));
"""

PYTHON="""
import beforeword_order_local as api
import copy,sys,json
x=json.load(sys.stdin)
seen=[]
def ask(display):
    seen.append(display)
    return 'A2' if len(seen)==1 else 'A3'
assert api.read(x['forms'][0],ask)=='B'
assert seen==[x['forms'][0],api.reverse_order(x['forms'][0])]
inspected=[]
def check(display):
    inspected.append(display)
    return 'A' if len(inspected)==1 else 'B'
assert api.read_checked(x['forms'][0],lambda display: 'B?',check)=='A'
assert inspected==seen
agree=iter(['A1','B-1'])
assert api.read_checked(x['forms'][0],lambda display: next(agree),check)=='A'
assert inspected==seen
assert api.choose_checked('A0','A63','A','A')=='A'
assert api.choose_checked('A0','A64','A','A')=='B'
try:
    api.reverse_order('Q')
except ValueError:
    pass
else:
    raise AssertionError('Invalid display accepted')
for v in (float('inf'),float('-inf'),float('nan')):
    item=copy.deepcopy(x['choices'][0])
    item['logprobs']['content'][0]['top_logprobs'][0]['logprob']=v
    assert api.encode_choice(item)=='A?'
print(json.dumps([[api.encode_choice(v) for v in x['choices']],
                  [api.choose(a,b) for a,b in x['pairs']],
                  [api.reverse_order(s) for s in x['forms']]]))
"""

TYPES="""
import {choose, read, reverseOrder, encodeChoice, chooseChecked, readChecked} from 'beforeword-order-local';
import type {Ask, Check, Decision, Observation} from 'beforeword-order-local';
const f: Ask = async text => encodeChoice(JSON.parse(text));
const first: Observation = encodeChoice(null);
const a: Decision = choose(first, 'B-3');
const both: Promise<Decision> = read(reverseOrder('Q'),f);
const check: Check = text => text.length ? 'A' : null;
const checked: Promise<Decision> = readChecked('Q',f,check);
const changed: Decision = chooseChecked('A0','A64',null,null);
// @ts-expect-error the check callback returns bare letters, never compact margins
const invalid: Check = () => 'A2';
// @ts-expect-error issued permissions are outside this interface
const grant: 'RESUME' = a;
"""


def check_install(out,work):
    # No shared configs, cache, home, registry access or install hooks.
    clean=(work/'user.npmrc')
    clean.write_text('')
    global_config=(work/'global.npmrc')
    global_config.write_text('')
    env=dict(PATH=os.environ['PATH'],HOME=str(work),TMPDIR=str(work),LC_ALL='C',
             PYTHONUTF8='1',PIP_NO_INDEX='1',PIP_DISABLE_PIP_VERSION_CHECK='1',
             PIP_CONFIG_FILE=os.devnull,npm_config_userconfig=str(clean),
             npm_config_globalconfig=str(global_config),npm_config_cache=str(work/'cache'),
             npm_config_offline='true',npm_config_update_notifier='false')
    def run(*args, payload=b'', expected=0):
        proc=subprocess.run(args,cwd=work,env=env,input=payload,capture_output=True,timeout=120)
        if proc.returncode!=expected:
            raise RuntimeError(f'{Path(args[0]).name} returned {proc.returncode}: '+
                               (proc.stdout+proc.stderr).decode('utf-8','replace')[-1500:])
        return proc.stdout
    npm=['npm','--offline','--ignore-scripts','--no-audit','--no-fund','--no-package-lock']
    (work/'package.json').write_text('{"private":true}\n')
    run(*npm,'install','--no-save',str(out/pkg.TGZ))
    run(sys.executable,'-IB','-m','venv',str(work/'venv'))
    python=str(work/'venv'/'bin'/'python')
    pip=[python,'-IB','-m','pip','--disable-pip-version-check','--no-cache-dir']
    run(*pip,'install','--no-index','--no-deps','--no-compile',str(out/pkg.WHL))
    dataset,expected=fixtures()
    wire=json.dumps(dataset,allow_nan=False).encode()
    first=json.loads(run('node','--input-type=module','-e',NODE,payload=wire))
    second=json.loads(run(python,'-IB','-X','utf8','-c',PYTHON,payload=wire))
    assert first==second and first[0]==expected
    assert len(first[1])==400 and len(first[2])==5
    print('PASS installed APIs',len(first[0]),'encodings,',len(first[1]),'pairings,',len(first[2]),'reversals',flush=True)
    for command in ([str(work/'node_modules'/'.bin'/pkg.NAME)], [python,'-IB','-m',pkg.MODULE],
                    [str(work/'venv'/'bin'/pkg.NAME)]):
        lines=''.join(json.dumps([q,'B-1','B-2'],ensure_ascii=False)+'\n'for q in dataset['forms'])
        result=run(*command,payload=lines.encode())
        assert [json.loads(v) for v in result.split(b'\n')[:-1]]==[[display,'A']for display in first[2]]
        assert json.loads(run(*command,payload=b'{}\n',expected=2))==[None,None]
        check_responses(run, command, dataset['forms'][0], first[2][0])
        assert not run(*command,'--mistake',expected=2)
        assert not run(*command,'--checked','--checked',expected=2)
    print('PASS three installed command lines',flush=True)
    if shutil.which('tsc',path=env['PATH']):
        (work/'test.mts').write_text(TYPES)
        run('tsc','--strict','--noEmit','--module','NodeNext','--moduleResolution','NodeNext',
            '--target','ES2022','test.mts')
        print('PASS installed TypeScript declarations',flush=True)
    else:
        print('SKIP TypeScript compiler unavailable',flush=True)
    run(*npm,'uninstall',pkg.NAME)
    run(*pip,'uninstall','-y',pkg.NAME)
    assert not (work/'node_modules'/pkg.NAME).exists()
    run(python,'-IB','-c','import importlib.util; assert importlib.util.find_spec("beforeword_order_local") is None')
    print('PASS offline install and uninstall',flush=True)


def check_responses(run, command, display, reverse):
    left = dict(index=0, **choice('B', -0.50, -0.25))
    left['logprobs']['content'].append({'token': '<eos>'})
    right = choice('B', -1, -0.25)
    first, second = {'choices':[left]}, {'choices':[right]}
    def encode(a=first, b=second, swapped=reverse):
        return json.dumps([display,a,swapped,b],ensure_ascii=False).encode()
    cases = [
        (encode(), ['B-8','B-24','A']),
        (encode(b=None), ['B-8', None, 'B']),
        (encode(a=None), [None, 'B-24', None]),
        (encode(b={'choices':[{**right,'logprobs':None}]}), ['B-8','B?', 'B']),
        (encode(a={'choices':[{**left,'finish_reason':'length'}]}), [None, 'B-24', None]),
        (encode(a={**first, 'metadata': {'}{"': '["a"]', 'text':'}}{"logprob":0}'}}),
         ['B-8', 'B-24', 'A']),
    ]
    for malformed in [1, [], 'A', {}, {'choices':[]}, {'choices':[left,left]},
                      {**first,'error':{'code':'x'}},
                      *[{'choices':[{**left,'index':i}]} for i in [None,True,False,'0',1,-1]]]:
        cases.append((encode(a=malformed),[None,'B-24',None]))
    corpus = b'\r\n'.join(row for row,_ in cases)
    result = run(*command, '--responses', payload=corpus)
    assert [json.loads(v) for v in result.splitlines()] == [target for _,target in cases]
    bad = [encode(swapped=display), encode(swapped=reverse+' '), b'{}', b'\xff',
           encode().replace(b'"index": 0', b'"in\\u0064ex": 1, "index": 0'),
           encode().replace(b'"choices":',b'"choices": [], "choices":')]
    mixed = b'\n'.join([*bad, encode()])
    result = run(*command, '--responses', payload=mixed, expected=2)
    assert [json.loads(v) for v in result.splitlines()] == [[None]*3]*len(bad) + [cases[0][1]]
    def short(letter):
        return {'choices':[{'finish_reason':'stop','message':{'role':'assistant','content':letter}}]}
    a,b=short('A'),short('B')
    rows=[
        (['B-8','B-24','A','B'], [first,second,a,b], 'A'),
        (['B-8','B-24','A','A'], [first,second,a,a], 'B'),
        (['B-8','B-24',None,'B'], [first,second,short('A '),b], 'B'),
        (['B-8','B-24','B',None], [first,second,b,{'choices':[left,left]}], 'B'),
        ([None,'B-24','A','B'], [None,second,a,b], None),
        (['B-8','A?',None,None], [first,a,None,None], 'B'),
        (['B-8','B-72','B','B'], [first,{'choices':[choice('B',-2.5,-.25)]},b,b], 'A'),
        (['B-8','B-71','B','B'], [first,{'choices':[choice('B',-2.5+1/32,-.25)]},b,b], 'B')
    ]
    compact=[json.dumps([display,*v]).encode() for v,_,_ in rows]
    full=[json.dumps([display,f,reverse,s,c,d]).encode() for _,(f,s,c,d),_ in rows]
    results=run(*command,'--checked',payload=b'\n'.join(compact))
    assert [json.loads(v) for v in results.splitlines()]==[[reverse,target]for _,_,target in rows]
    for options in [('--checked','--responses'),('--responses','--checked')]:
        results=run(*command,*options,payload=b'\n'.join(full))
        assert [json.loads(v) for v in results.splitlines()]==[[*v,target]for v,_,target in rows]
    broken=json.dumps([display,first,display,second,a,b]).encode()
    output=run(*command,'--checked','--responses',payload=broken+b'\n'+encode(),expected=2)
    assert [json.loads(v) for v in output.splitlines()]==[[None]*5]*2


if __name__=='__main__':
    if not __debug__:
        raise SystemExit('Enable Python assertions')
    output=Path(sys.argv[1]).resolve(strict=True)
    check_archives(output)
    with TemporaryDirectory(prefix='order-',dir=output) as tmp:
        check_install(output,Path(tmp))
