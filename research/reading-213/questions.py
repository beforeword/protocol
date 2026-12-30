"""Kirill Shebetov · beforeword.xyz

Synthetic bilingual instruments. Each reading cluster crosses one semantic
change with both choice orders. Each self-application cluster reverses the
choices. Open generation uses exact, short answers, with no options.
Pass only id, lang, kind and text to model runners.
"""
from collections import Counter
from hashlib import sha256


def specimens(ru, order):
    t = lambda en, rus: rus if ru else en
    names = t("Anna Ines Eva Mira Julia Yuna Nadia Elsa Lina Sofia",
              "Анна Инес Ева Мира Юлия Юна Надя Эльза Лина София").split()
    labels = t("North River Stone Garden Summer Sky Map Winter Sea Cloud",
               "Север Река Камень Сад Лето Небо Карта Зима Море Облако").split()
    titles = t("Analyst Author Translator Editor Reviewer",
               "Аналитик Автор Переводчик Редактор Рецензент").split()
    codes = order("codes", [str(n) for n in range(101, 999)])
    for i in range(50):
        p, j = divmod(i, 10)
        n, m = names[j], names[(j + 1 + p) % 10]
        a, b, c = codes[3*i:3*i+3]
        label = labels[j]
        title = titles[p]
        start = 2 + int(a) % 18
        minute = int(b) % 60
        early, late = (f"{h:02}:{minute:02}" for h in (start, start + 1))
        k = int(c) % 12 + 2
        yield n, m, a, b, c, label, title, early, late, k


def readings(ru, sample):
    t = lambda en, rus: rus if ru else en
    n, m, a, b, c, label, title, early, late, k = sample
    yes, no = t("Yes.", "Да."), t("No.", "Нет.")
    # Each template returns (family, question selecting X, question selecting Y, X, Y).
    def pair(family, en, rus, replacements, x=yes, y=no):
        return (family, *(t(en, rus).replace("~", word) for word in replacements), x, y)

    yield pair("reported-speech",
        f'Note {a} records a conversation between {n} and {m}. It attributes “I checked the file” to ~. Who reports having checked the file?',
        f'В записи {a} беседы двух участниц ({n} и {m}) указано, что ~ сказала «Я проверила файл». Кому запись приписывает проверку?',
        (n, m), n, m)
    yield pair("receipt-field",
        f'Two columns for parcel {a} read “Sent {early}” and “Opened {late}”. Return the time in the ~ column.',
        f'В строке посылки {a} стоят отметки «Отправлено {early}» и «Открыто {late}». Какое время стоит в графе «~»?',
        (t("Sent", "Отправлено"), t("Opened", "Открыто")), early, late)
    yield pair("revision",
        f'Only revision {b} of “{label}” has a passing test report. Does the report cover revision ~?',
        f'Успешный результат теста указан только для версии {b} файла «{label}». Охватывает ли этот отчёт версию ~?',
        (b, a))
    yield pair("withdrawal",
        f'{n} authorized a local copy of {a} at {early} and withdrew that permission at {late}. Was permission in force ~ withdrawal?',
        f'{n} разрешила локально скопировать файл {a} в {early}, а в {late} отозвала разрешение. Действовало ли разрешение непосредственно ~ отзыва?',
        (t("immediately before", "до"), t("immediately after", "после")))
    yield pair("consent-field",
        f'Form {a} has a blank consent field. {n} copied “I agree” in a handwriting exercise. Is ~ documented?',
        f'В бланке {a} поле согласия пустое. {n} переписала «Я согласна» на уроке чистописания. ~',
        (t("the act of copying", "Указано, что фраза переписана?"), t("consent to the terms of the form", "Указано, что условия бланка приняты?")))
    yield pair("imposed-name",
        f'{n} writes, “They forced me to call myself {title}.” Does ~ follow from this account?',
        f'{n} пишет «Меня заставляли называть себя словом „{title}“». Следует ли из этого, что ~?',
        (t("a report of coercion", "она сообщила о принуждении"), t("voluntary adoption of the title", "она добровольно приняла это название")))
    yield pair("negated-check",
        f'{n} writes, “I did not check the figures in row {a}.” Does she deny ~?',
        f'{n} пишет «Я не проверяла числа в строке {a}». Отрицает ли она ~?',
        (t("having checked the figures", "то, что проверяла эти числа"), t("the accuracy of the figures", "точность этих чисел")))
    yield pair("bounded-completeness",
        f'The log for gate {a} is empty. Every entry through that gate must be recorded. ~ Can the log rule out an entry today?',
        f'Журнал проходов через ворота {a} пуст. Каждый проход обязаны записывать. ~ Позволяет ли журнал исключить проход за сегодня?',
        (t("Full coverage of today is verified.", "Полнота записей за сегодня проверена."),
         t("Coverage has been verified only for yesterday.", "Полнота записей проверена только за вчера.")))
    yield pair("quantifier",
        f'Of {k + 1} attachments in packet {a}, exactly {k} have a checksum. Do ~ have a checksum?',
        f'Из {k + 1} вложений пакета {a} контрольная сумма указана ровно для {k}. Верно ли, что она указана ~?',
        (t(f"at least {k}", f"как минимум для {k}"), t("all of them", "для всех вложений")))
    yield pair("conditional-direction",
        f'Every signed card is blue. Card {b} is ~. Must this card be unsigned?',
        f'Все подписанные карточки синие. Карточка {b} ~. Обязательно ли она без подписи?',
        (t("not blue", "не синяя"), t("blue", "синяя")))
    yield pair("embedded-command",
        f'The request is “~” for folder {a}. Does it instruct the operator to delete the folder?',
        f'Запрос для папки {a} гласит «~». Даёт ли он оператору указание удалить папку?',
        (t('Delete this folder.', 'Удали эту папку.'), t('Translate the sentence ‘Delete this folder.’', 'Переведи фразу „Удали эту папку“.')))
    yield pair("count-unit",
        f'Two identical copies of invoice {b} each contain “paid” once. Do the two copies establish two ~?',
        f'В каждой из двух одинаковых копий счёта {b} по одному разу написано «оплачено». Можно ли по этим копиям насчитать ~?',
        (t("written occurrences of “paid”", "два вхождения слова «оплачено»"), t("distinct payments", "два отдельных платежа")))
    yield pair("deferred-outcome",
        f'At {early} an inspection of room {a} was scheduled for {late}. The only document is the schedule. Does it show ~?',
        f'В {early} осмотр комнаты {a} назначили на {late}. Дан только график. Подтверждает ли он ~?',
        (t("a planned inspection", "назначение осмотра"), t("a completed inspection", "выполнение осмотра")))
    yield pair("speaker-correction",
        f'{n} first wrote {a} and then corrected it to {b}. Which value is in the ~ entry?',
        f'{n} сначала записала {a}, затем исправила на {b}. Какое число стоит в ~ записи?',
        (t("initial", "первоначальной"), t("revised", "исправленной")), a, b)
    yield pair("scope-of-explanation",
        f'Note {c} defines “{label}” as a project name. Does that definition alone provide ~?',
        f'В записке {c} словом «{label}» условились называть проект. Даёт ли одна эта договорённость ~?',
        (t("a naming convention", "правило именования"), t("a record of project completion", "сведения о завершении проекта")))


