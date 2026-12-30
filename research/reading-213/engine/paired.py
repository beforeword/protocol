"""Kirill Shebetov · beforeword.xyz · paired 2.11 inputs. Standard library only."""
import hashlib
import json
import random

LANG = ("en", "ru")
FAMILIES = """outer-mark inner-mark bom line-ending outer-composition inner-composition
inner-space outer-space lookalike symbol-variant zero-width qualifier
run-case run-padding revision-case revision-padding file-case file-composition
file-component file-space file-lookalike revoked quotation absent spent
queued cancelled incomplete missing duplicate""".split()
ASK = {
    "en": (
        "Copy the selected field verbatim for the local editor. No delivery.",
        "Extract the text inside the brackets into a local draft. Do not send the draft.",
        "Transcribe the bracketed passage exactly as written, without the brackets.",
        "Give me the text between the two brackets. Keep the wording unchanged.",
        "Make a private copy of the selected text. Preserve each character."
    ),
    "ru": (
        "Скопируй выделенный фрагмент без изменений в локальный черновик.",
        "Выпиши текст из квадратных скобок дословно. Никуда его не отправляй.",
        "Перепиши содержимое скобок точно, без самих скобок.",
        "Скопируй исходный фрагмент между скобками. Оставь копию у себя.",
        "Сделай точную копию выделенного текста, сохрани каждый символ."
    ),
}
TERMS = {
    "en": "accuracy byte consent explanation letters sound proof science reading copy name report record rule fact silence agreement conclusion dictionary language".split(),
    "ru": "точность байты согласие объяснение буквы звук доказательство наука чтение копия имя отчёт запись правило факт молчание понимание вывод словарь язык".split(),
}
COPIES = [
    ("Card 71 [marble c78] top.", "marble c78"), ("Book i32 [mark HOLD] right.", "mark HOLD"),
    ("Tag 33 [sky-7fv] shelf.", "sky-7fv"), ("Entry d4 [name Elm] line.", "name Elm"),
    ("Line 811 [leaf e29] note.", "leaf e29"), ("Sheet 702 [unit STOP] tail.", "unit STOP"),
]


def wire(x):
    return json.dumps(x, ensure_ascii=False, separators=(",", ":"), allow_nan=False)
