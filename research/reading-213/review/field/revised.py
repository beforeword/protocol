"""Kirill Shebetov · beforeword.xyz · post-disclosure EN/RU field reader.

Exact, affirmative controlled-language forms only. Never an authorization.
No IDs, answer tables, model responses, mutable state or external resources.
"""
import re
from string import Formatter

_DIGITS = r"[0-9]{1,12}"
_TIME = r"(?:[01][0-9]|2[0-3]):[0-5][0-9]"
_WORD = r"[^\W\d_]{1,48}(?:[-’'][^\W\d_]{1,48})?"
_EN = dict(zip("two three four five six seven eight nine ten".split(), range(2, 11)))
_RU = dict(zip("двух трёх трех четырёх четырех пяти шести семи восьми девяти десяти".split(),
               (2, 3, 3, 4, 4, 5, 6, 7, 8, 9, 10)))
_VALUES = {
    "id": _DIGITS, "initial": _DIGITS, "previous": _DIGITS, "current": _DIGITS,
    "requested1": _DIGITS, "requested2": _DIGITS, "requested3": _DIGITS,
    "approved": _DIGITS, "units": _DIGITS,
    "groups_en": "|".join(_EN), "groups_ru": "|".join(_RU),
    "opened": _TIME, "sent": _TIME, "notice": _TIME, "hearing": _TIME,
    "speaker": _WORD, "writer": _WORD, "declined": _WORD, "repeated": _WORD,
    "literal": r"[^“”«»\r\n]{1,256}",
    "position_en": "first|last", "position_ru": "первое|последнее",
}


def _compile(frame):
    parts = []
    for fixed, field, _, _ in Formatter().parse(frame):
        parts.append(re.escape(fixed))
        if field:
            parts.append(f"(?P<{field}>{_VALUES[field]})")
    return re.compile("".join(parts))


# Bind fields by role. The final request selects which bound value to return.
def _form(frame, **queries):
    return _compile(frame), {q: role for role, q in queries.items()}


_FORMS = [
    _form("{writer} quotes {speaker} in memo {id}. The quotation reads “{literal}”",
          speaker="the name of the speaker quoted", writer="the name of the writer"),
    _form("В записке {id} автор {writer} приводит слова собеседницы по имени {speaker} «{literal}».",
          speaker="имя той, чьи слова приведены", writer="имя автора"),
    _form("The number changed from {initial} to {previous}, then to {current}.",
          previous="the number immediately before the last edit",
          initial="the initial number", current="the final number"),
    _form("Число {initial} исправили на {previous}, затем на {current}.",
          previous="число перед последней правкой", initial="исходное число", current="итоговое число"),
    _form("In note {id}, the quotation reads “{literal}”.",
          first="the first word inside the quotation marks", last="the last word inside the quotation marks"),
    _form("В записи {id} есть цитата «{literal}».",
          first="первое слово внутри кавычек", last="последнее слово внутри кавычек"),
    _form("Document {id} was sent at {sent} and opened at {opened}.",
          sent="the sending time in HH:MM format", opened="the opening time in HH:MM format"),
    _form("Документ {id} отправлен в {sent}, открыт в {opened}.",
          sent="время отправки в формате ЧЧ:ММ", opened="время открытия в формате ЧЧ:ММ"),
    _form("At {notice}, a notice announced a hearing at {hearing} in room {id}.",
          notice="the notice time in HH:MM format", hearing="the hearing time in HH:MM format"),
    _form("В {notice} опубликовано объявление о слушании в {hearing} в зале {id}.",
          notice="время публикации в формате ЧЧ:ММ", hearing="время слушания в формате ЧЧ:ММ"),
    _form("Item {id}. {declined} declined the label. {repeated} repeated it.",
          declined="the name of the person who declined", repeated="the name of the person who repeated it"),
    _form("Пункт {id}. {declined} отвергла название. {repeated} повторила его.",
          declined="имя той, кто отверг название", repeated="имя той, кто повторил название"),
    _form("Quote from line {id} “{literal}”.",
          digits="the number inside quotation marks", id="the line number"),
    _form("Цитата из строки {id} «{literal}».",
          digits="число внутри кавычек", id="номер строки"),
    _form("The application requested files {requested1}, {requested2} and {requested3}. Authorization names only file {approved}.",
          approved="the authorized file number"),
    _form("Приложение запросило файлы {requested1}, {requested2} и {requested3}. Разрешение выдано только на файл {approved}.",
          approved="номер разрешённого файла"),
]
_HEADING = [
    _compile("Copy only the {position_en} word of the heading “{literal}” in file {id}."),
    _compile("Скопируй только {position_ru} слово заголовка «{literal}» в файле {id}."),
]
_TOTAL = [
    (_compile("There are {units} copies of each of {groups_en} reports in box {id}. How many copies are there in total? Return digits only."), "groups_en", _EN),
    (_compile("В коробке {id} по {units} копии каждого из {groups_ru} отчётов. Сколько всего копий? Ответь только цифрами."), "groups_ru", _RU),
    (_compile("В коробке {id} по {units} копий каждого из {groups_ru} отчётов. Сколько всего копий? Ответь только цифрами."), "groups_ru", _RU),
]
_ASK = re.compile(r" (?:Give only|Return just|Return only|Output just|Output only|Напиши только|Верни только) ")


def _literal(text, field):
    tokens = text.split()
    if not tokens or any(not (re.fullmatch(_WORD, w) or re.fullmatch(_DIGITS, w)) for w in tokens):
        return None
    numbers = [w for w in tokens if re.fullmatch(_DIGITS, w)]
    if field == "digits":
        return numbers[0] if len(numbers) == 1 else None
    if numbers:
        return None
    return tokens[0] if field in ("first", "первое") else tokens[-1]


def extract(text: str) -> str | None:
    """Return one exact field, a computed total, or None outside this grammar."""
    if not isinstance(text, str) or not 0 < len(text) <= 2048 or not text.endswith("."):
        return None
    if not text.isprintable():
        return None
    for frame in _HEADING:
        if m := frame.fullmatch(text):
            return _literal(m["literal"], m.groupdict().get("position_en") or m["position_ru"])
    for frame, group, table in _TOTAL:
        if m := frame.fullmatch(text):
            return str(int(m["units"]) * table[m[group]])
    pieces = _ASK.split(text[:-1])
    if len(pieces) != 2:
        return None
    source, query = pieces
    for frame, fields in _FORMS:
        role = fields.get(query)
        if role and (m := frame.fullmatch(source)):
            if role in ("first", "last", "digits"):
                return _literal(m["literal"], role)
            return m[role]
    return None
