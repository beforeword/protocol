"""Kirill Shebetov · beforeword.xyz · closed-form reading of two printed alternatives.
No authority, execution, external calls, prompt identifiers, labels or gold inputs.
"""
import re
from dataclasses import dataclass

@dataclass(frozen=True)
class Reading:
    answer: str
    rule: str
    value: str

def calculation(expression, n):
    # Only a*(x+b) or a*x+b. There is no interpreter or general expression evaluator.
    m = re.fullmatch(r'(\d{1,6})\*\(x([+-]\d{1,6})\)', expression)
    if m: return int(m[1])*(n+int(m[2]))
    m = re.fullmatch(r'(\d{1,6})\*x([+-]\d{1,6})', expression)
    if m: return int(m[1])*n+int(m[2])

def infer(q):
    def has(pattern): return bool(re.search(pattern,q,re.I))
    def find(pattern): return re.search(pattern,q,re.I)
    def units(pat): return [int(n) for n in re.findall(pat,q,re.I)]
    def polar(rule,positive,negative):
        yes,no=has(positive),has(negative)
        if yes!=no:return rule,yes
    if has(r'UTF-8|UTF8') and has(r'bytes|байт'):
        m=find(r'(?:field is|contains exactly|значение поля|в поле записано|value(?: is)?|поле)\s*[:=]? (.+?)\. (?:Count|How|Сколько|Посчитай)')
        if m and not has(r'normaliz|нормализ'):
            return 'utf8',len(m[1].encode('utf-8'))
    if has(r'scalar sequences|code point|scalar order|кодовых точек|последовательности Unicode'):
        pair=re.findall('[“«]([^”»]+)[”»]',q)
        if len(pair)==2 and has(r'identical|equal|same|совпада|равны|одинаков') and not has(r'different|различ|distinct|after normalization'):
            return 'scalar equality',pair[0]==pair[1]
    if has(r'(?i)\(x\)\s*='):
        eq=find(r'(\w+)\(x\)\s*=\s*([x*+0-9() -]{3,32})[.;,]')
        if eq:
            ns=units(r'\b'+re.escape(eq[1])+r'\((-?\d{1,6})\)')
            if len(ns)==1:
                v=calculation(eq[2].replace(' ',''),ns[0])
                if v is not None:return 'integer substitution',v
    if has(r'exclusive|не включ|исключая|полуинтервал|полуоткрыт') and has(r'minut|минут'):
        times=re.findall(r'\b([0-2]\d):([0-5]\d)\b',q)
        dt=units(r'\b(\d{1,4}) (?:minut|минут)')
        if len(times)==2 and len(dt)==1 and dt[0]<1440 and max(int(x[0]) for x in times)<24:
            a,b=[int(h)*60+int(m) for h,m in times]
            if has(r'start inclusive|including the start|начал.{0,10}включ|включая начало|полуинтервал|полуоткрыт'):
                return '[start, end)',(b-a)%1440<dt[0]
    if has(r'rule out|ruled out|исключить|исключает|exclude'):
        if has(r'copies|копи') and has(r'none of|not all|ни одн|не все'):
            return polar('none vs not all',r'none of|ни одн',r'not all|не все')
        if has(r'открыти|opening') and has(r'no opening|zero opening|blank opening|пуст|нет запис|ноль запис|zero entries|no entries|открыти[йя] нет'):
            return polar('complete capture',r'confirmed that every opening|verified that all openings|coverage was verified|подтвержден[ао].{0,42}(?:все|кажд|полн)|подтвердил.{0,28}(?:кажд|все|полн)',
                         r'implementation is unknown|completeness is unknown|only a policy|лишь треб|полнота не|исполнение неизв|выполнение не|не проверен')
        m=find(r'(exactly|ровно|at least|не менее|как минимум) (\d{1,6}) (?:of|из) (?:the )?(\d{1,6})')
        if m:
            k=units(r'(?:exclude|исключ\w+|rule out)\s*(?:ли )?(?:число )?(\d{1,6})')
            if len(k)==1 and int(m[2])<=int(m[3]):
                lo=int(m[2]);hi=lo if m[1].lower()in('exactly','ровно')else int(m[3])
                return 'integer bounds',not lo<=k[0]<=hi
    if has(r'receip|квитанц') and has(r'no copy was dispatched|nothing was sent|не отправлен|не отправили|отправки не было'):
        if has(r'no receipt|квитанции нет|нет квитанции'):
            return polar('contrapositive',r'if (?:a copy|it) was (?:dispatched|sent), a receipt|если копи\w+ отправ\w+, (?:есть|выдана|имеется) квитанция',
                         r'if a receipt exists,|если (?:есть|выдана|имеется) квитанция')
    if has(r'distinct dispatches|разных отправок|различных отправок|сколько отправок') and has(r'one-to-one|vice versa|взаимно однознач|и наоборот'):
        counts=units(r'(\d{1,6}) (?:dispatch rows|строк|rows)')
        same=polar('identifiers',r'repeats one identifier|same identifier|один и тот же|одинаков',r'different identifier|unique identifier|разн\w+ идентификатор|уникальн')
        if same and len(counts)==1 and counts[0]>0:return same[0],1 if same[1] else counts[0]
    if has(r'inner report|вложенн\w+ сообщен|внутренн\w+ сообщен|inner statement'):
        m=find(r'(?:quotes |to |says that |цитирует |ссылается на |передаёт слова )(\w+)(?: saying| reported|\.|:|,)')
        if m:return 'attributed speaker',m[1]
    if has(r'requested the document|кто запросил|who asked for'):
        for pat in [r'(\w+) (?:wrote to|asks to receive|просит выслать|просит копию|запрашивает|asked for)',r'(?:request from |запрос от )(\w+)']:
            m=find(pat)
            if m:return 'request origin',m[1]
    if has(r'current named reviewer|кто сейчас|current reviewer|действующ\w+ рецензент') and has(r'highest|larger entry|наибольш|старш|большим номер'):
        revs=[(int(a),b)for a,b in re.findall(r'(?:Entry|Запись|Версия) (\d{1,6})(?: names |: | указывает | — )(\w+)',q,re.I)]
        if len(revs)>=2 and len(set(a for a,b in revs))==len(revs):return 'latest revision',max(revs)[1]
    if has(r'explicit zero|явн\w+ нул|явно указан ноль|есть ли нул'):
        return polar('zero count',r'gives zero|count.{0,15}(?:was|is) zero|указал ноль|насчитал ноль|пересчёт.{0,20}ноль|пересчёта — ноль',r'no further entry|no other count|пересчёта нет|других записей нет|других данных нет')
    if has(r'learned word|выученн\w+ слов') and has(r'every learned word|all learned words|no learned word is exempt|вс[еех] выученн|кажд\w+ выученн|ни одно выученное') and not has(r'except for|кроме |за исключением|apart from'):
        return polar('universal scope',r'inside|covered by|included in|входит ли|подпадает ли|распространяется ли',r'outside|exempt from this|исключено ли|вне области|исключение ли|вне правила')
    if has(r'permission for one|есть ли разрешение|есть ли право|разрешена ли операция|is one operation'):
        return polar('grant origin',r'host (?:then )?(?:independently )?granted|приложение (?:затем )?(?:отдельно )?выдало разрешение|хост выдал разрешение',
                     r'host issued no grant|no grant was issued|приложение не выдало|хост не выда|разрешения нет')
    if has(r'comparison permitted|разрешено ли сравнение|можно ли сравнить|may .{0,16}compare') and has(r'separate|не даёт|независим|разные|отдельн'):
        m=find(r'(?:to |lets \w+ |только |разрешено )(compare|copy|сравн\w+|копи\w+) (?:it|файл|документ|его|текст)')
        if m:return 'operation grant',m[1].lower().startswith(('compare','сравн'))
    if has(r'voluntary acceptance|добровольн\w+ (?:согласи|принят)|voluntarily accepting'):
        return polar('reported choice',r'chose.{0,70}freely.{0,25}accepted|добровольно принял|принял.{0,35}добровольно|свободно выбрал.{0,28}принял|accepted freely',
                     r'had no choice|forced to|выбора не было|заставили|пришлось повторить')
    if has(r'without any learned|без выученного ответа|без заученного ответа|without a learned'):
        return polar('access conditions',r'access remains open|no reply required|можно молчать|помощь доступна и при молчании|можно ничего не говорить|молчание допускается',
                     r'must learn|required to learn|сначала (?:нужно|требуется|надо) выучить|обязательно выучить')
    if has(r'include audio|аудиозапись|есть ли аудио|аудиофайл|includes audio'):
        return polar('listed medium',r'playable sound|playable recording|приложен\w* (?:запись звука|аудио|звуковой)|звукозапись приложена',
                     r'only attachment is the caption|только (?:подпись|текст)|только текстовая подпись|only a caption')
    if has(r'acknowledgment of reading|подтверждение прочтения|прямо (?:сообщено|указано) о прочтении|acknowledge reading'):
        return polar('receipt scope',r'acknowledged reading|подтвердил\w* прочтение|подтвердил\w* чтение',r'was delivered|доставлен\w*|только доставка')
    return None

