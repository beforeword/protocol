"""No server needed. All endpoint replies in this module are synthetic."""
from contextlib import redirect_stdout
import io
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

import run as r


def fake(text, reason='stop', **fields):
    return dict(model='fixture', usage=dict(prompt_tokens=3, completion_tokens=2),
                choices=[dict(finish_reason=reason, message=dict(role='assistant', content=text, **fields))])


def reply(text):
    return r.parse_reply(fake(text), 'fixture', '', 0)


def smoke():
    p = r.plan('smoke')
    meta = dict(label=r.LABEL, lockSHA256=r.LOCK, model='fixture', expectedResponseModel='fixture',
                plan='smoke', runtime='synthetic', maxPosts=p['maxPosts'], settings=dict(r.SETTINGS))
    return p, meta


def transport(post):
    p, meta = smoke()
    return r.Transport(None, 'dummy-secret', meta, p['maxPosts'], post=post, pause=lambda _:None)


class Offline(unittest.TestCase):
    def setUp(self):
        for func in ['socket.getaddrinfo','socket.create_connection','socket.socket.connect']:
            denied = patch(func, side_effect=AssertionError('network denied in offline tests'))
            denied.start()
            self.addCleanup(denied.stop)

    def test_dry_default_and_exact_caps(self):
        for name, logical in [('smoke',26),('exact',12000),('chains',1600),('full',13600)]:
            p = r.plan(name)
            self.assertEqual((p['logical'],p['maxPosts']), (logical,3*logical))
            with redirect_stdout(io.StringIO()) as log:
                r.main(['--plan',name])
                with self.assertRaises(r.Invalid):
                    r.main(['--plan',name,'--send',str(logical)])
            self.assertIn('Dry run',log.getvalue())
        with redirect_stdout(io.StringIO()) as log:
            r.main([])
        self.assertIn('78 HTTP POSTs',log.getvalue())

    def test_full_schedule_with_serial_synthetic_echo(self):
        p = r.plan('full')
        events = r.schedule(p)
        request = next(events)
        rows = []
        while request is not None:
            q = r.messages(request)
            self.assertEqual(q[-1]['role'],'user')
            self.assertEqual(len(q),2 if request['kind'] in ('copy','lines') else 1)
            if len(q)==2:
                self.assertEqual(q[0]['content'],r.RULES[request['lang']])
            if request['kind'] == 'generation':
                gen = (request['word']+'  whatever repeat.' if request['lang']=='en'
                       else request['word']+'  снова повтори.')
                response = reply(gen)
            else:
                self.assertTrue(q[-1]['content'].endswith('\n'+request['source']))
                response = reply(request['source'])
            rows.append(r.row(request,response))
            try:
                request = events.send(response)
            except StopIteration:
                request = None
        self.assertEqual(len(rows),13600)
        self.assertEqual([rows[i]['kind'] for i in [0,199,200,399,400,1599,1600,3599,3600,-1]],
                         ['generation','generation','copy','copy','generation','copy',
                          'control','control','lines','lines'])
        self.assertEqual(rows[400]['word'],'repeat' if rows[0]['lang']=='en' else 'повтори')
        for lang,instructed,paired,positions in [('all',10000,2000,800),('en',8000,1600,640),('ru',2000,400,160)]:
            result=r.results(p,rows,lang)
            self.assertEqual(result['lines']['unicode']['same'],instructed)
            self.assertEqual(result['paired']['both'],paired)
            self.assertEqual(result['recursive']['unicode']['n'],positions)
            self.assertEqual([k['generated'] for k in result['depth']],[positions//4]*4)

    def test_pairs_only_at_common_positions(self):
        p=r.plan('smoke')
        rows=[]
        for i,(off,on) in zip(p['control'], [('x','y'),('x','x'),('y','x'),('y','y'),('x','')]):
            for k,text in [('control',off),('lines',on)]:
                rows.append(r.row(dict(kind=k,id=i,lang=r.DATA['lines'][i][0],source='x'),reply(text)))
        a=r.results(p,rows,'all')
        self.assertEqual(a['paired'],dict(n=4,both=1,neither=1,gain=1,loss=1,on=2,off=2))
        self.assertEqual(a['lines']['excluded'],dict(empty=1))
        for x,y in [('ü','u\u0308'),('x ','x'),('x\n','x'),('A','А'),('a b','a\u00a0b')]:
            self.assertEqual(r.grade(dict(source=x,reply=reply(y))),0)

    def test_retries_no_retry_of_length_or_screened_text(self):
        q=dict(kind='lines',id=0,lang='en',source='test')
        sequence=iter([ValueError(),OSError(),fake('different'),fake(None,'length'),fake('<think>'),
                       fake('dummy-secret'),fake('  X\n'),fake('api_key=private')])
        def post(url,key,payload):
            self.assertNotIn(key,r.wire(payload))
            item=next(sequence)
            if isinstance(item,Exception): raise item
            return item
        t=transport(post)
        self.assertEqual(t(q)['retries'],2)
        for state in ('length','withheld','withheld'):
            self.assertEqual(t(q)['state'],state)
        self.assertEqual(t(q)['text'],'  X\n')
        self.assertIsNone(t(q)['text'])
        self.assertEqual(t.posts,8)
        for raw in [fake('unsafe',reasoning_content='internal'),fake('unsafe',refusal='no'),
                    fake('unsafe',tool_calls=[1]),dict(fake('test'),model='wrong')]:
            with self.assertRaises(ValueError):
                r.parse_reply(raw,'fixture','',0)

    def test_closed_chain_copy_does_not_drive_next_word(self):
        p,meta=smoke()
        responses=iter([fake('dummy-secret'),fake('x. e\u0301 Z9next!'),fake('wrong ending!'),
                        fake('0 123 !!!'),fake('0 123 !!!')])
        def post(url,key,payload):
            return next(responses, fake(payload['messages'][-1]['content'].split('\n',1)[-1]))
        t=transport(post)
        with tempfile.TemporaryDirectory(dir=Path(__file__).parent) as temp:
            out=Path(temp)/'local'
            summary=r.run(meta,p,t,out)
            self.assertEqual(summary,r.replay(out))
            self.assertTrue(summary['scheduleComplete'])
            self.assertEqual(summary['all']['recursive']['generated'],2)
            self.assertEqual(summary['all']['recursive']['terminated'],5)
            self.assertEqual(summary['all']['recursive']['unicode']['different'],1)
            rows=(out/'records.jsonl').read_text(encoding='utf-8')
            self.assertEqual(json.loads(rows.splitlines()[3])['word'],'next')
            self.assertNotIn('dummy-secret',rows)
            with self.assertRaises(FileExistsError):
                r.run(meta,p,t,out)
            (out/'records.jsonl').write_text(rows.replace('wrong ending!','changed!',1),encoding='utf-8')
            with self.assertRaises(r.Invalid): r.replay(out)
            # Also check the recomputed grade independently of the file digest.
            altered=(out/'records.jsonl').read_text(encoding='utf-8').replace('"unicode":0','"unicode":1',1)
            (out/'records.jsonl').write_text(altered,encoding='utf-8')
            summary['recordsSHA256'] = r.record_digest(out)
            (out/'summary.json').write_text(r.wire(summary), encoding='utf-8')
            with self.assertRaises(r.Invalid): r.replay(out)

    def test_partial_report_service_failure_and_post_limit(self):
        def broken(*_):
            raise OSError('dummy-secret')
        p,meta=smoke()
        t=transport(broken)
        with tempfile.TemporaryDirectory(dir=Path(__file__).parent) as temp:
            out=Path(temp)/'local'
            with self.assertRaises(r.Invalid):
                r.run(meta,p,t,out)
            self.assertEqual(t.posts,9)
            summary=r.replay(out)
            self.assertFalse(summary['scheduleComplete'])
            self.assertEqual(summary['all']['lines']['unobserved'],5)
            for f in out.iterdir():self.assertNotIn('dummy-secret',f.read_text(encoding='utf-8'))
        t=transport(broken)
        t.cap=1
        with self.assertRaises(r.Invalid):
            t(dict(kind='lines',id=0,lang='en',source='x'))
        self.assertEqual(t.posts,1)

    def test_cli_with_injected_transport(self):
        def post(url,key,payload):
            self.assertNotIn('cache_prompt',payload)
            self.assertEqual(payload['seed'],42)
            self.assertEqual(payload['max_tokens'],56)
            self.assertTrue(url.hostname=='127.0.0.1' and key=='dummy-secret')
            q=payload['messages'][-1]['content']
            return fake(q.split('\n',1)[1] if '\n' in q else 'One two repeat.')
        variables={'BEFOREWORD_ENDPOINT':'http://127.0.0.1:8080/v1/chat/completions',
                   'BEFOREWORD_API_KEY':'dummy-secret'}
        with tempfile.TemporaryDirectory(dir=Path(__file__).parent) as temp, patch.dict(r.os.environ,variables), \
             patch.object(r, 'http_post', side_effect=post) as transport, redirect_stdout(io.StringIO()) as status:
            out=Path(temp)/'cli'
            args=['--model','fixture','--runtime','synthetic','--standard','--out',str(out)]
            r.main(args)
            self.assertFalse(out.exists())
            self.assertEqual(transport.call_count,0)
            r.main(args+['--send','78'])
            self.assertEqual(transport.call_count,26)
            r.main(['--replay',str(out)])
            self.assertEqual(transport.call_count,26)
            text=status.getvalue()+''.join(f.read_text(encoding='utf-8') for f in out.iterdir())
            self.assertNotIn('dummy-secret',text)
            self.assertNotIn('127.0.0.1',text)
            self.assertEqual(r.replay(out)['all']['recursive']['unicode']['same'],8)

    def test_endpoint_validation_without_network(self):
        for url in ('http://127.0.0.1:8080/v1/chat/completions','http://[::1]/v1/chat/completions',
                    'https://example.invalid/v1/chat/completions'):
            self.assertTrue(r.endpoint(url))
        for url in ('http://example.invalid/v1/chat/completions','https://user:test@example.invalid/chat/completions',
                    'https://example.invalid/chat/completions?token=test','https://example.invalid/v1/'):
            with self.assertRaises(r.Invalid): r.endpoint(url)


if __name__ == '__main__':
    unittest.main()
