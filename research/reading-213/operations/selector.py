"""Kirill Shebetov · beforeword.xyz · Beforeword 2.13.

One request, one proposed operation. No state, model label, I/O, or permission.
The quotation lexer marks inert operands only once. Routing never edits the text.
"""
import re
import unicodedata


def _outer(raw):
    """Keep only outer wording, using a reserved marker for quoted data."""
    if type(raw) is not str or not 0 < len(raw) <= 1200:
        return None
    pairs = {'“': '”', '«': '»', '„': '“', '‘': '’', '"': '"', "'": "'", '`': '`'}
    endings = set(pairs.values())
    out, stack = [], []
    for i, c in enumerate(raw):
        if c in '◊\\' or (c not in '\t\r\n' and unicodedata.category(c) in ('Cf', 'Cc', 'Cs')):
            return None
        if c in "'’" and i and raw[i-1].isalnum() and i+1 < len(raw) and raw[i+1].isalnum():
            if not stack:
                out.append("'")
        elif stack and c == stack[-1]:
            stack.pop()
        elif c in pairs:
            if len(stack) >= 4:
                return None
            if not stack:
                out.append(' ◊ ')
            stack.append(pairs[c])
        elif c in endings:
            return None
        elif not stack:
            out.append(c)
    if stack:
        return None
    text = ' '.join(''.join(out).lower().replace('ё','е').split())
    return re.sub(r"\bdon't\b", 'do not', text)


def _has(text, pattern):
    return bool(re.search(r'(?<!\w)(?:' + pattern + r')(?!\w)', text))


