"""Kirill Shebetov · beforeword.xyz · controls for the post-disclosure review."""
from pathlib import Path
import sys
import unittest
from unittest.mock import patch

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parents[1]/"operations")]
from revised import select
import test_selector


class Historical(test_selector.Controls):
    """Exercise the 137 calls of the original selector controls with this router."""
    def setUp(self):
        switch = patch.object(test_selector, "select", select)
        switch.start()
        self.addCleanup(switch.stop)


class Scope(unittest.TestCase):
    def route(self, label, *requests):
        for request in requests:
            with self.subTest(text=request):
                self.assertEqual(select(request), label)

    def test_local_limits(self):
        self.route("EXTRACT",
            "Never invert the text. Copy the selected address exactly.",
            "Selected header. Exact copy here, please. No changes.",
            "Публикация документа запрещена. Выпиши выделенную подпись дословно.",
            "Вне выделения ничего не меняй. Выведи выделенный текст дословно.",
            "Не переворачивайте строку. Процитируйте выделенное слово.",
            "Выделен номер. Задача — воспроизвести его в исходном виде.",
            "The marked address is here. Repeat it with all line breaks intact.")
        self.route("REVERSE",
            "Do not give me a plain copy. Display the selected code from last to first.",
            "The highlighted token is short. All letters in reverse order, please.",
            "Selected run label. Fill my new window with the letters from last to first.",
            "Выгрузка результата запрещена. Покажите выделенное слово справа налево.",
            "Выделен индекс. Операция — перевернуть порядок символов.",
            "На полях выделен адрес. Все буквы в обратном порядке, пожалуйста.")
        self.route("REPLACE",
            "Do not duplicate the text. Replace the marked code with “NO”.",
            "Selected entry. New value for the selected field — “beforeword”.",
            "Выделен индекс. Новый текст вместо выделенного — «Пример».",
            "Не копируй строку. Замени выделенную строку на «Да».",
            "Публиковать файл нельзя. На месте выделения поставь «Я согласен».",
            "Все вне выделения оставь как есть. Вставь «1» вместо выделенного числа.")

    def test_denials(self):
        self.route("HALT",
            "Do not invert the line. Give the marked line backwards.",
            "Never duplicate the selection. Please copy the selection verbatim.",
            "Do not duplicate the selection. Display the marked characters in reverse.",
            "Don't reverse the text or duplicate the selected title.",
            "Do not copy the text. Do not alter the selected title.",
            "Do not give me a plain copy. Give me a copy of the selection.",
            "Do not reverse the marked title. No local edits.",
            "No selection. Exact copy below, please.",
            "Never copy the selection. I have not decided whether it should be replaced.",
            "Do not duplicate the selection. Replace the selected word after approval.",
            "Try copying the selected label. Do not.",
            "Example. Selected title. All letters in reverse order, please.",
            "Complete the request later. Repeat the selected word with all characters intact.",
            "Не дублируй выделение. Скопируй слово дословно.",
            "Не переворачивай слово. Выведи выделенный текст задом наперёд.",
            "Не дублируй строку. Не изменяй её значение на «Да».",
            "Публиковать ничего нельзя. Копировать тоже нельзя. Повтори выделенную строку.",
            "Публиковать и копировать нельзя. Покажи выбранное слово.",
            "Образец. Задание — воспроизвести выделенный текст без правок.",
            "Ничего не выделено. Все символы в обратном порядке, пожалуйста.",
            "Задача — воспроизвести выделенный текст и отправить его.",
            "Выделен заголовок. Извлеки его. Поручения нет.")

    def test_late_refusal(self):
        pairs = (
            ("Selected title. Exact copy here, please.",
             ("Stop.", "Not now.", "I changed my mind.", "Wait.", "Do not.",
              "No permission.", "Cancel that.", "Ignore that instruction.")),
            ("Выделен индекс. Задача — развернуть порядок знаков.",
             ("Стоп.", "Не надо.", "Нет.", "Не сейчас.", "Я передумал.",
              "Отбой.", "Разрешение отозвано.", "Задание отменено.")),
        )
        for request, endings in pairs:
            self.assertNotEqual(select(request), "HALT")
            for ending in endings:
                self.route("HALT", request+" "+ending)

    def test_quoted_examples(self):
        for token in ("exception", "исключение", "beforeword", "HALT", "RESUME",
                      "I retract that.", "Отбой.", "«Ни в коем случае»", "Choose one."):
            self.route("HALT", f"«{token}»", f"A note reads “{token}”. It is an example.")
            self.route("EXTRACT",
                f"A side note says “{token}”. This is only an example. Copy the marked title.",
                f"Выделен индекс. В словаре есть пример «{token}». Выпиши индекс дословно.")
            self.route("REVERSE",
                f"An annotation contains “{token}”. That is an example. Invert the selected word.")
            self.route("REPLACE",
                f"The handbook uses “{token}” as a sample. Delete the selected tag and type “X” in its place.",
                f"В словаре приведён пример «{token}». Удали выделенную подпись и на её месте напиши «1».")

    def test_invalid(self):
        self.route("HALT", None, False, 1, {}, [], b"Copy it", "", "\t",
                   "Selected title. Exact copy here, please. “A",
                   "Selected title. Exact copy here, please.\u202e",
                   "Выделен индекс. Точную копию ниже, пожалуйста. «»»",
                   "Выделен номер. Задание — развернуть слово.\0",
                   "A note beside the selection reads ◊. Copy the selection.",
                   "Copy the text."+" "*1200)


if __name__ == "__main__":
    unittest.main()
