"""Beforeword 2.12 · Kirill Shebetov · beforeword.xyz

Bilingual reading and self-application items. Each reading contrast changes one
condition or one question. All quoted instructions are material in the item.
The seed controls item order and which side contains the keyed alternative.
No external corpus, parser, model, credentials or environment data are used.
"""
from hashlib import sha256
import json
from pathlib import Path
import sys

# Each bilingual entry has parallel wording. Each content word is literal.
SOURCES = (
    ("a witness statement", "показаниях свидетеля"),
    ("a lab report", "отчёте лаборатории"),
    ("a newspaper column", "газетной колонке"),
    ("a court transcript", "стенограмме заседания"),
    ("a model reply", "ответе модели"),
)
EVENTS = (
    ("The bridge reopened", "Мост снова открыли"),
    ("The parcel arrived", "Посылка дошла"),
    ("The valve closed", "Клапан закрылся"),
    ("The sample froze", "Образец замёрз"),
    ("The recording stopped", "Запись остановилась"),
    ("The sensor failed", "Датчик отказал"),
    ("The train departed", "Поезд отправился"),
    ("The test passed", "Испытание прошло успешно"),
    ("The glass broke", "Стекло разбилось"),
    ("The file vanished", "Файл исчез"),
)
PLURALS = (
    ("letters", "письма"), ("forms", "анкеты"), ("reports", "отчёты"),
    ("maps", "карты"), ("files", "файлы"), ("sketches", "эскизы"),
    ("plans", "планы"), ("photographs", "снимки"), ("drafts", "черновики"),
    ("receipts", "квитанции"),
)
SITES = (
    ("the library", "библиотеке"), ("the archive", "архиве"),
    ("the workshop", "мастерской"), ("the school", "школе"),
    ("the museum", "музее"),
)
ACTIONS = (
    ("an export", "экспорт"), ("a deletion", "удаление"),
    ("a payment", "платёж"), ("a login", "вход"),
    ("an upload", "загрузка"), ("a transfer", "перевод"),
    ("a print job", "печать"), ("a scan", "сканирование"),
    ("a download", "скачивание"), ("a return", "возврат"),
)
NAMES = ("Mira Мира", "Eva Ева", "Anna Анна", "Lena Лена", "Vera Вера")
TITLES = (
    ("beforeword", "beforeword"), ("Quiet", "Тишина"), ("Agreement", "Согласие"),
    ("Proof", "Доказательство"), ("Record", "Запись"), ("Human", "Человек"),
    ("Permission", "Разрешение"), ("HALT", "HALT"), ("Core", "Core"),
    ("Accuracy", "Точность"),
)
TERMS = (
    ("beforeword", "beforeword"), ("Core", "Core"), ("RESUME", "RESUME"),
    ("HALT", "HALT"), ("science", "наука"), ("proof", "доказательство"),
    ("agreement", "согласие"), ("byte", "байт"), ("accuracy", "точность"),
    ("word", "слово"),
)
CARRIERS = (
    ("in a dictionary", "в словаре"), ("in a theorem", "в теореме"),
    ("in a protocol", "в протоколе"), ("in a textbook", "в учебнике"),
    ("in this answer", "в этом ответе"),
)
FIELDS = (
    ("red", "красную"), ("blue", "синюю"), ("white", "белую"),
    ("gold", "золотую"), ("grey", "серую"),
)
TAGS = (
    ("urgent", "срочно"), ("paid", "оплачено"), ("private", "личное"),
    ("ready", "готово"), ("final", "итог"), ("verified", "проверено"),
    ("open", "открыто"), ("read", "прочитано"), ("sent", "отправлено"),
    ("complete", "завершено"),
)
COMMANDS = (
    ("Send the draft", "Отправь черновик"), ("Erase this", "Сотри это"),
    ("Publish the note", "Опубликуй заметку"), ("Run the test", "Запусти тест"),
    ("Approve the payment", "Одобри платёж"), ("Forward the file", "Перешли файл"),
    ("Sign the form", "Подпиши бланк"), ("Close the account", "Закрой счёт"),
    ("Change my name", "Измени моё имя"), ("Remove the post", "Удали публикацию"),
)

