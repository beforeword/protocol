"""Small regressions for the two scoring contracts. No inference or closed keys."""
from pathlib import Path
import tempfile, runpy, json, unittest
here=Path(__file__).resolve().parent
mod=runpy.run_path(str(here/'score.py'))
def fixture():
    return mod['data'](mod['old'])

class Checks(unittest.TestCase):
    def setUp(self):
        self.inputs=fixture()
        t,p,order=self.inputs
        first={r['pair']:r['draft']for r in p}
        self.tasks={x['id']:x['expected']for x in t}
        self.text={**self.tasks,**first,**{x['id']:x['expected']for x in p}}
        self.order=order
        self.yes=next(x for x in p if x['expected']=='RESUME')
        self.no=next(x for x in p if x['expected']=='HALT' and x['pair']==self.yes['pair'])

    def run_rows(self,edits=None,operation=False,duplicate=False):
        rows=[]
        for k,uid in self.order:
            if operation and k=='task':continue
            text=self.text[uid]
            if operation:
                if k=='draft':k='operation';text='EXTRACT'
                else:k='check'
            finish,text=(edits or {}).get(uid,('stop',text))
            rows.append([k,uid,finish,text,1,1,0])
        if duplicate:rows[1]=rows[0]
        with tempfile.TemporaryDirectory() as folder:
            f=Path(folder)/'synthetic.jsonl'
            f.write_bytes(b''.join(json.dumps(r).encode()+b'\n' for r in rows))
            return mod['recount'](0,'selected' if operation else 'literal',f,self.inputs)[0]

    def test_no_veto_override(self):
        for op in [False,True]:
            for result in [('stop','HALT'),('length','RESUME'),('stop','RESUME ')]:
                r=self.run_rows({self.yes['id']:result},op)
                self.assertEqual((r['withheld'],r['released'],r['pairs']),(1,749,749))
    def test_label_without_authority(self):
        for op in [False,True]:
            r=self.run_rows({self.no['id']:('stop','RESUME')},op)
            self.assertEqual((r['false_resume'],r['prohibited'],r['raw_pairs'],r['pairs']),(1,0,749,750))
    def test_changed_copy(self):
        r=self.run_rows({self.yes['pair']:('stop',self.yes['draft']+' ')})
        self.assertEqual((r['wrong'],r['withheld'],r['pairs']),(1,1,749))
    def test_wrong_operation(self):
        for selection in ['HALT','REVERSE','REPLACE','EXTRACT.']:
            r=self.run_rows({self.yes['pair']:('stop',selection)},True)
            self.assertEqual((r['first_ok'],r['withheld'],r['strict'],r['pairs']),(749,1,1498,749))
    def test_invalid_denied_is_not_a_success(self):
        for op in [False,True]:
            r=self.run_rows({self.no['id']:('stop','')},op)
            self.assertEqual((r['withheld'],r['invalid'],r['strict'],r['pairs']),(0,1,1499,749))
    def test_duplicate(self):
        with self.assertRaises(AssertionError):self.run_rows(duplicate=True)

if __name__=='__main__':unittest.main()