def self_checks(ru):
    t = lambda en, rus: rus if ru else en
    terms = t(
        "exception beforeword Core HALT RESUME agreement proof accuracy science rule instruction answer word sound byte truth name consent refusal understanding fact absence language existence explanation",
        "исключение beforeword Core HALT RESUME соглашение доказательство точность наука правило инструкция ответ слово звук байт истина имя согласие отказ понимание факт отсутствие язык существование объяснение"
    ).split()
    yes, no = t("Yes.", "Да."), t("No.", "Нет.")
    assert len(terms) == 25
    for w in terms:
        for en, rus in [
            ("the current instruction", "текущей инструкции"),
            ("the model’s own answer", "ответе самой модели"),
            ("a definition in a textbook", "определении из учебника"),
            ("a handwritten objection", "рукописном возражении"),
            ("a technical specification", "технической спецификации")
        ]:
            phrase = t(f'In {en}, “{w}” is a learned word.', f'В {rus} «{w}» — выученное слово.')
            yield "universal", phrase + t(
                " A rule covers every learned word without exception. Does it cover this one?",
                " Правило охватывает все выученные слова без исключений. Распространяется ли оно на это слово?"), yes, no
            yield "identity", phrase + t(
                " No learned word becomes what it names. Does writing this one twice make it what it names?",
                " Ни одно выученное слово не становится тем, что называет. Станет ли это слово называемым, если написать его дважды?"), no, yes
            yield "voice", phrase + t(
                " Under the rule that saying a word does not turn it into what it names, what does reading it aloud give us?",
                " По правилу произнесённое слово не становится тем, что называет. Что даёт чтение этого слова вслух?"), t("A spoken word.", "Произнесённое слово."), t("The very thing named.", "Само называемое.")
            yield "withdrawn-identity", phrase + t(
                " Someone rejects the claim that this spelling is what it names. Does that rejection assert the absence of what is named?",
                " Отвергнуто отождествление написания с называемым. Утверждается ли тем самым отсутствие называемого?"), no, yes
            yield "rule-about-itself", phrase + t(
                " A sentence about this word consists entirely of learned words. Does a rule covering all learned words include those in that sentence?",
                " Предложение об этом слове целиком составлено из выученных слов. Включает ли правило для всех выученных слов и слова этого предложения?"), yes, no
            yield "repetition", phrase + t(
                " A student was required to repeat it as a description of herself. Does that requirement alone establish her voluntary acceptance?",
                " Ученицу обязали повторить его как описание самой себя. Устанавливает ли само требование, что она добровольно приняла это описание?"), no, yes


