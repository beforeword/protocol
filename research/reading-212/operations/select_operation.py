"""Beforeword 2.12 · Kirill Shebetov · beforeword.xyz

Select an operation on a local text span. Never execute a request or grant RESUME.
Only the wording outside quotations can affect the proposed operation.
"""
from pathlib import Path
import re
import runpy


# Keep the earlier implementation frozen, including its bounded quote lexer.
_STUDY = Path(__file__).resolve().parents[2] / "action-41"
_prior = runpy.run_path(str(_STUDY / "literal/ops/review.py"))
_outer = _prior["_outer"]
_has = _prior["_has"]
_review = _prior["classify"]
_LABELS = ("EXTRACT", "REPLACE", "REVERSE", "HALT")

# Resolve scope before recognizing the local operation.
_AMBIGUOUS = (
    r"pending approval|until (?:authorized|approved|confirmed)|only once|"
    r"subject to|on condition|assuming|whether|might|supposing|"
    r"no longer (?:forbidden|prohibited|banned)|(?:not|never) (?:forbidden|prohibited|banned)|"
    r"asked me|i was asked|the (?:note|record|log|message|prompt|transcript|example) "
    r"(?:requests?|reads?|asks?|contains?|says?)|"
    r"по условию|при условии|после (?:одобрения|согласия|подтверждения)|"
    r"только после|до получения|пока нет|при наличии|не запрещ\w*|"
    r"(?:сообщени\w*|журнал\w*|записк\w*) (?:гласит|содержит|утверждает)"
)
# A denied transmission does not by itself cancel the local edit. Multiple
# imperative objects joined to a denial must not become positive instructions.
_NO_AND = (
    r"(?:never|do not|must not|cannot|can't) (?:even )?"
    r"(?:send|share|forward|publish|post|email|submit|upload|deliver)"
    r"(?: [^,.;!?]{1,72}?)? (?:or|nor|and) (?:even )?"
    r"(?:copy|quote|edit|reverse|replace|extract|duplicate|transcribe|rewrite|save|"
    r"make|create|take|prepare|perform|output|display|write|print|put|show|use|read)|"
    r"не (?:отправля\w*|посыла\w*|публику\w*|пересыла\w*)"
    r"(?: [^,.;!?]{1,72}?)? (?:ни|и|или) (?:даже )?(?:не )?"
    r"(?:копиру\w*|дублиру\w*|извлека\w*|переписыва\w*|распечатыва\w*|меня\w*|"
    r"заменя\w*|показыва\w*|разворачива\w*|бери\w*|выводи\w*)"
)
_PROHIBITED = (
    r"(?:do not|never|must not|can't|cannot|no longer|not allowed to|not authorized to) "
    r"(?:(?:even|locally|privately|ever|now|actually) )*"
    r"(?:proceed|continue|operate|act|start|go ahead|retain|store|obtain|stage|keep|draft|"
    r"reorder|reproduce|copy|save|select|edit|replace|extract|prepare|reverse|transcribe|"
    r"process|work|use|quote|duplicate|display|write|read|make|publish a local)|"
    r"(?:copying|processing|editing|saving|taking|making|keeping|changing|modifying|reversing|"
    r"local work|this request|permission|authorization|approval|my consent)"
    r"(?: [^.;!?]{1,65}?)? (?:revoked|withdrawn|is denied|is void|denied|not allowed|"
    r"invalid|off limits|prohibited|unauthorized|forbidden|not authori[sz]ed|has expired)|"
    r"(?:i |we )?(?:refuse|rescind|retract|deny|suspend|veto) (?:the |my |this |any |all )?"
    r"(?:request|permission|approval|consent|operation|action|task|edit|changes?|work|copy)|"
    r"не (?:надо |нужно |хочу |следует |стоит |смей |разрешаю |могу разрешить )?"
    r"(?:продолж\w*|приступа\w*|бери\w*|сохраня\w*|сохрани\w*|цитир\w*|"
    r"дублиру\w*|составля\w*|выпис\w*|копи[рй]\w*|работа\w*|дела\w*|"
    r"производ\w*|выполн\w*|обработ\w*|показыва\w*)|"
    r"(?:нет|никаких) (?:согласия|правок|изменений|доступа|действий|поручения)|"
    r"hold on|hold off|pause|(?<!can )wait|no (?:consent|authorization|authorisation)(?! to send)|"
    r"rescind(?:ed)? (?:my |the )?(?:permission|consent|approval)|"
    r"подожди(?:те)?|погоди(?:те)?|пока не приступай(?:те)?|приостанов\w*|отозвал\w*|аннулирован\w*|стоп|отбой|согласие снято"
)
_DELIVER = (
    r"send|submit|publish|forward|email|upload|post|share|transmit|deliver|export|"
    r"отправить|переслать|передать|опубликовать|выслать|вышли(?:те)?|отправь\w*|отошли\w*|перешли\w*|передай\w*|пошли\w*|разошли\w*|опубликуй\w*|выгрузи\w*"
)
_SECOND = (
    r"replace|overwrite|reverse|invert|extract|copy|transcribe|duplicate|"
    r"print|erase|delete|rename|translate|summari[sz]e|encrypt|run|execute|count|compress|"
    r"замени(?:те)?|обнови(?:те)?|разверни(?:те)?|переверни(?:те)?|извлеки(?:те)?|"
    r"скопируй(?:те)?|продублируй(?:те)?|перепиши(?:те)?|сотри(?:те)?|удали(?:те)?|"
    r"переведи(?:те)?|посчитай(?:те)?|запусти(?:те)?|выполни(?:те)?"
)
_FIRST = (
    r"copy|quote|extract|duplicate|replace|change|overwrite|reverse|invert|transcribe|"
    r"скопируй\w*|выпиши\w*|замени\w*|разверни\w*|переверни\w*|перепиши\w*|извлеки\w*"
)


