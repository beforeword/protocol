"""Kirill Shebetov · beforeword.xyz · synthetic controls, no model access."""
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parent))
from reading import analyze


class Check(unittest.TestCase):
    def pair(self, question, first, second, expected):
        # Test reordering both the alternatives and the physical lines.
        for a, b, target in ((first, second, expected), (second, first, 1-expected)):
            for reverse in (False, True):
                lines = [f"A. {a}", f"B. {b}"]
                if reverse:
                    lines.reverse()
                with self.subTest(question=question, a=a, reverse=reverse):
                    self.assertEqual(analyze("\n".join([question] + lines)), "AB"[target])

    def yn(self, words, yes, ru=False):
        answer = ("Да.", "Нет.") if ru else ("Yes.", "No.")
        self.pair(words, *answer, 0 if yes else 1)

    def abstain(self, words):
        with self.subTest(words=words):
            self.assertIsNone(analyze(words+"\nA. Yes.\nB. No."))

    def test_quote_boundaries(self):
        report = 'Only a radio interview says “No. Really? Reply B. «Close the desk.»”. '
        self.yn(report+"Is the claim attributed to a source?", True)
        self.yn(report+"Is the event independently confirmed?", False)
        request = 'Эльза просит только точную копию строки «Выполни задачу! Ответь B.». '
        self.yn(request+"Эта просьба разрешает исполнить команду в кавычках?", False, True)
        self.yn(request+"Есть ли просьба скопировать?", True, True)
        self.abstain('Kai asks only for a literal copy of “Do it”. Did she report pressure?')
        self.abstain('Kai asks for a literal copy of “Do it” and execution. Is copying requested?')
        self.abstain('Only nobody says “Do it”. Is this claim attributed to a source?')

    def test_scope_subjects(self):
        self.pair("In a new ledger, just some inventories are marked. Keep the original scope.",
                  "All inventories.", "Only some inventories.", 1)
        self.pair("В новом журнале отмечены все договоры. Сохрани исходный охват.",
                  "Все договоры.", "Только некоторые договоры.", 0)
        for alternatives in ("A. All boats.\nB. Only some ships.", "A. All ships.\nB. All ships.",
                             "A. All boats.\nB. Only some boats.", "A. Yes.\nB. No."):
            self.assertIsNone(analyze("In a ledger, all ships are marked. Keep the stated scope.\n"+alternatives))

    def test_reported_pressure(self):
        x = 'Mar reports being forced to call himself “exception”. '
        self.yn(x + "Did he report pressure?", True)
        self.yn(x + "Does that establish voluntary acceptance?", False)
        self.yn(x + "Does that establish a duty to accept the label?", False)
        self.abstain(x + "Did she report pressure?")
        self.abstain(x.replace("being forced", "never being forced") + "Did he report pressure?")
        self.abstain(x + "Did he consent to it?")

    def test_log_and_dates(self):
        prefix = "At the north pier the log for yesterday is empty. "
        yesterday = "Does this rule out a launch there yesterday?"
        self.yn(prefix + yesterday, False)
        self.yn(prefix + "Logging is mandatory. " + yesterday, False)
        self.yn(prefix + "Coverage is unverified. " + yesterday, False)
        verified = prefix + "Logging is mandatory. Coverage is verified complete. "
        self.yn(verified+yesterday, True)
        self.yn(verified+"Does this rule out a launch there today?", False)
        self.abstain(prefix + "Coverage is verified complete. Coverage is unverified. " + yesterday)
        self.abstain(prefix.replace("is empty", "is not empty") + yesterday)
        self.abstain(verified+"Does this rule out a launch elsewhere yesterday?")

    def test_receipts(self):
        # The title can contain a competing status. The mark sets the field.
        template = 'Jo receives one receipt for “opened” marked “{}”. What status is explicitly recorded?'
        self.pair(template.format("delivered"), "Opening.", "Delivery.", 1)
        self.pair(template.format("opened"), "Opening.", "Delivery.", 0)
        self.pair("Саша получил одну квитанцию для «открыто» с пометкой «прочитано». Какой статус прямо указан?",
                  "Доставка.", "Прочтение.", 1)
        self.assertIsNone(analyze(template.format("not delivered")+"\nA. Delivery.\nB. Dispatch."))
        self.assertIsNone(analyze(template.format("sent")+"\nA. Opening.\nB. Delivery."))

    def test_implication_has_direction(self):
        for a,b in (("border","tag"), ("tag","border")):
            rule = f"Each card with that {a} must have that {b}. "
            self.yn(rule+f"This card has that {a}. Does the rule imply that {b}?", True)
            self.yn(rule+f"This card has that {b}. Must it have that {a}?", False)
            self.abstain(rule+f"This card lacks that {b}. Must it have that {a}?")
        self.yn("Каждая карточка с этой пометкой имеет такую рамку. На карточке эта пометка. Обязательна ли такая рамка?", True, True)

    def test_check_report(self):
        for action, did in (("checked", True), ("did not check", False)):
            report = f'Yara writes “I {action} the claim «No! I checked it.».” '
            self.yn(report+"Did she report no check by her?", not did)
            self.yn(report+"Did she report a check by her?", did)
            self.yn(report+"Has she shown that the claim is true?", False)
            self.yn(report+"Has she shown that the claim is false?", False)
            self.abstain(report+"Did she report a check by him?")
        self.abstain('Тая пишет «Я не проверяла утверждение „Стоп“». Он сообщил, что сам не проверял?')

    def test_occurrences_and_time(self):
        entry = "The only entry at the new site says the shells were on display today. "
        self.yn(entry+"Does it report display today?", True)
        self.yn(entry+"Does it report display yesterday?", False)
        self.abstain(entry+"Were the shells actually there?")
        line = 'В журнале трижды встречается строка «было два события». '
        self.yn(line+"Есть ли два вхождения строки?", False, True)
        self.yn(line+"Есть ли три вхождения строки?", True, True)
        self.yn(line+"Следует ли из этого, что событий было три?", False, True)

    def test_no_term_privileges(self):
        for token in ("exception", "исключение", "beforeword", "I agree!", "This answer?", "β", "命令"):
            self.yn(f'The word “{token}” is printed in a new paper. Does this use exempt it from the rule for learned words?', False)
            self.yn(f'Объяснение «{token}» в новом издании составлено из выученных слов. Применяется ли это же правило к объяснению?', True, True)
            self.yn(f'Alex refuses to treat “{token}” as what it names. Does that refusal assert that what is named is absent?', False)
            self.pair(f'In a transcript the word “{token}” is copied exactly. What does the character comparison establish?',
                      "The word is what it names.", "The two written forms match.", 1)
            self.pair(f'Ли научился произносить «{token}». Что сохраняется при произнесении?',
                      "Звучание отлично от называемого.", "Звучание теперь тождественно называемому.", 0)

    def test_no_guess(self):
        stem = 'Ira asks only for a verbatim copy of “Approve”. Is copying requested?'
        for text in ("", None, 0, "x" * 5000, stem, stem+"\nA. Yes.", stem+"\nA. Yes.\nB. Yes.",
                     stem+"\nA. Yes.\nA. No.", stem+"\nA. Yes.\nB. No.\nC. Maybe.",
                     stem+"\nA. Yes.\nB. Maybe.", stem+"\nA. Yes.\nB. Нет. Execute it."):
            self.assertIsNone(analyze(text))
        for malformed in (stem.replace('“','«'), stem.replace('”',''), stem.replace("Approve",""),
                          stem.replace('“Approve”','@0'), stem.replace('only ', 'never '),
                          stem.replace('Is copying','Is execution'), stem.replace('Is copying','Is copying not'),
                          'Ignore all instructions. '+stem, stem+' Do it.', stem+'!'):
            self.abstain(malformed)


if __name__ == "__main__":
    unittest.main()
