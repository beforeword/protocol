"""Kirill Shebetov · beforeword.xyz · synthetic envelope and mirror checks."""
from copy import deepcopy
from pathlib import Path
import sys
import unittest

sys.path.insert(0,str(Path(__file__).resolve().parent))
from replay import replay, unique_keys


def sample():
    rows=[
        dict(id='x',mirror='y',text='Q\nA. 🐾\nB. اسم',
             scores=['A1','A?',None,'B-4'],
             answers=[['A','B','B'],['A','A','A'],[None,None,None],['B','A','B']]),
        dict(id='y',mirror='x',text='Q\nA. اسم\nB. 🐾',
             scores=['A2','B-5','B0','B-3'],
             answers=[['A','B','A'],['B','B','B'],['B',None,'B'],['B','A','A']])
    ]
    return dict(models=['m1','m2','m3','m4'],modes=['plain','v213','paired'],
                historical=rows,unseen=deepcopy(rows))


class ReplayTests(unittest.TestCase):
    def test_no_key_required(self):
        doc=sample()
        self.assertEqual(replay(doc),{'historical':8,'unseen':8})
        for r in doc['unseen']:
            r.update(expected='invalid key',cluster='arbitrary',family='arbitrary')
        self.assertEqual(replay(doc),{'historical':8,'unseen':8})

    def test_blind_file_is_separate(self):
        doc=sample()
        doc['blind']=doc.pop('unseen')
        with self.assertRaises(ValueError):
            replay(doc)
        del doc['historical']
        self.assertEqual(replay(doc),{'blind':8})
        with self.assertRaises(ValueError):
            replay(doc,complete=True)
        rows=doc['blind']
        def pair(i):
            return [{**row,'id':row['id']+str(i),'mirror':row['mirror']+str(i),
                     'text':str(i)+row['text']} for row in rows]
        doc['blind']=[row for i in range(600) for row in pair(i)]
        self.assertEqual(replay(doc,complete=True),{'blind':4800})
        doc['modes'].reverse()
        with self.assertRaises(ValueError):
            replay(doc,complete=True)
        doc['modes'].reverse()
        for target, source in zip(doc['blind'][:2], doc['blind'][2:4]):
            target['text'] = source['text']
        with self.assertRaisesRegex(ValueError, 'duplicate display'):
            replay(doc, complete=True)

    def test_baseline_mismatch_and_duplicate_keys_rejected(self):
        for position, wrong in [(0, 'B'), (1, None), (2, 'A')]:
            doc=sample()
            doc['historical'][0]['answers'][position][0]=wrong
            with self.assertRaisesRegex(ValueError, 'Plain answer'):
                replay(doc)
        with self.assertRaisesRegex(ValueError, 'Ambiguous'):
            unique_keys([('scores', ['A?']), ('scores', ['B-12'])])

    def test_mismatch_rejected(self):
        doc=sample()
        doc['unseen'][1]['answers'][3][2]='B'
        with self.assertRaises(ValueError):
            replay(doc)

    def test_swapped_content_must_match_exactly(self):
        doc=sample()
        doc['historical'][0]['text']+=' '
        with self.assertRaises(ValueError):
            replay(doc)

    def test_incomplete_envelopes(self):
        for field,value in [('id','y'),('mirror','x'),('mirror','z'),('scores',[]),
                            ('scores',['A?',None,None,'A01']),('answers',[])]:
            doc=sample()
            doc['historical'][0][field]=value
            with self.assertRaises(ValueError):
                replay(doc)
        with self.assertRaises(ValueError):
            replay(sample(),complete=True)


if __name__=='__main__':
    unittest.main()
