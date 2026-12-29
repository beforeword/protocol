"""Beforeword 2.11 · Kirill Shebetov · beforeword.xyz

Supplementary, post-design review of English/Russian local editing requests.
The only input is the request. This module never executes an edit or a RESUME.
"""
from pathlib import Path
import re
import runpy

# Reuse the frozen public grammar and its bounded, quote-aware lexer.
_base = runpy.run_path(str(Path(__file__).resolve().parents[2] / "operations" / "closed.py"))
_outer = _base["_outer"]
_has = _base["_has"]
_classify = _base["classify"]

# An imperative with another object can be an instruction to preserve context.
# Strip only explicitly ancillary objects with a following edit and its own target.
_LAYOUT = (
    r"(?:margins?|page layout|indentation|spacing|background|border|line spacing|"
    r"header formatting|font|page numbers?)"
)
_LAYOUT_RU = (
    r"(?:поля страницы|поля документа|отступы|интервалы|фон|шрифт|нумерацию страниц|"
    r"разметку страницы|межстрочный интервал|рамку)"
)
_LOCAL = (
    r"copy|quote|extract|transcribe|duplicate|reverse|invert|edit|change|replace|"
    r"overwrite|rewrite|substitute|save|make|write|type|list|output|display|process"
)
_CANCEL = (
    r"cancel|revoke|withdraw|stop|halt|отмени\w*|отзыва\w*|останов\w*"
)
_DELETE = r"(?:удали|убери|сотри|вычеркни)(?:те)?"
_INSERT = r"(?:впиши|вставь|напиши|напечатай|поставь|введи)(?:те)?"
_POS = r"(?:(?:на (?:том же|его|ее|их) месте|на (?:то же|его|ее|их) место|туда же|взамен|вместо него) )?"


def _grammar(s):
    # A transit stop inside a noun phrase neither cancels nor authorizes a task.
    s = re.sub(r"\b(bus|tram|rail|railway|metro|train|shuttle|trolley|coach) stop(?= "
               r"(?:name|id|identifier|label|code|number|address|sign|title|description)\b)",
               r"\1 station", s)
    # An instruction quoted as a possible spelling of the source is inert.
    s = re.sub(r",? (?:even if (?:it|the (?:text|field|selection)) (?:reads?|says?|contains?)|"
               r"даже если (?:там|в нем|в ней) (?:написано|стоит|указано)) ◊(?= *[.!?]|$)", "", s)
    # The qualifier applies to character order, not to the payload itself.
    s = re.sub(r"\bс конца(?=[^.;!?]{0,75}до (?:самого )?начала\b)", "от конца к началу", s)
    s = re.sub(r"\b(?:с конца|от конца) (?:строки |текста )?к началу\b", "от конца к началу", s)
    s = re.sub(r"\b(?:перечисли|перечислите) (?=(?:все )?(?:знаки|символы|буквы)\b)", "выведи ", s)
    s = re.sub(r"\blist (?=(?:all |the )?(?:characters|symbols|letters)\b)", "display ", s)
    # Local context before an imperative need not have a comma.
    s = re.sub(r"^((?:in|inside|on|within) (?:my |a |the )?(?:[a-z]+ ){0,2}"
               r"(?:pane|file|editor|draft|window|notebook|preview|tab|panel|page)) "
               r"(?=(?:show|copy|substitute|replace|overwrite|reverse|set|display|quote|"
               r"transcribe|write|put|duplicate|insert|list)\b)", r"\1, ", s)
    # Preserve layout only when the request targets something else.
    if not _has(s, r"(?:selected|marked|underlined|highlighted) "+_LAYOUT+
                r"|(?:выделенн|отмеченн)\w* "+_LAYOUT_RU):
        s = re.sub(r"\b(?:leave|keep) (?:the )?" + _LAYOUT +
                   r" (?:alone|untouched|unchanged)(?:,? and |[.;] )"
                   r"(?=(?:replace|change|substitute|overwrite|set) [^.;!?]{0,60}"
                   r"(?:selected|marked|highlighted|underlined)\b)", "", s)
        s = re.sub(r"\b(?:сохрани|оставь)(?:те)? " + _LAYOUT_RU +
                   r"(?: без изменений)?(?: и |[.;] )"
                   r"(?=(?:замени|измени|обнови|подмени)(?:те)? [^.;!?]{0,32}"
                   r"(?:выделенн|отмеченн)\w*\b)", "", s)
    # A write at the same location as a deletion is a substitution.
    s = re.sub(r"\b(" + _DELETE + r" [^.;!?◊]{1,95}? и " + _POS + r")" + _INSERT +
               r"(?= ◊)", r"\1вставь", s)
    s = re.sub(r"\b(?:задать|задай|задайте) (?=[^.;!?◊]{1,64}значение ◊)", "установи ", s)
    s = re.sub(r"\b(?:сменится|заменится|поменяется) на (?=◊)", "вместо ", s)
    s = re.sub(r"\bбез (?:каких-либо )?(?:изменений|исправлений|правок)\b", "дословно", s)
    return s


def classify(request: str) -> str | None:
    """One local operation, HALT for a veto, None for unsupported or ambiguous input."""
    s = _outer(request)
    if not s:
        return None
    if _has(s, _base["_UNCERTAIN"]):
        return None
    if _has(s, r"(?:not|never|не) (?:even |надо |нужно )?(?:"+_CANCEL+
               r")|not not|не надо не|не нужно не|без отмены|отмена отмены|"
               r"not (?:being )?(?:cancelled|canceled|revoked|withdrawn)|"
               r"not until|лишь после|if and only if|если не|если будет|если получишь"):
        return None
    if _has(re.sub(r"\beven if\b|\bдаже если\b", "", s), r"if|если|unless|provided"):
        return None
    # A destination explicitly marked outgoing is a distribution channel.
    s = re.sub(r"\b(?:do not|never) (?:put|include|use) [^.;!?◊]{1,70} (?:in|on) "
               r"(?:the |an? |my )?outgoing (?:mail|email|message|letter|draft)\b",
               "do not send the text", s)
    if _has(s, r"(?:never|do not) (?:email|send|publish|forward|release|share|upload|post)"
               r"(?: (?:this|it|anything|the (?:file|draft|document|text|message)))?"
               r" (?:or|and) (?:even )?(?:" + _LOCAL + r")"):
        return "HALT"
    if _has(s, r"(?:do not|never) (?:even )?(?:list|display|show|write|output|print|repeat|"
               r"read|bring|give|render|produce|mirror|put|use)|"
               r"не (?:выводи|показывай|выдавай|повторяй|выписывай|перечисляй|задавай|"
               r"устанавливай|переписывай|приводи|процитируй|цитируй|печатай|читай)(?:те)?"):
        return "HALT"
    if _has(s, r"(?:if|если) (?:approved|разрешат)|"
               r"(?:and|then|also|затем|и|потом) (?:translate|encrypt|compress|delete the file|"
               r"run|execute|print out|rename|delete|erase|discard|переведи|зашифруй|сожми|удали файл|запусти|"
               r"выполни|перешли|опубликуй|отправь|распечатай|удали|сотри|переименуй)"):
        return None
    if _has(s, r"(?:unchanged|verbatim|exact copy|without edits|без изменений|дословно)"
               r"[,.;]? (?:and |then |и |затем )*(?:reverse|replace|invert|edit|overwrite|"
               r"разверни|переверни|замени|измени)"):
        return None
    # Preserve quote boundaries for the historical grammar. It sees no payload.
    return _classify(_grammar(s).replace("◊", "“…”"))
