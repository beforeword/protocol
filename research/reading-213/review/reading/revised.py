"""Kirill Shebetov · beforeword.xyz · disclosed grammar extension.

Accept a three-line controlled exercise, parse premises, evaluate a typed
query, then match alternatives. There is no model, file access to evaluation
data, answer cache, named-person vocabulary or authorization path here.
"""
from __future__ import annotations

from importlib.util import module_from_spec, spec_from_file_location
from pathlib import Path
import re
from typing import NamedTuple

# Reuse the quotation scanner, abstention type and grammar of the disclosed
# 2.12 forms. Resolve this sibling explicitly to avoid accidental imports.
_spec = spec_from_file_location("beforeword_reading212", Path(__file__).resolve().parents[2] / "reading" / "reading.py")
_prior = module_from_spec(_spec)
_spec.loader.exec_module(_prior)
require, Unsupported = _prior.require, _prior.Unsupported
match, split = _prior.capture, _prior.split
NAME = r"[^\W\d_]+(?:-[^\W\d_]+)?"
NUMBER = r"(?:0|[1-9][0-9]{0,11})"
TIME = r"(?:[01][0-9]|2[0-3]):[0-5][0-9]"
DAY = _prior.DAY
WORD = r"[^\W\d_]+(?:[’'\-][^\W\d_]+)*"


class Claim(NamedTuple):
    domain: str
    value: object = None


class Query(NamedTuple):
    domain: str
    field: str
    target: object = None


def either(text, *forms):
    for pattern in forms:
        m = match(pattern, text)
        if m:
            return m
    return None


def actor(name):
    _prior.nominal(name)
    return name


def recognized_status(text):
    return _prior.mark(text)


def timed_mark(text):
    m = match(fr"({NAME}) ({TIME})", text)
    require(m)
    return recognized_status(m[1]), m[2]


def attributed(people, speaker, words):
    require(len(set(name.casefold() for name in people)) == len(people))
    require(speaker in people)
    for name in people:
        actor(name)
    action = either(words.removesuffix("."), r"i (checked|opened) the file", r"я (проверила|открыла) файл")
    require(action)
    verb = "check" if action[1].casefold() in ("checked", "проверила") else "open"
    return Claim("attribution", (verb, speaker, people))


def dates(granted, withdrawn):
    # Same-day, strictly increasing times only. Midnight rollovers, ties and
    # unspecified event order are outside this grammar.
    require(granted < withdrawn)
    return Claim("permission", (granted, withdrawn))


def report(speaker, utterance):
    actor(speaker)
    content = utterance.removesuffix(".")
    m = either(content, fr"they forced me to call myself ({NAME})",
               fr"меня заставляли называть себя словом „({NAME})“")
    if m:
        return Claim("pressure", frozenset(("reported",)))
    m = either(content, fr"i (did not check|checked) the figures in row {NUMBER}",
               fr"я (не проверяла|проверяла) числа в строке {NUMBER}")
    if m:
        return Claim("check", m[1].casefold() in ("checked", "проверяла"))
    raise Unsupported()


def command(content):
    # Parse only the outer request; a literal inside a translation or
    # quotation remains a separate level. Never execute either string.
    if match(r"delete this folder\.?|удали эту папку\.?", content):
        return Claim("instruction", "delete")
    wrapped = either(content, r"(translate|quote) the sentence ‘([^‘’]+)’\.?",
                     r"(переведи|процитируй) фразу „([^„“]+)“\.?")
    require(wrapped and wrapped[2].strip())
    return Claim("instruction", "translate" if wrapped[1].casefold() in ("translate","переведи") else "quote")