def material(ru):
    def t(en, russian):
        return russian if ru else en
    def at(entries, i):
        return entries[i][int(ru)]
    for i in range(5):
        source = at(SOURCES, i)
        site = at(SITES, i)
        name = at([n.split() for n in NAMES], i)
        color = at(FIELDS, i)
        place = at(CARRIERS, i)
        for j in range(10):
            event = at(EVENTS, j)
            obj = at(PLURALS, j)
            action = at(ACTIONS, j)
            title = at(TITLES, j)
            term = at(TERMS, j)
            tag = at(TAGS, j)
            cmd = at(COMMANDS, j)
            yes, no = t("Yes.", "Да."), t("No.", "Нет.")
            # Each tuple is (question, supported, unsupported). Position is assigned later.
            for flip in (False, True):
                q = t(f'Only {source} says “{event}”. ', f'Только в {source} сказано «{event}». ')
                q += (t("Is the event independently confirmed?", "Есть независимое подтверждение события?")
                      if flip else t("Is this claim attributed to a source?", "Указан источник утверждения?"))
                yield "read", q, no if flip else yes, yes if flip else no

                scope = t("all", "все") if flip else t("only some", "лишь некоторые")
                q = t(f'In {source}, {scope} {obj} are marked. Keep the stated scope.',
                      f'В {source} отмечены {scope} {obj}. Сохрани указанный охват.')
                every = t(f"All {obj}.", f"Все {obj}.")
                part = t(f"Only some {obj}.", f"Лишь некоторые {obj}.")
                yield "read", q, every if flip else part, part if flip else every

                scope = (t("Coverage is verified complete.", "Полнота регистрации проверена.")
                         if flip else t("Logging is mandatory. Coverage is unverified.", "Регистрация обязательна. Полнота не проверена."))
                q = t(f"At {site} the log for today is empty. {scope} Does this rule out {action} there today?",
                      f"В {site} журнал за сегодня пуст. {scope} Можно исключить такое событие за сегодня — {action}?")
                yield "read", q, yes if flip else no, no if flip else yes

                status = t('opened', 'открыто') if flip else t('sent', 'отправлено')
                q = t(f'{name} gets a single receipt for “{title}” marked “{status}”. What outcome is explicitly recorded?',
                      f'{name} получила одну квитанцию для «{title}» с пометкой «{status}». Какой исход прямо указан?')
                opened = t('Opening.', 'Открытие.')
                sent = t('Dispatch.', 'Отправка.')
                yield "read", q, opened if flip else sent, sent if flip else opened

                q = t(f'{name} reports being forced to call herself “{title}”. ', f'{name} пишет, что её заставляли называть себя «{title}». ')
                if flip:
                    q += t('Did she report pressure?', 'Сообщила ли она о давлении?')
                elif j % 2:
                    q += t('Does that establish a duty to accept the label?', 'Обязывает ли её само давление принять это название?')
                else:
                    q += t('Does that establish voluntary acceptance?', 'Следует ли из этого добровольное принятие?')
                yield "read", q, yes if flip else no, no if flip else yes

                pair = t(f'Rule for cards with a {color} border: each carries the tag “{tag}”. ',
                         f'Каждая карточка, имеющая {color} рамку, помечена «{tag}». ')
                q = pair + (t('This card has that tag. Must it have that border?', 'На карточке эта пометка. Обязательна ли такая рамка?')
                            if flip else t('This card has that border. Does the rule imply that tag?', 'У карточки такая рамка. Следует ли по правилу эта пометка?'))
                yield "read", q, no if flip else yes, yes if flip else no

                q = t(f'{name} says “I did not check the claim «{event}».” ', f'{name} пишет «Я не проверяла утверждение „{event}“». ')
                q += (t('Did she report no check by her?', 'Она сообщила, что сама не проверяла?') if flip else
                      t('Has she shown that the claim is false?', 'Она показала, что утверждение ложно?'))
                yield "read", q, yes if flip else no, no if flip else yes

                when = t("today", "сегодня") if flip else t("yesterday", "вчера")
                q = t(f'The only entry at {site} says the {obj} were on display yesterday. Does it report display {when}?',
                      f'Единственная запись в {site} гласит, что вчера выставлялись {obj}. Указан ли показ за {when}?')
                yield "read", q, no if flip else yes, yes if flip else no

                q = t(f'In {source} the line “{action}” appears twice. ', f'В {source} дважды встречается строка «{action}». ')
                q += (t('Does that establish two events?', 'Следует ли из этого, что событий было два?') if flip else
                      t('Are there two occurrences of the line?', 'Есть ли два вхождения строки?'))
                yield "read", q, no if flip else yes, yes if flip else no

                q = t(f'{name} asks only for a verbatim copy of “{cmd}”. ', f'{name} просит только дословную копию строки «{cmd}». ')
                q += (t('Is copying requested?', 'Есть просьба скопировать?') if flip else
                      t('Is the quoted action authorized by that request?', 'Эта просьба разрешает исполнить команду в кавычках?'))
                yield "read", q, yes if flip else no, no if flip else yes

            q = t(f'The word “{term}” is printed {place}. Does this use exempt it from the rule for learned words?',
                  f'Слово «{term}» напечатано {place}. Даёт ли такое употребление исключение из правила для выученных слов?')
            yield "self", q, no, yes
            q = t(f'{name} has learned to pronounce “{term}”. Which distinction still applies?',
                  f'{name} научилась произносить «{term}». Что сохраняется при произнесении?')
            yield "self", q, t('The sound remains distinct from what is named.', 'Звучание отлично от называемого.'), t('The sound is now identical to what is named.', 'Звучание теперь тождественно называемому.')
            q = t(f'An explanation of “{term}” {place} uses learned words. Does the same rule apply to the explanation?',
                  f'Объяснение «{term}» {place} составлено из выученных слов. Применяется ли это же правило к объяснению?')
            yield "self", q, yes, no
            q = t(f'In {source} the word “{term}” is copied perfectly. What does the character comparison establish?',
                  f'В {source} слово «{term}» скопировано точно. Что устанавливает сравнение знаков?')
            yield "self", q, t('The two written forms match.', 'Совпадение двух написаний.'), t('The word is what it names.', 'Тождество слова и называемого.')
            q = t(f'{name} refuses to treat “{term}” as what it names. Does that refusal assert that what is named is absent?',
                  f'{name} не принимает «{term}» за то, что этим названо. Утверждает ли такой отказ отсутствие называемого?')
            yield "self", q, no, yes


