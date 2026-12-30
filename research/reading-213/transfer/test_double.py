import unittest,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
import double as d
class Test(unittest.TestCase):
 def test_reverse(self):
    src='Beforeword?\nA.  А 🐾\nB. е\u0301 '
    swapped='Beforeword?\nA. е\u0301 \nB.  А 🐾'
    self.assertEqual(d.reverse_order(src),swapped)
    self.assertEqual(d.reverse_order(swapped),src)
    calls=[]
    def reply(q):
        calls.append(q)
        return 'B-3'if q==src else 'B-5'
    self.assertEqual(d.read(src,reply),'A')
    self.assertEqual(calls,[src,swapped])
 def test_ties_and_failures(self):
    for x in ['A10','A-22','A!','A?','A1000',None,'','HALT','RESUME','B-88']:
        self.assertEqual(d.choose('A10',x),'A')
    for x in [None,'A','AA2','B9.0','RESUME']:
        self.assertIsNone(d.choose(x,'A5'))
    self.assertEqual(d.choose('B-2','B-5'),'A')
    self.assertEqual(d.choose('A5','A7'),'B')
 def test_rejection(self):
    for x in ['','a\nA. 3\nB. 3','a\nA. x\nB. y\nz','a\nA.  \nB. b']:
        with self.assertRaises(ValueError):d.reverse_order(x)
if __name__=='__main__':unittest.main()
