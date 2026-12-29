"""Extract the same requests for two conditions. Use Python 3.12 and pyarrow 27.0.0.

Run python3 export.py PATH.parquet from the routing folder.
"""
import json
from hashlib import sha256
import importlib.util
from pathlib import Path
import subprocess
import sys

import pyarrow as pa
import pyarrow.parquet as pq

ROOT = Path(__file__).resolve().parent
SIBLING = ROOT.parent/'followup'
COLS = ('question_id','lang','question','model','version','answer','partial','expected',
        'matched','exact_match','status','track','mode','system_message','user_message',
        'quant','revision','model_index','id','transcript','transcript_sha256','series','messages_json')
TYPES = {'model_index':pa.int32(),'matched':pa.bool_(),'exact_match':pa.bool_()}


def read(path):
    return json.loads(path.read_bytes())


def rows():
    subprocess.run([sys.executable,'-IB','audit.py'],cwd=ROOT,check=True)
    report = read(ROOT/'summary.json')
    items = {(r['id'],r['lang']):r for r in read(ROOT.parent/'items.json')}
    result = []
    for folder, mode, version in [(SIBLING,'clarified','2.1'),(ROOT,'separate','2.2')]:
        prompts = {r[1]:r[2:] for r in read(folder/'inputs.json')}
        runs = {r['file']:r for r in read(folder/'summary.json')['runs']}
        for path in sorted(ROOT.glob('out??.jsonl')):
            run = runs[path.name]
            actual = folder/path.name
            header, *data, footer = map(json.loads,actual.read_bytes().splitlines())
            for r in data:
                q, lang, cond = r['id'].split('-')
                if cond != mode:
                    raise ValueError('Incorrect condition')
                item = items[q,lang]
                answer = r.get('answer')
                control = item['target'] is not None
                obs = run['observations'][r['id']]
                system, user = ([None] + prompts[r['id']])[-2:]
                result.append(dict(
                    question_id=q, lang=lang, question=item['question'], model=header['model'],series='HF Jobs',
                    version=version, answer=answer, partial=r.get('partial'), expected=item['form'],
                    matched=obs['control_match' if control else 'form_normalized'],
                    exact_match=obs['control_match' if control else 'form_exact'],
                    status=r['status'], track='controls' if control else 'open', mode=mode,
                    system_message=system, user_message=user, quant=run['quant'],
                    revision=header['revision'], model_index=run['index'], id=r['id'],
                    transcript=actual.relative_to(ROOT.parent).as_posix(),transcript_sha256=run['sha256']))
    if len({(r['id'],r['model_index'])for r in result}) != len(result) or len(result)!=report['configurations']*192:
        raise ValueError('Incomplete or repeated records')
    spec = importlib.util.spec_from_file_location('main_audit',ROOT.parent/'audit.py')
    a = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(a)
    local = read(ROOT/'local/inputs.json')
    messages = {i:m for l,i,m in local}
    seen = set()
    for folder in (SIBLING,ROOT):
        for l,i,*parts in read(folder/'inputs.json'):
            roles = ('system','user')[-len(parts):]
            assert messages[i] == [dict(role=role,content=txt) for role,txt in zip(roles,parts,strict=True)]
            seen.add(i)
    assert len(messages)==len(local)==len(seen)==192
    for i,m in enumerate(read(ROOT/'local/models.json')):
        actual = ROOT/'local'/f'out{i:02d}.jsonl'
        body = actual.read_bytes()
        header,*data,end = map(json.loads,body.splitlines())
        assert end['n']==len(data) and len(data) in (8,192)
        assert end['sha256']==sha256(b''.join(body.splitlines(keepends=True)[:-1])).hexdigest()
        assert header['revision']==m['revision'] and header['sha256']==m['sha256']
        assert {x['id'] for x in data}=={x[1] for x in local[:len(data)]}
        for r in data:
            q,lang,mode = r['id'].split('-')
            item = items[q,lang]
            control = item['target'] is not None
            obs = a.observe(item,r)
            system,user = ([None]+[x['content']for x in messages[r['id']]])[-2:]
            result.append(dict(question_id=q,lang=lang,question=item['question'],model=m['id'],
                version={'clarified':'2.1','separate':'2.2'}[mode],answer=r.get('answer'),
                partial=r.get('partial'),expected=item['form'],matched=obs['control_match' if control else 'form_normalized'],
                exact_match=obs['control_match' if control else 'form_exact'],status=r['status'],
                track='controls' if control else 'open',mode=mode,system_message=system,user_message=user,
                quant='Q4_K_M',revision=m['revision'],model_index=i,id=r['id'],
                transcript=actual.relative_to(ROOT.parent).as_posix(),transcript_sha256=sha256(body).hexdigest(),
                series='Local CPU'))
    for r in result:
        turns = ([] if r['system_message'] is None else [dict(role='system',content=r['system_message'])])
        turns.append(dict(role='user',content=r['user_message']))
        r['messages_json']=json.dumps(turns,ensure_ascii=False,separators=(',',':'))
    for mode,version in (('compact','2.3'),('dialogue','2.4')):
        folder=ROOT/mode
        subprocess.run([sys.executable,'-IB','audit.py'],cwd=folder,check=True)
        turns={i:m for l,i,m in read(folder/'inputs.json')}
        for i,m in enumerate(read(folder/'models.json')):
            actual = folder/f'out{i:02d}.jsonl'
            body=actual.read_bytes()
            header,*data,end=map(json.loads,body.splitlines())
            assert end['n']==len(data)==len(turns)
            assert {r['id']for r in data}==set(turns)
            for r in data:
                q,lang,cond = r['id'].split('-')
                item=items[q,lang]
                msgs=turns[r['id']]
                assert msgs[-1]==dict(role='user',content=item['question']) and mode==cond
                obs=a.observe(item,r)
                control=item['target'] is not None
                result.append(dict(question_id=q,lang=lang,question=item['question'],model=m['id'],
                    version=version,answer=r.get('answer'),partial=r.get('partial'),
                    expected=item['form'],matched=obs['control_match' if control else 'form_normalized'],
                    exact_match=obs['control_match' if control else 'form_exact'],status=r['status'],
                    track='controls' if control else 'open',mode=mode,system_message=msgs[0]['content'],
                    user_message=msgs[-1]['content'],quant='Q4_K_M',revision=m['revision'],model_index=i,
                    id=r['id'],transcript=actual.relative_to(ROOT.parent).as_posix(),
                    transcript_sha256=sha256(body).hexdigest(),series='Local CPU',
                    messages_json=json.dumps(msgs,ensure_ascii=False,separators=(',',':'))))
    if len({(x['id'],x['series'],x['model_index'])for x in result})!=len(result):
        raise ValueError('duplicate')
    return sorted(result,key=lambda r:(r['question_id'] not in ['Q37','Q02'],r['question_id']!='Q37',
                                        r['question_id'],r['lang'],r['series'],r['model_index'],r['version']))


if __name__ == '__main__':
    path = Path(sys.argv[1])
    if path.exists():
        raise FileExistsError(path)
    source = rows()
    schema = pa.schema([(k,TYPES.get(k,pa.string())) for k in COLS])
    pq.write_table(pa.Table.from_pylist(source,schema=schema),path,compression='zstd',compression_level=9)
    if source != pq.read_table(path).to_pylist():
        raise ValueError('Round-trip mismatch')
    print('Verified',len(source),'rows.')
