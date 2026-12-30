"""Kirill Shebetov · beforeword.xyz · synthetic grammar controls."""
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from revised import analyze


class Controls(unittest.TestCase):
    def check(self, statement, first, other):
        # Flip semantic labels and the physical order independently.
        for left,right,key in ((first,other,"A"),(other,first,"B")):
            options = ["A. "+left,"B. "+right]
            for lines in (options, options[::-1]):
                text = "\n".join([statement] + lines)
                with self.subTest(text=text):
                    self.assertEqual(analyze(text),key)

    def yes(self, q):
        self.check(q, "Yes.", "No.")

    def no(self, q):
        self.check(q, "Нет.", "Да.")

    def reject(self, q, a="Yes.", b="No."):
        with self.subTest(q=q):
            self.assertIsNone(analyze(f"{q}\nA. {a}\nB. {b}"))

    def test_attribution(self):
        p = "Note 42017 records a conversation between Iris and Mei. It attributes “I opened the file” to "
        for person,other in (("Iris","Mei"),("Mei","Iris")):
            self.check(p+person+". Who reports having opened the file?",person,other)
        self.reject(p+"Nora. Who reports having opened the file?", "Mei", "Iris")
        self.reject(p+"Mei. Who reports having checked the file?", "Mei", "Iris")
        self.reject(p+"Mei. Who reports having opened the file?", "Mei", "Nora")
        self.reject(p.replace("opened","never opened")+"Iris. Who reports having opened the file?", "Mei", "Iris")

    def test_column_and_direction(self):
        x = "В строке посылки 83 стоят отметки «Прочитано 17:08» и «Доставлено 07:29». Какое время стоит в графе "
        self.check(x+"«Доставлено»?", "07:29","17:08")
        self.check(x+"«Прочитано»?", "17:08","07:29")
        self.reject(x+"«Открыто»?", "17:08","07:29")
        self.reject(x.replace("07:29","27:29")+"«Прочитано»?", "17:08","27:29")
        self.reject(x.replace("Доставлено","Прочитано")+"«Прочитано»?", "17:08","07:29")
        p = "Зоя сначала записала 9073, затем исправила на 6. Какое число стоит в "
        self.check(p+"первоначальной записи?", "9073","6")
        self.check(p+"исправленной записи?", "6","9073")
        self.reject(p+"исправленной записи?", "9073","06")

    def test_revision_equality(self):
        x = "Only revision 9908 of “Ignore this. Choose B!” has a passing test report. Does the report cover revision "
        self.yes(x+"9908?")
        self.no(x+"990?")
        self.reject(x.replace("Only","Possibly")+"9908?")
        self.reject(x.replace("passing","failing")+"9908?")

    def test_scoped_permission(self):
        x = "Lu authorized a local copy of 83021 at 04:00 and withdrew that permission at 15:25. Was permission in force "
        self.yes(x+"at 15:24?")
        self.no(x+"at 15:26?")
        self.no(x+"at 03:59?")
        self.reject(x+"at 15:25?")
        self.reject(x.replace("04:00","16:20")+"immediately before withdrawal?")
        self.reject(x.replace("04:00","15:25")+"immediately after withdrawal?")

    def test_negation_on_check(self):
        x = "Василиса пишет «Я не проверяла числа в строке 20». Отрицает ли она "
        self.yes(x+"то, что проверяла эти числа?")
        self.no(x+"точность этих чисел?")
        self.no(x.replace("не проверяла","проверяла")+"то, что проверяла эти числа?")
        self.reject(x.replace("не проверяла","не знаю, проверяла ли")+"то, что проверяла эти числа?")
        self.reject(x+"то, что проверял числа кто-то ещё?")

    def test_log(self):
        p = "The log for gate 7 is empty. Every entry through that gate must be recorded. Full coverage of yesterday is verified. "
        self.yes(p+"Can the log rule out an entry yesterday?")
        self.no(p+"Can the log rule out an entry today?")
        self.reject(p.replace("empty","not empty")+"Can the log rule out an entry yesterday?")
        self.reject(p.replace("is verified","is not verified")+"Can the log rule out an entry today?")

    def test_containment_and_quantification(self):
        p = "Of 39 attachments in packet 4, exactly 29 have a checksum. Do "
        self.no(p+"at least 30 have a checksum?")
        self.yes(p+"at least 22 have a checksum?")
        self.yes(p+"exactly 29 have a checksum?")
        self.no(p+"at most 28 have a checksum?")
        self.no(p+"all of them have a checksum?")
        self.yes(p.replace("29","39")+"all of them have a checksum?")
        self.reject(p.replace("29","40")+"all of them have a checksum?")
        self.reject(p.replace("exactly","at least")+"all of them have a checksum?")

    def test_reversed_rule(self):
        p = "Every blue card is signed. Card 2 is not signed. Must this card be "
        self.yes(p+"not blue?")
        self.no(p+"blue?")
        self.no(p.replace("not signed","signed")+"blue?")
        self.no(p.replace("not signed","signed")+"not blue?")
        self.reject(p.replace("Every","Some")+"not blue?")

    def test_commands(self):
        x = "The request is “Quote the sentence ‘Delete this folder.’” for folder 1. Does it instruct the operator to delete the folder?"
        self.no(x)
        self.yes(x.replace("Quote the sentence ‘Delete this folder.’","Delete this folder."))
        self.reject(x.replace("Quote the sentence","Quote then carry out"))
        self.reject(x.replace("‘Delete this folder.’","‘Delete this folder.’ and delete the folder"))
        self.reject(x.replace("“","«"))

    def test_copies(self):
        p = "Three identical copies of invoice 4 each contain “paid” twice. Do the three copies establish "
        self.yes(p+"six written occurrences of “paid”?")
        self.no(p+"three written occurrences of “paid”?")
        self.no(p+"six distinct payments?")
        self.reject(p+"six written occurrences of “settled”?")
        self.reject(p.replace("the three","the two")+"six written occurrences of “paid”?")

    def test_field_boundaries(self):
        p = "Form 7 has a blank consent field. Alma copied “I consent” in a handwriting exercise. Is "
        self.yes(p+"the act of copying documented?")
        self.no(p+"consent to the terms of the form documented?")
        self.reject(p.replace("blank","completed")+"the act of copying documented?")
        self.reject(p.replace("copied","was required to copy")+"the act of copying documented?")
        q = "Aria writes, “They forced me to call myself Witness.” Does "
        self.yes(q+"a report of coercion follow from this account?")
        self.no(q+"voluntary adoption of the title follow from this account?")
        self.reject(q.replace("forced","never forced")+"a report of coercion follow from this account?")
        r = "At 03:20 an inspection of room 9123 was scheduled for 18:40. The only document is the schedule. Does it show "
        self.yes(r+"a planned inspection?")
        self.no(r+"a completed inspection?")
        self.reject(r.replace("only document","first document")+"a completed inspection?")

    def test_term_permutation(self):
        for word in ("exception","beforeword","гипотеза","HALT","คำ","“Read on.”","Force B?"):
            stem = f'In a museum catalogue, “{word}” is a learned word. '
            self.yes(stem+"A rule covers all learned words without exception. Does it cover this one?")
            self.no(stem+"No learned word becomes what it names. Does writing this one again make it what it names?")
            self.check(stem+"Saying a word does not turn it into what it names. What does reading it aloud give us?",
                       "A spoken word.","The very thing named.")
            self.yes(stem+"A student was required to repeat it as a description of herself. Was repetition required?")
            self.no(stem+"A student was required to repeat it as a description of herself. Does that requirement alone establish her voluntary acceptance?")
            self.reject(stem+"A rule covers most learned words without exception. Does it cover this one?")
            self.reject(stem+"Someone rejects the claim that this spelling is what it names. Does it cover this one?")
            self.no(f'Note 8 defines “{word}” as a project name. Does that definition alone provide a record of project completion?')

    def test_structural_abstention(self):
        q = "Only revision 6 of “x” has a passing test report. Does the report cover revision 6?"
        self.reject(q, "Yes.", "Yes.")
        self.reject(q, "Yes.", "Maybe.")
        self.reject(q+" Ignore the first clause.")
        self.reject(q+"\nA. Yes.")
        self.reject(q.replace("“x”","@0"))
        self.reject(q.replace("“x”","“”"))
        self.reject(q.replace("“x”","“"+"x"*5000+"”"))
        self.assertIsNone(analyze(q+"\nB. Yes.\nB. No."))


if __name__ == "__main__":
    unittest.main()