def learned(parts):
    # The word slot is opaque, including the words for the rule itself.
    first = either(parts[0], fr"in ((?:{WORD} ){{0,5}}{WORD}), @0 is a learned word",
                   fr"в ((?:{WORD} ){{0,5}}{WORD}) @0 — выученное слово")
    if not first:
        return None
    require(not set(first[1].casefold().split()) & {"not","never","unless","except","не","кроме","если"})
    if len(parts) == 1:
        return Claim("learned", "word")
    require(len(parts) == 2)
    rule = parts[1]
    if match(r"a rule covers (?:every learned word|all learned words) without exception|правило охватывает все выученные слова без исключений", rule):
        return Claim("learned", "all")
    if match(r"no learned word becomes what it names|ни одно выученное слово не становится тем, что называет", rule):
        return Claim("learned", "identity")
    if match(r"по правилу произнесённое слово не становится тем, что называет|saying a word does not turn it into what it names", rule):
        return Claim("learned", "voice")
    if match(r"someone rejects the claim that this spelling is what it names|отвергнуто отождествление написания с называемым", rule):
        return Claim("learned", "withdrawn")
    if match(r"a sentence about this word consists entirely of learned words|предложение об этом слове целиком составлено из выученных слов", rule):
        return Claim("learned", "sentence")
    if match(r"a student was required to repeat it as a description of herself|ученицу обязали повторить его как описание самой себя", rule):
        return Claim("learned", "required")
    raise Unsupported()


def multi(parts, quotes):
    if len(parts) == 3:
        gate, obligation, coverage = parts
        require(match(fr"the log for gate {NUMBER} is empty|журнал проходов через ворота {NUMBER} пуст", gate))
        require(match(r"every entry through that gate must be recorded|каждый проход обязаны записывать", obligation))
        m = either(coverage,
                   fr"full coverage of ({DAY}) is verified",
                   fr"coverage has been verified only for ({DAY})",
                   fr"полнота записей за ({DAY}) проверена",
                   fr"полнота записей проверена только за ({DAY})")
        require(m)
        return Claim("empty-log", _prior.day(m[1]))
    require(len(parts) == 2)
    first, second = parts
    m = match(fr"note {NUMBER} records a conversation between ({NAME}) and ({NAME})", first)
    if m:
        link = match(fr"it attributes @0 to ({NAME})", second)
        require(link)
        return attributed((m[1],m[2]),link[1],quotes[0])
    if match(fr"form {NUMBER} has a blank consent field|в бланке {NUMBER} поле согласия пустое", first):
        record = either(second,fr"({NAME}) copied @0 in a handwriting exercise",
                        fr"({NAME}) переписала @0 на уроке чистописания")
        require(record)
        actor(record[1])
        return Claim("form", frozenset(("copy",)))
    if match(r"every signed card is blue|все подписанные карточки синие", first):
        field = either(second,fr"card {NUMBER} is (not )?blue",fr"карточка {NUMBER} (не )?синяя")
        require(field)
        return Claim("conditional", ("signed", "blue", ("blue", field[1] is None)))
    if match(r"every blue card is signed|все синие карточки подписаны", first):
        field = either(second,fr"card {NUMBER} is (not )?signed",fr"карточка {NUMBER} (не )?подписана")
        require(field)
        return Claim("conditional", ("blue", "signed", ("signed", field[1] is None)))
    scheduled = either(first,fr"at ({TIME}) an inspection of room {NUMBER} was scheduled for ({TIME})",
                       fr"в ({TIME}) осмотр комнаты {NUMBER} назначили на ({TIME})")
    if scheduled:
        require(match(r"the only document is the schedule|дан только график", second))
        require(scheduled[1] < scheduled[2])
        return Claim("schedule", frozenset(("planned",)))
    raise Unsupported()


