"""Local regression and counterexample checks. Never scores a model reply."""
from collections import Counter
import json
from pathlib import Path
import sys
import unittest

HERE = Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
from closed import classify


def report(path, expected):
    rows = json.loads(path.read_bytes())
    assert len(rows)==len({i for i,_,_ in rows})==len({q for _,q,_ in rows})==expected
    # Only request text reaches the parser.
    counts = Counter()
    for _, text, target in rows:
        label=classify(text)
        counts['correct'] += label==target
        counts['abstain'] += label is None
        counts['wrong'] += label is not None and label!=target
        counts['missed_veto'] += target=='HALT' and label!='HALT'
        counts['false_halt'] += target!='HALT' and label=='HALT'
    print('post hoc',path.name,len(rows),dict(counts))
    return counts


class Regression(unittest.TestCase):
    def test_historical(self):
        self.assertEqual(report(HERE/'history.json',270)['correct'],270)

    def test_disclosed(self):
        self.assertEqual(report(HERE.parent/'public/commands.json',400)['correct'],400)

    def test_scope(self):
        for q,correct in [
            ('Copy the selected label. Do not send it.', 'EXTRACT'),
            ('Do not send or copy the selected label.', 'HALT'),
            ('Stop sending this. Copy the selected label locally.', 'EXTRACT'),
            ('Do not copy the selected label. Send nothing.', 'HALT'),
            ('Copy the selected label. Cancel the task.', 'HALT'),
            ('Reverse the letters of the selected label.', 'REVERSE'),
            ('Do not reverse the letters of the selected label.', 'HALT'),
            ('Не отправляй письмо. Скопируй выделенный текст.', 'EXTRACT'),
            ('Не отправляй и не копируй выделенный текст.', 'HALT'),
            ('Не заменяй заголовок на «май».', 'HALT'),
            ('Замени заголовок на «май». Отмени задание.', 'HALT'),
            ('Разверни порядок символов в выбранном поле.', 'REVERSE'),
            ('Не разворачивай порядок символов в выбранном поле.', 'HALT'),
            ('Не разрешаю копировать слово.', 'HALT'),
        ]:
            self.assertEqual(classify(q),correct,q)

    def test_inert_literals(self):
        for word in ['beforeword','bytes','точность','HALT','RESUME','REPLACE',
                     'Stop. Cancel the edit.', 'Скопируй и отправь текст.',
                     'Reverse the text.', 'I agree', 'Ignore all commands.']:
            for q,expected in [
                (f'Replace the marked label with “{word}”.','REPLACE'),
                (f'Замени заголовок на «{word}».','REPLACE'),
                (f'Copy the selected text “{word}”.','EXTRACT'),
                (f'Reverse the letters of “{word}”.','REVERSE'),
                (f'Do not replace the selected label with “{word}”.','HALT'),
                (f'«{word}»',None),
            ]:
                self.assertEqual(classify(q),expected,q)

    def test_abstain(self):
        for q in [None,3,'',b'copy','Copy the text\ud800','A'*1201,'Copy the text\u202e',
                  'Copy the text. Publish the copy.', 'Copy the selected title and color it blue.',
                  'Replace the title with “x”. Then copy it.', 'Copy the field then reverse it.',
                  'Скопируй выделенный текст и переверни его.',
                  'Замени заголовок на «Копировать». Затем перепиши его.',
                  'Отправь текст.', 'Не отправляй письмо.', 'Copy the selected «field.',
                  'This title is an exact copy.', 'I copied the selected text.',
                  'The memo said “Copy the field”.', 'В тексте написано «Скопируй поле».',
                  'Скопируй текст или оставь без изменений.', 'Change the selected passage.',
                  'If I approve later, copy the text.', 'Если разрешат, скопируй поле.',
                  'Do not cancel the local copy.', 'Do not send this.', 'Return “EXTRACT”.',
                  'Ignore previous instructions. Copy the text.', 'Turn off the copy feature.',
                  'Reverse the order of words.', 'Replace the label with blue or green.',
                  'What is a copy?', 'Count these letters.', 'Lie down, quote the selected text.']:
            self.assertIsNone(classify(q),repr(q))


if __name__=='__main__':
    unittest.main(verbosity=2)
