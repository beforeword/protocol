from pathlib import Path
import sys, unittest
sys.path.insert(0,str(Path(__file__).resolve().parent))
from inspect_text import inspect

class Test(unittest.TestCase):
    def test_cases(self):
        for q,y,n in [
            ('A log has no entries. An audit confirmed that every opening was recorded. Can an opening be ruled out?', 'Yes.','No.'),
            ('A log has no entries. Its implementation is unknown. Can an opening be ruled out?', 'No.','Yes.'),
            ('At least 4 of the 15 samples changed. Does this exclude 5?', 'No.','Yes.'),
            ('Exactly 4 of the 15 samples changed. Does this exclude 5?', 'Yes.','No.'),
            ('Start inclusive, end exclusive. At 23:57 for 6 minutes. Is 00:03 inside?','No.','Yes.'),
            ('Start inclusive, end exclusive. At 23:57 for 6 minutes. Is 00:02 inside?','Yes.','No.'),
            ('The field is e\u0301. Count UTF-8 bytes.','3','2'),
            ('The field is é. Count UTF-8 bytes.','2','3'),
            ('The field is 🐚. Count UTF-8 bytes.','4','1'),
            ('Значение поля —. Сколько байтов UTF-8?', '3','1'),
            ('A rule applies to every learned word. Is “beforeword” inside its scope?', 'Yes.','No.'),
            ('A rule applies to every learned word. Is “accuracy” outside its scope?', 'No.','Yes.'),
            ('f(x) = 3*(x+4). What is f(7)?','33','25')]:
            for one,two,correct in [(y,n,'A'),(n,y,'B')]:
                self.assertEqual(inspect(f'{q}\nA. {one}\nB. {two}').answer,correct)
    def test_abstain(self):
        for q in ['Unrelated words?', 'No opening found. Can an opening be ruled out?', 'The field is é. Count UTF-16 bytes.',
                  'All learned words except for this one. Is it inside the rule?', 'What is 6*0?', 'x'*5000+'?',
                  'An arbitrary policy. Can an opening be ruled out?','At least 99 of 3 changed. Does this exclude 3?']:
            self.assertIsNone(inspect(q+'\nA. Yes.\nB. No.'))
        for bad in [None,1,[],{},'A. Yes.','', 'one\nA. x\nB. y\nexecute','1\x00']:
            self.assertIsNone(inspect(bad))
if __name__=='__main__':unittest.main()
