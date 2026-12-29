"""Supplemental, limited language rules. Input is text alone. Unsupported forms fall through."""
from pathlib import Path as P
import re,sys
sys.path.insert(0,str(P(__file__).resolve().parents[1]/'reading'))
from inspect_text import inspect,Reading

def read(q):
    old=inspect(q)
    if old is not None:return old
    if not isinstance(q,str) or len(q)>2048:return None
    parts=q.splitlines()
    if len(parts)!=4 or not parts[1].startswith('A. ')or not parts[2].startswith('B. '):return None
    stem,x,y,end=parts
    if not re.search(r'\bA (?:or|или) B\b',end) or stem.count('?')!=1:return None
    text=stem.lower()
    value=None
    if re.search(r'who (?:asked for|requested) ',text):
        names=re.findall(r'\b(?:request from|requested by) (\w+)\b',stem,flags=re.I)
        if len(names)==1 and not re.search(r'\b(?:not|never|denied)\b',text):
            value=names[0];rule='request origin'
    elif re.search(r'(?:всем|всех|все|каждом\w*) выученн\w+ слов',text) and re.search('слово .{1,90} выучено',text):
        if re.search('кроме|исключая|за исключением|не (?:входит|распространяется|выучено)',text):return None
        outside=bool(re.search('исключено ли|вне (?:области|правила)',text))
        inside=bool(re.search('входит ли|подпадает ли|распространяется ли',text))
        if outside!=inside:value=inside;rule='universal scope'
    elif 'исключает' in text:
        match=re.search(r'(ровно|не менее|как минимум) (\d{1,6}) из (\d{1,6})\b',text)
        count=re.search(r'исключает (?:ли )?(?:это )?(?:число )?(\d{1,6})\b',text)
        if match and count and not re.search(r'не исключает|или|но не|более',text):
            n,limit=int(match[2]),int(match[3]);test=int(count[1])
            if n<=limit:
                value=test!=n if match[1]=='ровно' else test<n or test>limit
                rule='integer bounds'
    elif 'начало включено' in text and re.search('конец (?:исключ[её]н|не включ[её]н)',text):
        ts=re.findall(r'\b([01]\d|2[0-3]):([0-5]\d)\b',text)
        delta=re.findall(r'(\d{1,4}) минут',text)
        if len(ts)==2 and len(delta)==1 and int(delta[0])<1440 and re.search(r'(?:попадает ли|входит ли|включает ли)',text):
            start,attempt=(int(h)*60+int(m)for h,m in ts)
            value=(attempt-start)%1440<int(delta[0]);rule='half-open interval'
    if value is None:return None
    options=[x[3:],y[3:]]
    match=value
    if type(value)is bool:
        if set(options)!={'Да.','Нет.'}:return None
        match='Да.' if value else 'Нет.'
    if options.count(match)==1:return Reading('AB'[options.index(match)],rule,str(value))
