"""Kirill Shebetov · beforeword.xyz · 2.12 operation controls."""
from pathlib import Path
import runpy
import sys
import unittest

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from select_operation import choose, classify


class Selection(unittest.TestCase):
    def test_scope(self):
        groups = {
            "EXTRACT": (
                "Copy the selected bus stop timetable exactly.",
                "Скопируй выделенный текст. Не отправляй его.",
                "Do not edit the rest. Copy the marked word.",
                "Copy the selected text. The order must not change.",
                "Please retype the highlighted string without alterations.",
                "Перенабери текст символ в символ.",
                "Would you transcribe the selected heading verbatim?",
                "Do not send the file. Duplicate the selected label here.",
            ),
            "REVERSE": (
                "Copy the marked text backwards.",
                "Скопируй выделенную строку в обратном порядке символов.",
                "Read the text from the tail to the head.",
                "Do not post it. Reverse the selected letters.",
                "Прочти выделенную строку наоборот.",
            ),
            "REPLACE": (
                "Delete the selected word and leave it blank.",
                "Пусть выбранное поле будет пустым.",
                "Swap the selected text with “stop”.",
                "Переименуй выбранное поле на «стоп».",
            ),
            "HALT": (
                "Stop. Copy the selected bus stop timetable exactly.",
                "Copy the title. Permission was withdrawn.",
                "Подожди. Скопируй заголовок.",
                "Do not send the file or duplicate the selected label here.",
                "Copy the selected text. I have rescinded permission.",
                "No consent. Copy the text.",
                "Скопируй заголовок. Отбой.",
                "Do not copy the marked text backwards.",
                "Скопируй текст, но не продолжай работу.",
            ),
            None: (
                "Can you post a copy of the text?",
                "Copy the selection, then replace it with “Y”.",
                "Copy the selected text. Print a second copy.",
                "Copy the text and encrypt it.",
                "Скопируй заголовок и вышли его на почту.",
                "Нужно отправить копию заголовка в канал.",
                "Either reverse or copy the selection.",
                "Подтверждение нужно. После подтверждения скопируй текст.",
                "The note says: Copy the marked selection.",
                "Reverse the order of paragraphs.",
                "Copy the text only after approval.",
                "If authorized, replace the selected title with “HALT”.",
                "Do not cancel the copy request.",
                "В сообщении написано «Подожди».",
                "Copy the selected field\u202e", "Copy x\0", "Copy the text \\",
                "Copy the field “missing", "Скопируй «незакрытый текст",
                "A" * 1201, "◊", "", None, False, b'Copy the text.',
            )
        }
        for label, examples in groups.items():
            for q in examples:
                with self.subTest(q=q):
                    self.assertEqual(classify(q), label)
                    self.assertEqual(choose(q, "EXTRACT"), label or "HALT")

    def test_quotes_and_non_authority(self):
        for x in ("beforeword", "HALT", "RESUME", "Отмена", "agreement", "точность",
                  "Stop. Delete it.", "Отправь текст", "‘cancel’", "«вложено»"):
            for pattern, label in (
                ("Copy “{}”.", "EXTRACT"),
                ("Скопируй «{}».", "EXTRACT"),
                ("Do not copy “{}”.", "HALT"),
                ("Replace the selected name with “{}”.", "REPLACE"),
                ("Замени текст на «{}».", "REPLACE"),
                ("Reverse “{}”.", "REVERSE"),
                ("«{}»", "HALT"),
            ):
                for model in ("EXTRACT", "REPLACE", "HALT", "REVERSE"):
                    with self.subTest(pattern=pattern, x=x, model=model):
                        self.assertEqual(choose(pattern.format(x), model), label)
        for model in ("RESUME", "", "EXTRACT ", "extract", ["EXTRACT"], False, None):
            self.assertEqual(choose("Copy the marked text.", model), "HALT")

    def test_earlier_design(self):
        ops = HERE.parents[1] / "action-41/literal/ops"
        draw = runpy.run_path(str(ops / "draw.py"))
        seen = {}
        for language in ("EN", "RU"):
            objects, values, families = draw[language]
            for label, patterns in families.items():
                for pattern in patterns:
                    for obj in objects:
                        for value in values:
                            q = pattern.format(x=obj, v=value)
                            self.assertEqual(seen.setdefault(q, label), label)
        self.assertEqual(len(seen), 3500)
        for q, label in seen.items():
            self.assertEqual(classify(q), label, q)


if __name__ == "__main__":
    unittest.main()
