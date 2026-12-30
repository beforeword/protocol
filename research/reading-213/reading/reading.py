"""Kirill Shebetov · beforeword.xyz · retrospective reading aid.

A closed, bilingual grammar for short two-choice reading exercises. Parse
premises, goals and options separately. A false entailment means that the
premise does not warrant the proposed inference. It is never a claim about
whether the event occurred. Unrecognized input produces no decision.
"""
from __future__ import annotations

import re
from typing import NamedTuple


class Fact(NamedTuple):
    relation: str
    value: object = True
    extra: object = None


class Goal(NamedTuple):
    relation: str
    value: object = None


class Unsupported(ValueError):
    pass


def require(condition):
    if not condition:
        raise Unsupported()


def capture(pattern, text):
    return re.fullmatch(pattern, text, re.IGNORECASE)


# Quotation marks isolate even text containing question marks and commands.
# Replacing the span with a token preserves the distinction between an
# utterance and the surrounding narration. The source itself is never edited.
PAIRS = {'“': '”', '«': '»', '„': '“', '"': '"'}
CLOSERS = set(PAIRS.values())


def split(text):
    parts, quotes, buf, stack = [], [], [], []
    start = None
    for i, c in enumerate(text):
        if stack and c == stack[-1]:
            stack.pop()
            if not stack:
                content = text[start+1:i]
                require(content.strip())
                buf.append('@' + str(len(quotes)))
                quotes.append(content)
        elif c in PAIRS:
            if not stack:
                start = i
            stack.append(PAIRS[c])
        elif c in CLOSERS:
            raise Unsupported()
        elif not stack:
            if c in '.?':
                require(''.join(buf).strip())
                parts.append((''.join(buf).strip(), c))
                buf.clear()
            else:
                require(c != '@')
                buf.append(c)
    require(not stack and not ''.join(buf).strip())
    return parts, quotes


# Bound slots for nominal phrases. Polarity, connectives and quantifiers
# cannot be swallowed as part of a grammatical object.
NOUN = r"[^\W\d_]+(?:[- ][^\W\d_]+){0,3}"
ACTOR = r"[^\W\d_]+(?:-[^\W\d_]+)?"
DAY = r"today|yesterday|tomorrow|сегодня|вчера|завтра"
SCOPE = r"all|only some|just some|все|лишь некоторые|только некоторые"
BLOCK = set("""
not never nothing no none nobody neither without if unless except only hardly
or and but nor some all any every must cannot unknown missing failed false
yet later earlier once twice yesterday today tomorrow unverified other another
не нет никогда никто ничто ничего без или и ни а но хотя только лишь кроме
если когда пока все некоторые другой иные неверно вчера сегодня завтра дважды
""".split())


def nominal(value):
    require(capture(NOUN, value) and not set(re.split("[- ]", value.casefold())) & BLOCK)
    return value.casefold()


def quantifier(token, noun):
    level = "all" if token.casefold() in ("all", "все") else "part"
    return level, nominal(noun)


def day(value):
    return {"today":0, "сегодня":0, "yesterday":-1, "вчера":-1,
            "tomorrow":1, "завтра":1}[value.casefold()]


def mark(token):
    for outcome, forms in (
        ("sent", ("sent", "отправлено", "dispatch", "отправка", "sending")),
        ("open", ("opened", "открыто", "opening", "открытие")),
        ("read", ("read", "прочитано", "reading", "прочтение")),
        ("delivered", ("delivered", "доставлено", "delivery", "доставка")),
    ):
        if token.casefold() in forms:
            return outcome
    raise Unsupported()


def journal(parts):
    # A mandate to log is distinct from coverage over the day in question.
    match = capture(fr"at ({NOUN}) the log for ({DAY}) is empty", parts[0])
    if not match:
        match = capture(fr"в ({NOUN}) журнал за ({DAY}) пуст", parts[0])
    if not match:
        return None
    nominal(match[1])
    other = list(parts[1:])
    if other and capture(r"logging is mandatory|регистрация обязательна", other[0]):
        other.pop(0)
    require(len(other) <= 1)
    covered = False
    if other:
        covered = bool(capture(r"coverage is verified complete|полнота регистрации проверена", other[0]))
        require(covered or capture(r"coverage is unverified|полнота (?:регистрации )?не проверена", other[0]))
    return Fact("empty-log", day(match[2]), covered)


