"""Recreate the public response viewer and Hugging Face table. Requires pyarrow for Parquet only."""
import argparse, json, runpy
from pathlib import Path
from hashlib import sha256

HERE=Path(__file__).resolve().parent

def export(out,parquet):
    audit=runpy.run_path(str(HERE/'audit.py'))
    config,items=audit['study']()
    items_main=items[:1000]
    summary=json.loads((HERE/'summary.json').read_bytes())
    viewer=dict(models=[m['id'] for m in config],
                tasks=[[t[k] for k in ('id','section','prompt','target','split')] for t in items_main],runs={})
    rows=[]
    for run in summary['runs']:
        check,details=audit['read_run'](run,items)
        if check!=run:
            raise ValueError('Changed counts')
        records=[json.loads(line) for line in (HERE/run['file']).read_bytes().splitlines()] if run['rows'] else []
        key=f"{run['index']}-{run['mode']}-{run['round']}"
        answers=viewer['runs'][key]=[]
        for i,(item,obs,_) in enumerate(details[:1000]):
            r=records[i] if i<len(records) else [item['id'],None,None,None,None]
            answers.append([obs['status'],r[2],obs['matched'],obs['exact']])
            rows.append(dict(task_id=item['id'],model=run['model'],instruction=run['mode'],repeat=run['round'],
                section=item['section'],family=item['family'],partition=item['split'],prompt=item['prompt'],
                target=item['target'],response=r[2],status=obs['status'],matched=obs['matched'],exact=obs['exact'],
                operation=item['op'],finish_reason=r[1],error_type=r[5] if len(r)>5 else None,
                prompt_tokens=r[3] if r[1] not in ('error',None) else None,
                completion_tokens=r[4] if r[1] not in ('error',None) else None,
                gate='missing' if obs['status']=='missing' else ('PASS' if obs['exact'] else 'HALT'),
                file=run['file'],log_sha256=run['sha256'],line=i+1,lock_sha256=summary['lock_sha256']))
    if len(rows)!=18000 or len(viewer['runs'])!=18:
        raise ValueError('Incomplete schedule')
    out.mkdir(exist_ok=True,parents=True)
    path=out/'wave68-replies.json'
    path.write_bytes(json.dumps(viewer,ensure_ascii=False,separators=(',',':')).encode()+b'\n')
    print(path,sha256(path.read_bytes()).hexdigest())
    if parquet:
        import pyarrow as pa
        import pyarrow.parquet as pq
        schema=pa.schema([(k, pa.int64() if k in ('repeat','line','prompt_tokens','completion_tokens') else
                          pa.bool_() if k in ('exact','matched') else pa.string()) for k in rows[0]])
        tab=pa.Table.from_pylist(rows,schema=schema)
        path=out/'wave68.parquet'
        pq.write_table(tab,path,compression='zstd',row_group_size=1000)
        if pq.read_table(path).to_pylist()!=rows:
            raise ValueError('Parquet round trip')
        print(path,len(rows),sha256(path.read_bytes()).hexdigest())
    print('Scheduled',len(rows),'recorded',sum(x['status']!='missing' for x in rows))

if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('out',type=Path)
    parser.add_argument('--parquet',action='store_true')
    args=parser.parse_args()
    export(args.out,args.parquet)
