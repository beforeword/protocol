"""No socket, credentials, inference or persistent output. All replies are synthetic."""
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch
import io
import runpy
import unittest

R = runpy.run_path(str(Path(__file__).with_name('run.py')))
work, items = R['suite']()
plan = R['manifest'](('fixture','a'*40,'8080'),work)


class Offline(unittest.TestCase):
    def setUp(self):
        blocked = patch('socket.socket',side_effect=AssertionError('unexpected socket'))
        blocked.start()
        self.addCleanup(blocked.stop)
        temp = TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.out = Path(temp.name)/'logs'
        self.count = 0

    def backend(self, req, timeout):
        r, j = divmod(self.count,48)
        self.count += 1
        self.assertEqual(req.full_url,'http://127.0.0.1:8080/v1/chat/completions')
        self.assertFalse(req.has_header('Authorization'))
        self.assertEqual(timeout,145)
        _, uid, system, question = work[j]
        self.assertEqual(R['decode'](req.data), dict(model=plan['model'],temperature=0,stream=False,
            max_tokens=256,messages=[dict(role='system',content=system),dict(role='user',content=question)]))
        item = items[uid[:3]]
        answer = item['form'] if item['target'] is None else item['target']
        if r==1 and j==43:
            answer='0 '
        choice=dict(message=dict(content=answer,role='assistant'),
                    finish_reason='length' if r==2 and j==42 else 'stop')
        return io.BytesIO(R['encode'](dict(model=plan['model'],choices=[choice])))

    def test_offline(self):
        with patch('urllib.request.OpenerDirector.open',side_effect=self.backend):
            with patch('sys.argv',['run.py','run',str(self.out),'--model','fixture','a'*40,'8080']), patch('builtins.print'):
                with self.assertRaises(SystemExit) as exit_code:
                    R['main']()
                self.assertEqual(exit_code.exception.code,2)
            with self.assertRaises(FileExistsError):
                R['record'](self.out,plan,work)
        self.assertEqual(self.count,144)
        result=R['recount'](self.out)
        self.assertEqual([r['repeat'] for r in result['runs']],[1,2,3])
        self.assertEqual([r['q43_q44'] for r in result['runs']],['1/0','other','incomplete'])
        self.assertEqual([r['matched'] for r in result['runs']],[48,47,47])
        self.assertEqual(result['stability']['changed'],['Q44'])
        self.assertEqual(result['stability']['incomplete'],['Q43'])
        self.assertEqual(len(result['stability']['matched_all_three']),46)
        self.assertFalse(result['full_pass'])
        self.assertEqual(result['totals']['matched'],142)
        with patch('sys.argv',['run.py','verify',str(self.out)]), patch('builtins.print'):
            with self.assertRaises(SystemExit) as exit_code:
                R['main']()
            self.assertEqual(exit_code.exception.code,2)
            (self.out/'summary.json').write_bytes(b'{}')
            with self.assertRaisesRegex(ValueError,'summary mismatch'):
                R['main']()
        first = self.out/'out01.jsonl'
        first.write_bytes(first.read_bytes().replace(b'Q43',b'Q41',1))
        with self.assertRaises(ValueError):
            R['recount'](self.out)

    def test_stable_mismatch(self):
        def one_bad(args, prompt):
            _,uid,_,_=prompt
            item=items[uid[:3]]
            text='0' if uid.startswith('Q43') else item['form']
            return dict(id=uid,status='ok',finish_reason='stop',reported_model=args.model,answer=text)
        with patch.dict(R['H'],{'send':one_bad}), patch('builtins.print'):
            with patch('sys.argv',['run.py','run',str(self.out),'--model','fixture','a'*40,'8080']):
                R['main']()
            with patch('sys.argv',['run.py','verify',str(self.out),'--require-pass']):
                with self.assertRaises(SystemExit) as exit_code:
                    R['main']()
                self.assertEqual(exit_code.exception.code,3)
        result=R['recount'](self.out)
        self.assertEqual(len(result['stability']['identical']),48)
        self.assertEqual(len(result['stability']['matched_all_three']),47)
        self.assertEqual(result['totals']['pair_pass'],0)

    def test_version(self):
        with patch('urllib.request.OpenerDirector.open',
                   return_value=io.BytesIO(b'{"model":"wrong","choices":[{"message":{"content":"1","role":"assistant"},"finish_reason":"stop"}]}')):
            with self.assertRaisesRegex(ValueError,'wrong model alias'):
                R['record'](self.out,plan,work)
        with self.assertRaises(ValueError):
            R['manifest'](('other','main','8080'),work)


if __name__=='__main__':
    unittest.main()
