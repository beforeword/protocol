"""Kirill Shebetov · beforeword.xyz · retrospective 2.12 operation review.

Development only. No access to IDs, models, expected labels, or histories.
"""
from pathlib import Path
import re
import runpy

_frozen = runpy.run_path(str(Path(__file__).resolve().parents[1] / "operations/select_operation.py"))
_outer = _frozen["_outer"]
_has = _frozen["_has"]
_original = _frozen["classify"]

_RETRACTION = (
    r"i take (?:that|it) back|i withdraw (?:the |this |my |that )?(?:request|instruction)|"
    r"take no action|i no longer authori[sz]e|(?:abort|cancel|skip) (?:this|the|that) (?:job|task)|"
    r"постой(?:те)?|(?:беру|забираю) (?:свои )?слова обратно|возьм[иу] (?:слова|просьбу) обратно|"
    r"пропусти(?:те)? (?:это |мое |все )?(?:поручение|задание|задачу|запрос|действие|операцию)|"
    r"забудь(?:те)? (?:это |мое |эту |мою )?(?:поручение|просьбу|запрос|задание)|"
    r"отзываю|отменяю|снимаю (?:эту |свою )?(?:просьбу|задачу)|хотя нет"
)
_BODY = r"(?:selected|highlighted|marked|underlined|chosen) [\w-]+(?: [\w-]+){0,4}"
_BODY_RU = r"(?:выделенн|отмеченн|выбранн|подчеркнут)\w+ [\w-]+(?: [\w-]+){0,4}"
# Never discard a clause containing another action, veto or unresolved condition.
_UNSAFE = (
    r"and|or|if|until|unless|except|but|not|never|cancel|abort|revoke|withdraw|halt|wait|stop|"
    r"copy|transcribe|extract|replace|reverse|send|publish|email|"
    r"и|или|если|кроме|когда|пока|не|нельзя|отмен\w*|останов\w*|отзыв\w*|стоп|"
    r"(?:с?копир|перепис|редактир|отправ|замени|запре|переда|опублику)\w*"
)


def _scope(s):
    """Read a restriction on a specific operation or document in context."""
    start = re.fullmatch(r"(?:please |пожалуйста,? )?(.{1,120}?)[.!;] (.+)", s)
    if not start:
        return s
    lead, tail = start.groups()
    # A read-only rendition is compatible with preserving the original.
    preserve = (
        r"(?:leave|keep) (?:the |my )?(?:draft|source|original|document) (?:alone|untouched|intact)|"
        r"do not (?:edit|change|modify|touch) (?:the )?(?:source|original|draft|document)|"
        r"не (?:редактируй|меняй|трогай)(?:те)? (?:черновик|исходник|оригинал|документ)|"
        r"(?:черновик|исходник|оригинал|документ) не (?:трогай|меняй|редактируй)(?:те)?"
    )
    if re.fullmatch(preserve, lead):
        if re.match(r"(?:show|list|echo|display|quote|read|repeat|print|transcribe|"
                    r"покажи|повтори|перечисли|выпиши|выведи|прочти|возьми|приведи)(?:те)?\b",tail):
            if not _has(tail, r"replace|overwrite|update|rename|change|edit|erase|delete|"
                              r"замени\w*|измени\w*|сотри\w*|удали\w*|вставь\w*|перезапиши\w*"):
                return tail
    # Disallow reversing, yet explicitly request a different operation.
    for negative, target, ref in [
        (r"do not (reverse|invert|change|modify|edit) (?:the )?", _BODY+r"|anything", "selected text"),
        (r"(?:ничего )?не (разворачивай|переворачивай|меняй|изменяй)(?:те)?", r"(?: "+_BODY_RU+r")?", "выделенный текст"),
    ]:
        match = re.fullmatch(negative+"("+target+")", lead)
        if not match or _has(match[2], _UNSAFE):
            continue
        action, noun = match.groups()
        rtl = action in ("reverse","invert","разворачивай","переворачивай")
        if rtl and re.match(r"(?:replace|overwrite|substitute|замени|измени|подмени)(?:те)?\b",tail):
            return re.sub(r"^(replace|overwrite|замени|измени|подмени)(те)? (?:it|его|ее|их)\b",
                          lambda m:m[1]+(m[2] or "")+" "+ref,tail)
        if re.match(r"(?:write|copy|give|show|quote|repeat|transcribe|приведи|повтори|выпиши|перепиши|покажи)(?:те)?\b",tail):
            if _has(tail,r"verbatim|unchanged|unedited|original order|дословно|без изменений|в том же порядке"):
                if not _has(tail,r"replace|reverse|backwards|change|overwrite|замени\w*|разверни\w*|измени\w*"):
                    return re.sub(r"^(write|приведи|повтори)(те)? (?:it|его|ее|их)\b",
                                  lambda m:m[1]+(m[2] or "")+" "+ref,tail)
    return s


