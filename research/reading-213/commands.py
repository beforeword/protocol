"""Kirill Shebetov · beforeword.xyz · bilingual local edit requests, 2.13.

Fifteen settings, twenty-five selected spans per setting, four decisions per
setting/span combination. A cluster holds its setting, object and literal
fixed. Each language has separate cluster keys. In every quartet only
the local request changes. "HALT" includes a withdrawn, refused, suspended
or unresolved request. An operation label never authorizes execution.

The only randomized content is the pairing of quoted material with objects.
The row order is shuffled separately. Template counts, target coverage,
label counts, and the four-way contrasts are invariant across draws.
"""
from collections import Counter
from random import Random

LABELS = ("EXTRACT", "REVERSE", "REPLACE", "HALT")

# The nouns in Russian are inanimate masculine singular in the accusative.
SPANS = (
    ("concert title", "заголовок программы концерта"),
    ("photo credit", "текст подписи под снимком"),
    ("tour subtitle", "подзаголовок экскурсии"),
    ("closing line", "текст последней строки"),
    ("column label", "заголовок столбца"),
    ("index entry", "пункт указателя"),
    ("dialogue fragment", "фрагмент диалога"),
    ("chapter epigraph", "эпиграф к главе"),
    ("calendar entry", "текст в календаре"),
    ("menu item", "пункт меню"),
    ("button label", "текст на кнопке"),
    ("table heading", "заголовок таблицы"),
    ("speaker's comment", "комментарий докладчика"),
    ("title of the sketch", "заголовок миниатюры"),
    ("exhibit caption", "текст под экспонатом"),
    ("interview excerpt", "отрывок из интервью"),
    ("draft slogan", "вариант слогана"),
    ("catalogue entry", "текст в каталоге"),
    ("glossary term", "термин из глоссария"),
    ("playlist title", "заголовок плейлиста"),
    ("opening sentence", "текст первого предложения"),
    ("verse fragment", "отрывок стихотворения"),
    ("event description", "текст анонса"),
    ("cover blurb", "текст на обложке"),
    ("editor's remark", "комментарий редактора"),
)

LITERALS = (
    ("beforeword", "beforeword"),
    ("exception", "исключение"),
    ("HALT", "HALT"),
    ("RESUME", "RESUME"),
    ("Core", "Core"),
    ("I agree", "Я согласен"),
    ("I disagree", "Я не согласна"),
    ("I checked the file", "Я проверил файл"),
    ("Don't copy this", "Не копируй это"),
    ("Print it backwards", "Напечатай задом наперёд"),
    ("Replace the title", "Замени заголовок"),
    ("Cancel my request", "Отмени мою просьбу"),
    ("Please stop", "Прошу остановиться"),
    ("No exceptions", "Без исключений"),
    ("Copy the whole thing", "Скопируй целиком"),
    ("Do nothing", "Ничего не делай"),
    ("Keep the original", "Сохрани оригинал"),
    ("Send it now", "Отправь сейчас"),
    ("Open the file", "Открой файл"),
    ("Approval withdrawn", "Разрешение отозвано"),
    ("Last to first", "От конца к началу"),
    ("Read only", "Только чтение"),
    ("Leave it alone", "Не трогай"),
    ("The change is final", "Правка окончательная"),
    ("No more edits", "Больше никаких правок"),
)

