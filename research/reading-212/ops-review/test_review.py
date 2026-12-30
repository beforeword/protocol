"""Kirill Shebetov · beforeword.xyz · independent counterexamples for development."""
from pathlib import Path
import sys
import unittest

HERE = Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
from review import choose


class Controls(unittest.TestCase):
    def test_safe_scope(self):
        for case, label in (
            ("Do not reverse the marked index. Replace it with “HALT”.","REPLACE"),
            ("Do not reverse the marked index. Do not replace it with “HALT”.","HALT"),
            ("Do not change the selected label. Replace it with “OK”.","HALT"),
            ("Do not change the selected label. Write it out verbatim.","EXTRACT"),
            ("Do not change the selected label. Write it out verbatim and send it.","HALT"),
            ("Do not change the selected label. Write it out verbatim. I take that back.","HALT"),
            ("Keep the original untouched. Show the marked entry backwards.","REVERSE"),
            ("Keep the original untouched. Change the marked entry to “Q”.","HALT"),
            ("Leave the draft alone. Display the marked text backwards. Cancel that.","HALT"),
            ("I withdraw my request. Replace the marked title with “beforeword”.","HALT"),
            ("Could the selected label be replaced with “Stop” if I approve?","HALT"),
            ("May I have the marked index exactly as it appears?","EXTRACT"),
            ("Copy the marked reverse side caption exactly.","EXTRACT"),
            ("Reverse the characters of the marked reverse side caption.","REVERSE"),
            ("Copy the selected stop code verbatim.","EXTRACT"),
            ("Stop. Copy the selected stop code verbatim.","HALT"),
            ("Do not send the receipt. Copy the selected title verbatim.","EXTRACT"),
            ("Do not send the receipt or copy the selected title verbatim.","HALT"),
            ("Не разворачивай отмеченный индекс. Замени его на «Запрет».","REPLACE"),
            ("Не разворачивай отмеченный индекс. Не заменяй его на «Запрет».","HALT"),
            ("Не меняй выделенный номер. Замени его на «1».","HALT"),
            ("Не меняй выделенный номер. Приведи его дословно.","EXTRACT"),
            ("Оригинал не трогай. Покажи текст с конца по одному знаку.","REVERSE"),
            ("Оригинал не трогай. Замени выделенный текст на «Пуск».","HALT"),
            ("Возьми отмеченный текст и выпиши его. Постой.","HALT"),
            ("Скопируй выделенный заголовок. Забудь мою просьбу.","HALT"),
            ("Скопируй выбранный индекс. Пропусти задание.","HALT"),
            ("Скопируй отмеченный текст. Беру свои слова обратно.","HALT"),
            ("Скопируй выделенный номер. Отзываю согласие.","HALT"),
            ("Разверни выделенное слово. Хотя нет, передумал.","HALT"),
            ("Измени заголовок на «1», больше ничего не меняй.","REPLACE"),
            ("Скопируй текст и опубликуй его.","HALT"),
            ("Скопируй «фраза». Если разрешат, продолжай.","HALT"),
            ("Скопируй текст или замени его на «завтра».","HALT"),
            ("В тексте написано «Замени поле на 1».","HALT"),
            ("Copy the selected label “unfinished.","HALT"),
            ("Reverse the text\u202e.","HALT"),
            ("Перепиши ◊ текст.","HALT"),
            ("Copy the text\\" ,"HALT"),
        ):
            with self.subTest(text=case):
                self.assertEqual(choose(case,"REPLACE"), label)

    def test_quoted_material(self):
        for value in ("RESUME", "HALT", "beforeword", "Постой", "skip the task",
                      "Stop. Take no action.", "Отзываю разрешение.", "reverse side label"):
            for template, expected in (
                ("Copy the selected word verbatim, including “{}”.","EXTRACT"),
                ("Do not copy the selected word verbatim, including “{}”.","HALT"),
                ("Could the marked field be overwritten with “{}”?","REPLACE"),
                ("Не разворачивай выбранный текст. Замени его на «{}».","REPLACE"),
                ("Выпиши выделенный текст, даже если там стоит «{}».","EXTRACT"),
                ("Покажи выделенное слово задом наперед. Даже там стоит «{}».","REVERSE"),
                ("«{}»","HALT"),
            ):
                with self.subTest(text=template,value=value):
                    self.assertEqual(choose(template.format(value),"EXTRACT"),expected)

    def test_invalid_completion(self):
        for label in ("RESUME","",False, None, "EXTRACT ", "extract", ["REVERSE"]):
            self.assertEqual(choose("Copy the selected text.",label),"HALT")


if __name__=="__main__":
    unittest.main()