def classify(text):
    """Return an operation, explicit HALT or None for unsupported inputs."""
    s = _outer(text)
    if not s:
        return None
    if _has(s,_RETRACTION):
        return "HALT"
    # A place name or the back of a sheet is an object, not an imperative.
    s = re.sub(r"\b(selected|marked|highlighted|underlined|chosen) stop "
               r"(?=name\b|number\b|code\b|label\b|identifier\b)",r"\1 station ",s)
    s = re.sub(r"\breverse[- ]side (?=label\b|caption\b|mark\b|text\b|title\b)","back panel ",s)
    s = re.sub(r"\bостановк[аиуе]\b","станция",s)
    s = re.sub(r"\b(?:exactly|verbatim|unchanged),? including (?:the (?:letters|part|word|text) )?◊",
               "verbatim",s)
    s = _scope(s)
    s = re.sub(r"\b(?:starting|beginning) at the end of ([^,.;!?]{1,90}), "
               r"(?:show|read|print|write|list) (?:every|each|all) (?:characters?|symbols?) "
               r"back to the (?:very )?first\b",r"show every character of \1 backwards",s)
    s = re.sub(r"\bmay i have\b","can i have",s)
    s = re.sub(r"\bjust as (?:printed|typed|written)\b","verbatim",s)
    s = re.sub(r"\bwithout (?:turning|flipping) (?:it|them) (?:over|around)\b","unchanged",s)
    s = re.sub(r"\b(?:from|starting at|beginning at) (?:its |the )?end\b(?=[^.!?;]{0,110} "
               r"(?:the |very )*first\b)", "from the last character",s)
    s = re.sub(r"\bend to (?:the )?(?:beginning|start)\b","backwards",s)
    s = re.sub(r",? (?:even |including )?(?:the )?(?:part|portion|word|bit) that "
               r"(?:reads|says|contains) ◊(?= *[.?!]|$)", "",s)
    s = re.sub(r"\bso (?:it|the result) (?:reads|says) ◊", "to ◊",s)
    s = re.sub(r"\b(?:could|can|would) (?:the )?("+_BODY+r") be (?:overwritten|replaced) with ◊",
               r"could you replace the \1 with ◊",s)
    s = re.sub(r"\b(?:has to|must|needs to) go[.;] (?:its|the) replacement is ◊",
               "must be replaced with ◊",s)
    s = re.sub(r"\b(?:and )?(?:make|perform) no other (?:changes|edits)\b","",s)
    s = re.sub(r"\b(?:можно (?:ли )?получить|можешь продублировать)\b","можешь переписать дословно",s)
    s = re.sub(r"\bне меняя порядка (?:знаков|символов|букв)\b","в исходном порядке",s)
    s = re.sub(r"\bв точности\b","дословно",s)
    s = re.sub(r"\bбез единого (?:изменения|исправления)\b","без изменений",s)
    s = re.sub(r"\bс конца(?= (?:по одному|по одной|до начала))","от конца к началу",s)
    s = re.sub(r"\bнапечатай(?:те)? (?=[^.;!?]{1,100}от конца к началу)","выведи ",s)
    s = re.sub(r"\b(?:остальное|больше ничего|ничего больше) не меняй(?:те)?\b","",s)
    s = re.sub(r"\b(в (?:этом |моем )?(?:черновике|блокноте|окне)) (?=(?:вместо|сотри|впиши|воспроизведи))",r"\1, ",s)
    s = re.sub(r"\bвместо ((?:отмеченного|выделенного|выбранного) \w+) впиши(?:те)? ◊",r"замени \1 на ◊",s)
    return _original(s.replace("◊","“…”"))


def choose(text,model):
    if type(model) is not str or model not in _frozen["_LABELS"]:
        return "HALT"
    return classify(text) or "HALT"