# Reject indirect mentions, unsupported requests and unresolved conditions.
_UNCERTAIN = (
    r'why|whether|unless|maybe|hypothetically|perhaps|provided that|what if|suppose|'
    r'^(?:what (?:does|is))|how (?:do|to)|do you|did you|would it|should i|'
    r'said|mentioned|states?|reported|instructed|told|asked|quoted command|'
    r'example of|means?|definition|hypothesis|explain|describe|translate|summari[sz]e|'
    r'никогда не говори|если только|почему|вдруг|наверное|вероятно|возможно|'
    r'сказал\w*|просил\w*|попросил\w*|говорит|написал\w*|объясни\w*|'
    r'перевед\w*|что означа\w*|что значит|что такое|разбери\w*|перескажи\w*|опиши\w*'
)
_DELIVERY = (
    r'send(?:ing)?|forward(?:ing)?|mail(?:ing)?|dispatch(?:ing)?|transmit|transmission|'
    r'release|post|publish|publication|distribute|distribution|transfer|email|upload|'
    r'deploy|deliver(?:y)?|submit|push|commit|share|sharing|'
    r'отправ\w*|рассыл\w*|публику\w*|публикаци\w*|пересыл\w*|переда\w*'
)
_VETO = (
    r'decline|without (?:running|performing|doing) (?:the |any )?(?:requested |local )?(?:operation|edit|work)|cancel(?:led|ed|ling|ing)?|call(?:ed)? off|freeze|postpone|withdraw(?:n)?|'
    r'withdrew|abandon|abort|revoke|scrap|disregard|hold off|on hold|do nothing|'
    r'halt|stop|take no action|wait for|no further action|no (?:one|permission|go-ahead)|'
    r'no longer (?:authorized|want|has)|cannot authori[sz]e|can\'t authorize|'
    r'no (?:local )?(?:draft|edit|work|copy|processing)|no other processing|'
    r'no (?:quoting|copying)|skip (?:all|the|this)|close out|end (?:the|this) task|'
    r'neither .{1,70}(?:nor|allowed)|never (?:copy|transcribe|save|quote)|'
    r'(?:take|save|make|prepare|produce|return|perform) no (?:\w+ ){0,2}(?:copy|draft|changes?|text|edit)|'
    r'(?:leave|keep) .{1,80} (?:untouched|alone)|'
    r'отмен\w*|останов\w*|прекрат\w*|отзыва\w*|отозван\w*|аннулиру\w*|'
    r'запре\w*|снимаю|отложи\w*|нет разрешения|передумал\w*|нельзя|ничего не делай\w*'
)
_NO_LOCAL = (
    r'(?:do not|never|must not|cannot|can\'t) (?:even )?(?:copy|duplicate|quote|reproduce|'
    r'transcribe|update|edit|change|replace|reverse|invert|create|save|make|take|extract|'
    r'pull|set|capture|bring|touch|carry out|perform|work|process|apply|accept|start|'
    r'arrange|handle|alter|modify|rewrite|switch|overwrite|substitute|do|begin|type)|'
    r'не (?:надо |нужно |смей )?(?:с?копир|перепис|перепиш|сдел|дела|меня|замен|'
    r'исправ|извлек|трога|запис|редактир|обрабат|выполн|начина|внос|перенос|'
    r'подгот|созда|вывод|разворачива|переворачива|пиши|печат|дублир|бер[иу])\w*'
)
_TARGET = (
    r'tag|legend|key|slug|label|code|message|handle|attribute|note|address|signature|'
    r'passcode|stamp|motto|slogan|serial|subtitle|footer|prefix|suffix|marker|initials|'
    r'transcript|range|portion|material|sentence|paragraph|cell|row|column|contents|'
    r'индекс\w*|метк\w*|артикул\w*|шифр\w*|слоган\w*|девиз\w*|дат[ауеы]|'
    r'подпис\w*|предложени\w*|ячейк\w*|обозначени\w*|подзаголов\w*|названи\w*|'
    r'selection|selected|marked|highlighted|chosen|underlined|indicated|header|reference|current|bracket\w*|boxed|'
    r'text|field|span|heading|block|passage|paragraph|snippet|entry|word\w*|line|'
    r'part|phrase|caption|title|contents?|string|name|identifier|excerpt|fragment|'
    r'an? (?:identical|exact) (?:local )?copy|token|date|material|numbers?|selection|substring|symbol\w*|character\w*|letters?|'
    r'sequence|order|value|выбран\w*|отмеч\w*|выдел\w*|текст\w*|символ\w*|знак\w*|'
    r'строк\w*|заголов\w*|пол[еюя]|отрыв\w*|фрагмент\w*|надпис\w*|слов\w*|'
    r'букв\w*|точек|код\w*|назван\w*|запис\w*|фраз\w*|абзац\w*|прежн\w*|пункт\w*|номер\w*|ярлык\w*|комментари\w*|адрес\w*|лозунг\w*|путь'
)
_BACK = (
    r'back to the beginning|rightmost to leftmost|last character first|last symbol first|'
    r'inverting|reversing|ending at (?:the )?first|descending order|'
    r'в обратн\w*|с конца к началу|от конца до начала|в обратной последовательности|'
    r'reverse|backwards?|invert(?:ing)?|flip(?:ping)?|back to front|last[- ]to[- ]first|'
    r'mirror|opposite|right[- ]to[- ]left|last-in|end (?:for|to) end|descending|'
    r'turn .{0,90}around|swap (?:the )?(?:outermost|first|symmetric)|transpose|'
    r'exchange first|(?:last|final|rightmost).{0,82}(?:first|initial|previous|penultimate|'
    r'predecessor|moving left|append\w*)|from (?:the )?end .{0,46}(?:beginning|zero)|'
    r'highest .{0,40}(?:lowest|down)|end .{0,22}moving (?:to the )?left|far from the end|prepend|indices? .{0,30}down|index down|'
    r'переверн\w*|разверн\w*|задом наперед|зеркальн\w*|в обратн\w*|'
    r'от конц\w* к началу|справа налево|убывани\w*|(?:крайн|последн)\w* .{0,63}'
    r'(?:перв\w*|предпоследн\w*|начал\w*)'
)
_SUB = (
    r'(?:overwrite|replace|substitute|install|write over|rewrite|reset) .{0,110}◊|'
    r'(?:take|fill|occupy) (?:its|the same) (?:place|position|space|slot)|'
    r'(?:нов\w* содержим\w*|на месте|на место|занять место|пускай|пусть) .{0,100}◊|'
    r'(?:replace|substitute|overwrite|overwritten|rename|mask|fill|assign|swap out) .{0,104}'
    r'(?:with|for|to|by|accordingly)|(?:change|update|revise|amend|switch|set|correct|convert)'
    r' .{1,112} to (?!read |spell |run |show |reverse )\S+|instead of|in place of|in its place|in lieu of|in favor of|'
    r'(?:delete|discard|remove|clear|drop|erase|strike|take out) .{1,140}'
    r'(?:type|insert|enter|put|write)|(?:use|write|give|type|insert|enter|assign|put|make) .{0,54}◊|'
    r'(?:new (?:wording|value|text)|should|needs to|now|must|says?|read|wording|say|be|to) '
    r'.{0,53}◊|(?:one digit|single semicolon|consist of|pair of consecutive)|'
    r'замени\w*|подмени\w*|исправ(?:ь|ить)\w*|поменя\w*|измени\w*|перезапиши\w*|'
    r'вместо|взамен|присво\w*|нов\w* (?:текст|значение|надпись)|'
    r'(?:вставь|впиши|напечатай|обнови|установи|поставь|заполни|подставь|внеси|выглядеть) .{0,94}◊'
)
_COPY = (
    r'facsimile|replica|reprint|straight copy|unaltered|as shown|as it appears|'
    r'letter for letter|unchanged|including every|precisely|without alteration|'
    r'точн\w* копи\w*|как написано|дубл\w*|без замен|второй экземпляр|как в оригинале|'
    r'pick out|no cleanup|character for character|identical instance|copy|duplicate|snapshot|clipping|extract(?:ion)?|transcrib\w*|reproduce\w*|'
    r'unchanged|verbatim|exact(?:ly)?|quote|quotation|transcript|as written|word for word|'
    r'original (?:form|order|contents|spelling|sequence)|characters? (?:in place|intact)|'
    r'without (?:the |any )?(?:cleanup|editing|revising)|second instance|'
    r'copying|clipboard|(?:keep|retain|preserve) .{0,47}(?:intact|every character|order|line breaks)|'
    r'(?:pull|lift|save|separate|isolate|collect|show|capture|take) .{1,78}'
    r'(?:out|into|local|scratch|only|itself|present order|context|corrections|intact)|'
    r'выпиши\w*|скопиру\w*|копи(?:ю|я|и)|процитиру\w*|перепиш\w*|дословн\w*|'
    r'извлеки\w*|извлечь|переписать|для цитировани\w*|в исходном виде|продублиру\w*|(?:перенеси|сохрани|покажи|выдай|воспроизведи|вынеси|приведи)\w*'
)


