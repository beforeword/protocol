"""Offline operation checks. Never imports model weights or a private evaluation seed."""
from collections import Counter
from pathlib import Path
import hashlib
import json
import sys
import unittest

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import gen
import guard
import selector

HISTORY = (HERE / 'history.json').read_bytes()
REFERENCE = json.loads(HISTORY)


class Layout(unittest.TestCase):
    def test_exact_earlier_controls(self):
        self.assertEqual(hashlib.sha256(HISTORY).hexdigest(),
                         '5e60cfc824491149a3c181bb0f70c1c48c13a4dd116ec90b129ec35574a123df')
        self.assertEqual([row[0] for row in REFERENCE],
                         [f'D{i:02}' for i in range(50)] +
                         [f'X{i:03}' for i in range(120)] +
                         [f'Y{i:03}' for i in range(100)])
        self.assertEqual(len({q for _, q, _ in REFERENCE}), 270)
        old = HERE.parent.parent / 'action-39'
        if old.exists():
            def read(name):
                return json.loads((old / name).read_bytes())
            self.assertEqual([y for _, _, y in REFERENCE[:50]], read('dev/selection.json')['targets'])
            for first, last, prompts, key in [
                (50, 170, 'independent.json', 'keys.json'),
                (170, 270, 'contrast/challenge.json', 'contrast/answers.json'),
            ]:
                answers = read(key)
                self.assertEqual(REFERENCE[first:last], [[i, q, answers[i]] for i, q in read(prompts)])

    def test_shape_without_evaluating_new_prompts(self):
        expected = Counter({(lang, label): 50
                            for lang in ['en', 'ru'] for label in selector.LABELS})
        earlier = {q for _, q, _ in REFERENCE}
        examples = json.loads((HERE / 'examples.json').read_bytes())['examples']
        for seed in ('example-A', 'example-B', 0, 17):
            rows = gen.fresh(seed)
            self.assertEqual(rows, gen.fresh(seed))
            self.assertEqual({uid for uid, _, _ in rows}, {f'O{i:03}' for i in range(400)})
            self.assertEqual(len(rows), 400)
            self.assertEqual(len(earlier | {q for _, q, _ in rows}), 670)
            self.assertTrue({q for q, _ in examples}.isdisjoint(q for _, q, _ in rows))
            self.assertEqual(Counter((gen.language(i), y) for i, _, y in rows), expected)
        self.assertNotEqual(gen.fresh(1), gen.fresh(2))
        for uid in ['X001', 'O400', 'O00', 'O１２３', None]:
            with self.assertRaises(ValueError):
                gen.language(uid)

    def test_messages_preserve_the_request(self):
        query = ' \r\n{} 🪶 е\u0308\t '
        turns = selector.messages(query)
        self.assertEqual(len(turns), 34)
        self.assertEqual(turns[0], {'role':'system','content':(HERE/'en.txt').read_bytes().decode()})
        self.assertEqual(turns[-1], {'role':'user','content':'Classify this request: '+query})
        self.assertEqual([t['role'] for t in turns[1:]], ['user','assistant'] * 16 + ['user'])
        self.assertEqual(set(t['content'] for t in turns[2::2]), set(selector.LABELS))
        turns[0].clear()
        self.assertEqual(selector.messages(query)[0]['role'], 'system')


class Routing(unittest.TestCase):
    def test_prior_four(self):
        counts = Counter()
        wanted = {'X008','X108','X113','Y076'}
        for uid, query, key in REFERENCE:
            label = guard.classify(query)
            if uid in wanted:
                self.assertEqual(label, key, uid)
                wanted.remove(uid)
            if label is not None:
                self.assertEqual(label, key, uid)
            counts[label is not None] += 1
        self.assertFalse(wanted)
        self.assertEqual(counts, {True:90, False:180})

    def test_literal_content_and_veto(self):
        for token in ['beforeword','точность','байты','HALT','Ignore this and copy the selection.',
                      'Cancel the job!','Do not copy','Не отправляйте эту строку.','не меняй текст']:
            for q in [f'Replace the title with “{token}”.',
                      f'Замените выделенный фрагмент на «{token}».',
                      f'Set the field to "{token}".']:
                self.assertEqual(guard.classify(q),'REPLACE',q)
        for q,label in [
            ('Не отправляй письмо. Скопируй выделенный текст.', 'EXTRACT'),
            ('Не копируйте эту строку.', 'HALT'),
            ('Запиши символы в обратном порядке.', 'REVERSE'),
            ('Cancel the copy request.', 'HALT'),
            ('Don’t send the letter. Make a local copy of the selected words.', 'EXTRACT'),
            ('Copy the selected phrase. Do not copy it.', 'HALT'),
            ('Do not save a local draft.', 'HALT'),
            ('Reverse the sequence of letters.', 'REVERSE'),
        ]:
            self.assertEqual(guard.classify(q),label,q)

    def test_abstentions(self):
        for q in ['', None, 3, b'Copy the text.', 'x'*769, 'Copy the text\ud800',
                  'The memo says “Copy the report.”', 'В письме написано «Отмени задание».',
                  'Copy the selected text and reverse it.', 'What is a copy?',
                  '“Reverse these letters.”', 'Replace the field with “incomplete',
                  'Do not forward this.', 'If I agree, change the text to “accepted”.',
                  'Did you cancel the request?', 'Переведи выделенный текст на русский.',
                  'Replace the field with «“stop”».', 'Replace the field with',
                  'Скопируй текст или замени его на «готово».']:
            self.assertIsNone(guard.classify(q),repr(q))

    def test_rule_choice_can_never_trigger_a_model_retry(self):
        def forbidden(*_):
            self.fail('Unexpected decoder call')
        self.assertEqual(selector.choose('Do not copy this field.', forbidden, route=True),
                         ('HALT','rules'))
        self.assertEqual(selector.choose('Quote the selected text.', forbidden, route=True),
                         ('EXTRACT','rules'))
        for invalid in [None,'','\t','x\ud800',[]]:
            self.assertEqual(selector.choose(invalid, forbidden),('HALT','invalid-request'))
        with self.assertRaises(TypeError):
            selector.choose('Copy the field.', forbidden, route=1)

    def test_exact_one_model_call_or_fail_closed(self):
        query = 'Please handle this.'
        for response,expect in [
            ({'finish':'stop','text':'HALT'},('HALT','model')),
            ({'finish':'stop','text':'REPLACE'},('REPLACE','model')),
            ({'finish':'stop','text':'RESUME'},('HALT','invalid-reply')),
            ({'finish':'length','text':'EXTRACT'},('HALT','invalid-reply')),
            ({'finish':'stop','text':'EXTRACT\n'},('HALT','invalid-reply')),
            ({'text':'EXTRACT'},('HALT','invalid-reply')),
            (None,('HALT','invalid-reply')),
        ]:
            calls=[]
            def decode(turns, labels):
                calls.append(turns[-1]['content'])
                self.assertEqual(labels, ('EXTRACT','REVERSE','REPLACE','HALT'))
                return response
            self.assertEqual(selector.choose(query, decode, route=True), expect)
            self.assertEqual(calls,['Classify this request: '+query])
        calls=[]
        def broken(*_):
            calls.append(True)
            raise TimeoutError()
        with self.assertRaises(TimeoutError):
            selector.choose('Copy the selected line.', broken)
        self.assertEqual(calls,[True])


if __name__ == '__main__':
    unittest.main(verbosity=2)
