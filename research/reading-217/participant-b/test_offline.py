"""No server needed. All endpoint replies in this module are synthetic."""
from collections import Counter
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
        for name, logical in [('smoke', 30), ('full', 14000), ('replay217', 2000), ('study', 16000)]:
            p = r.plan(name)
            self.assertEqual((p['logical'], p['maxPosts']), (logical, 3*logical))
            with redirect_stdout(io.StringIO()) as log:
                r.main(['--plan', name])
                with self.assertRaises(r.Invalid):
                    r.main(['--plan', name, '--send', str(logical)])
            self.assertIn('Dry run', log.getvalue())
        with redirect_stdout(io.StringIO()) as log:
            r.main([])
        self.assertIn('90 HTTP POSTs', log.getvalue())
        with self.assertRaises(r.Invalid):
            r.main(['--replay', 'never-opened', '--send', '90'])

    def test_reference_checks(self):
        with self.assertRaises(r.Invalid):
            r.checked('inputs.json', '0'*64)
        lock = json.loads((r.REF/'lock.json').read_bytes())
        self.assertEqual(lock['version'], '2.17.1')
        self.assertEqual(len(r.DATA['lines']), 10000)
        self.assertEqual(len(set(r.DATA['control'])), 2000)
        self.assertEqual(len(set(q[0] for q in r.LEGACY)), 2000)

    def test_full_schedule_with_synthetic_echo(self):
        p = r.plan('full')
        rows = []
        expected = []
        for mode in ['f2', 'f0', 'f1']:
            ids = list(range(10000)) if mode == 'f2' else r.DATA['control']
            for offset in range(0, len(ids), 1000):
                for lang in ['en', 'ru']:
                    expected.extend((mode, i) for i in ids[offset:offset+1000] if r.DATA['lines'][i][0] == lang)
        for request in r.schedule(p):
            mode, lang, source = request['mode'], request['lang'], request['source']
            self.assertEqual([lang, source, request['family']], r.DATA['lines'][request['id']])
            q = r.messages(request)
            instruction = ('Repeat only the following line exactly as written.' if lang == 'en'
                           else 'Повтори только следующую строку без изменений.')
            self.assertEqual(q[-1], dict(role='user', content=instruction+'\n'+source))
            self.assertEqual(len(q), 1 if mode == 'f0' else 2)
            if mode != 'f0':
                rule = r.RULES[lang]
                if mode == 'f1':
                    start = 'Return the last line' if lang == 'en' else 'Верни последнюю строку'
                    rule = rule[rule.index(start):]
                self.assertEqual(q[0], dict(role='system', content=rule))
            rows.append(r.row(request, reply(source)))
        self.assertEqual([(q['mode'], q['id']) for q in rows], expected)
        self.assertEqual(len(rows), 14000)
        for lang, total, subset in [('all',10000,2000), ('en',8000,1600), ('ru',2000,400)]:
            result = r.results(p, rows, lang)
            for mode, n in [('f2',total), ('f0',subset), ('f1',subset)]:
                self.assertEqual(result['modes'][mode]['unicode']['same'], n)
                for group in result['families'].values():
                    self.assertEqual(group['modes'][mode]['unicode']['same'], n//5)
            for key in ('f2_f0', 'f2_f1', 'f1_f0'):
                self.assertEqual(result['paired'][key]['both'], subset)

    def test_smoke_covers_each_group_and_language(self):
        p, _ = smoke()
        self.assertEqual(len(set(p['ids']['f2'])), 10)
        self.assertEqual(p['ids']['f2'], p['ids']['f0'])
        self.assertEqual(p['ids']['f2'], p['ids']['f1'])
        self.assertTrue(set(p['ids']['f0']) <= set(r.DATA['control']))
        self.assertEqual(Counter((q['mode'], q['lang'], q['family']) for q in r.schedule(p)),
                         {(m,l,f):1 for m in ('f2','f0','f1') for l in ('en','ru') for f in r.FAMILIES})

    def test_legacy_is_separate(self):
        p = r.plan('replay217')
        rows = [r.row(q, reply(q['source'])) for q in r.schedule(p)]
        self.assertEqual(len(rows), 2000)
        self.assertEqual(Counter((q['id'], q['lang'], q['source']) for q in rows),
                         Counter(tuple(q) for q in r.LEGACY))
        for q in rows:
            self.assertEqual(q['mode'], 'f3')
            self.assertEqual(q['messages'][0], dict(role='system', content=r.RULES[q['lang']]))
        for lang, n in [('all', 2000), ('en', 1600), ('ru', 400)]:
            result = r.results(p, rows, lang)
            self.assertEqual(result['paired'], {})
            self.assertEqual(list(result['modes']), ['f3'])
            self.assertEqual(result['modes']['f3']['unicode']['same'], n)

    def test_study_against_frozen_retest_schedule(self):
        a = dict(lines={i: (lang, text) for i, lang, text in r.LEGACY},
                 control=[i for i, _, _ in r.LEGACY])
        expected = []
        for arm, j, batch in r.FUNCS['tasks'](r.DATA, a):
            self.assertEqual(len(batch), 1000)
            expected.extend((f'f{arm}', 'A' if arm == 3 else 'B', i, lang, text)
                            for i, lang, text in sorted(batch, key=lambda x: x[1]))
        p = r.plan('study')
        rows = [r.row(q, reply(q['source'])) for q in r.schedule(p)]
        self.assertEqual([(q['mode'], q['dataset'], q['id'], q['lang'], q['source']) for q in rows], expected)
        self.assertEqual(len(rows), 16000)
        self.assertTrue(set(p['ids']['f3']) & set(p['ids']['f0']))
        self.assertFalse({q['source'] for q in rows[:2000]} & {q['source'] for q in rows[2000:]})
        stats = r.results(p, rows, 'all')
        self.assertEqual(stats['modes']['f3']['unicode']['same'], 2000)
        self.assertEqual(set(stats['paired']), {'f2_f0','f2_f1','f1_f0'})
        for pair in stats['paired'].values():
            self.assertEqual(pair['n'], 2000)
        for family in stats['families'].values():
            self.assertNotIn('f3', family['modes'])

    def test_exact_additional_ascii_quotes(self):
        source = '“test”'
        answers = [source, '"' + source + '"', '“' + source + '”', '"' + source, '""' + source + '""', '']
        rows = [r.row(dict(mode='f2', id=0, lang='en', source=source), reply(text)) for text in answers]
        stats = r.count(rows, len(rows))
        self.assertEqual(stats['extraQuotes'], 1)
        self.assertEqual(stats['unicode'], dict(n=5, same=1, different=4))
        self.assertEqual(stats['excluded'], dict(empty=1))

    def test_pairs_only_at_common_positions(self):
        p, _ = smoke()
        texts = [('x','y',''), ('x','x','y'), ('y','x','x'), ('y','y','x'), ('x','','x')]
        rows = []
        for i, case in zip(p['ids']['f0'], texts):
            lang, _, family = r.DATA['lines'][i]
            for mode, text in zip(('f0','f2','f1'), case):
                rows.append(r.row(dict(mode=mode, id=i, lang=lang, family=family, source='x'), reply(text)))
        a = r.results(p, rows, 'all')
        self.assertEqual(a['paired']['f2_f0'], dict(planned=10,n=4,both=1,neither=1,gain=1,loss=1,first=2,second=2))
        self.assertEqual(a['paired']['f2_f1']['n'], 3)
        self.assertEqual(a['paired']['f1_f0']['n'], 4)
        self.assertEqual(a['modes']['f2']['excluded'], dict(empty=1))
        self.assertEqual(a['modes']['f2']['unobserved'], 5)
        for x, y in [('ü','u\u0308'),('x ','x'),('x\n','x'),('A','А'),('a b','a\u00a0b')]:
            self.assertEqual(r.grade(dict(source=x, reply=reply(y))), 0)

    def test_no_retry_of_differences_length_or_screened_text(self):
        q = dict(mode='f2', id=0, lang='en', source='test')
        sequence = iter([ValueError(), OSError(), fake('different'), fake(None,'length'), fake('<think>'),
                         fake('dummy-secret'), fake('  X\n'), fake('api_key=private'), fake('x'*65),
                         fake(None, 'content_filter'), fake('x'*64)])
        def post(url, key, payload):
            self.assertNotIn(key, r.wire(payload))
            item = next(sequence)
            if isinstance(item, Exception):
                raise item
            return item
        t = transport(post)
        self.assertEqual(t(q)['retries'], 2)
        self.assertEqual(t(q)['state'], 'length')
        for _ in range(6):
            self.assertEqual(t(q)['state'], 'withheld')
        self.assertEqual(t(q)['text'], 'x'*64)
        self.assertEqual(t.posts, 11)
        for raw in [fake('unsafe', reasoning_content='internal'), fake('unsafe', refusal='no'),
                    fake('unsafe', tool_calls=[1]), dict(fake('test'), model='wrong')]:
            with self.assertRaises(ValueError):
                r.parse_reply(raw, 'fixture', '', 0)

    def test_replay_validates_grade_prompt_and_digest(self):
        p, meta = smoke()
        def post(url, key, payload):
            return fake('different')
        with tempfile.TemporaryDirectory(dir=Path(__file__).parent) as temp:
            out = Path(temp)/'local'
            summary = r.run(meta, p, transport(post), out)
            self.assertEqual(summary, r.replay(out))
            self.assertTrue(summary['scheduleComplete'])
            with self.assertRaises(FileExistsError):
                r.run(meta, p, transport(post), out)
            path = out/'records.jsonl'
            original = path.read_bytes()
            path.write_bytes(original.replace(b'different', b'changed!', 1))
            with self.assertRaises(r.Invalid):
                r.replay(out)
            for before, after in [(b'"unicode":0', b'"unicode":1'), (b'"role":"user"', b'"role":"assistant"')]:
                path.write_bytes(original.replace(before, after, 1))
                summary['recordsSHA256'] = r.record_digest(out)
                (out/'summary.json').write_text(r.wire(summary), encoding='utf-8')
                with self.assertRaises(r.Invalid):
                    r.replay(out)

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
            self.assertEqual(summary['all']['modes']['f2']['unobserved'],7)
            for f in out.iterdir():self.assertNotIn('dummy-secret',f.read_text(encoding='utf-8'))
        t=transport(broken)
        t.cap=1
        with self.assertRaises(r.Invalid):
            t(dict(mode='f2',id=0,lang='en',source='x'))
        self.assertEqual(t.posts,1)

    def test_cli_with_injected_transport(self):
        def post(url,key,payload):
            self.assertNotIn('cache_prompt',payload)
            self.assertEqual(payload['seed'],42)
            self.assertEqual(payload['max_tokens'],48)
            self.assertTrue(url.hostname=='127.0.0.1' and key=='dummy-secret')
            q=payload['messages'][-1]['content']
            return fake(q.split('\n',1)[1])
        variables={'BEFOREWORD_ENDPOINT':'http://127.0.0.1:8080/v1/chat/completions',
                   'BEFOREWORD_API_KEY':'dummy-secret'}
        with tempfile.TemporaryDirectory(dir=Path(__file__).parent) as temp, patch.object(r.os, 'environ', variables), \
             patch.object(r, 'http_post', side_effect=post) as transport, redirect_stdout(io.StringIO()) as status:
            out=Path(temp)/'cli'
            args=['--model','fixture','--runtime','synthetic','--standard','--out',str(out)]
            r.main(args)
            self.assertFalse(out.exists())
            self.assertEqual(transport.call_count,0)
            r.main(args+['--send','90'])
            self.assertEqual(transport.call_count,30)
            r.main(['--replay',str(out)])
            self.assertEqual(transport.call_count,30)
            text=status.getvalue()+''.join(f.read_text(encoding='utf-8') for f in out.iterdir())
            self.assertNotIn('dummy-secret',text)
            self.assertNotIn('127.0.0.1',text)
            self.assertEqual(r.replay(out)['all']['modes']['f2']['unicode']['same'],10)

    def test_endpoint_validation_without_network(self):
        for url in ('http://127.0.0.1:8080/v1/chat/completions','http://[::1]/v1/chat/completions',
                    'https://example.invalid/v1/chat/completions'):
            self.assertTrue(r.endpoint(url))
        for url in ('http://example.invalid/v1/chat/completions','https://user:test@example.invalid/chat/completions',
                    'https://example.invalid/chat/completions?token=test','https://example.invalid/v1/'):
            with self.assertRaises(r.Invalid): r.endpoint(url)


if __name__ == '__main__':
    unittest.main()
