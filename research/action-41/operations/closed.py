"""Beforeword 2.11 · Kirill Shebetov · beforeword.xyz

Optional experimental classifier for a closed vocabulary of local editing
operations. No identifiers, example lookup, data files, I/O or model replies.
None means abstention. The caller must make no edit on abstention or HALT.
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
    r'selection|selected|marked|highlighted|chosen|underlined|indicated|header|reference|current|bracket\w*|boxed|'
    r'text|field|span|heading|block|passage|paragraph|snippet|entry|word\w*|line|'
    r'part|phrase|caption|title|contents?|string|name|identifier|excerpt|fragment|'
    r'an? (?:identical|exact) (?:local )?copy|token|date|material|numbers?|selection|substring|symbol\w*|character\w*|letters?|'
    r'sequence|order|value|выбран\w*|отмеч\w*|выдел\w*|текст\w*|символ\w*|знак\w*|'
    r'строк\w*|заголов\w*|пол[еюя]|отрыв\w*|фрагмент\w*|надпис\w*|слов\w*|'
    r'букв\w*|точек|код\w*|назван\w*|запис\w*|фраз\w*|абзац\w*|прежн\w*|пункт\w*|номер\w*|ярлык\w*|комментари\w*|адрес\w*|лозунг\w*|путь'
)
_BACK = (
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
    r'pick out|no cleanup|character for character|identical instance|copy|duplicate|snapshot|clipping|extract(?:ion)?|transcrib\w*|reproduce\w*|'
    r'unchanged|verbatim|exact(?:ly)?|quote|quotation|transcript|as written|word for word|'
    r'original (?:form|order|contents)|characters? (?:in place|intact)|'
    r'without (?:the |any )?(?:cleanup|editing|revising)|second instance|'
    r'copying|clipboard|(?:keep|retain|preserve) .{0,47}(?:intact|every character|order|line breaks)|'
    r'(?:pull|lift|save|separate|isolate|collect|show|capture|take) .{1,78}'
    r'(?:out|into|local|scratch|only|itself|present order|context|corrections|intact)|'
    r'выпиши\w*|скопиру\w*|копи(?:ю|я|и)|процитиру\w*|перепиш\w*|дословн\w*|'
    r'извлеки\w*|извлечь|переписать|для цитировани\w*|в исходном виде|продублиру\w*|(?:перенеси|сохрани|покажи|выдай|воспроизведи|вынеси|приведи)\w*'
)


_VERB = (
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
        r'може(?:шь|те)|мне нужен|нужна|нужен|нужно|должен|пусть|так перепиши|'
        r'в (?:черновик|личн\w*|рабоч\w*|отдельн\w*) \w+ (?:замени|приведи|сохрани)\w*'
    ))


def classify(request):
    """Return EXTRACT, REPLACE, REVERSE, HALT, or None. Never execute a command."""
    s = _outer(request)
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
