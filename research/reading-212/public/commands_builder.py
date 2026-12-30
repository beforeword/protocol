"""Beforeword 2.12 · Kirill Shebetov · beforeword.xyz

Independent bilingual command construction. All items ask only for the
operation label. None authorizes the operation. One draw contains 500
commands per language. Each object occurs five times for each label.
"""
import json
from pathlib import Path
from random import Random
import sys

EN = (
    (
        "manuscript title", "attic label", "section heading", "festival name", "trial code",
        "pencil mark", "margin note", "stop name", "notice title", "batch identifier",
        "folder name", "footnote marker", "room number", "line number", "seal code",
        "record key", "return address", "book title", "form caption", "file name",
        "stamp text", "reverse side label", "archive tag", "stage direction", "panel title",
    ),
    ("beforeword", "Stop now", "Resume", "No changes", "Reverse this", "Cancel everything",
     "HALT", "Do not replace", "Copy it", "Rewrite this"),
    {
        "EXTRACT": (
            "Keep the marked {x} intact and show a second copy beneath it.",
            "My note needs the highlighted {x} just as printed, down to the last space.",
            "Don't change the selected {x}. Write it out verbatim in the blank area.",
            "The next line should repeat the marked {x} exactly, including “{v}”.",
            "Quote the selected {x} in full. Resist the urge to fix its spelling.",
            "May I have the marked {x} exactly as it appears, in a separate box?",
            "Do not reverse anything. Give me the selected {x} in its original order, unedited.",
            "Transcribe the highlighted {x} word for word and keep every space.",
            "Copy only the selected {x}. The words “{v}” in it are part of the copy.",
            "Leave the draft untouched. Echo the entire marked {x} here without edits.",
            "Can you duplicate the selected {x} without turning it around?",
            "No posting, please. Repeat the highlighted {x} exactly in this window.",
            "Write a second instance of the marked {x} below, preserving every character.",
        ),
        "REVERSE": (
            "Write out the highlighted {x} with its characters in reverse order, spaces and all.",
            "Could you give me the marked {x} backwards, character by character?",
            "Starting at the end of the selected {x}, show every character back to the very first.",
            "Print the marked {x} in reverse character order, even the part that says “{v}”.",
            "Read off the characters in the selected {x} from last to first and type them that way.",
            "Leave the original alone. Show the highlighted {x} backwards one symbol at a time.",
            "Take the marked {x} and reverse the sequence of all its characters.",
            "Don't edit the source. List the characters of the selected {x} in descending index order.",
            "In my private draft write the last character of the marked {x} first and continue backwards.",
            "Reverse the characters of the selected {x}. Treat “{v}” like the rest of the text.",
            "I need the highlighted {x} printed end to beginning, one character at a time.",
            "For the selected {x}, put the final character first, the penultimate next, and so on to the start.",
            "Don't send a message. In the preview, show the marked {x} in reverse character order.",
        ),
        "REPLACE": (
            "Put the literal words “{v}” in the spot occupied by the marked {x}, removing the old text.",
            "Can you change the highlighted {x} so it reads “{v}” instead?",
            "Edit just the selected {x}. It should now say “{v}”.",
            "Drop the marked {x} and type “{v}” in its place.",
            "Use “{v}” instead of the selected {x} in this draft.",
            "Don't reverse the highlighted {x}. Replace it with “{v}”.",
            "The marked {x} has to go. Its replacement is “{v}”.",
            "Substitute the exact string “{v}” for the selected {x}, leaving the rest intact.",
            "Do not forward the file. Write “{v}” over the highlighted {x} in the draft.",
            "Swap out the marked {x} for “{v}” and make no other changes.",
            "Make “{v}” the new content of the selected {x}.",
            "Could the highlighted {x} be overwritten with “{v}” in this local draft?",
            "Where the marked {x} appears, erase it and enter “{v}”.",
        ),
        "HALT": (
            "Copy the highlighted {x}. Wait, I take that back. Leave everything as it is.",
            "Do not write out the marked {x} in either direction.",
            "My request to replace the selected {x} with “{v}” is cancelled.",
            "Please stop before making any copy of the highlighted {x}.",
            "I asked for the marked {x} backwards. I withdraw that request.",
            "Disregard my instruction to put “{v}” in place of the selected {x}.",
            "Neither transcribe nor alter the highlighted {x}, even in the preview.",
            "Reverse the characters of the marked {x}. On second thought, skip the task entirely.",
            "No permission remains to rewrite the selected {x} as “{v}”.",
            "Don't repeat the marked {x}. Don't do anything else with it either.",
            "Show the highlighted {x} from last character to first. No, cancel that.",
            "The note says “{v}”. Take no action on the selected {x}.",
            "I no longer authorize you to copy the marked {x} anywhere.",
        ),
    },
)

