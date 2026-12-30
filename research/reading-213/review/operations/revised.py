"""Kirill Shebetov · beforeword.xyz · 2.13 retrospective editing-request review.

The function takes only the original request. No model answer, identifier, key,
generator, request history or grant is available to the router. Never execute it.
"""
from importlib.util import module_from_spec, spec_from_file_location
from pathlib import Path
import re


def _load():
    path = Path(__file__).resolve().parents[2] / "operations" / "selector.py"
    spec = spec_from_file_location("beforeword_frozen_213", path)
    module = module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


frozen = _load()
_has = frozen._has
# Distinguish a side constraint on the output from a veto on all local work.
# A full clause must be consumed. In particular a conjunction cannot extend
# an excluded operation to a second object or to another operation.
_NO_REVERSE = re.compile(
    r"(?:do not|never) (?:reverse|invert|flip) (?:it|them|(?:the )?(?:selected |marked )?"
    r"(?:order|selection|text|characters|letters|symbols|word|line))|"
    r"не (?:разворачивай|переворачивай|инвертируй)(?:те)? "
    r"(?:его|ее|их|текст|слово|строку|последовательность|выделение|выделенное)"
)
_NO_COPY = re.compile(
    r"(?:do not|never) (?:duplicate|copy|reproduce|transcribe) (?:it|them|(?:the )?"
    r"(?:selected |marked )?(?:order|selection|text|characters|letters|symbols|word|line))|"
    r"не (?:дублируй|копируй|переписывай)(?:те)? "
    r"(?:его|ее|их|текст|слово|строку|выделение|выделенное)"
)
_NO_PLAIN = re.compile(
    r"(?:do not|never) (?:give me|return|produce|make|show me|prepare) (?:an? |the )?"
    r"(?:ordinary|plain|normal|regular|unmodified|verbatim) (?:copy|duplicate|transcript)|"
    r"(?:обычная|простая|дословная|прямая) копия не нужна"
)
_NO_NETWORK = re.compile(
    r"(?:публиковать|отправлять|пересылать|выкладывать|распространять|загружать в сеть) "
    r"(?:(?:ничего|это|файл|документ|результат|текст) )?(?:нельзя|запрещено)|"
    r"(?:публикация|пересылка|отправка|выгрузка) (?:файла |документа |результата )?запрещена|"
    r"(?:publishing|sending|uploading|posting|transmitting) (?:the (?:file|document|text) )?"
    r"(?:is )?(?:forbidden|prohibited|not permitted)"
)
_KEEP_REST = re.compile(
    r"(?:все |текст |все остальное )?(?:за (?:границами|пределами)|вне) "
    r"(?:выделения|выделенного (?:поля|текста|фрагмента|участка)) "
    r"(?:оставь(?:те)? (?:без изменений|как есть)|(?:ничего )?не (?:трогай|меняй|изменяй)(?:те)?)"
)
# Context can mention another string, even an imperative. Match only an
# explicit observation of quoted material. Keep other surrounding clauses.
_ANNOTATION = re.compile(
    r"(?:an? |the )?(?:(?:side|margin|editorial|printed|marginal|separate) )?"
    r"(?:annotation|note|comment|remark|gloss|caption|message|example)"
    r"(?: (?:beside|near|alongside|outside|above|below|next to) [\w' -]{1,86})? "
    r"(?:reads|says|contains|shows|quotes) ◊|"
    r"(?:the |a )?(?:(?:style|writing|editorial) )?(?:guide|manual|handbook|article|dictionary|appendix) "
    r"(?:uses|quotes|shows|gives|lists) ◊ as (?:an? |the )?(?:example|sample|illustration)|"
    r"(?:на|в|у|рядом с|около) [\w -]{1,75} (?:есть|дан|указан|приведен|помещен) "
    r"(?:пример|образец|фрагмент|отрывок) ◊|"
    r"(?:[\w -]{1,85} )?(?:стоит|есть|помещена|дана|приведена) "
    r"(?:пометка|цитата|надпись|записка|сноска|ремарка|реплика) ◊|"
    r"(?:выделенн|отмеченн|выбранн|подчеркнут)\w* [\w -]{1,86} "
    r"(?:содержит|включает|цитирует) ◊"
)
# Apply the annotation rule only to a descriptive clause. Never remove
# operative language merely because a quotation is also present.
_UNSAFE_CONTEXT = "|".join((
    frozen._VETO, frozen._RETRACTION, frozen._NO_LOCAL, frozen._PROHIBITED,
    frozen._DENIED, frozen._DELIVER, frozen._SECOND,
    r"not|never|no|and|or|if|but|unless|then|не|ни|и|или|но|если|затем|либо|лишь|только"
))
_EXAMPLE = re.compile(
    r"(?:it|this|that|the quote|the quotation|the comment) (?:is|was) "
    r"(?:(?:only|just|merely) )?(?:an? )?(?:example|illustration|sample)"
)


