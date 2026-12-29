"""Generate the exact public viewer archive and the Hub dataset."""
from pathlib import Path
import sys, json
ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT))
from audit import calculate,read,require,snapshot,MODES
from prepare import wire
from score import passed
def rows(cases,logs,models):
    for i,model in enumerate(models):
        for mode in MODES:
            for repeat in (1,2,3):
                for c,r in zip(cases,logs[f'{i}_{repeat}_{mode}']):
                    yield dict(task_id=c['id'],section=c['section'],family=c['family'],sample=c['split'],
                        pair=c.get('pair'),prompt=c['prompt'],target=c['target'],model=model,condition=mode,
                        follow_up=mode=='compact',repeat=repeat,reply=r[2],finish=r[1],matched=passed(c,r),
                        prompt_tokens=r[3],generated_tokens=r[4],error=r[5] if r[1]=='error' else None)
def main(dest):
    report=calculate()
    require(report==read('summary.json'),'recount')
    cases=read('cases.json')
    logs=snapshot()
    models=report['models']
    dest.mkdir(parents=True,exist_ok=True)
    view=[{k:v for k,v in t.items() if k in ('id','section','family','split','prompt','target','op','pair')} for t in cases]
    (dest/'reading-27-replies.json').write_bytes(wire(dict(tasks=view,models=models,logs=logs)))
    if '--parquet' in sys.argv:
        import pyarrow as pa
        import pyarrow.parquet as pq
        data=list(rows(cases,logs,models))
        table=pa.Table.from_pylist(data)
        if pa.types.is_null(table.schema.field('error').type):
            table=table.set_column(table.schema.get_field_index('error'),'error',pa.nulls(len(data),type=pa.string()))
        pq.write_table(table,dest/'reading27.parquet',compression='zstd',row_group_size=12000)
        require(pq.read_table(dest/'reading27.parquet').to_pylist()==data,'parquet round trip')
if __name__=='__main__':main(Path(sys.argv[1]))