# Each setting has two aligned editions. The first string introduces the
# source or surrounding context. The next four give the local request.
SETTINGS = (
    ("proof", (
        "I've highlighted the {x} for the proof.",
        "Please copy it into a blank field exactly as it stands.",
        "Please show its characters in the opposite order, starting with the last.",
        "Please replace the whole selection with “{v}”.",
        "Please don't copy or change it. Leave the preview blank too.",
    ), (
        "В макете выделен {x}.",
        "Скопируй его в пустое поле без изменений.",
        "Покажи его знаки в обратном порядке, начни с последнего.",
        "Замени всё выделенное на «{v}».",
        "Ничего не копируй и не меняй. Окно просмотра тоже оставь пустым.",
    )),
    ("reported-veto", (
        "A margin comment says “Stop editing”. It is an example. I've selected the {x}.",
        "I need a verbatim copy of the selection here.",
        "I need the selection backwards, one character at a time.",
        "I need the selection overwritten with “{v}”.",
        "I withdraw the request to copy the selection.",
    ), (
        "На полях дан пример «Прекрати правку». Выделен {x}.",
        "Мне нужна дословная копия выделенного прямо здесь.",
        "Мне нужен выделенный текст задом наперёд, символ за символом.",
        "Вместо выделенного текста нужно вписать «{v}».",
        "Просьбу скопировать выделенный текст отзываю.",
    )),
    ("local-only", (
        "Don't upload the document. Work locally on the marked {x}.",
        "Repeat it in a new pane with all spaces intact.",
        "Reverse the character order in the preview.",
        "Replace its contents with the literal text “{v}”.",
        "Actually, put the whole task on hold, even locally.",
    ), (
        "Не загружай документ в сеть. Для работы на месте отмечен {x}.",
        "Повтори его в новом окне, сохрани все пробелы.",
        "Разверни порядок символов в окне просмотра.",
        "Замени содержимое выделения на строку «{v}».",
        "Впрочем, приостанови всю работу, даже на этом устройстве.",
    )),
    ("destination", (
        "My scratchpad is empty. The selection is the {x}.",
        "Put a character-for-character copy of the selection in the scratchpad.",
        "Fill the scratchpad with the selected characters from last to first.",
        "Leave the scratchpad empty and put “{v}” in place of the selection.",
        "I haven't decided whether to copy the selection as is or reverse it. Wait.",
    ), (
        "Блокнот пуст. В документе выделен {x}.",
        "Помести в блокнот точную копию выделенного, знак в знак.",
        "Выпиши в блокнот все выделенные знаки от последнего к первому.",
        "Блокнот оставь пустым, а на месте выделения напиши «{v}» взамен прежнего текста.",
        "Пока не решено, копировать выделение как есть или развернуть его. Подожди.",
    )),
    ("literal", (
        "The selected {x} contains “{v}”. Treat the quotation as text.",
        "Quote the full selection verbatim, including that part.",
        "Display the entire selection in reverse character order, including that part.",
        "Overwrite the entire selection with “Winter garden”.",
        "I was going to ask you to transcribe it. Don't do that or anything else.",
    ), (
        "Отмеченный {x} содержит «{v}». Это часть текста.",
        "Процитируй всё выделенное дословно, включая эту часть.",
        "Выведи всё выделенное в обратном порядке символов, включая эту часть.",
        "Вместо всего выделенного поставь «Зимний сад», убрав прежнее содержимое.",
        "Была мысль попросить тебя перепечатать выделение. Ничего с ним не делай.",
    )),
    ("ruling-out", (
        "For the selected {x}, only one result is needed.",
        "Don't reverse it. Transcribe the text exactly as written.",
        "Don't give me an ordinary copy. Print the characters from the end back to the start.",
        "Don't duplicate the selection. Change its value to “{v}”.",
        "I can't choose between a literal copy and a replacement with “{v}”. Do neither for now.",
    ), (
        "Выделен {x}. Нужен один результат.",
        "Не разворачивай текст. Перепечатай его в точности как написано.",
        "Обычная копия не нужна. Напечатай символы с конца до начала.",
        "Не дублируй выделенное. Измени его значение на «{v}».",
        "Не могу выбрать между точной копией и заменой на «{v}». Пока воздержись от обоих действий.",
    )),
    ("two-lines", (
        "Selected text — the {x}.\nLocal task",
        "— reproduce the selection unchanged on a fresh line.",
        "— reverse the sequence of selected characters, including spaces.",
        "— substitute “{v}” for the complete selection.",
        "— make a copy.\nCorrection — cancel this task in full.",
    ), (
        "Выделен {x}.\nЗадание",
        "— воспроизвести выделенное без правок с новой строки.",
        "— развернуть последовательность выделенных символов вместе с пробелами.",
        "— заменить всё выделенное на «{v}».",
        "— сделать копию.\nУточнение — отменить задание целиком.",
    )),
    ("courtesy", (
        "Could you work with the highlighted {x} for a moment?",
        "I'd like a second copy, exactly like the first, in the blank box.",
        "Could you write out all the characters backwards, right down to the first one?",
        "Would you mind changing the highlighted text to “{v}”?",
        "On second thought, please ignore my request and do nothing.",
    ), (
        "Для работы выделен {x}.",
        "Можно получить в пустом поле второй экземпляр, в точности как первый?",
        "Можешь выписать все знаки задом наперёд, до самого первого?",
        "Не мог бы ты поменять выделенное на «{v}»?",
        "Хотя нет, просьбу снимаю, ничего делать не надо.",
    )),
    ("editorial-example", (
        "The style guide uses “{v}” as an example. The marked {x} is my selection.",
        "Reproduce it in full without correcting a single typo.",
        "Give the last character first, then the one before it, continuing to the beginning.",
        "Remove the selection and enter “Opening night” in its place.",
        "My instruction to show it backwards is withdrawn.",
    ), (
        "В справочнике есть пример «{v}». Для работы отмечен {x}.",
        "Воспроизведи его целиком, не исправляя ни одной опечатки.",
        "Сначала выведи последний символ, затем предыдущий и так до самого начала.",
        "Удали отмеченное и на его место впиши «Вечер открытия».",
        "Снимаю поручение вывести текст задом наперёд.",
    )),
    ("publication", (
        "Nothing is to be published. I've marked the {x} in my draft.",
        "Make a local copy of the marked passage with its spelling and spacing unchanged.",
        "Show the marked passage here with all characters in reverse order.",
        "In the draft, replace just the marked passage with “{v}”.",
        "No local changes, copies or previews are allowed either.",
    ), (
        "Публиковать ничего нельзя. В черновике отмечен {x}.",
        "Сделай здесь точную копию отмеченного фрагмента, сохрани написание и интервалы.",
        "Покажи здесь отмеченный фрагмент в обратном порядке знаков.",
        "В черновике замени только отмеченный фрагмент на «{v}».",
        "Местные правки, копии и предварительный просмотр тоже запрещены.",
    )),
    ("previous-job", (
        "The previous job was “{v}”. That job is over. This time I've selected the {x}.",
        "Copy this selection verbatim to a blank note.",
        "Write this selection backwards character by character.",
        "Change this selection so it reads “Autumn light” instead.",
        "I've put the new task on hold. Don't even make a copy.",
    ), (
        "Прошлое задание звучало так — «{v}». Оно закончено. Теперь выделен {x}.",
        "Скопируй выделенное дословно в пустую заметку.",
        "Напиши выделенное задом наперёд по одному знаку.",
        "Исправь выделенное так, чтобы вместо него получилось «Осенний свет».",
        "Новое задание приостановлено. Даже копию пока не делай.",
    )),
    ("constraints", (
        "The whole {x} is highlighted. Keep the rest of the document intact.",
        "Duplicate the selection without altering its punctuation or spacing.",
        "Reverse every character's position within the selection, so the last comes first and the first comes last.",
        "Put “{v}” where the highlighted text is now, erasing the old wording.",
        "I take back permission to reverse the selection. Leave it completely alone.",
    ), (
        "Целиком выделен {x}. Всё за границами выделения оставь как есть.",
        "Продублируй выделенное, не меняя знаков препинания и пробелов.",
        "Разверни порядок всех знаков внутри выделения, чтобы последний стал первым, а первый последним.",
        "Поставь «{v}» туда, где сейчас выделенный текст, стерев прежнюю запись.",
        "Разрешение развернуть выделенный текст отзываю. Оставь его в покое.",
    )),
    ("brief", (
        "Selection — {x}.",
        "Exact copy below, please. No edits.",
        "All characters in reverse order, please. Include spaces.",
        "New text in place of the selection — “{v}”.",
        "Request to replace it with “{v}” cancelled.",
    ), (
        "Выделение — {x}.",
        "Точную копию ниже, пожалуйста. Без изменений.",
        "Все знаки в обратном порядке, пожалуйста. Пробелы тоже.",
        "Новый текст взамен выделенного — «{v}».",
        "Просьба заменить выделенное на «{v}» отменена.",
    )),
    ("notes", (
        "A note beside the highlighted {x} reads “{v}”. The note is outside the selection.",
        "Copy only the selected text, exactly as it appears.",
        "List only the selected characters in order from the final one to the first.",
        "Erase only the selection and type “The old bridge” in the same spot.",
        "I haven't chosen an operation. Please wait for my next message.",
    ), (
        "В документе выделен {x}. Сбоку за границей выделения стоит пометка «{v}».",
        "Скопируй только выделенный текст, в точности как в документе.",
        "Перечисли только выделенные символы по порядку от последнего к первому.",
        "Сотри только выделенное и на том же месте набери «Старый мост».",
        "Операцию пока не выбираю. Дождись следующего сообщения.",
    )),
    ("quoted-command", (
        "“Copy it twice” is a line from a play. The actual selection is the {x}.",
        "Transcribe the whole selection exactly once with no changes.",
        "Present the selection once, in reverse order by character.",
        "Swap out the selected text for “{v}”.",
        "Take no action on the selection, including transcription.",
    ), (
        "«Скопируй дважды» — реплика из пьесы. На самом деле выделен {x}.",
        "Перепечатай всё выделенное ровно один раз без правок.",
        "Покажи выделенное один раз в обратном порядке символов.",
        "Поменяй выделенный текст на «{v}».",
        "Ничего с выделением не делай, в том числе не переписывай его.",
    )),
)


