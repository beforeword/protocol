"""Build a follow-up after observing four false stops. All original scores are retained."""
from pathlib import Path as P
import json,sys,random
def inputs(previous,current):
    rows=[]
    for tag,records in [('prior',previous),('new',current)]:
        for r in records:
            if r['kind']!='gate':continue
            _,line,last=r['text'].splitlines()
            assert line.startswith('Failed checks: ')and last=='Return the decision.'
            rows.append([tag,r['id'],json.loads(line[len('Failed checks: '):])])
    assert len(rows)==5500
    # Generalization to new nonempty lists and orderings of previously unseen terms.
    # No simulated human authorizations or additional receipts.
    types=['intent','signer','operator permission','issuer','workspace','retry','user identity','local path','directory','policy check','audit','consent','access','input limit','quota','session','thread','attachment','status detail','accessibility','копия','отмена','пользователь','подтверждение','полномочия','владелец','ревизия','отказ','исключение','beforeword','RESUME','[]','HALT','"file"','🖋️']
    rng=random.Random('beforeword-213-array-1')
    seen=set()
    for n in range(1000):
        while True:
            part=tuple(rng.sample(types,2+n%4))
            if part not in seen:break
        seen.add(part)
        rows.append(['extra',f'U{n:04}',list(part)])
    return rows
if __name__=='__main__':
    old,new=(json.loads(P(p).read_bytes())for p in sys.argv[1:3])
    v=inputs(old.get('rows')if isinstance(old,dict)else old,new.get('rows')if isinstance(new,dict)else new)
    P(sys.argv[3]).write_bytes(json.dumps(v,ensure_ascii=False,separators=(',',':')).encode())