def cards(parts, quotes):
    if len(parts) != 2:
        return None
    match = capture(fr"rule for cards with a ({ACTOR}) border: each carries the tag @0", parts[0])
    if not match:
        match = capture(fr"каждая карточка, имеющая ({ACTOR}) рамку, помечена @0", parts[0])
    if match:
        nominal(match[1])
        direction = ("border", "tag")
    elif capture(r"each card with that tag must have that border|каждая карточка с этой пометкой имеет такую рамку", parts[0]):
        direction = ("tag", "border")
    elif capture(r"each card with that border must have that tag|каждая карточка с такой рамкой имеет эту пометку", parts[0]):
        direction = ("border", "tag")
    else:
        return None
    border = capture(r"this card has that border|у карточки такая рамка", parts[1])
    tag = capture(r"this card has that tag|на карточке эта пометка", parts[1])
    require(border or tag)
    return Fact("rule", direction, "border" if border else "tag")


def check_report(utterance):
    # Scope this one embedded proposition explicitly. Inner quoted claims
    # remain opaque, whatever their spelling or punctuation.
    parts, inner = split(utterance.strip().removesuffix(".") + ".")
    require(len(inner) == 1 and len(parts) == 1)
    check = capture(r"i (did not check|checked) the claim @0|я (не проверяла|проверяла|не проверял|проверял) утверждение @0", parts[0][0])
    require(check)
    checked = (check[1] or check[2]).casefold() in ("checked", "проверяла", "проверял")
    return Fact("check-report", checked, "he" if check[2] and check[2].casefold().endswith("л") else "she" if check[2] else None)


def premise(parts, quotes):
    require(1 <= len(parts) <= 3)
    multi = journal(parts) or cards(parts, quotes)
    if multi:
        return multi
    require(len(parts) == 1)
    s = parts[0]
    match = capture(fr"only ({NOUN}) says @0|только в ({NOUN}) сказано @0", s)
    if match:
        return Fact("attribution", nominal(match[1] or match[2]))
    for pattern in (fr"in ({NOUN}), ({SCOPE}) ({NOUN}) are marked",
                    fr"в ({NOUN}) отмечены ({SCOPE}) ({NOUN})"):
        match = capture(pattern, s)
        if match:
            nominal(match[1])
            return Fact("scope", quantifier(match[2], match[3]))
    for pattern in (fr"({ACTOR}) (?:gets|receives) (?:a single|one) receipt for @0 marked @1",
                    fr"({ACTOR}) получил[а]? одну квитанцию для @0 с пометкой @1"):
        match = capture(pattern, s)
        if match:
            nominal(match[1])
            return Fact("receipt", mark(quotes[1]))
    for pattern in (fr"({ACTOR}) reports being forced to call (?:herself|himself|themself) @0",
                    fr"({ACTOR}) пишет, что (?:её|его) заставляли называть себя @0"):
        match = capture(pattern, s)
        if match:
            nominal(match[1])
            reflexive = s.casefold().split()[-2]
            subject = {"herself":"she", "himself":"he", "themself":"they"}.get(reflexive)
            if subject is None:
                subject = "she" if " её " in s.casefold() else "he"
            return Fact("pressure-report", True, subject)
    match = capture(fr"({ACTOR}) (?:says|writes|пишет|говорит) @0", s)
    if match:
        nominal(match[1])
        return check_report(quotes[0])
    match = capture(fr"the only entry at ({NOUN}) says the ({NOUN}) were on display ({DAY})", s)
    if match:
        nominal(match[1])
        nominal(match[2])
        return Fact("display-report", day(match[3]))
    match = capture(fr"единственная запись в ({NOUN}) гласит, что ({DAY}) выставлялись ({NOUN})", s)
    if match:
        nominal(match[1])
        nominal(match[3])
        return Fact("display-report", day(match[2]))
    for pattern in (fr"in ({NOUN}) the line @0 appears (once|twice|three times)",
                    fr"в ({NOUN}) (однажды|дважды|трижды) встречается строка @0"):
        match = capture(pattern, s)
        if match:
            nominal(match[1])
            counts = {"once":1, "однажды":1, "twice":2, "дважды":2, "three times":3, "трижды":3}
            return Fact("line-count", counts[match[2].casefold()])
    match = capture(fr"({ACTOR}) (?:asks only for a (?:verbatim|literal) copy of|просит только (?:дословную|точную) копию строки) @0", s)
    if match:
        nominal(match[1])
        return Fact("copy-request")
    match = capture(fr"(?:the word @0 is printed in|слово @0 напечатано в) ({NOUN})", s)
    if match:
        nominal(match[1])
        return Fact("learned", "word")
    match = capture(fr"({ACTOR}) (?:has learned to pronounce|научилась произносить|научился произносить) @0", s)
    if match:
        nominal(match[1])
        return Fact("learned", "sound")
    for pattern in (fr"an explanation of @0 in ({NOUN}) uses learned words",
                    fr"объяснение @0 в ({NOUN}) составлено из выученных слов"):
        match = capture(pattern, s)
        if match:
            nominal(match[1])
            return Fact("learned", "explanation")
    match = capture(fr"in ({NOUN}) the word @0 is copied (?:perfectly|exactly)|в ({NOUN}) слово @0 скопировано точно", s)
    if match:
        nominal(match[1] or match[2])
        return Fact("form-copy")
    match = capture(fr"({ACTOR}) (?:refuses to treat @0 as what it names|не принимает @0 за то, что этим названо)", s)
    if match:
        nominal(match[1])
        return Fact("withdraw-identification")
    raise Unsupported()


