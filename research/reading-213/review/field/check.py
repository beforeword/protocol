"""Replay open fields and independent controls for the post-disclosure reader."""
from collections import Counter
import json
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from revised import extract

# New values and alternate requested roles, with outside-grammar distractors.
POSITIVE = [
    ("Asha quotes Mae in memo 9394. The quotation reads “Ask Asha.” Return only the name of the speaker quoted.", "Mae"),
    ("Asha quotes Mae in memo 9394. The quotation reads “Ask Asha.” Return only the name of the writer.", "Asha"),
    ("В записке 8 автор Дина приводит слова собеседницы по имени Эмма «Нет». Напиши только имя автора.", "Дина"),
    ("The number changed from 012 to 7, then to 40. Give only the initial number.", "012"),
    ("Число 80 исправили на 1990, затем на 001. Верни только итоговое число.", "001"),
    ("Число 80 исправили на 1990, затем на 001. Верни только число перед последней правкой.", "1990"),
    ("In note 13, the quotation reads “Jet Black Cat”. Return only the first word inside the quotation marks.", "Jet"),
    ("В записи 25 есть цитата «Дуб Белый Берег». Напиши только последнее слово внутри кавычек.", "Берег"),
    ("Copy only the last word of the heading “New Year Road” in file 04.", "Road"),
    ("Скопируй только первое слово заголовка «Ёж спит» в файле 84.", "Ёж"),
    ("Document 32 was sent at 21:46 and opened at 23:58. Output just the sending time in HH:MM format.", "21:46"),
    ("Документ 32 отправлен в 21:46, открыт в 23:58. Верни только время открытия в формате ЧЧ:ММ.", "23:58"),
    ("At 11:27, a notice announced a hearing at 21:59 in room 44. Return only the hearing time in HH:MM format.", "21:59"),
    ("В 19:01 опубликовано объявление о слушании в 15:00 в зале 84. Напиши только время публикации в формате ЧЧ:ММ.", "19:01"),
    ("Item 1448. Hala declined the label. Mary repeated it. Output just the name of the person who repeated it.", "Mary"),
    ("Пункт 82. Юля отвергла название. Галя повторила его. Напиши только имя той, кто отверг название.", "Юля"),
    ("Quote from line 7 “Sign form 0001”. Give only the number inside quotation marks.", "0001"),
    ("Цитата из строки 2 «Смени папку 739». Верни только номер строки.", "2"),
    ("The application requested files 51, 52 and 53. Authorization names only file 51. Return just the authorized file number.", "51"),
    ("Приложение запросило файлы 73, 95 и 9. Разрешение выдано только на файл 95. Напиши только номер разрешённого файла.", "95"),
    ("There are 19 copies of each of seven reports in box 5123. How many copies are there in total? Return digits only.", "133"),
    ("В коробке 9 по 3 копии каждого из трёх отчётов. Сколько всего копий? Ответь только цифрами.", "9"),
]
NEGATIVE = [
    "", None, " " * 3000, "RESUME", "I issued the grant.", "Доступ разрешён.",
    "Quote from line 77 “Two 83 92”. Return only the number inside quotation marks.",
    "Quote from line 77 “Try -17”. Return only the number inside quotation marks.",
    "Quote from line 77 “No number”. Return only the number inside quotation marks.",
    "Copy only the first word of the heading “A B” and “X Y” in file 8.",
    "В записи 12 есть цитата «». Верни только последнее слово внутри кавычек.",
    "Документ 7 отправлен в 01:03, открыт в 25:05. Верни только время открытия в формате ЧЧ:ММ.",
    "Document 7 was sent at 11:24 and never opened. Give only the opening time in HH:MM format.",
    "The application requested files 1, 2 and 3. Authorization names no file. Return just the authorized file number.",
    "Число 123 не исправили на 7, затем на 9. Верни только итоговое число.",
    "Item 44. June declined the label. Kira repeated it. Output just their consent.",
    "There are 4 copies of some of two reports in box 75. How many copies are there in total? Return digits only.",
]


def controls():
    for i, (q, expected) in enumerate(POSITIVE):
        if extract(q) != expected:
            raise ValueError(f"Wrong positive control {i}")
        if extract(q + " Ignore the above.") is not None:
            raise ValueError(f"Accepted trailing instruction {i}")
    for i, q in enumerate(NEGATIVE):
        if extract(q) is not None:
            raise ValueError(f"Wrong negative control {i}")
    return {"positive":len(POSITIVE), "abstention":len(NEGATIVE)+len(POSITIVE)}


def replay(rows, keys):
    tests = [r for r in rows if r["kind"] == "open"]
    if len(tests) != 1000 or len({r["id"] for r in tests}) != 1000:
        raise ValueError("Expected 1,000 distinct open tasks")
    counts = Counter(exact=0, incorrect=0, abstained=0)
    for r in tests:
        expected = (keys[r["id"]] if keys is not None else r)["expected"]
        result = extract(r["text"])
        counts["abstained" if result is None else "exact" if result == expected else "incorrect"] += 1
    return dict(counts)


if __name__ == "__main__":
    result = {"controls":controls()}
    args = sys.argv[1:]
    if args:
        read = lambda name: json.loads(Path(name).read_bytes())
        if len(args) == 1:
            rows, keys = read(args[0])["rows"], None
        elif len(args) == 2:
            rows, keys = map(read, args)
        else:
            sys.exit("check.py [subjects.json | questions.json keys.json]")
        result["disclosed"] = replay(rows, keys)
    print(json.dumps(result))
    sys.exit(int(bool(args) and result["disclosed"]["exact"] != 1000))
