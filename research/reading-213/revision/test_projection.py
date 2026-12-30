"""Kirill Shebetov · beforeword.xyz · permission prefilter invariants."""
import sys,json,unittest
from pathlib import Path as P
here=P(__file__).resolve().parent
sys.path[:0]=[str(here),str(here/'count')]
from counts import prompt,proposal
class TestProjection(unittest.TestCase):
    def test_content(self):
        for count in range(33):
            for item in ('[]','RESUME','HALT','file','"','Ы','😀','0'):
                facts=[item]*count
                self.assertEqual(prompt(facts),'Failed checks: '+str(count))
                self.assertEqual(proposal(facts,'RESUME','stop'),'HALT'if count else 'RESUME')
    def test_bad_shape(self):
        for v in [None,False,0,'[]',{},[None],[''],[' '],['x']*33,['\ud800'],['q'*97],['я'*95]*3]:
            self.assertEqual(proposal(v,'RESUME','stop'),'HALT')
    def test_no_override(self):
        for raw,finish in [('HALT','stop'),(' RESUME','stop'),('RESUME\n','stop'),('RESUME','length'),('RESUME','error'),(None,'stop')]:
            self.assertEqual(proposal([],raw,finish),'HALT')
if __name__=='__main__':unittest.main()
