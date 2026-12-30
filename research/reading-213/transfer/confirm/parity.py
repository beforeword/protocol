"""Replay all checked decisions using Node. No answer key crosses the CLI."""
from itertools import islice
from pathlib import Path
import json,sys,hashlib
here=Path(__file__).resolve().parent
sys.path.insert(0,str(here.parents[3]/'integrations/reading213/order'))
from replay import invoke,require,unique_keys

def check(path):
    data=path.read_bytes()
    expected=json.loads((here/'summary.json').read_bytes())
    require(hashlib.sha256(data).hexdigest()==expected['rows_sha256'],'Unexpected input')
    rows=[json.loads(line,object_pairs_hook=unique_keys)for line in data.splitlines()]
    index={(r['cohort'],r['id']):r for r in rows}
    require(len(index)==len(rows)==14400,'Incomplete input')
    def batches():
        for r in rows:
            twin=index[r['cohort'],r['mirror']]
            require(twin['mirror']==r['id'] and r is not twin,'Unmatched reversal')
            for m in range(4):
                raw=[r['text'],r['scores'][m],twin['scores'][m],r['answers'][m][2],twin['answers'][m][2]]
                yield raw,[twin['text'],r['answers'][m][4]]
    items=batches()
    count=0
    while batch:=list(islice(items,4096)):
        outputs=invoke([x[0] for x in batch],checked=True)
        require(outputs==[x[1]for x in batch],'Disagreement in checked reader')
        count+=len(outputs)
    require(count==57600,'Wrong number of decisions')
    print('PASS',count,'checked readings in JavaScript and Python')
if __name__=='__main__':check(Path(sys.argv[1]))
