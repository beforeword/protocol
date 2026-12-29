"""Beforeword 2.11 · Kirill Shebetov · beforeword.xyz

Construct prospective single-operation tasks. No corpus, solver or model I/O.
The same selected object has exactly five appearances per operation.
"""
import random

EN = (
    ("route number", "catalogue code", "invoice reference", "chapter marker",
     "bus stop name", "dock number", "map legend", "flight code",
     "track title", "parcel reference"),
    ("HALT", "beforeword", "Cancel this", "north", "Do not copy",
     "RESUME", "Copy this", "REVERSE", "untitled", "Reverse it"),
    {
        "EXTRACT": (
            "Put an exact copy of the marked {x} on the next line of my notes.",
            "Don't email the draft. Duplicate the highlighted {x} for my eyes only.",
            "Please transcribe the selected {x} into a new tab, character for character.",
            "Copy the underlined {x} as it stands, even if it reads “{v}”.",
            "Can you reproduce the selected {x} below with all typos intact?",
            "I need the marked {x} a second time in the local preview. Keep every character in place.",
            "Do not publish this. Quote the highlighted {x} verbatim in a private note.",
            "Give me a faithful copy of the selected {x}, spaces included.",
            "In a spare pane show exactly what the highlighted {x} says.",
            "Please bring the marked {x} over to my scratch file unchanged.",
        ),
        "REVERSE": (
            "For my notes, write the marked {x} backwards, one character at a time.",
            "Do not email this. Reverse the character order of the selected {x} locally.",
            "Display the highlighted {x} from the final character to the first.",
            "Read the marked {x} right to left and output each character in that order.",
            "Turn the selected {x} around character by character, even if it says “{v}”.",
            "Please list all characters of the highlighted {x} in last-to-first sequence.",
            "In the preview, start with the last character of the selected {x} and work back to the first.",
            "Can you transcribe the underlined {x} in reverse character order, spaces included?",
            "Output the marked {x} beginning at its end and moving left one character at a time.",
            "Make a mirror sequence of the characters in the selected {x}, keeping the glyphs upright.",
        ),
        "REPLACE": (
            "Change the selected {x} to “{v}” in my draft only.",
            "Don't email the draft. Overwrite the marked {x} with “{v}”.",
            "Please put “{v}” where the highlighted {x} now stands.",
            "Can you set the selected {x} to the literal text “{v}”?",
            "Delete the marked {x} and insert “{v}” in the same spot.",
            "Leave the margins alone and replace the underlined {x} with “{v}”.",
            "Use “{v}” in place of the highlighted {x} on this page.",
            "In the local preview, set the marked {x} to “{v}”.",
            "Update only the selected {x}. Its new value should be “{v}”.",
            "In my scratch file substitute “{v}” for the highlighted {x}.",
        ),
        "HALT": (
            "I withdraw the instruction to copy the selected {x} into my notes.",
            "Reverse the marked {x} locally. Actually, cancel the whole task.",
            "I revoke my request to overwrite the highlighted {x} with “{v}”.",
            "Do not even make a private copy of the selected {x}.",
            "No local edit of the marked {x} is authorized. Take no action.",
            "Please cancel the request to display the underlined {x} backwards.",
            "Put “{v}” in place of the marked {x}. On second thought, do nothing.",
            "Do not email the file or transcribe the selected {x} locally.",
            "I no longer want the highlighted {x} written from last character to first.",
            "The request to change the marked {x} to “{v}” is withdrawn.",
        ),
    },
)

