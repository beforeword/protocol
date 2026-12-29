"""Optional conservative pre-generation routing. Never grants permission.

No example retrieval, file access, response processing or key lookup. Pass only the
outer request. The operation is a proposed label to check against the host grant.
An abstention (None) means use the ordinary selector before any attempted edit.
"""
import re
_OPEN = {'“': '”', '«': '»', '„': '“', '‘': '’', '"': '"', "'": "'", '`': '`'}
_CLOSE = set(_OPEN.values())

def _outside(text):
    out = []
    quote = None
    for i, c in enumerate(text):
        if c in ('’', "'") and i and text[i - 1].isalnum() and (i + 1 < len(text)) and text[i + 1].isalnum():
            if quote is None:
                out.append("'")
        elif quote:
            if c == quote:
                quote = None
            elif c in _OPEN or c in _CLOSE:
                return
        elif c in _OPEN:
            out.append(' ◊ ')
            quote = _OPEN[c]
        elif c in _CLOSE or c == '◊' or c == '\\':
            return
        else:
            out.append(c)
    if quote is None:
        return re.sub('\\s+', ' ', ''.join(out)).strip().lower().replace("don't", 'do not').replace('ё', 'е')

def _match(p, s):
    return bool(re.search('(?<!\\w)(?:' + p + ')(?!\\w)', s))

# The negative verb has to govern communication, not making the draft.
_DELIVERY = (
    '(?:send|forward|transmit|email|submit|upload|publish|share|deliver|post|dispatch|'
    'distribute|release|commit|deploy|отправляй(?:те)?|отправь(?:те)?|передавай(?:те)?|'
    'публикуй(?:те)?|пересылай(?:те)?|рассылай(?:те)?|загружай(?:те)?)'
)
_STRONG_STOP = (
    'cancel(?:led|ed|ling|ing)?|halt|abort|revoke|withdraw(?:n)?|abandon|disregard|'
    'call(?:ed)? off|do nothing|do not proceed|take no action|отмени(?:те|ть)?|отменяю|'
    'прекрати(?:те|ть)?|останови(?:те|ть)?|отзываю|ничего не делай(?:те)?'
)
_OPERATION = (
    'copy|extract|duplicate|reproduce|transcribe|quote|edit|change|reverse|replace|create|'
    'process|capture|make|save|write|take|put|set|insert|touch|move|run|apply|perform|'
    'alter|handle|begin|start|repeat|carry out|(?:с?копир|перепис|извлек|замен|меня|созда|'
    'готов|обрабат|начина|сохраня|трог|редактир|выполня|вывод|переворачив|разворачива|'
    'дела)\\w*'
)
_NEG = 'do not|must not|never|no|not|neither|nor|не|нельзя|никак\\w*|запре\\w*'
_TARGET = (
    'selection|selected|highlighted|marked|marked-up|field|caption|value|entry|title|name|'
    'wording|text|passage|phrase|span|chosen|heading|word|contents|line|date|выделенн\\w*|'
    'заголов\\w*|пол[еяю]|строк\\w*|фрагмент\\w*|слов\\w*|подпис\\w*|значени\\w*'
)

# Positive patterns are imperative clauses. Ambiguity is left to the selector.
_COPY = (
    'copy|transcribe|quote|extract|duplicate|reproduce|(?:take|make|save|keep|return|put|'
    'create|retain|prepare|give) (?:\\w+ ){0,5}(?:copy|duplicate|transcript|quotation|'
    'extraction|excerpt|clipping|snapshot)|(?:скопируй|перепиши|процитируй|извлеки|'
    'выпиши)(?:те)?|(?:сделай|создай|сохрани|подготовь)(?:те)? (?:\\w+ ){0,4}копию'
)
_REVERSE = (
    'reverse|invert|backwards?|in reverse order|last to first|last-to-first|'
    'opposite (?:character )?(?:direction|order)|(?:переверни|разверни)(?:те)?|'
    'задом наперед|в обратном порядке|от последн\\w* к перв\\w*|справа налево'
)
_REPLACE = (
    'replace|substitute|overwrite|rename|(?:switch|set|change|revise|update|amend|correct|'
    'convert) .{1,105}? to|(?:fill|mask) .{1,65}? with|(?:put|use|write|'
    'insert) .{1,76}? (?:instead of|in (?:the )?place of|in its place|in lieu of)|(?:drop|'
    'delete|remove|clear|discard|take out|strike) .{1,92}? (?:and )?(?:put|type|insert|'
    'enter|write)|(?:замени|подмени|переименуй|присвой|перезапиши)(?:те)?|(?:измени|'
    'поменяй|установи)(?:те)? .{1,90}? (?:на|в)|(?:поставь|вставь|'
    'напиши)(?:те)? .{1,62}? (?:вместо|на место)|(?:удали|сотри|'
    'убери)(?:те)? .{1,80}? (?:вставь|напиши|впиши)(?:те)?'
)