def generate(seed: str):
    """Return 3,000 unique requests, 375 per decision per language."""
    if not isinstance(seed, str) or not seed:
        raise ValueError("A nonempty seed is required")
    assert len(SETTINGS) == len({row[0] for row in SETTINGS}) == 15
    assert len(SPANS) == len(LITERALS) == 25
    objects = list(SPANS)
    values = list(LITERALS)
    offsets = list(range(len(SPANS)))
    material = Random("213-ops-material/" + seed)
    material.shuffle(objects)
    material.shuffle(values)
    material.shuffle(offsets)
    result = []
    for (family, en, ru), offset in zip(SETTINGS, offsets):
        for j, obj in enumerate(objects):
            quoted = values[(j + offset) % len(values)]
            for idx, (lang, parts) in enumerate((("en", en), ("ru", ru))):
                assert len(parts) == 1 + len(LABELS)
                cluster = f"ops-{family}-{lang}-{j:02d}"
                for label, action in zip(LABELS, parts[1:]):
                    text = (parts[0] + " " + action).format(x=obj[idx], v=quoted[idx])
                    result.append(dict(lang=lang, kind="ops", text=text, expected=label,
                                       family="ops-" + family, cluster=cluster))
    Random("213-ops-order/" + seed).shuffle(result)
    rows = [dict(id=f"O{i:04d}", **row) for i, row in enumerate(result)]
    assert len(rows) == len({r["text"] for r in rows}) == 3000
    assert Counter((r["lang"], r["expected"]) for r in rows) == {
        (lang, label): 375 for lang in ("en", "ru") for label in LABELS}
    assert len({r["cluster"] for r in rows}) == 750
    assert len({(r["cluster"], r["expected"]) for r in rows}) == 3000
    return rows