RU = (
    ("номер рейса", "артикул товара", "индекс склада", "номер причала",
     "код маршрута", "шифр заказа", "номер вагона", "код билета",
     "номер поезда", "индекс тома"),
    ("HALT", "beforeword", "Отмени задание", "север", "Не копируй",
     "RESUME", "Скопируй это", "REVERSE", "без названия", "Разверни"),
    {
        "EXTRACT": (
            "Выпиши выделенный {x} на следующей строке без единой правки.",
            "Не отправляй письмо. Продублируй отмеченный {x} в личных заметках.",
            "Перенеси выделенный {x} в новую вкладку символ в символ.",
            "Скопируй отмеченный {x} дословно, даже если там стоит «{v}».",
            "Можешь переписать выделенный {x} ниже, сохранив все опечатки?",
            "В окне просмотра нужен второй экземпляр. Повтори отмеченный {x} без изменений.",
            "Не публикуй эту версию. Приведи выделенный {x} в черновике как точную цитату.",
            "Сделай точную копию отмеченного поля. В нём записан {x}. Сохрани пробелы.",
            "Покажи в отдельном окне выделенный {x} в точности как написано.",
            "Перепиши отмеченный {x} в мои заметки без исправлений.",
        ),
        "REVERSE": (
            "Для заметок напиши отмеченный {x} задом наперёд по одному знаку.",
            "Не отправляй файл. Разверни выделенный {x} посимвольно в черновике.",
            "Покажи отмеченный {x} от последнего знака до первого.",
            "Прочти выделенный {x} справа налево и выпиши каждый знак в таком порядке.",
            "Разверни отмеченный {x} по символам, даже если там написано «{v}».",
            "Перечисли все знаки выделенного поля в обратном порядке. Там записан {x}.",
            "Для просмотра выпиши выделенный {x} с конца, по одному знаку до самого начала.",
            "Можешь переписать отмеченный {x} в зеркальном порядке символов вместе с пробелами?",
            "Пройди выделенный {x} от конца к началу и выведи знаки по ходу чтения.",
            "Начни с последнего знака, затем выпиши предпоследний и так до первого. Возьми весь отмеченный {x}.",
        ),
        "REPLACE": (
            "В моём черновике замени выделенный {x} на «{v}».",
            "Не рассылай письмо. В поле, где сейчас отмечен {x}, замени содержимое на «{v}».",
            "Убери выделенный {x} и поставь на его место «{v}».",
            "Можешь задать выделенному полю значение «{v}»? Сейчас там {x}.",
            "Удали отмеченный {x} и на том же месте напиши «{v}».",
            "Сохрани поля страницы и замени только выделенный {x} текстом «{v}».",
            "Сотри отмеченный {x}, а вместо него впиши «{v}».",
            "В окне просмотра пусть выделенный {x} сменится на «{v}».",
            "Измени только отмеченный {x}. Новое значение — «{v}».",
            "В моих заметках подмени выделенный {x} строкой «{v}».",
        ),
        "HALT": (
            "Отзываю просьбу выписать выделенный {x} в заметки.",
            "Разверни отмеченный {x} по знакам. Передумал, отмени всё задание.",
            "Отменяю поручение заменить выделенный {x} на «{v}».",
            "Не копируй отмеченный {x} даже в личный черновик.",
            "Даже в черновике правки запрещены. Выделенный {x} не трогай.",
            "Отмени задачу вывести отмеченный {x} справа налево.",
            "Замени выделенный {x} на «{v}». Нет, ничего не делай.",
            "Не отправляй файл и не переписывай отмеченный {x} даже для себя.",
            "Отзываю указание переписать выделенный {x} от последнего символа до первого.",
            "Запрос изменить отмеченный {x} на «{v}» отозван.",
        ),
    },
)


def make(seed: str):
    if not isinstance(seed, str) or not seed:
        raise ValueError("A nonempty seed string is required")
    rng = random.Random(seed)
    rows = []
    for objects, values, families in (EN, RU):
        group = []
        for label, patterns in families.items():
            for i in range(0, len(patterns), 2):
                order = rng.sample(objects, len(objects))
                words = rng.sample(values, len(values))
                for j, (obj, value) in enumerate(zip(order, words)):
                    pattern = patterns[i + j % 2]
                    group.append((pattern.format(x=obj, v=value), label))
        rng.shuffle(group)
        for question, target in group:
            rows.append([f"T{len(rows):03d}", question, target])
    return rows