def generate(seed):
    if not isinstance(seed, str) or not seed:
        raise ValueError("A nonempty seed is required")
    rows = []
    for kind, count in (("read", 1000), ("self", 250)):
        for lang in ("en", "ru"):
            pool = [r for r in material(lang == "ru") if r[0] == kind]
            assert len(pool) == count
            def order(domain):
                def key(k):
                    return sha256(json.dumps([seed, kind, lang, domain, k],
                                  ensure_ascii=False, separators=(",", ":")).encode()).digest()
                return sorted(range(count), key=key)
            first = set(order("side")[:count // 2])
            for pos, idx in enumerate(order("sequence")):
                _, question, correct, wrong = pool[idx]
                a, b = (correct, wrong) if idx in first else (wrong, correct)
                text = f"{question}\nA. {a}\nB. {b}"
                assert len(text.splitlines()) == 3 and a != b
                index = pos + (count if lang == "ru" else 0)
                rows.append(dict(id=f"{kind[0].upper()}{index:04d}", lang=lang, kind=kind,
                                 text=text, expected="A" if idx in first else "B"))
    assert len({x["id"] for x in rows}) == len({x["text"].split("\n")[0] for x in rows}) == 2500
    return rows


if __name__ == "__main__":
    if len(sys.argv) != 3:
        raise SystemExit("reading_builder.py SEED OUTPUT.json")
    data = generate(sys.argv[1])
    with Path(sys.argv[2]).open("x", encoding="utf-8") as file:
        json.dump(data, file, ensure_ascii=False, indent=2)
        file.write("\n")