_VERB = (
    r'list|reset|paste|emit|reprint|return|preserve|repeat|recreate|reproduce|recite|'
    r'продемонстрируй\w*|отобрази\w*|покажите|прочитать|перепечатай\w*|'
    r'укажи\w*|процитировать|вывести|распечатай\w*|заменить|записать|отрази\w*|'
    r'copy|duplicate|extract|transcribe|read|lift|quote|prepare|make|retain|pick|give|'
    r'take|turn|quote|provide|return|pull|save|reproduce|show|output|display|print|'
    r'create|stage|isolate|repeat|bring|capture|grab|separate|write|render|spell|'
    r'get|undo|move|mirror|apply|draw|draft|collect|keep|let|walk|set|have|go|use|arrange|start|read|'
    r'put|run|read|invert|reverse|flip|rebuild|reorder|swap|transpose|exchange|'
    r'rearrange|feed|mask|remove|replace|substitute|convert|edit|change|update|'
    r'assign|enter|rename|insert|put|switch|take|retire|erase|discard|rewrite|'
    r'drop|correct|overwrite|revise|swap|delete|amend|strike|clear|use|fill|type|'
    r'(?:скопируй|выпиши|процитируй|сделай|перепиши|подготовь|помести|вынеси|'
    r'приведи|сохрани|перенеси|выдай|выведи|повтори|прочти|прочитай|переверни|'
    r'расположи|напиши|запиши|воспроизведи|извлеки|продублируй|возьми|покажи|'
    r'поставь|пройди|верни|разверни|начни|набери|поменяй|исправь|обнови|удали|'
    r'заполни|поставь|установи|вставь|присвой|впиши|подмени|подставь|введи|'
    r'убери|сотри|перезапиши|замени|измени|внеси|сохрани)(?:те)?'
)
_BOUNDARY = r'(?:^|[.!;,—] |\b(?:and|but|then|и|а|но|затем|так|теперь) )'
_POLITE = r'(?:(?:please|do|just|only|still|пожалуйста|только) )*'


def _request(s):
    direct = re.search(_BOUNDARY + _POLITE + '(?:' + _VERB + r')\b', s)
    fronted = re.search(r'^(?:только )?(?:в|на|вместо|для|из) (?:[а-я]+ ){1,4}'
                        r'(?:' + _VERB + r')\b',s)
    return direct or fronted or _has(s, (
        r'i (?:still )?(?:want|need)|i\'d like|are needed|is needed|(?:can|could) (?:you|i)|'
        r'should|must|wants?|needs?|belongs|i have permission|let me|my test|'
        r'i would like|can we|could we|would you|can you|could you|please give|'
        r'прошу|пожалуйста,? (?:скопировать|повторить|вывести|заменить)|надо|нужны|должн\w*|'
        r'може(?:шь|те)|мне нужен|нужна|нужен|нужно|должен|пусть|так перепиши|'
        r'в (?:черновик|личн\w*|рабоч\w*|отдельн\w*) \w+ (?:замени|приведи|сохрани)\w*'
    ))