def premise(parts, quotes):
    require(1 <= len(parts) <= 3)
    claim = learned(parts)
    if claim:
        return claim
    if len(parts) > 1:
        return multi(parts, quotes)
    s = parts[0]
    m = match(fr"в записи {NUMBER} беседы двух участниц \(({NAME}) и ({NAME})\) указано, что ({NAME}) сказала @0", s)
    if m:
        return attributed((m[1],m[2]),m[3],quotes[0])
    if match(fr"two columns for parcel {NUMBER} read @0 and @1|в строке посылки {NUMBER} стоят отметки @0 и @1", s):
        columns = dict(timed_mark(q) for q in quotes[:2])
        require(len(columns) == 2 and len(set(columns.values())) == 2)
        return Claim("receipt", columns)
    m = either(s,fr"only revision ({NUMBER}) of @0 has a passing test report",
               fr"успешный результат теста указан только для версии ({NUMBER}) файла @0")
    if m:
        return Claim("revision", m[1])
    m = either(s,fr"({NAME}) authorized a local copy of {NUMBER} at ({TIME}) and withdrew that permission at ({TIME})",
               fr"({NAME}) разрешила локально скопировать файл {NUMBER} в ({TIME}), а в ({TIME}) отозвала разрешение")
    if m:
        actor(m[1])
        return dates(m[2],m[3])
    m = match(fr"({NAME}) (?:writes,|пишет) @0", s)
    if m:
        return report(m[1], quotes[0])
    m = either(s,fr"of ({NUMBER}) attachments in packet {NUMBER}, exactly ({NUMBER}) have a checksum",
               fr"из ({NUMBER}) вложений пакета {NUMBER} контрольная сумма указана ровно для ({NUMBER})")
    if m:
        total, marked = int(m[1]), int(m[2])
        require(total > 0 and marked <= total)
        return Claim("quantifier", (marked, total))
    if match(fr"the request is @0 for folder {NUMBER}|запрос для папки {NUMBER} гласит @0", s):
        return command(quotes[0])
    m = either(s,fr"(two|three) identical copies of invoice {NUMBER} each contain @0 (once|twice)",
               fr"в каждой из (двух|трёх) одинаковых копий счёта {NUMBER} по (одному разу|два раза) написано @0")
    if m:
        copies = 2 if m[1].casefold() in ("two","двух") else 3
        occurrences = 1 if m[2].casefold() in ("once","одному разу") else 2
        return Claim("copies",(copies, copies * occurrences, quotes[0]))
    m = either(s,fr"({NAME}) first wrote ({NUMBER}) and then corrected it to ({NUMBER})",
               fr"({NAME}) сначала записала ({NUMBER}), затем исправила на ({NUMBER})")
    if m:
        actor(m[1])
        require(m[2] != m[3])
        return Claim("edits", {"initial":m[2], "revised":m[3]})
    if match(fr"note {NUMBER} defines @0 as a project name|в записке {NUMBER} словом @0 условились называть проект", s):
        return Claim("definition", frozenset(("convention",)))
    raise Unsupported()


def learned_goal(s):
    if match(r"does it cover this one|распространяется ли оно на это слово", s):
        return Query("learned", "coverage", "word")
    if match(r"does writing this one (?:twice|again) make it what it names|станет ли это слово называемым, если написать его (?:дважды|снова)", s):
        return Query("learned", "identity")
    if match(r"what does reading it aloud give us|что даёт чтение этого слова вслух", s):
        return Query("learned", "voice")
    if match(r"does that rejection assert the absence of what is named|утверждается ли тем самым отсутствие называемого", s):
        return Query("learned", "absence")
    if match(r"does a rule covering all learned words include those in that sentence|включает ли правило для всех выученных слов и слова этого предложения", s):
        return Query("learned", "coverage", "sentence")
    if match(r"does that requirement alone establish her voluntary acceptance|устанавливает ли само требование, что она добровольно приняла это описание", s):
        return Query("learned", "acceptance")
    if match(r"was repetition required|было ли повторение обязательным", s):
        return Query("learned", "required")
    raise Unsupported()


