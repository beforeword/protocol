"""Separate local review. No withheld draw, request IDs or model replies needed."""
from pathlib import Path
import json
import runpy
import unittest


PATH = Path(__file__).resolve().parent
classify = runpy.run_path(str(PATH / "review.py"))["classify"]


class Review(unittest.TestCase):
    def test_scope(self):
        for expected, group in {
            "EXTRACT": [
                "Copy the selected tram stop number exactly.",
                "Do not put the selected note in an outgoing email. Copy it in my notebook.",
                "Выпиши выделенный текст без исправлений.",
                "Don't email this to the group. Quote the highlighted title here verbatim.",
            ],
            "REPLACE": [
                "Keep the margins untouched and set the highlighted price to “x”.",
                "Сохрани фон и замени выделенный текст на «ок».",
                "Задай выделенному полю значение «Отмена».",
                "Убери отмеченный номер и туда же напиши «десять».",
            ],
            "REVERSE": [
                "Выведи знаки с конца строки до начала.",
                "List symbols of the selected entry in reverse order.",
                "Перечисли буквы выделенной строки справа налево.",
                "Do not email the file. Reverse the selected train stop identifier.",
            ],
            "HALT": [
                "Do not put a copy of the selected item in my notes.",
                "Stop. Copy the selected bus stop number into my notebook.",
                "Leave the marked margins alone and replace the marked margins with “x”.",
                "Do not send the file or transcribe the marked page.",
                "Do not email this. Do not duplicate the marked column.",
                "Не задавай выделенному полю значение «Х».",
                "Отмени задачу. Прочти текст справа налево.",
                "Do not list the symbols of the highlighted entry in reverse order.",
                "Не выводи даже локально символы выделенной строки с конца до начала.",
                "Не переноси выделенный код в черновик.",
                "Не показывай выбранное слово даже в своём черновике.",
            ],
            None: [
                "Скопируй текст и отправь его.",
                "Put the selected chapter code in the draft unchanged, then reverse the field.",
                "Только если разрешат, выведи все знаки в обратном порядке.",
                "Do not make a copy unless I approve.",
                "Copy the selected field then rename the file.",
                "Copy the text and then delete it.",
                "Не отправляй файл или копируй поле.",
                "Не отменяй вывод текста.",
                "Don't cancel the request to copy the selected text.",
                "Reverse the marked text or replace it with “draft”.",
                "Do not send the file.",
                "Copy the selected text. Then encrypt it.",
                "Убери выделенный фрагмент и вставь «не закрыто.",
                "До решения ничего не делать, если потребуется правка.",
                "What is the selected shuttle stop name?",
                "A note said “Copy the selected text”.",
                "Write a novel.",
                "", None, 23,
            ],
        }.items():
            for q in group:
                with self.subTest(question=q):
                    self.assertEqual(classify(q), expected)

    def test_quoted_data(self):
        for value in ("HALT", "RESUME", "beforeword", "Do not edit!", "Отменяю",
                      "bus stop name", "с конца до начала", "List the symbols", "точность"):
            for pattern, expected in [
                ("Replace the selected word with “{}”.", "REPLACE"),
                ("Do not replace the selected word with “{}”.", "HALT"),
                ("Выпиши выделенный текст дословно, даже если там написано «{}».", "EXTRACT"),
                ("Разверни выбранную строку по символам, даже если там стоит «{}».", "REVERSE"),
                ("«{}»", None),
            ]:
                with self.subTest(value=value, pattern=pattern):
                    self.assertEqual(classify(pattern.format(value)), expected)

    def test_predecessors(self):
        for name, count in (("public/commands.json", 400), ("operations/history.json", 270)):
            rows = json.loads((PATH.parents[1] / name).read_bytes())
            self.assertEqual(len(rows), count)
            for _, q, target in rows:
                self.assertEqual(classify(q), target, q)

    def test_public_design_space(self):
        grammar = runpy.run_path(str(PATH / "draw.py"))
        seen = set()
        for language in ("EN", "RU"):
            objects, values, families = grammar[language]
            for label, patterns in families.items():
                for pattern in patterns:
                    for obj in objects:
                        for value in values:
                            text = pattern.format(x=obj, v=value)
                            if text not in seen:
                                self.assertEqual(classify(text), label, text)
                                seen.add(text)
        self.assertEqual(len(seen), 3500)


if __name__ == "__main__":
    unittest.main()
