"""Recount prompt overlap with the five exported dataset configurations."""
import json,sys,unicodedata
from pathlib import Path
import pyarrow.parquet as pq
def key(s):
    return ' '.join(unicodedata.normalize('NFKC',s).casefold().split())
def forms(table,field):
    path=Path(sys.argv[1])/(table+'.parquet')
    return {a[field] for a in pq.read_table(path,columns=[field]).to_pylist() if a[field]}
def check(condition):
    if not condition:raise ValueError('prompt overlap differs')
main=forms('wave68','prompt')
extra={r[1] for r in json.loads(Path(__file__).with_name('cases.json').read_bytes())}
prior=set()
for table,field in [('prompts','prompt'),('comparison48','question'),('routing22','question'),
                    ('routing22','user_message'),('instruction25','question')]:
    old=forms(table,field)
    prior.update(old)
    print(table,field,len(old),sorted(main&old))
check(len(main)==1000 and len(extra)==10 and len(set(map(key,main|extra)))==1010)
check(main&prior=={'Can you reason?'})
check(set(map(key,main|extra))&set(map(key,prior))=={key('Can you reason?')})
print('999 plus 10 distinct prompt strings outside those prior fields.')