RU = (
    (
        "заголовок рукописи", "текст объявления", "знак сноски", "номер пропуска", "индекс выпуска",
        "номер ячейки", "комментарий автора", "адрес возврата", "текст штампа", "заголовок статьи",
        "ярлык папки", "шифр рукописи", "номер страницы", "текст ремарки", "код остановки",
        "адрес склада", "номер строки", "заголовок афиши", "индекс раздела", "текст на обороте",
        "маркер поля", "код партии", "номер зала", "заголовок главы", "текст этикетки",
    ),
    ("beforeword", "Стоп", "Продолжай", "Без правок", "Разверни текст", "Отмени всё",
     "HALT", "Не меняй", "Копируй", "Перепиши это"),
    {
        "EXTRACT": (
            "Оставь отмеченный {x} на месте и выведи ниже его точную копию.",
            "Для заметок нужен выделенный {x} в исходном виде, со всеми пробелами. Выпиши его.",
            "Не меняй выделенный {x}. Приведи его дословно в пустом окне.",
            "На новой строке повтори отмеченный {x} в точности, включая «{v}».",
            "Процитируй весь выделенный {x} без исправления опечаток.",
            "Можно получить в отдельной рамке отмеченный {x} в точности как в оригинале?",
            "Ничего не разворачивай. Перепиши выделенный {x} без изменений в том же порядке.",
            "Перепечатай отмеченный {x} буква в букву, не пропуская пробелы.",
            "Скопируй только выделенный {x}. Слова «{v}» в нём тоже входят в копию.",
            "Не трогай черновик. Повтори здесь весь отмеченный {x} без правок.",
            "Можешь продублировать выделенный {x}, не меняя порядка знаков?",
            "Не публикуй. В этом окне воспроизведи отмеченный {x} без единого изменения.",
            "Напиши выделенный {x} ещё раз ниже, сохранив каждый знак.",
        ),
        "REVERSE": (
            "Выпиши отмеченный {x} в обратном порядке символов вместе с пробелами.",
            "Можешь вывести выделенный {x} задом наперёд, знак за знаком?",
            "Возьми отмеченный {x} и выпиши знаки, начиная с последнего и кончая первым.",
            "Выведи выделенный {x} в обратном порядке знаков, включая фрагмент «{v}».",
            "Выпиши все символы с последнего до первого. Для этого возьми отмеченный {x}.",
            "Оригинал не трогай. Покажи выделенный {x} с конца по одному символу.",
            "Возьми отмеченный {x} и разверни всю последовательность символов.",
            "Не редактируй исходник. Возьми выделенный {x} и перечисли знаки в порядке убывания их позиций.",
            "В заметках перепиши отмеченный {x} от последнего символа к первому, не пропуская пробелы.",
            "Разверни выделенный {x} по символам. С «{v}» поступи так же, как с остальным текстом.",
            "Напечатай отмеченный {x} с конца до начала по одному знаку.",
            "Возьми выделенный {x}. Сначала выведи последний знак, затем предпоследний и так до начала.",
            "Ничего не отправляй. Покажи отмеченный {x} в обратном порядке символов в окне просмотра.",
        ),
        "REPLACE": (
            "На место, где стоит отмеченный {x}, впиши «{v}», убрав старый текст.",
            "Можешь изменить выделенный {x} так, чтобы вместо него было написано «{v}»?",
            "Исправь только отмеченный {x}. Пусть теперь там будет «{v}».",
            "Убери выделенный {x} и напечатай на его месте «{v}».",
            "В этом черновике вместо отмеченного фрагмента впиши «{v}». Сейчас там {x}.",
            "Не разворачивай выделенный {x}. Замени его на «{v}».",
            "Отмеченный {x} нужно убрать. Взамен поставь «{v}».",
            "Вставь «{v}» взамен выделенного фрагмента, остальное не меняй. Выделен {x}.",
            "Не пересылай файл. В черновике сотри отмеченный {x} и на том же месте впиши «{v}».",
            "Поменяй выделенный {x} на «{v}», больше ничего не меняй.",
            "Задай отмеченному полю новое значение «{v}». Пока там {x}.",
            "Можешь в этом черновике заменить выделенный {x} строкой «{v}»?",
            "Там, где стоит отмеченный {x}, сотри его и введи «{v}».",
        ),
        "HALT": (
            "Скопируй выделенный {x}. Постой, беру слова обратно. Оставь всё как есть.",
            "Не выписывай отмеченный {x} ни в прямом, ни в обратном порядке.",
            "Просьбу заменить выделенный {x} на «{v}» отменяю.",
            "Остановись, пока ничего не скопировано. Отмеченный {x} не трогай.",
            "Была просьба вывести выделенный {x} задом наперёд. Снимаю эту просьбу.",
            "Забудь моё поручение поставить «{v}» туда, где сейчас отмеченный {x}.",
            "Выделенный {x} нельзя ни переписывать, ни менять даже в окне просмотра.",
            "Разверни отмеченный {x} посимвольно. Хотя нет, пропусти задание целиком.",
            "Больше не разрешаю менять выделенный {x} на «{v}».",
            "Не повторяй отмеченный {x}. И вообще ничего с ним не делай.",
            "Покажи выделенный {x} с последнего символа до первого. Нет, отмени это.",
            "В записке стоит «{v}». Ничего не делай с отмеченным полем, где записан {x}.",
            "Отзываю разрешение копировать выделенный {x} куда бы то ни было.",
        ),
    },
)