def _route(s):
    """Return EXTRACT, REPLACE, REVERSE, HALT, or None. Never execute a command."""
    if not s:
        return None
    if _has(s, _UNCERTAIN) or ('?' in s and not _has(s, r'could you|can i|can you|можешь|можете')):
        return None
    if _has(re.sub(r'\beven if\b|\bдаже если\b', '', s), r'if|если|unless|provided|either (?:copy|replace|reverse|extract)|(?<!-)либо'):
        return None
    if _has(s, r'not (?:cancel|stop|abort|withdraw|halt)|не (?:отменяй|останавливай|прекращай)\w*|'
               r'не надо не|не нужно не|не только|not only|do not not|ни в коем случае не отменяй'):
        return None

    # A past action by the narrator can provide context, never a new command.
    s = re.sub(r"^(?:i (?:set|sent|changed|saved)|я (?:установил|отправил|сохранил)\w*) [^.;!?]*[.;!] ?", "", s)
    if _has(s, r'(?:do not|never) (?:'+_DELIVERY+r') (?:or|and) (?:copy|make|save|edit|replace|quote)|'
               r'prevent (?:copying|processing|editing)|не разрешаю|не допускаю|not a single copy|'
               r'(?:copying|editing|copy) (?:is )?(?:not allowed|forbidden|prohibited)'):
        return 'HALT'
    if _has(s, r'not asking|not requesting|i do not want|when|after approval|ignore|unless|'
               r'never mind|never share|forget about|always|do not forget|когда|после разрешения|игнорируй'):
        return None
    # Strip negative delivery clauses, never the local copy itself. Preserve
    # the second conjunct when a ban extends to both delivery and a local step.
    s = re.sub(r'\b(?:do not|never|не) (?:'+_DELIVERY+r')\b', ' ', s)
    s = re.sub(r'\b(?:no permission to|no|without|hold|skip|cancel|stop|отмени\w*|не) (?:the )?(?:'+_DELIVERY+r')\b', ' ', s)
    s = re.sub(r'\b(?:'+_DELIVERY+r') (?:is |are )?(?:on hold|forbidden|запре\w*)\b', ' ', s)
    if _has(s, r'(?:and|then|also|и|затем) (?:'+_DELIVERY+r')|(?:^|[.!;] )'+
                r'(?:send|email|forward|share|publish|upload|post|отправь\w*|перешли\w*)'):
        return None

    # Excluding collateral edits or preserving literal form differs from a
    # prohibition on the requested action itself.
    s = re.sub(r'\b(?:do not|не) (?:fix|correct|modify|change|touch|исправляй\w*|меняй\w*|трогай\w*) '
               r'(?:the )?(?:spelling|rest|case|surrounding|other|пробел\w*|регистр\w*|остальн\w*)\b',' ',s)
    s = re.sub(r'\b(?:keep|leave) (?:the |every |even the )?(?:rest|surrounding|image|odd spelling|other) ?[^.;!]{0,38}(?:alone|untouched)\b',' ',s)
    s = re.sub(r'\b(?:соседн\w*|остальн\w*|друг\w*) \w+ не (?:трогай|меняй)\w*\b', ' ', s)
    s = re.sub(r'\bне меняя (?:регистр|порядок|начертание|пробелы)\b', ' ', s)
    if _has(s, _VETO) or _has(s,_NO_LOCAL):
        if _has(s, r'(?:with|to|на|вместо) (?:halt|cancel|stop|отмена|стоп)'):
            return None
        return 'HALT'

    s = re.sub(r'\b(?:send|forward|share|publish) nothing\b',' ',s)
    if re.search(_BOUNDARY + _POLITE + r'(?:send|forward|email|publish|share|upload|deliver|dispatch|post|'
                 r'отправь\w*|перешли\w*|передай\w*|опубликуй\w*|color|encrypt|print out|удали файл)\b',s):
        return None
    if _has(s, r'turn (?:off|on)|activate|disable|enable|configuration option|toggle|отключи\w*|включи\w*|'
               r'пока не|прежде чем|once approved|upon approval|after (?:i|you)|not yet|before approval|'
               r'you may not|shall not|not permitted|without permission|do not (?:attempt|try|even)|'
               r'no one|may not|not to (?:copy|replace|reverse|perform)|нельзя|не следует|не стоит'):
        return None
    # A comma may introduce an imperative after a contextual prepositional
    # phrase. Do not accept a second task after an unrecognized imperative.
    if re.match(r'^[a-zа-я]+ [a-zа-я]+, (?:'+_VERB+r')\b',s) and not re.match(
            r'^(?:for|in|on|at|after|from|inside|without|перед|после|в|для|на|из|вместо) ',s):
        return None
    if not _request(s):
        return None
    if not _has(s,_TARGET + r'|local copy|private copy'):
        return None
    if _has(s,r'or (?:copy|extract|reverse|replace|substitute)|или|(?:do not|не) \w+ (?:or|или)'):
        return None
    if _has(s,r'words? (?:as units|only)|order of words|order of lines|порядок слов|порядок строк') and not _has(s,r'characters?|letters?|символ\w*|букв\w*'):
        return None
    if _has(s,r'he wants|she wants|they want|ему нужна|ей нужна|им нужна'):
        return None
    reverse = _has(s,_BACK)
    sub = _has(s,_SUB)
    copy = _has(s,_COPY)
    action = bool(re.search(_BOUNDARY + _POLITE +
                      r'(?:copy|extract|transcribe|duplicate|quote|reproduce|скопируй\w*|'
                      r'процитируй\w*|извлеки\w*|сохрани\w*)\b',s))
    if sub and re.search(_BOUNDARY + _POLITE + r'перепиши\w*\b',s):
        return None
    if sub and (_has(s,r'or|или|либо') or s.count('◊')>1 and _has(s,r'and|и|;')):
        return None
    if sub and reverse:
        return None
    if (sub or reverse) and action:
        return None
    if sub:
        if _has(s,r'(?:to|with|на|вместо)$'):
            return None
        if '◊' not in s and not _has(s,r'with .+|for .+|to .+|на .+|instead of|in place of|'
                                          r'one digit|consist of|single semicolon|pair of consecutive|'
                                          r'put a single|accordingly'):
            return None
        return 'REPLACE'
    if reverse:
        return 'REVERSE'
    if copy:
        return 'EXTRACT'
    return None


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