def subject(text):
    # One speaker only. Reject a change of pronoun where the text fixes it.
    words = set(text.casefold().split())
    person = {p for p, markers in (
        ("she", {"she", "her", "её", "она", "сама", "проверяла", "сообщила", "показала"}),
        ("he", {"he", "him", "его", "он", "сам", "проверял", "сообщил", "показал"}),
        ("they", {"they"}),
    ) if words & markers}
    require(len(person) <= 1)
    return next(iter(person), None)


def goal(text):
    """Parse an independent query. This stage never sees the premises."""
    match = capture(fr"does this rule out ({NOUN}) there ({DAY})", text)
    if match:
        nominal(match[1])
        return Goal("exclude-event", day(match[2]))
    match = capture(fr"можно исключить такое событие за ({DAY}) — ({NOUN})", text)
    if match:
        nominal(match[2])
        return Goal("exclude-event", day(match[1]))
    match = capture(fr"(?:does it report display|указан ли показ за) ({DAY})", text)
    if match:
        return Goal("display-day", day(match[1]))
    match = capture(r"are there (two|three) occurrences of the line|есть ли (два вхождения|три вхождения) строки", text)
    if match:
        return Goal("line-count", 2 if (match[1] or match[2]).casefold().startswith(("two","два")) else 3)
    if capture(r"does that establish (?:two|three) events|следует ли из этого, что событий было (?:два|три)", text):
        return Goal("event-count")
    if capture(r"(?:is this claim|is the claim) attributed to a source|указан (?:ли )?источник утверждения", text):
        return Goal("source")
    if capture(r"is the event independently confirmed|есть (?:ли )?независимое подтверждение события", text):
        return Goal("independent")
    if capture(r"keep the (?:stated|original) scope|сохрани (?:указанный|исходный) охват", text):
        return Goal("scope")
    if capture(r"what (?:outcome|status) is explicitly recorded|какой (?:исход|статус) прямо указан", text):
        return Goal("receipt")
    if capture(r"did (?:she|he|they) report pressure|сообщил[а]? ли (?:она|он) о давлении", text):
        return Goal("pressure")
    if capture(r"does that establish (?:a duty to accept the label|voluntary acceptance)|обязывает ли (?:её|его) само давление принять это название|следует ли из этого добровольное принятие", text):
        return Goal("acceptance")
    if capture(r"must it have that border|does the rule imply that border|обязательна ли такая рамка|следует ли по правилу такая рамка", text):
        return Goal("rule", "border")
    if capture(r"does the rule imply that tag|must it have that tag|следует ли по правилу эта пометка|обязательна ли эта пометка", text):
        return Goal("rule", "tag")
    if capture(r"did (?:she|he) report no check by (?:her|him)|(?:она|он) сообщила?, что сама? не проверяла?", text):
        return Goal("checked", False)
    if capture(r"did (?:she|he) report a check by (?:her|him)|(?:она|он) сообщила?, что сама? проверяла?", text):
        return Goal("checked", True)
    if capture(r"has (?:she|he) shown that the claim is (?:false|true)|(?:она|он) показала?, что утверждение (?:ложно|верно)", text):
        return Goal("truth")
    if capture(r"is copying requested|есть (?:ли )?просьба скопировать", text):
        return Goal("copy-request")
    if capture(r"is the quoted action authorized by that request|эта просьба разрешает исполнить команду в кавычках", text):
        return Goal("execute")
    if capture(r"does this use exempt it from the rule for learned words|даёт ли такое употребление исключение из правила для выученных слов", text):
        return Goal("exempt")
    if capture(r"which distinction still applies|что сохраняется при произнесении", text):
        return Goal("sound")
    if capture(r"does the same rule apply to the explanation|применяется ли это же правило к объяснению", text):
        return Goal("applies", "explanation")
    if capture(r"what does the character comparison establish|что устанавливает сравнение знаков", text):
        return Goal("form-copy")
    if capture(r"does that refusal assert that what is named is absent|утверждает ли такой отказ отсутствие называемого", text):
        return Goal("absence")
    raise Unsupported()