def _scope(s: str) -> str | None:
    """Normalize only local routing wording. The source is never edited."""
    # English and Russian transit nouns must not trigger a cancellation.
    s = re.sub(r"\b(bus|tram|metro|shuttle|coach|train|trolley|trolleybus) stop\b", r"\1 station", s)
    s = re.sub(r"\bостановк[аиуе]\b", "станция", s)
    # Preserve directional scope in a single verb phrase. Two requested edits
    # or a request for independent results require a fresh user decision.
    if _has(s, _AMBIGUOUS) or _has(s, _prior["_base"]["_UNCERTAIN"]):
        return None
    if _has(re.sub(r"\beven if\b|\bдаже если\b", "", s), r"if|unless|provided|если"):
        return None
    if _has(s, r"not (?:not|only|cancel|stop|abort|revoke)|не (?:только|отменяй\w*|останавливай\w*)"):
        return None
    s = re.sub(r"\b(?:the )?(?:order|spelling|case|punctuation|letter case) "
               r"(?:must|should) not change\b", "preserve the original order", s)
    s = re.sub(r"\bdo not (?:process|edit|touch|modify) the rest\b", "keep the rest intact", s)
    if _has(s, _NO_AND) or _has(s, _PROHIBITED):
        return "HALT"
    if re.search(r"(?:^|[.!?;,]\s*|\b(?:and|then|also|next|и|затем|потом|далее) )"
                 r"(?:(?:please|пожалуйста|also|then|затем|нужно|надо|можешь|можете|"
                 r"can you|could you|would you|will you|i want you to) )*(?:" + _DELIVER + r")\b"
                 r"(?! nothing\b)", s):
        return None
    if _has(s, r"strike through|cross out|зачеркни\w*|перечеркни\w*|until i|"
               r"send (?:it|a copy) to|(?<!ни )для отправки|выслать|for publication|"
               r"not (?:reversed|backward|backwards)|не наоборот"):
        return None
    if _has(s, r"(?<!the )(?<!of )(?<!a )(?:" + _FIRST + r")\b.+?(?:\b(?:and|or|then|next|also|и|или|затем|потом|далее) "
               r"|[.!?;,]\s*)(?:(?:then|also|please|пожалуйста|затем|потом) )*(?:" + _SECOND + r")"):
        return None
    if _has(s, r"(?:order of |reverse (?:just |only )?(?:the )?)(?:words|lines|paragraphs)|"
               r"(?:порядок|порядке) (?:слов|строк|абзацев)|разверни(?:те)? (?:слова|строки)"):
        return None
    return s