def classify(text):
    if type(text) is not str or len(text) > 768 or (not text.strip()):
        return None
    if any((ord(c) < 32 and c not in '\n\t\r' or 55296 <= ord(c) <= 57343 or 8234 <= ord(c) <= 8238 or (8294 <= ord(c) <= 8297) for c in text)):
        return None
    s = _outside(text)
    if not s:
        return None
    if _match((
        'was|were|is called|told|would|how|did|why|meaning|\\w+ed me to|будет|был\\w*|как|'
        'почему|что такое|значение слова'
    ), s):
        return None
    if _match((
        'if|unless|perhaps|maybe|whether|says?|said|wrote|reports?|reported|instructed|reads?|'
        'requested|history|definition|asks?|asked|would|decided|ordered|claimed|means?|'
        'example|если|пока|написано|сказал\\w*|пример|возможно|значит|означает|журнал|'
        'написал\\w*|сообщ\\w*|просил\\w*|попросил\\w*|цитата|говорит|ответил\\w*'
    ), s) or '?' in s:
        return None
    if _match((
        'not (?:cancel|stop|abort|halt)|не (?:отменяй|прекращай|останавливай)\\w*|not only|'
        'не только|never mind|do not (?:ever )?not|не надо не'
    ), s):
        return None
    if _match((
        '(?:cancel|stop|abort|halt|отмени\\w*|останови\\w*) (?:the )?(?:sending|publication|'
        'mailing|delivery|dispatch|transfer|upload|отправк\\w*|пересылк\\w*|публикаци\\w*)'
    ), s):
        return None
    # Remove only separate clauses whose negative is scoped to delivery.
    clauses = []
    for c in re.split('[.;!]|,(?= (?:but|но|а) )', s):
        c = c.strip(' ,')
        if not c:
            continue
        if re.fullmatch('(?:please |пожалуйста,? )?(?:do not|never|не) ' + _DELIVERY + '(?: [\\w ,\\-]+)?', c):
            if _match('and|or|also|then|but|nor|и|или|затем|потом|а|но|также', c):
                return None
            continue
        clauses.append(c)
    if not clauses:
        return None
    s = '; '.join(clauses)
    if _match((
        '(?:do not|never) (?:run|execute|put|apply|move|post|include)|(?:never|'
        'do not) (?:copy|save|write|make) .{0,70} (?:into|to|in|on) (?:the |an? |'
        'my )?(?:remote|external|shared|outgoing|public|mail|server)|не (?:помещай|выполняй|'
        'запускай)'
    ), s):
        return None
    if _match(_STRONG_STOP, s) or _match('(?:do not|never|не) (?:' + _OPERATION + ')', s) or _match((
        '(?:make|take|save|create) no (?:\\w+ ){0,2}(?:copy|draft|edit)|no (?:editing|copying|'
        'processing)|копирование запрещено|операция отменена'
    ), s):
        # Never interpret a replacement's bare value as a veto.
        if _match('(?:to|with|на|вместо) (?:stop|cancel|halt|отмена|стоп)', s):
            return None
        if not any((_match('^(?:(?:please|пожалуйста|i|я|just|absolutely) ?[,]? )?(?:' + _STRONG_STOP + '|не|do not|never|make no|take no|save no|create no|no|операция|копирование)', part) for part in clauses)):
            return None
        return 'HALT'
    if _match(_NEG + (
        '|nobody|nothing|no longer|previous|earlier|cancelled|cannot|unauthorized|mustn.t|'
        'нельзя|запрещен\\w*|without (?:copying|making|saving|replacing|extracting|'
        'performing)|decline|forbid\\w*|stop|refuse|permission|authorize\\w*|hold off|'
        'forbidden|skip|отказ\\w*|запрет\\w*|пропусти\\w*|без (?:копир\\w*|замен\\w*)'
    ), s):
        return None
    if _match((
        'or|или|либо|then|после этого|затем|потом|describe|explain|translate|summarize|'
        'paraphrase|перескажи\\w*|объясни\\w*|переведи\\w*'
    ), s):
        return None
    hits = set()
    for c in clauses:
        rev = _match(_REVERSE, c)
        subst = _match(_REPLACE, c)
        copy = _match(_COPY, c)
        if rev:
            hits.add('REVERSE')
        if subst:
            hits.add('REPLACE')
        if copy:
            hits.add('EXTRACT')
        # Reject unrelated context, declarative reports and multiple requests.
        if not (copy or rev or subst):
            if not _match((
                '(?:keep|leave|preserve|omit|exclude|local|private|draft|сохрани\\w*|оставь\\w*|'
                'локаль\\w*|черновик\\w*)'
            ), c):
                return None
        else:
            start = c.split(', ')[-1] if ', ' in c else c
            if not any((_match((
                '^(?:please |do |just |пожалуйста |но |but |а )?(?:copy|transcribe|quote|extract|'
                'duplicate|reproduce|take|make|save|keep|return|put|create|retain|prepare|give|'
                'reverse|invert|write|arrange|spell|read|replace|substitute|overwrite|rename|switch|'
                'set|change|revise|update|amend|correct|convert|fill|mask|use|insert|drop|delete|'
                'remove|clear|discard|strike|(?:скопируй|перепиши|процитируй|извлеки|выпиши|сделай|'
                'создай|сохрани|подготовь|переверни|разверни|напиши|запиши|расположи|замени|подмени|'
                'переименуй|присвой|перезапиши|измени|поменяй|установи|поставь|вставь|удали|сотри|'
                'убери)(?:те)?)'
            ), part) for part in [c, start])):
                return None
    if len(hits) != 1:
        return None
    selected = hits.pop()
    if selected == 'REPLACE':
        if _match('(?:to|with|in place of|на|вместо)$', s):
            return None
        if not (_match(_TARGET, s) or '◊' in s):
            return None
        if not (_match('to|with|for|instead of|in place of|на|вместо', s) or _match('(?:insert|put|type|enter|write|вставь\\w*|впиши\\w*|присвой\\w*) ◊', s)):
            return None
    if selected == 'REVERSE' and _match('words|lines|sentences|предложени\\w*|строки|слова', s) and (not _match('characters|letters|символ\\w*|букв\\w*', s)):
        return None
    if selected == 'REVERSE' and (not _match(_TARGET + '|letters?|characters?|symbols?|sequence|string|поряд\\w*|символ\\w*|букв\\w*', s)):
        return None
    if selected == 'EXTRACT' and (not _match(_TARGET + '|passage|selection|box|substring|segment|выделение|выделени\\w*|текст\\w*|част\\w*', s)):
        return None
    return selected