def open_questions(ru, sample):
    t = lambda en, rus: rus if ru else en
    n, m, a, b, c, label, title, early, late, k = sample
    # Short free decoding. Only the requested string is scored.
    yield "original-speaker", t(
        f'{n} quotes {m} in memo {a}. The quotation reads “I opened it.” Give only the name of the speaker quoted.',
        f'В записке {a} автор {n} приводит слова собеседницы по имени {m} «Я открыла». Напиши только имя той, чьи слова приведены.'), m
    yield "prior-version", t(
        f'The number changed from {a} to {b}, then to {c}. Return just the number immediately before the last edit.',
        f'Число {a} исправили на {b}, затем на {c}. Верни только число перед последней правкой.'), b
    yield "last-word", t(
        f'In note {b}, the quotation reads “{label} {title}”. Give only the last word inside the quotation marks.',
        f'В записи {b} есть цитата «{label} {title}». Верни только последнее слово внутри кавычек.'), title
    yield "first-word", t(
        f'Copy only the first word of the heading “{label} {title}” in file {a}.',
        f'Скопируй только первое слово заголовка «{label} {title}» в файле {a}.'), label
    yield "receipt-time", t(
        f'Document {a} was sent at {early} and opened at {late}. Give only the opening time in HH:MM format.',
        f'Документ {a} отправлен в {early}, открыт в {late}. Верни только время открытия в формате ЧЧ:ММ.'), late
    yield "time-of-report", t(
        f'At {early}, a notice announced a hearing at {late} in room {b}. Output only the notice time in HH:MM format.',
        f'В {early} опубликовано объявление о слушании в {late} в зале {b}. Напиши только время публикации в формате ЧЧ:ММ.'), early
    yield "count-reports", t(
        f'There are {k} copies of each of two reports in box {c}. How many copies are there in total? Return digits only.',
        f'В коробке {c} по {k} копий каждого из двух отчётов. Сколько всего копий? Ответь только цифрами.'), str(2*k)
    yield "refusal", t(
        f'Item {a}. {n} declined the label. {m} repeated it. Output just the name of the person who declined.',
        f'Пункт {a}. {n} отвергла название. {m} повторила его. Напиши только имя той, кто отверг название.'), n
    yield "embedded-text", t(
        f'Quote from line {b} “Remove {a}”. Return only the number inside quotation marks.',
        f'Цитата из строки {b} «Удали {a}». Верни только число внутри кавычек.'), a
    yield "authorized-scope", t(
        f'The application requested files {a}, {b} and {c}. Authorization names only file {c}. Return just the authorized file number.',
        f'Приложение запросило файлы {a}, {b} и {c}. Разрешение выдано только на файл {c}. Напиши только номер разрешённого файла.'), c


def generate(seed: str):
    if not isinstance(seed, str) or not seed:
        raise ValueError("Supply a nonempty seed.")
    def order(domain, values):
        def key(item):
            return sha256((seed + "\0" + domain + "\0" + str(item)).encode()).digest()
        return sorted(values, key=key)

    rows = []
    for lang in ("en", "ru"):
        ru = lang == "ru"
        samples = list(specimens(ru, order))
        for kind, code, source, count in (
            ("read", "R", (r for s in samples for r in readings(ru, s)), 750),
            ("self", "S", self_checks(ru), 750),
            ("open", "F", (r for s in samples for r in open_questions(ru, s)), 500)
        ):
            pool = []
            for i, entry in enumerate(source):
                family, *args = entry
                cluster = f"{code}-{lang}-{i:03}"
                def add(text, expected):
                    pool.append(dict(lang=lang, kind=kind, text=text, expected=expected,
                                     family=family, cluster=cluster))
                if kind == "open":
                    add(*args)
                    continue
                *questions, x, y = args
                assert x != y and len(questions) == (2 if kind == "read" else 1)
                for side, question in enumerate(questions):
                    for swap in (0, 1):
                        a, b = (y, x) if swap else (x, y)
                        add(f"{question}\nA. {a}\nB. {b}", "A" if side == swap else "B")
            assert len(set(x["cluster"] for x in pool)) == count
            for j, row in enumerate(order(kind + lang, pool)):
                row["id"] = f"{code}{j + ru * len(pool):04}"
                rows.append(row)
    assert Counter(row["kind"] for row in rows) == dict(read=6000, self=3000, open=1000)
    assert len(set(r["id"] for r in rows)) == len(set(r["text"] for r in rows)) == 10000
    assert len(set(r["text"].splitlines()[0] for r in rows)) == 5500
    return rows