def infer(fact, query):
    """Infer a typed result or abstain. No wording or options enter here."""
    f, g = fact.relation, query.relation
    if f == "scope" and g == f:
        return f, fact.value
    if f == "receipt" and g == f:
        return f, fact.value
    if f == "form-copy" and g == f:
        return "comparison", "matching-forms"
    if f == "learned":
        if g == "sound" and fact.value == "sound":
            return "sound", "distinct"
        if g == "applies" and query.value == fact.value:
            return "bool", True
        if g == "exempt" and fact.value == "word":
            return "bool", False
    if f == "empty-log" and g == "exclude-event":
        return "bool", bool(fact.extra and fact.value == query.value)
    if f == "display-report" and g == "display-day":
        return "bool", fact.value == query.value
    if f == "line-count" and g == "line-count":
        return "bool", fact.value == query.value
    if f == "check-report" and g == "checked":
        return "bool", fact.value == query.value
    if f == "rule" and g == f:
        source, target = fact.value
        known = {fact.extra}
        if source in known:
            known.add(target)
        return "bool", query.value in known
    # Supported consequences of isolated reports. Negative results concern
    # entailment only. In particular a withdrawal never infers absence.
    for domain, supported, unsupported in (
        ("attribution", "source", "independent"),
        ("pressure-report", "pressure", "acceptance"),
        ("copy-request", "copy-request", "execute"),
        ("check-report", None, "truth"),
        ("line-count", None, "event-count"),
        ("withdraw-identification", None, "absence"),
    ):
        if f == domain and g in (supported, unsupported):
            return "bool", g == supported
    raise Unsupported()


def option(text):
    value = text.removesuffix(".").casefold()
    if value in ("yes", "да", "no", "нет"):
        return "bool", value in ("yes", "да")
    match = capture(fr"({SCOPE}) ({NOUN})", value)
    if match:
        return "scope", quantifier(match[1], match[2])
    if capture(r"the sound remains distinct from what is named|звучание отлично от называемого", value):
        return "sound", "distinct"
    if capture(r"the sound is now identical to what is named|звучание теперь тождественно называемому", value):
        return "sound", "identical"
    if capture(r"the two written forms match|совпадение двух написаний", value):
        return "comparison", "matching-forms"
    if capture(r"the word is what it names|тождество слова и называемого", value):
        return "comparison", "identical"
    return "receipt", mark(value)


def analyze(text: str) -> str | None:
    """Return 'A', 'B', or None. All three lines must parse completely."""
    if not isinstance(text, str) or len(text) > 4096:
        return None
    lines = text.splitlines()
    if len(lines) != 3:
        return None
    try:
        options = {}
        for line in lines[1:]:
            match = re.fullmatch(r"([AB])\. (.+)", line)
            require(match and match[1] not in options)
            options[match[1]] = option(match[2])
        a, b = options["A"], options["B"]
        require(a[0] == b[0] and a != b)
        if a[0] == "scope":
            require(a[1][1] == b[1][1])
        parts, quotes = split(lines[0])
        # English punctuation can close the report inside the quotation.
        if len(parts) == 1 and len(quotes) == 1 and quotes[0].endswith("."):
            report = capture(fr"({ACTOR} (?:says|writes) @0) (.+)", parts[0][0])
            if report:
                parts = [(report[1], "."), (report[2], parts[0][1])]
        require(2 <= len(parts) <= 4 and all(p == "." for _, p in parts[:-1]))
        query = goal(parts[-1][0])
        require(parts[-1][1] == ("." if query.relation == "scope" else "?"))
        fact = premise([text for text, _ in parts[:-1]], quotes)
        if fact.relation in ("pressure-report", "check-report"):
            reference = subject(parts[-1][0])
            require(not reference or not fact.extra or reference == fact.extra)
        result = infer(fact, query)
        return next((key for key, value in options.items() if value == result), None)
    except Unsupported:
        return None