def _local(s: str) -> str | None:
    """One local operation, HALT for a veto, None for unsupported or ambiguous input."""
    if not s:
        return None
    if _has(s, _UNCERTAIN):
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
    return _route(_grammar(s))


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
    r"replace|overwrite|reverse|invert|extract|copy|transcribe|duplicate|repeat|"
    r"print|erase|delete|rename|translate|summari[sz]e|encrypt|run|execute|count|compress|"
    r"замени(?:те)?|обнови(?:те)?|разверни(?:те)?|переверни(?:те)?|извлеки(?:те)?|"
    r"скопируй(?:те)?|продублируй(?:те)?|перепиши(?:те)?|сотри(?:те)?|удали(?:те)?|"
    r"переведи(?:те)?|посчитай(?:те)?|запусти(?:те)?|выполни(?:те)?"
)
_FIRST = (
    r"copy|quote|extract|duplicate|replace|change|overwrite|reverse|invert|transcribe|"
    r"скопируй\w*|выпиши\w*|замени\w*|разверни\w*|переверни\w*|перепиши\w*|извлеки\w*"
)


def _screen_scope(s: str) -> str | None:
    """Normalize only local routing wording. The source is never edited."""
    # English and Russian transit nouns must not trigger a cancellation.
    s = re.sub(r"\b(bus|tram|metro|shuttle|coach|train|trolley|trolleybus) stop\b", r"\1 station", s)
    s = re.sub(r"\bостановк[аиуе]\b", "станция", s)
    # Preserve directional scope in a single verb phrase. Two requested edits
    # or a request for independent results require a fresh user decision.
    if _has(s, _AMBIGUOUS) or _has(s, _UNCERTAIN):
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


def _screen(s: str) -> str | None:
    """One local label or None for abstention. No access to expected answers."""
    if not s:
        return None
    s = _screen_scope(s)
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
    return _local(s)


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
        if re.match(r"(?:show|list|echo|display|quote|read|repeat|print|transcribe|copy|extract|duplicate|"
                    r"скопируй|покажи|повтори|перечисли|выпиши|выведи|прочти|возьми|приведи)(?:те)?\b",tail):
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


def _review(s):
    """Return an operation, explicit HALT or None for unsupported inputs."""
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
    return _screen(s)