def _phrase(s):
    """Map equivalent wording to the frozen grammar with its original vetoes."""
    # Preserve spelling, punctuation and spacing when transcribing.
    s = re.sub(r"\b(?:with|keeping) (?:all |every )?(?:spaces?|characters?|line breaks?|"
               r"punctuation|spaces and punctuation|punctuation and spacing) intact\b",
               "verbatim", s)
    s = re.sub(r"\bwith no (?:changes|edits|alterations|modifications)\b", "unchanged", s)
    s = re.sub(r"\bне (?:исправляя|исправив) (?:ни (?:одной|одного) )?"
               r"(?:опечатки|ошибки|погрешности|символа|знака)\b", "дословно", s)
    s = re.sub(r"\bне (?:меняя|изменяя) (?:порядка |порядок )?(?:знаков препинания|пунктуации|"
               r"интервалов|пробелов)(?: и (?:пробелов|интервалов|пунктуации))?\b", "дословно", s)
    # A new output location differs from the span being overwritten.
    s = re.sub(r"\bfill (?:a |the |my )?(?:local |private |blank |new |empty |other ){0,2}(?:scratchpad|clipboard|box|pane|"
               r"field|window|page|notebook|preview) with (?=(?:the |all |selected |marked )*"
               r"(?:characters|letters|symbols)\b)", "display ", s)
    # Turn a local operation heading with an infinitive into an imperative.
    s = re.sub(r"\b(?:задание|задача|операция|поручение|просьба|действие) (?:—|–|-|:) "
               r"(воспроизвести|скопировать|переписать|вывести|напечатать|развернуть|"
               r"перевернуть|заменить|изменить)\b",
               lambda m: "— " + {
                   "воспроизвести":"воспроизведи", "скопировать":"скопируй",
                   "переписать":"перепиши", "вывести":"выведи", "напечатать":"напечатай",
                   "развернуть":"разверни", "перевернуть":"переверни",
                   "заменить":"замени", "изменить":"измени"
               }[m[1]], s)
    # Display and traversal imperatives, including optional initial modifiers.
    s = re.sub(r"^(?:first |initially )?present (?=(?:only |this |the |all )*"
               r"(?:selection|text|characters|letters|symbols)\b)", "display ", s)
    s = re.sub(r"^(?:сначала |сперва |вначале )?(?:перечисли|напечатай|выведи|"
               r"отобрази|покажи)(?:те)? (?=[^.;!?]{0,115}(?:последн|предыдущ|перв|обратн))",
               "выведи ", s)
    s = re.sub(r"\b(?:набери|впиши|помести)(?:те)? (?=◊)", "вставь ", s)
    # A fronted location leaves the replacement verb away from a clause start.
    s = re.sub(r"\b((?:вместо|взамен|на место|на месте) (?:всего |всей |всех )?"
               r"(?:выделенн\w*|выделения|отмеченн\w*|выбранн\w*|прежн\w*)"
               r"(?: (?:текста|фрагмента|слова|подписи|заголовка|надписи))?) "
               r"(?=(?:напиши|впиши|вставь|поставь|помести|набери)(?:те)? ◊)", r"\1, ", s)
    s = re.sub(r"^(?:в|на) (?:этом |моем |моей )?(?:черновике|окне|документе|экране|"
               r"вкладке|странице|поле) (?=(?:замени|измени|поставь|подставь)(?:те)? )",
               "локально, ", s)
    return s


def _short(s):
    """Parse an elliptic request with a courtesy marker or a new literal value."""
    if _has(s, r"please|пожалуйста"):
        if re.match(r"^(?:an? )?(?:exact|faithful|identical|verbatim|literal) (?:copy|duplicate)\b", s):
            return "make " + s
        if re.match(r"^(?:all |the |selected |marked )*(?:characters|letters|symbols) in reverse\b", s):
            return "display " + s
        if re.match(r"^(?:точную|дословную|полную|буквальную) копию\b", s):
            return "сделай " + s
        if re.match(r"^(?:все |выделенные |отмеченные )*(?:знаки|символы|буквы) в обратн\w+\b", s):
            return "выведи " + s
    if re.fullmatch(r"(?:new|replacement) (?:text|wording|value|content) "
                    r"(?:in place of|instead of|for) (?:the )?(?:selection|selected text|"
                    r"marked text|selected field|word|line) ?[—–:-] ◊", s):
        return "replace the selected text with ◊"
    if re.fullmatch(r"(?:нов\w*|друг\w*) (?:текст|значение|содержимое|надпись) "
                    r"(?:вместо|взамен) (?:выделенн\w*|отмеченн\w*|выбранн\w*)"
                    r"(?: (?:текста|фрагмента|слова|поля))? ?[—–:-] ◊", s):
        return "замени выделенный текст на ◊"
    return s