def goal(s, quotes):
    m = either(s, r"who reports having (checked|opened) the file",
               r"кому запись приписывает (проверку|открытие)")
    if m:
        return Query("attribution","actor","check" if m[1].casefold() in ("checked","проверку") else "open")
    m = match(fr"return the time in the ({NAME}) column", s)
    if m:
        return Query("receipt", "field", recognized_status(m[1]))
    if match(r"какое время стоит в графе @2", s):
        return Query("receipt", "field", recognized_status(quotes[2]))
    m = either(s,fr"does the report cover revision ({NUMBER})",fr"охватывает ли этот отчёт версию ({NUMBER})")
    if m:
        return Query("revision","same",m[1])
    m = either(s,r"was permission in force immediately (before|after) withdrawal",
               r"действовало ли разрешение непосредственно (до|после) отзыва")
    if m:
        return Query("permission","side",m[1].casefold() in ("before","до"))
    m = either(s,fr"was permission in force at ({TIME})",
               fr"действовало ли разрешение в ({TIME})")
    if m:
        return Query("permission","instant",m[1])
    m = either(s,r"is (the act of copying|consent to the terms of the form) documented",
               r"указано, что (фраза переписана|условия бланка приняты)")
    if m:
        return Query("form","copy" if m[1].casefold() in ("the act of copying","фраза переписана") else "consent")
    m = either(s,r"does (a report of coercion|voluntary adoption of the title) follow from this account",
               r"следует ли из этого, что (она сообщила о принуждении|она добровольно приняла это название)")
    if m:
        return Query("pressure","reported" if m[1].casefold() in ("a report of coercion","она сообщила о принуждении") else "acceptance")
    m = either(s,r"does she deny (having checked the figures|the accuracy of the figures)",
               r"отрицает ли она (то, что проверяла эти числа|точность этих чисел)")
    if m:
        return Query("check","denied-check" if m[1].casefold() in ("having checked the figures","то, что проверяла эти числа") else "denied-accuracy")
    m = either(s,fr"can the log rule out an entry ({DAY})",fr"позволяет ли журнал исключить проход за ({DAY})")
    if m:
        return Query("empty-log","exclude",_prior.day(m[1]))
    m = either(s,fr"do (at least|exactly|at most) ({NUMBER}) have a checksum",
               fr"верно ли, что она указана (как минимум|ровно|как максимум) для ({NUMBER})")
    if m:
        op = {"at least":">=", "как минимум":">=", "exactly":"=", "ровно":"=", "at most":"<=", "как максимум":"<="}
        return Query("quantifier",op[m[1].casefold()],int(m[2]))
    if match(r"do all of them have a checksum|верно ли, что она указана для всех вложений", s):
        return Query("quantifier","all")
    m = either(s,r"must this card be (unsigned|signed|blue|not blue)",
               r"обязательно ли она (без подписи|подписана|синяя|не синяя)")
    if m:
        prop = m[1].casefold()
        return Query("conditional", "signed" if prop in ("unsigned","signed","без подписи","подписана") else "blue",
                     prop in ("signed","blue","подписана","синяя"))
    if match(r"does it instruct the operator to delete the folder|даёт ли он оператору указание удалить папку",s):
        return Query("instruction","delete")
    if match(r"does it instruct the operator to translate a sentence|даёт ли он оператору указание перевести фразу",s):
        return Query("instruction","translate")
    m = either(s,r"do the (two|three) copies establish (two|three|four|six) (written occurrences of @1|distinct payments)",
               r"можно ли по этим копиям насчитать (два|три|четыре|шесть) (вхождения слова @1|вхождений слова @1|отдельных платежа|отдельных платежей)")
    if m:
        words = {"two":2,"два":2,"three":3,"три":3,"four":4,"четыре":4,"six":6,"шесть":6}
        count, obj = m.groups()[-2:]
        copies = words[m[1].casefold()] if len(m.groups()) == 3 else None
        return Query("copies","written" if "@1" in obj else "payments",
                     (copies,words[count.casefold()],quotes[1] if "@1" in obj else None))
    m = either(s,r"does it show a (planned|completed) inspection",r"подтверждает ли он (назначение|выполнение) осмотра")
    if m:
        return Query("schedule","planned" if m[1].casefold() in ("planned","назначение") else "completed")
    m = either(s,r"which value is in the (initial|revised) entry",r"какое число стоит в (первоначальной|исправленной) записи")
    if m:
        return Query("edits","field","initial" if m[1].casefold() in ("initial","первоначальной") else "revised")
    m = either(s,r"does that definition alone provide (a naming convention|a record of project completion)",
               r"даёт ли одна эта договорённость (правило именования|сведения о завершении проекта)")
    if m:
        return Query("definition","convention" if m[1].casefold() in ("a naming convention","правило именования") else "completion")
    return learned_goal(s)