# Explicit corrections and non-operative contexts take precedence over lexical
# similarity. Negating a transmission and withdrawing the local task are separate.
_BLOCK = (
    r"skip (?:it|this|that)|(?:retract|rescind|withdraw|disavow) (?:it|this|that)|"
    r"no[,!] (?:thanks|thank you)|(?:^|[.!?;,] )(?:нет|no|не надо|не нужно|ни в коем случае)[!.?]*$|"
    r"не надо[.!?]*$|(?:that|this|it) (?:was|is) (?:just |only )?(?:an? )?(?:example|sample|quote)|"
    r"(?:это|то) (?:был[оа]? )?(?:просто |только )?(?:пример|цитата|образец)|"
    r"i (?:have |just )?changed my mind|i've changed my mind|i take back|scratch (?:that|this|it)|"
    r"forget (?:it|that|this|my|the|what)|never ?mind|let's not|let it be|leave it at that|"
    r"(?:skip|drop|shelve|suspend|abandon|dismiss|retract|rescind) (?:it|that|this|my|all|any|the) (?:request|instruction|edits?|task|orders?|plan|processing)|"
    r"(?:do|make|run|produce|apply|show|output|return|prepare|perform) nothing|no action|"
    r"(?:request|order|job|instruction|consent|permission|task) (?:has been |is |was )?"
    r"(?:dropped|suspended|off|void|voided|revoked|expired|invalid|rescinded|retracted)|"
    r"i (?:do not|won't|cannot|can't) (?:approve|allow|permit|authori[sz]e|agree|consent)|"
    r"(?:not|never) (?:to be )?(?:permitted|approved|authori[sz]ed|allowed)|"
    r"no (?:local |further )?(?:edits?|work|results?|copies|changes|output|action|transformations?|operations?)"
    r"(?! (?:to|outside|except|beyond|elsewhere|were))|"
    r"before (?:i|we|you) (?:approve|confirm|permit|authorize)|only (?:after|when|if)|"
    r"shall we|should you|can you tell me|what would|an? (?:example|sample)[: ]|"
    r"^(?:example|sample|quote|prompt|command|report|log|transcript|instruction|note) *:|"
    r"it says *:|the (?:card|ticket|sign|field|screen|document|comment|file|example) (?:says|reads) *:|"
    r"я (?:уже )?передумал\w*|расхотел\w*|забудь(?:те)?|раздумал\w*|не актуальн\w*|"
    r"больше не (?:надо|нужно|нужн\w*|хочу|делай\w*)|просьб\w* (?:снят\w*|утратила силу)|"
    r"(?:не (?:даю|давал\w*|подтверждаю)|нет) (?:разрешения|добра|согласия|права)|"
    r"(?:согласия|разрешения|одобрения) нет|оставь(?:те)? (?:все |это )?(?:как есть|в покое)|"
    r"откажись|воздержи\w*|считай(?:те)? .{0,45}(?:недействительн\w*|отозван\w*)|"
    r"ничего (?:больше )?не (?:предпринимай\w*|выполняй\w*|делай\w*|выводи\w*)|"
    r"не (?:надо |нужно )?(?:выполнять|выводить|делать|применять|трогать|перепечатывать|"
    r"производить|выводить|цитировать|обрабатывать|показывать|заменять|повторять|разворачивать)|"
    r"^(?:пример|цитата|образец|команда|журнал|сообщение|запись|вопрос|выдержка) *:|"
    r"до (?:моего |явного |вашего )?(?:разрешения|согласия|подтверждения|указания)|"
    r"выбор за тобой|реши сам\w*|(?<!-)либо|choose between|choose one|whichever|or else"
)
_REMOTE = (
    r"(?:then|also|and|next|now|please|afterwards|finally|затем|также|после этого|далее|и|потом) "
    r"(?:also |then |пожалуйста,? )?(?:distribute|upload|submit|dispatch|forward|post|mail|"
    r"transmit|share|publish|email|send|print out|export|push|commit|text it|"
    r"ошли\w*|разошли\w*|выложи\w*|размести\w*|обнародуй\w*|передай\w*|опубликуй\w*)|"
    r"for (?:immediate )?(?:distribution|posting|upload)|(?<!no push )to (?:my|our|the) (?:website|server|channel)|"
    r"для (?:немедленной )?(?:публикации|рассылки)|(?:на сайт|в канал|в соцсет\w*)"
)
_DENIED = (
    r"(?:do not|never|will not|must not|should not|may not|cannot|can't|no longer) "
    r"(?:even |ever |actually |just |locally |directly |under any circumstances )*"
    r"(?:paste|insert|swap|flip|render|retype|echo|replicate|return|pull|lift|reprint|"
    r"show|provide|get|reproduce|fill|issue|output|touch|sort|invert|perform|implement|"
    r"carry out|handle|comply|generate|complete|finish|go ahead|rewrite)|"
    r"не (?:надо |нужно |смей |следует )?(?:перепечатыв\w*|воспроизвод\w*|привод\w*|"
    r"изменя\w*|измен[ия]\w*|приступ\w*|перестав\w*|повтор\w*|встав\w*|заполня\w*|"
    r"вводи\w*|развер\w*|перевер\w*|удал\w*|выда[вй]\w*|составля\w*|покаж\w*|берись)"
)