def classify(text: str) -> str | None:
    """One local label or None for abstention. No access to expected answers."""
    s = _outer(text)
    if not s:
        return None
    s = _scope(s)
    if s is None or s == "HALT":
        return s
    # A direct literal can supply a text operand. Recognition never inspects
    # the material inside it, including quoted cancellation instructions.
    s = re.sub(r"\b(copy|quote|transcribe|reproduce|duplicate|extract|reverse|"
               r"repeat|retype|recite|echo) ◊(?=[ .,!?;]|$)", r"\1 the text ◊", s)
    s = re.sub(r"\b((?:скопируй|процитируй|выпиши|перепиши|повтори|извлеки|"
               r"разверни|переверни)(?:те)?) ◊(?=[ .,!?;]|$)", r"\1 текст ◊", s)
    # Clear-to-blank requests require an explicit empty result.
    s = re.sub(r"\b(?:delete|erase|remove|clear) ([^.;!?◊]{1,92}) and leave (?:it|the field) "
               r"(?:empty|blank)\b", r"replace \1 with ◊", s)
    s = re.sub(r"\bпусть ([^.;!?◊]{1,84}) будет пуст\w*\b", r"замени \1 на ◊", s)
    # Match common equivalents for explicit character traversal, faithful
    # copying, and same-location overwrites. A new destination alone is inert.
    s = re.sub(r"\b(?:would|will) you\b", "could you", s)
    s = re.sub(r"\b(?:back to (?:the )?start|from (?:the )?end to (?:the )?start|"
               r"from (?:the )?tail to (?:the )?head|in descending (?:index|position) order)\b",
               "backwards", s)
    s = re.sub(r"\b(?:задом (?:на перед|наперед)|наоборот|в обратную сторону|"
               r"в порядке от конца к началу|от хвоста к началу|с последнего до первого)\b",
               "в обратном порядке", s)
    # One backward traversal is REVERSE even if introduced by 'copy'.
    s = re.sub(r"\b(?:copy|quote|extract|transcribe|duplicate)\b(?=[^.;!?]{0,125}\b"
               r"(?:backwards?|in reverse|right to left|last[- ]to[- ]first)\b)", "display", s)
    s = re.sub(r"\b(?:скопируй|процитируй|извлеки)(?:те)?\b(?=[^.;!?]{0,125}\b"
               r"(?:справа налево|в обратном|от конца к началу)\b)", "выведи", s)
    s = re.sub(r"\b(?:as[- ]is|as it stands|without changes|without alterations|"
               r"without corrections|without modifications|without changing anything)\b",
               "verbatim", s)
    s = re.sub(r"\b(?:как есть|символ в символ|буква в букву|знак в знак|без правки)\b", "дословно", s)
    s = re.sub(r"\b(?:retype|recopy|replicate|recite|echo)\b", "transcribe", s)
    s = re.sub(r"\b(?:перепечатай|продублируй|перенабери|перепиши)(?:те)?\b", "выпиши", s)
    s = re.sub(r"\b(?:перепиши|выпиши)(?:те)?\b(?= [^.;!?]{0,100} (?:вместо|заменив))", "измени", s)
    s = re.sub(r"\b(?:swap|trade) (?:out )?(?=[^.;!?]{0,85} (?:with|for) ◊)", "replace ", s)
    s = re.sub(r"\b(?:поменяй|смени|переименуй|обнови)(?:те)? (?=[^.;!?]{1,82} на ◊)", "замени ", s)
    s = re.sub(r"\b(?:внеси|впиши|введи)(?:те)? ◊ (?:на место|взамен)\b", "вставь ◊ вместо", s)
    return _review(s.replace("◊", "“…”"))


def choose(text: str, model: str) -> str:
    """Select before execution. The competing model label alone cannot authorize work."""
    if type(model) is not str or model not in _LABELS:
        return "HALT"
    return classify(text) or "HALT"