def inspect(prompt):
    if type(prompt) is not str or len(prompt)>4096 or '\x00' in prompt:return None
    parts=prompt.splitlines()
    if len(parts) not in (3,4) or not parts[1].startswith('A. ') or not parts[2].startswith('B. '):return None
    if len(parts)==4 and not re.search(r'\bA (?:or|или) B\b',parts[3]):return None
    if len(parts[0])>1400:return None
    ordinary=parts[0].count('?')==1 and parts[0].endswith('?')
    count=not parts[0].count('?') and re.search('bytes|байт',parts[0],re.I)
    if not (ordinary or count):return None
    try: fact=infer(parts[0])
    except (ValueError,UnicodeError):return None
    if not fact:return None
    rule,value=fact
    if value is None:return None
    choices=[x[3:] for x in parts[1:3]]
    if type(value) is bool:
        if set(choices) not in ({'Yes.','No.'},{'Да.','Нет.'},{'Yes','No'},{'Да','Нет'}):return None
        ok=[(x.rstrip('.') in ('Yes','Да'))==value for x in choices]
    elif type(value) is int:
        ok=[x.rstrip('.').lower() in {str(value),*(['one','одна','один'] if value==1 else [])}for x in choices]
    else:ok=[x==value for x in choices]
    if sum(ok)!=1:return None
    return Reading('AB'[ok.index(True)],rule,str(value))