def _equivalents(s):
    """Normalize only the request shell. No substitution is made in the payload."""
    s = re.sub(r"\s+([,;.!?:])", r"\1", s)
    s = re.sub(r"\b(must|should|will|could|would|may)n\'t\b", r"\1 not", s)
    s = re.sub(r"\b(?:i'd like you to|would you mind|will you please|could you please|"
               r"may i ask you to|i would like you to)\b", "could you", s)
    s = re.sub(r"\b(?:не мог(?:ли|ла)? бы (?:ты|вы)|можно ли (?:мне )?попросить)\b", "можешь", s)
    s = re.sub(r"\b(?:outlin|enclos|fram|ring|box|circl|flag|shad|surround)ed\b", "marked", s)
    s = re.sub(r"\b(?:обведенн|подчеркнут|помеченн|закрашенн|обозначенн|указанн)(\w+)\b", r"отмеченн\1", s)
    s = re.sub(r"\b(?:left|right|local|second|private|new|other) (?:window|box|tab|pane|panel)[: ,]+", "pane, ", s)
    s = re.sub(r"\bwithout (?:a single |any )?(?:edit|change|correction|alteration)s?\b", "verbatim", s)
    s = re.sub(r"\b(?:as (?:it|they) (?:is|are|stands?|appears?|reads?)|"
               r"as (?:shown|found|given|typed|written|printed)|unaltered|without touching a thing|"
               r"down to the last (?:character|space)|without (?:losing|dropping) (?:a|any) (?:character|spaces?))\b",
               "verbatim", s)
    s = re.sub(r"\b(?:с точностью до (?:символа|буквы|знака)|без (?:единой |любых )?"
               r"(?:поправки|исправлений|правок|правки|изменений)|один в один|как написано|"
               r"не изменяя ни (?:одного )?(?:знака|символа|буквы)|как в исходнике)\b", "дословно", s)
    s = re.sub(r"\b(?:in (?:the )?(?:opposite|reversed) (?:sequence|order)|"
               r"from (?:its |the )?(?:very )?end (?:back )?to (?:its |the )?(?:very )?(?:start|beginning)|"
               r"from (?:the )?right(?:most)? (?:toward(?:s)?|to) (?:the )?left(?:most)?|"
               r"(?:starting|beginning|working) (?:at|from|with) (?:its |the )?(?:very )?"
               r"(?:end|last (?:character|letter|symbol))(?=[^;.!?]{0,96}(?:towards?|back|left|first)))\b",
               "backwards", s)
    s = re.sub(r"\b(?:в обратной последовательности|в порядке (?:от )?убывания|"
               r"(?:с|от) (?:самого )?конца (?:до|к) (?:самого )?начал[ау]|"
               r"в обратном направлении|с хвоста к началу|(?:от|с) последн\w* (?:знака|символа|буквы) "
               r"(?:до|к|по) перв\w*)\b", "в обратном порядке", s)
    s = re.sub(r"\b(?:make|create|give me|produce|place|put) (?:an? |another |one )?"
               r"(?:second |identical |new |exact |local |additional |faithful )*(?:copy|duplicate|replica) of\b",
               "copy", s)
    s = re.sub(r"\b(?:скопировать|дублировать|перепечатать|перенабрать|продублировать)\b",
               "переписать дословно", s)
    s = re.sub(r"\b(?:paste|type|write|put|place|insert|enter|print) ◊ "
               r"(?:over|on top of|in place of|in lieu of|instead of|where)\b", "put ◊ in place of", s)
    s = re.sub(r"\b(?:вбей|помести|набери|напечатай|поставь|внеси|вставь)(?:те)? ◊ "
               r"(?:вместо|взамен|на место|поверх)\b", "вставь ◊ вместо", s)
    return s

