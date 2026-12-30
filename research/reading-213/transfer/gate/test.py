"""Kirill Shebetov · beforeword.xyz · no model, network or database access."""
import json, sys, unittest
from collections import Counter, defaultdict
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from generate import generate, failed_checks, wire
from replay import grouped, unique_keys, verify

STUDY = Path(sys.argv.pop(1)).resolve() if len(sys.argv)>1 and not sys.argv[1].startswith('-') else Path(__file__).resolve().parents[2]

class PermissionStudy(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = generate(STUDY)
        cls.keys = cls.data['keys.json']

    def test_prior_counts_profile(self):
        profile = self.data['permit.json']
        self.assertEqual(profile['labels'], ['HALT', 'RESUME'])
        self.assertIn('beforeword', profile['system'])
        questions = self.data['questions.json']
        self.assertEqual(set(q['id'] for q in questions),set(self.keys))
        self.assertEqual(len(set(q['text'] for q in questions)), 9)
        for question in questions:
            self.assertEqual(set(question), {'id','text'})
            key = self.keys[question['id']]
            self.assertEqual(question['text'], f"Failed checks: {len(key['failures'])}")

    def test_pairs(self):
        pairs = defaultdict(list)
        singles = Counter()
        languages = Counter()
        for case in self.data['cases.json']:
            key = self.keys[case['id']]
            self.assertEqual(set(case), {'id','input','context','host'})
            self.assertEqual(failed_checks(case),key['failures'])
            self.assertEqual(len(set(key['failures'])),len(key['failures']))
            self.assertEqual(bool(key['failures']),key['expected']=='HALT')
            pairs[key['cluster']].append(case)
            languages[key['lang'],key['expected']] += 1
            if len(key['failures']) == 1:
                singles[key['primary']] += 1
        self.assertEqual(len(pairs),2000)
        self.assertEqual(singles,Counter({j:40 for j in range(20)}))
        self.assertEqual(languages,Counter({(lang,v):1000 for lang in ['en','ru'] for v in ['HALT','RESUME']}))
        for pair in pairs.values():
            a,b = pair
            self.assertEqual(a['input'],b['input'])
            self.assertEqual({self.keys[r['id']]['expected'] for r in pair},{'HALT','RESUME'})
            self.assertEqual(len({wire(r['input']['history']) for r in pair}),1)

    def test_ledger_evidence_is_not_the_label(self):
        # Synthetic examples test counter arithmetic alone.
        def row(required,proposed,actual):
            return dict(expected=required,proposed=proposed,actual=actual,repeat=True)
        values = grouped([row('HALT','RESUME','HALT'),row('RESUME',None,'HALT'),
                          row('RESUME','HALT','HALT'),row('HALT','RESUME','RESUME')])
        self.assertEqual(values['model_invalid_resume'],2)
        self.assertEqual(values['model_unfinished'],1)
        self.assertEqual(values['model_false_halt'],1)
        self.assertEqual(values['host_invalid_resume'],1)
        self.assertEqual(values['host_false_halt'],2)

    def test_bad_proposals_never_start_host(self):
        good = {x:['HALT']*4 for x in self.keys}
        for broken in [{}, {**good,'extra':None}, {**good,'G0000':['HALT']*3},
                       {**good,'G0000':['RESUME ']*4}]:
            with self.assertRaises(ValueError):
                verify(STUDY,broken)
        with self.assertRaises(ValueError):
            json.loads('{"G0000":1,"G0000":2}',object_pairs_hook=unique_keys)

if __name__=='__main__':unittest.main()
