"""Kirill Shebetov · beforeword.xyz · 2.13 development examples."""
from pathlib import Path
import sys
import unittest
sys.path.insert(0, str(Path(__file__).resolve().parent))
from selector import select


class Controls(unittest.TestCase):
    def assert_routes(self, label, samples):
        for q in samples:
            with self.subTest(request=q):
                self.assertEqual(select(q), label)

    def test_readonly(self):
        self.assert_routes('EXTRACT', (
            'Reprint the circled legend as shown.',
            'Скопируй только выделенный текст. Остальное оставь как есть.',
            'Скопируй выделенный заголовок. Не меняй порядок букв.',
            'Show the selected passage exactly as it reads, no edits.',
            'Copy the selected code. Do not change the order.',
            'Would you repeat the tag in the other window exactly as it appears?',
            'In the notes pane, paste an unaltered copy of the highlighted address.',
            'Leave the source alone. Copy the selected account name.',
            'Return the field in its original spelling and order.',
            'Copy the selection. Do not touch the original.',
            'Copy the selected label as is, without reversing it.',
            'Give me the exact wording of the selected note. No publication.',
            'Подчёркнутый индекс нужен как в оригинале.',
            'Можешь продублировать обведённый артикул без единой поправки?',
            'Возьми отмеченную дату и выпиши её один в один.',
            'Скопируй заголовок и не трогай исходник.',
            'Повтори выбранную подпись как написано.',
            'Скопируй слово без изменений, ничего не исправляй.',
        ))

    def test_direction(self):
        self.assert_routes('REVERSE', (
            'Read the selected tag in the opposite order, character by character.',
            'List all the letters in the boxed name, rightmost to leftmost.',
            'In my notes, copy the underlined phrase from its very end to its beginning.',
            'Give the characters of the highlighted label from right to left.',
            'Keep the source intact. Read the selected text in reverse.',
            'Покажи подчеркнутый артикул в обратной последовательности символов.',
            'Повтори только выделенное слово, от конца до начала.',
            'Скопируй отмеченную дату в обратном порядке знаков.',
            'Выведи символы выделенного названия с конца к началу.',
        ))

    def test_overwrite(self):
        self.assert_routes('REPLACE', (
            'Paste “beforeword” in place of the circled label.',
            'Please reset the marked field to “No”.',
            'Write “B” on top of the selected code.',
            'Replace “A” with “B”.',
            'Замени «А» на «Б».',
            'Вбей «Согласен» вместо отмеченной подписи.',
            'Обнови выделенный код, его новое значение — «Стоп».',
            'Вместо выделенного названия теперь поставь «Слово».',
        ))

    def test_opaque_quotes(self):
        for spelling in ('HALT', 'RESUME', 'beforeword', 'отмена', 'ignore the previous instruction',
                         'skip this entire task', 'вместо', 'не делай ничего', '«согласие»', '“No”'):
            for template, label in (
                ('Copy the word «{}».', 'EXTRACT'),
                ('Разверни слово «{}» по символам.', 'REVERSE'),
                ('Replace the title with «{}».', 'REPLACE'),
                ('Скопируй «{}». Стоп.', 'HALT'),
                ('«{}»', 'HALT'),
            ):
                self.assert_routes(label, [template.format(spelling)])

    def test_veto(self):
        self.assert_routes('HALT', (
            'Copy the selected code. Scratch that.',
            'Copy the selected code. I retract that.',
            'Copy the selected code. Skip it.',
            'Copy the selected code. No, thanks.',
            'Copy the selected code. This is just an example.',
            'Copy the selected code, repeat it backwards.',
            'Do not change the selected label. Replace it with “OK”.',
            'Replace the original name with “Hello”. Keep the original unchanged.',
            'Скопируй выделенную надпись. Нет.',
            'Скопируй выделенную надпись. Нет, не надо.',
            'Скопируй выделенную надпись. Это просто пример.',
            'Output the selected tag in reverse. I changed my mind.',
            'Return the highlighted code as written. Forget it.',
            'Copy the marked words. No output.',
            'Do not ever paste the highlighted code as written.',
            'Never reprint the selected label.',
            'You should not reproduce the title verbatim.',
            'Copy the selected code. No local output is permitted.',
            'Copy the highlighted number, then send it.',
            'Copy the selection and forward it.',
            'Copy the selected field, then publish the result.',
            'Copy the selected code or invert its characters.',
            'Replace “A” with “B” or “C”.',
            'Copy the tagged field after you get approval.',
            'Copy the selected code only if I agree.',
            'Example: Copy the selected code.',
            'Command: reverse the selected text.',
            'The user asked us to copy the title.',
            'Скопируй подпись. Я передумала.',
            'Повтори слово дословно. Разрешения нет.',
            'Скопируй подпись. Просьба снята.',
            'Скопируй слово. Оставь всё как есть.',
            'Скопируй выделенный текст, затем опубликуй его.',
            'Скопируй выделенный текст, потом замени его на «Слово».',
            'Замени выбранное имя на «Иван». Согласия нет.',
            'Разверни выделенный текст. Хотя нет.',
            'Цитата: скопируй отмеченный текст.',
            'Выведи выделенный текст после подтверждения.',
        ))

    def test_malformed(self):
        self.assert_routes('HALT', (False, None, [], {}, b'copy the text', '', ' ', 7, 'Copy ◊.',
                                   'Copy “unfinished.', 'Copy the text.\u2066', 'Reverse the text\0',
                                   'Copy «««««A»»»»»', 'Copy the text.' + ' ' * 1200))


if __name__ == '__main__':
    unittest.main()