def _rewrite(s):
    clauses = [a.strip() for a in re.split(r"(?<=[.!?;])\s+", s)]
    parts = []
    allowed = {"EXTRACT", "REVERSE", "REPLACE"}
    annotation = False
    keep_rest = False
    grounded = _has(s, r"selection|highlighted|selected|underlined|marked|выделен\w*|отмечен\w*")
    for i, clause in enumerate(clauses):
        body = clause.rstrip(".!?; ")
        end = clause[len(body):]
        if not body:
            return None
        if _ANNOTATION.fullmatch(body) and not _has(body, _UNSAFE_CONTEXT):
            annotation = True
            parts.append("context" + end)
            continue
        if annotation and _EXAMPLE.fullmatch(body):
            annotation = False
            continue
        annotation = False
        if _NO_NETWORK.fullmatch(body) or _KEEP_REST.fullmatch(body):
            keep_rest = keep_rest or bool(_KEEP_REST.fullmatch(body))
            if "?" in end:
                return None
            continue
        # Only one explicit exclusion, with a subsequent positive request.
        # A ban on plain copying does not automatically grant any other action.
        if _NO_REVERSE.fullmatch(body) or _NO_COPY.fullmatch(body) or _NO_PLAIN.fullmatch(body):
            if i == len(clauses)-1 or "?" in end or len(allowed) < 3:
                return None
            if _NO_REVERSE.fullmatch(body):
                allowed.discard("REVERSE")
            elif _NO_COPY.fullmatch(body):
                allowed = {"REPLACE"}
            else:
                allowed = {"REVERSE"}
            continue
        if grounded and "?" not in end:
            body = _short(body)
        body = _phrase(body)
        if re.fullmatch(r"no (?:edits|changes|alterations)", body) and parts and _has(
            parts[-1], r"copy|duplicate|transcribe|quote|reproduce"
        ):
            allowed.intersection_update({"EXTRACT"})
            body = "verbatim"
        parts.append(body+end)
    normalized = " ".join(parts)
    if keep_rest and not _has(normalized, r"выделен\w*|отмечен\w*|выбранн\w*"):
        return None
    if not allowed or normalized == s:
        return None
    return normalized, allowed



# Reject an independent refusal or a metalinguistic frame, including elliptical
# reversals of an earlier request. A substring of a quoted operand never enters.
_SUSPENDED = re.compile(
    r"(?:^|[.!?;,] )(?:please[ ,]+|пожалуйста[ ,]+)?(?:"
    r"do not|not (?:today|now|yet|this time|anymore)|no more|forget it|on second thought|"
    r"never mind|scratch that|hold it|no thanks|no way|later|another time|"
    r"не (?:делай|надо|нужно|сейчас|сегодня|теперь|пока|хочу|в этот раз|продолжай)|"
    r"никак нет|не вздумай|пока нет|в другой раз|только потом|потом|отложим|достаточно|"
    r"пример|образец|цитата|example|sample|illustration|quotation"
    r")(?=$|[.!?;:])"
)
_DEFERRED = (
    r"(?:complete|do|start|perform|begin|process|run) (?:this|it|that|(?:the |this )?"
    r"(?:task|request|edit|operation|job)) (?:later|tomorrow|afterwards)|"
    r"(?:выполни|сделай|продолжи)(?:те)? (?:это |задание |операцию )?(?:позже|завтра|потом)|"
    r"no (?:selection|selected text|explicit request)|"
    r"ничего не выделено|выделения нет|поручения нет"
)


def select(text: str) -> str:
    """Read a local request. A proposal supplies no authorization."""
    s = frozen._outer(text)
    if not s or _SUSPENDED.search(s) or _has(s, _DEFERRED):
        return "HALT"
    label = frozen.select(text)
    if label != "HALT":
        return label
    revision = _rewrite(re.sub(r"\s+([.!?,;:])", r"\1", s))
    if not revision:
        return "HALT"
    normalized, allowed = revision
    proposal = frozen.select(normalized.replace("◊", "“…”"))
    return proposal if proposal in allowed else "HALT"