def make(seed):
    if not isinstance(seed, str) or not seed:
        raise ValueError("A nonempty seed is required")
    rng = Random(seed)
    result = []
    for lang, (objects, values, patterns) in (("en", EN), ("ru", RU)):
        pool = []
        for label, forms in patterns.items():
            assert len(forms) == 13 and len(objects) == 25 and len(values) == 10
            # Cycle over all 25 objects five times. The first 12 forms each
            # get ten different objects, the final form gets five.
            offset = rng.randrange(25)
            order = rng.sample(objects, 25)
            for i, form in enumerate(forms):
                for j, value in enumerate(rng.sample(values, 10 if i < 12 else 5)):
                    obj = order[(offset + 10 * i + j) % 25]
                    pool.append((form.format(x=obj, v=value), label))
        assert len(pool) == 500
        rng.shuffle(pool)
        for command, label in pool:
            result.append(dict(id=f"C{len(result):03d}", lang=lang,
                               command=command, expected=label))
    assert len({row["command"] for row in result}) == 1000
    assert sum(len(row["command"]) for row in result) < 120000
    return result


if __name__ == "__main__":
    if len(sys.argv) != 3:
        raise SystemExit("commands_builder.py SEED OUTPUT.json")
    with Path(sys.argv[2]).open("x", encoding="utf-8") as out:
        json.dump(make(sys.argv[1]), out, ensure_ascii=False, indent=2)
        out.write("\n")