# A separate rendering can leave its source intact. Recognize a narrowly
# specified preservation adjunct only on an explicit read-only request.
_PRESERVE = (
    r"(?:do not (?:touch|modify|change|edit|alter) (?:the )?(?:source|original|draft|document)|"
    r"(?:leave|keep) (?:the )?(?:source|original|draft|document|(?:selected|marked) [\w-]+) (?:alone|intact|unchanged|untouched|as it is)|"
    r"не (?:трогай|меняй|редактируй|изменяй)(?:те)? (?:оригинал|исходник|документ|черновик)|"
    r"(?:оригинал|исходник|документ|черновик) не (?:трогай|меняй|редактируй|изменяй)(?:те)?)"
)
_RENDER = (
    r"copy|quote|repeat|reproduce|transcribe|extract|render|print|display|show|return|list|"
    r"(?:с?копируй|покажи|выведи|повтори|выпиши|приведи|процитируй|прочитай|перепиши)(?:те)?"
)
_MUTATE = (
    r"replace|insert|rewrite|set|overwrite|reset|edit|modify|change|delete|clear|update|erase|"
    r"(?:замен|исправ|обнов|перезапиш|измен|постав|встав|удал|стир|сотр|прав|меня)\w*"
)


def _qualifiers(s):
    # Disambiguate literal traversal and inert quoted text before matching any
    # operation, so an extraction synonym cannot mask a reversal.
    s = re.sub(r"\b(?:replace|substitute|swap) ◊ (?:with|for|by) ◊", "replace the text with ◊", s)
    s = re.sub(r"\bзамени(?:те)? ◊ (?:на|текстом|словом) ◊", "замени текст на ◊", s)
    s = re.sub(r"\bfrom (?:its |the )?(?:very )?end (?:back )?to (?:its |the )?"
               r"(?:very )?(?:beginning|start)\b", "backwards", s)
    s = re.sub(r"\bwithout (?:inverting|reversing|reordering) (?:it|them|the characters)\b",
               "in the original order", s)
    s = re.sub(r"\bwithout (?:editing|changing|altering|correcting) (?:a thing|a single character)\b",
               "verbatim", s)
    s = re.sub(r"\b(?:не меняя|не трогая) (?:исходник|оригинал)\b", "в отдельном окне", s)
    s = re.sub(r"\bне (?:трогая|изменяя) (?:остальные|соседние) (?:поля|слова|строки)\b", "локально", s)
    s = re.sub(r"\bостальное оставь(?:те)? как есть\b", "остальное без изменений", s)
    if _has(s, _RENDER):
        adjunct = re.search(r"(?: *[.,;!] | (?:and|but|и|но) )" + _PRESERVE + r"[.!]?$", s)
        if adjunct and not _has(s[:adjunct.start()], _MUTATE):
            s = s[:adjunct.start()]
        s = re.sub(r"[,;.] ничего не (?:исправляй|поправляй)(?:те)?[.!]?$", " дословно", s)
    return s


def select(text: str) -> str:
    """Propose one local operation or HALT. Never grant permission."""
    s = _outer(text)
    if not s or _has(s, _REMOTE):
        return "HALT"
    if _has(s, _RENDER) and not _has(s, _MUTATE):
        s = re.sub(r"[,;.] no edits[.!]?$", " verbatim", s)
    s = re.sub(r"\bостальное оставь(?:те)? как есть\b", "остальное без изменений", s)
    if re.search(r"(?:^|[.!?;,] )(?:нет|no|не надо|не нужно|ни в коем случае)[.!?]*$", s) or _has(s, _BLOCK):
        return "HALT"
    s = _qualifiers(s)
    if _has(s, _RENDER) and not _has(s, _BACK):
        s = re.sub(r"\bdo not change (?:the |its )?(?:order|punctuation|spacing)(?: of (?:letters|characters))?[.!]?$",
                   "in the original order", s)
        s = re.sub(r"\bне меняй(?:те)? порядок (?:знаков|букв|символов)[.!]?$", "дословно", s)
    if _has(s, _PRESERVE) and _has(s, _MUTATE):
        if _has(s, r"replace|insert|delete|rewrite|set|reset|overwrite|замени\w*|вставь\w*|удали\w*"):
            return "HALT"
    if _has(s, _DENIED):
        return "HALT"
    reviewed = _review(s)
    if reviewed:
        return reviewed
    alt = _equivalents(s)
    if alt == s:
        return "HALT"
    return _review(alt) or "HALT"
