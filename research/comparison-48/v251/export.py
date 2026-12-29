"""Export one row per new request with a matched prior run where one exists.
Run python3 -B export.py OUTPUT.parquet using Python 3.12 and pyarrow 27.
"""
from hashlib import sha256
from pathlib import Path as P
import json,runpy,subprocess,sys

HERE=P(__file__).resolve().parent
OLD=HERE.parent
BASE=OLD/'v25'
read=lambda p:json.loads(p.read_bytes())
observe=runpy.run_path(str(OLD/'audit.py'))['observe']

def raw(path):
    data=path.read_bytes()
    h,*r,f=map(json.loads,data.splitlines())
    if len(r)!=f['n'] or f['sha256']!=sha256(b''.join(data.splitlines(keepends=True)[:-1])).hexdigest():
        raise ValueError('inconsistent transcript')
    return h,{row['id'].rsplit('-',1)[0]:row for row in r},sha256(data).hexdigest()

def rows():
    subprocess.run([sys.executable,'-IB','audit.py'],cwd=HERE,check=True)
    tasks={t['id']+'-'+t['lang']:t for t in read(OLD/'items.json')}
    instructions={lang:(HERE/f'instruction-{lang}.txt').read_text(encoding='utf-8').strip() for lang in ('en','ru')}
    result=runpy.run_path(str(BASE/'export.py'))['rows']()
    before=len(result)
    for family,source,prior,label in [('HF Jobs',HERE,BASE,'2.5'),('Local CPU',HERE/'local',BASE/'local','2.5')]:
        for path in sorted(source.glob('out??.jsonl')):
            header,records,digest=raw(path)
            previous,prior_rows,prior_hash=raw(prior/path.name)
            if set(records)!=set(tasks) or any(header[k]!=previous[k] for k in ('model','revision','temperature','max_tokens')):
                raise ValueError('different cases, weights or decoding settings')
            for key,item in tasks.items():
                rec=records[key]
                base=prior_rows.get(key)
                control=item['target'] is not None
                obs=observe(item,rec)
                old=observe(item,base) if base else {}
                metric='control_match' if control else 'form_normalized'
                value,former=obs[metric],old.get(metric)
                difference=('unpaired' if not base else 'incomplete' if None in (former,value) else
                            'retained' if former and value else 'gained' if value else 'lost' if former else 'neither')
                result.append(dict(question_id=item['id'],lang=item['lang'],model=header['model'],
                    question=item['question'],answer=rec.get('answer'),expected=item['form'],
                    matched=value,change=difference,prior_version=label if base else None,
                    prior_answer=base.get('answer') if base else None,prior_matched=former,
                    exact_match=obs['control_match' if control else 'form_exact'],
                    track='practical' if control else 'open',status=rec['status'],partial=rec.get('partial'),
                    prior_status=base['status'] if base else None,prior_partial=base.get('partial') if base else None,
                    series=family,version='2.5.1',id=rec['id'],system_message=instructions[item['lang']],
                    revision=header['revision'],quant='Q8_0' if family=='HF Jobs' else 'Q4_K_M',
                    transcript=path.relative_to(OLD).as_posix(),transcript_sha256=digest,
                    prior_transcript=(prior/path.name).relative_to(OLD).as_posix() if base else None,
                    prior_sha256=prior_hash if base else None))
    report=read(HERE/'summary.json')
    subprocess.run([sys.executable,'-IB','local/audit.py'],cwd=HERE,check=True)
    cpu=read(HERE/'local/summary.json')
    if len(result)!=before+(report['configurations']+len(cpu['runs']))*96 or len(result)!=len({(x['model'],x['id'])for x in result}):
        raise ValueError('request coverage')
    for folder,record in [('v251/',report),('v251/local/',cpu)]:
        for run in record['runs']:
            group=[r for r in result if r['transcript']==folder+run['file']]
            if len(group)!=96 or sum(r['matched'] is True for r in group)!=run['by_condition']['v251']['matched']:
                raise ValueError('score mismatch '+run['file'])
    return sorted(result,key=lambda x:(x['lang']!='en',x['version']!='2.5.1',x['question_id'] not in ('Q02','Q37','Q20'),x['question_id'],x['lang'],x['series'],x['model']))

if __name__=='__main__':
    import pyarrow as pa
    import pyarrow.parquet as pq
    target=P(sys.argv[1])
    data=rows()
    if target.exists():
        raise FileExistsError(target)
    types={c:pa.bool_() for c in ('matched','prior_matched','exact_match')}
    schema=pa.schema([(c,types.get(c,pa.string())) for c in data[0]])
    pq.write_table(pa.Table.from_pylist(data,schema=schema),target,compression='zstd',compression_level=9)
    if pq.read_table(target).to_pylist()!=data:
        raise ValueError('export mismatch')
    print('Verified',len(data),'new requests.')