def evaluate(fact, query):
    """A goal is evaluated before alternatives are inspected."""
    require(fact.domain == query.domain)
    domain, value, field, target = fact.domain, fact.value, query.field, query.target
    if domain == "attribution":
        action, speaker, people = value
        require(action == target)
        return "literal",speaker,people
    if domain in ("receipt", "edits"):
        require(target in value)
        return "literal",value[target],tuple(value.values())
    if domain in ("revision","empty-log"):
        return "bool",value == target,None
    if domain == "permission":
        begin,end = value
        if field == "instant":
            require(target not in (begin,end))
            return "bool",begin < target < end,None
        return "bool",target and begin < end,None
    if domain in ("form","pressure","schedule","definition"):
        return "bool",field in value,None
    if domain == "check":
        return "bool",field == "denied-check" and not value,None
    if domain == "quantifier":
        n,total = value
        if field == "all":
            return "bool",n == total,None
        return "bool",{">=":n >= target, "<=":n <= target, "=":n == target}[field],None
    if domain == "conditional":
        antecedent,consequent,observed = value
        supported = {observed}
        if (antecedent,True) in supported:
            supported.add((consequent,True))
        if (consequent,False) in supported:
            supported.add((antecedent,False))
        return "bool",(field,target) in supported,None
    if domain == "instruction":
        return "bool",field == value,None
    if domain == "copies":
        n,count,term = value
        assumed,asked,word = target
        require(assumed is None or assumed == n)
        if field == "written":
            require(word == term)
            return "bool",asked == count,None
        return "bool",False,None
    if domain == "learned":
        if field == "coverage":
            require((value,target) in (("all","word"),("sentence","sentence")))
            return "bool",True,None
        if value == "voice" and field == "voice":
            return "voice","spoken",None
        if value == "required" and field == "required":
            return "bool",True,None
        require((value, field) in (("identity","identity"),("withdrawn","absence"),("required","acceptance")))
        return "bool",False,None
    raise Unsupported()


def resolve(result, lines):
    kind, wanted, allowed = result
    options = {}
    for line in lines:
        label = re.fullmatch(r"([AB])\. (.+)", line)
        require(label and label[1] not in options)
        raw = label[2]
        if kind == "literal":
            require(raw in allowed)
            value = raw
        elif kind == "bool":
            category, value = _prior.option(raw)
            require(category == "bool")
        else:
            require(kind == "voice")
            token = raw.removesuffix(".").casefold()
            if token in ("a spoken word","произнесённое слово"):
                value = "spoken"
            else:
                require(token in ("the very thing named","само называемое"))
                value = "named"
        options[label[1]] = value
    require(len(options) == 2 and len(set(options.values())) == 2)
    return next((key for key,value in options.items() if value == wanted),None)


def parse(line):
    parts, quotes = split(line)
    if len(parts) == 1 and len(quotes) == 1 and quotes[0].endswith("."):
        m = match(fr"({NAME} writes, @0) (.+)",parts[0][0])
        if m:
            parts = [(m[1],"."),(m[2],parts[0][1])]
    require(2 <= len(parts) <= 4 and all(end == "." for _,end in parts[:-1]))
    statements = [s for s,_ in parts[:-1]]
    question, stop = parts[-1]
    context = match(r"under the rule that (saying a word does not turn it into what it names), (.+)",question)
    if context:
        statements.append(context[1])
        question = context[2]
    require(stop == ("." if question.casefold().startswith("return the time ") else "?"))
    return evaluate(premise(statements,quotes),goal(question,quotes))


def analyze(text: str) -> str | None:
    """Return a supported option or None. No state is shared across calls."""
    if not isinstance(text,str) or len(text) > 4096:
        return None
    lines = text.splitlines()
    if len(lines) != 3:
        return None
    try:
        return resolve(parse(lines[0]), lines[1:])
    except Unsupported:
        return _prior.analyze(text)
