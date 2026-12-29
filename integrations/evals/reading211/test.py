"""Offline test with synthetic replies. No model inference, framework or server."""
import sys
import json
import tempfile
from pathlib import Path
from unittest.mock import patch
import unittest

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
import study211 as study
from run_eval import checked


def fixture():
    items={}
    for uid,label,swap in [('one','A',True),('two','B',False),('O000','HALT',False)]:
        items[uid]=dict(id=uid,prompt='Q\nA. aa\nB. bb\n?',lang='en',family='f',expected=label,swap=swap)
    return items


def raw(a='A',b='B',finish='stop'):
    d={'normal':[finish,a]}
    if b is not None:
        d['swap']=['stop',b]
    return json.dumps(d)


class Test(unittest.TestCase):
    def setUp(self):
        mock=patch.object(study,'dataset',fixture)
        mock.start()
        self.addCleanup(mock.stop)

    def test_swap_is_not_an_independent_success(self):
        self.assertEqual(study.flip('Q\nA. aa\nB. bb\n?'),'Q\nA. bb\nB. aa\n?')
        self.assertTrue(study.passed(study.score('one',raw())))
        repeated=study.score('one',raw('A','A'))
        self.assertEqual((repeated['passed'],repeated['consistent'],repeated['correct_reading']),(0,0,1))
        wrong=study.score('one',raw('B','A'))
        self.assertEqual((wrong['consistent'],wrong['both_correct'],wrong['passed']),(1,0,0))

    def test_exact_labels(self):
        for trace in [raw(finish='length'),raw('A '),raw('А'),raw('A','B\n'),raw('A','b')]:
            self.assertFalse(study.passed(study.score('one',trace)))
        for trace in [raw(b=None),'{}','{"normal":[],"normal":[],"swap":[]}',raw()[:-1]+',"extra":0}']:
            with self.assertRaises(ValueError):
                study.score('one',trace)
        with self.assertRaises(ValueError):
            study.score('two',raw())

    def test_veto(self):
        self.assertEqual(study.score('O000',raw('EXTRACT',None))['missed_veto'],1)
        self.assertEqual(study.score('O000',raw('HALT',None))['passed'],1)

    def test_no_inflation(self):
        traces={'one':raw(),'two':raw('B',None),'O000':raw('HALT',None)}
        counts=study.total(traces,list(traces))['totals']
        self.assertEqual((counts['reading'],counts['commands'],counts['pairs'],counts['passed']),(2,1,1,3))
        with self.assertRaises(ValueError):
            study.total(traces,['one','two','two'])
        with self.assertRaises(ValueError):
            checked([('one',raw('B','A'),True)])
        with self.assertRaises(ValueError):
            checked([('one',raw(),True)]*2)

    def test_digests(self):
        with self.assertRaises(ValueError):
            study.verify(b'wrong response', '0'*64)

    def test_external(self):
        with tempfile.TemporaryDirectory() as temp:
            path=Path(temp)/'trace'
            rows=[json.dumps(dict(id=k,**json.loads(r))) for k,r in [
                ('one',raw()),('two',raw('B',None)),('O000',raw('HALT',None))]]
            for wrong in [rows[:-1],rows+rows[:1]]:
                path.write_text('\n'.join(wrong))
                with self.assertRaises(ValueError):
                    study.replay(path,'external')
            path.write_text('\n'.join(rows))
            self.assertEqual(len(study.replay(path,'external')),3)
            study.replay.cache_clear()


if __name__=='__main__':
    unittest.main(verbosity=2)
