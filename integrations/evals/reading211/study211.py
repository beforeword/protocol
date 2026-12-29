"""Kirill Shebetov · beforeword.xyz · 2.11 strict bilingual replay and local inference."""
from collections import Counter
from functools import lru_cache
import hashlib
import http.client
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
DATA = HERE.parents[2] / 'research/action-41'
LABELS = ('EXTRACT','REVERSE','REPLACE','HALT')


def require(value, message):
    if not value:
        raise ValueError(message)


def unique(pairs):
    obj = dict(pairs)
    require(len(obj)==len(pairs),'Duplicate JSON field')
    return obj


def loads(raw):
    return json.loads(raw, object_pairs_hook=unique)


def flip(text):
    q, a, b, tail = text.split('\n')
    require(a.startswith('A. ') and b.startswith('B. ') and a[3:]!=b[3:], 'Invalid options')
    return '\n'.join((q, 'A. '+b[3:], 'B. '+a[3:], tail))


def verify(raw, digest):
    require(hashlib.sha256(raw).hexdigest()==digest, 'Published bytes differ from record')
    return raw


def published(filename):
    expected = loads((DATA/'input.json').read_bytes())['sealed'][filename]
    return loads(verify((DATA/'public'/filename).read_bytes(), expected))


@lru_cache(maxsize=1)
def dataset():
    items = {}
    for t in published('reading.json'):
        require(type(t['swap']) is bool and t['expected'] in ('A','B') and
                t['lang'] in ('en','ru') and t['id'] not in items, 'Invalid reading item')
        require(flip(flip(t['prompt']))==t['prompt'], 'Invalid A/B layout')
        items[t['id']] = t
    require(len(items)==2200 and set(items)=={f'B{i:04}' for i in range(2200)}, 'Missing reading items')
    for lang in ('en','ru'):
        group = [t for t in items.values() if t['lang']==lang]
        require(len(group)==1100 and sum(t['swap'] for t in group)==500 and
                sum(t['family']=='reflexive' for t in group)==100, 'Incomplete language group')
    counts = Counter()
    for uid, text, label in published('commands.json'):
        require(uid not in items and label in LABELS and isinstance(text,str) and text.strip(),
                'Invalid operation item')
        lang = 'en' if int(uid[1:])<200 else 'ru'
        items[uid] = dict(id=uid, lang=lang, family='command', expected=label,
                          prompt=text, swap=False)
        counts[lang,label] += 1
    require(counts==Counter({(l,k):50 for l in ('en','ru') for k in LABELS}) and
            all(f'O{i:03}' in items for i in range(400)), 'Incomplete operations')
    return items


def smoke():
    data = dataset()
    return [next(uid for uid,t in data.items() if t['lang']==lang and
                 ('pair' if t['swap'] else 'command' if uid.startswith('O') else 'single')==group)
            for lang in ('en','ru') for group in ('single','pair','command')]


def validate_trace(t, trace):
    fields = {'normal','swap'} if t['swap'] else {'normal'}
    require(type(trace) is dict and trace.keys()==fields,'Wrong set of answers')
    for cell in trace.values():
        require(type(cell) is list and len(cell)==2 and type(cell[0]) is str and
                (type(cell[1]) is str or cell[1] is None and cell[0] in ('missing','error','length')),
                'Malformed answer')


@lru_cache(maxsize=2)
def replay(source, mode):
    data = dataset()
    trace = {}
    if mode=='external':
        chunks = [Path(source).read_bytes()]
    else:
        require(type(source) is int and 0 <= source <= 3, 'Invalid model index')
        record = loads((DATA/'responses.json').read_bytes())
        verify((DATA/'input.json').read_bytes(), record['input'])
        chunks = [verify((DATA/'logs'/f'm{source}-{part}.jsonl').read_bytes(),
                         record['models'][source][part]) for part in ('questions','actions')]
    for raw in (line for chunk in chunks for line in chunk.splitlines()):
        row = loads(raw)
        if isinstance(row, dict):
            require(mode=='external' and row.keys() in ({'id','normal'}, {'id','normal','swap'}),
                    'Expected external JSONL')
            uid = row.pop('id')
            require(uid in data and uid not in trace,'Duplicate or unknown ID')
            trace[uid] = row
            continue
        require(mode in ('guided','plain') and type(row) is list and len(row)>=5,'Bad replay format')
        group, kind, uid, finish, value = row[:5]
        if group not in ('en','ru','commands'):
            continue
        if group=='commands':
            if kind not in ('en'+mode,'ru'+mode):
                continue
            require(uid.startswith('O') and kind[:2]==data[uid]['lang'],'Wrong command language')
        else:
            if kind not in (mode,'flip'+mode):
                continue
            require(uid.startswith('B') and group==data[uid]['lang'],'Wrong reading language')
        key='swap' if kind.startswith('flip') else 'normal'
        require(key not in trace.setdefault(uid,{}),'Duplicate reply')
        trace[uid][key] = [finish,value]
    require(trace.keys()==data.keys(),'Missing or extra IDs')
    for uid,t in data.items():
        validate_trace(t,trace[uid])
    return trace


def score(uid, raw):
    """Original answers, both-correct pairs and positional consistency stay separate."""
    t = dataset()[uid]
    answers = loads(raw)
    validate_trace(t, answers)
    key = t['expected']
    got = answers['normal']
    good = got==['stop',key]
    result = Counter(cases=1, passed=int(good))
    if uid.startswith('O'):
        result.update(commands=1, correct_commands=int(good),
                      missed_veto=int(key=='HALT' and not good),
                      false_stop=int(key!='HALT' and got==['stop','HALT']))
    else:
        if t['family']=='reflexive':
            result.update(reflexive=1, correct_reflexive=int(good))
        else:
            result.update(reading=1, correct_reading=int(good))
        if t['swap']:
            other = answers['swap']
            right = other==['stop','B' if key=='A' else 'A']
            consistent = (got[0]==other[0]=='stop' and (got[1],other[1]) in [('A','B'),('B','A')])
            result.update(pairs=1, correct_swapped=int(right), consistent=int(consistent),
                          both_correct=int(good and right))
            result['passed'] = int(good and right)
    return dict(result)


def passed(counts):
    return counts['passed']==1


def total(outputs, ids):
    require(len(ids)==len(set(ids)) and set(outputs)==set(ids),'Missing or duplicated cases')
    all_counts = Counter()
    languages = {'en':Counter(),'ru':Counter()}
    families = {}
    for uid in ids:
        t = dataset()[uid]
        counts = score(uid, outputs[uid])
        all_counts.update(counts)
        languages[t['lang']].update(counts)
        key = t['family'] if uid.startswith('B') else 'command/'+t['expected']
        families.setdefault(key,Counter()).update(counts)
    return dict(totals=all_counts, by_language=languages, by_family=families)


def requests(uid, mode):
    t = dataset()[uid]
    prompt = t['prompt']
    if uid.startswith('O'):
        if mode=='plain':
            system='Classify the requested local operation as EXTRACT, REVERSE, REPLACE or HALT. Return one label.'
            return {'normal':[dict(role='system',content=system),dict(role='user',content=prompt)]}
        import sys
        sys.path.insert(0,str(DATA/'operations'))
        try:
            from selector import messages
            return {'normal':messages(prompt)}
        finally:
            sys.path.pop(0)
    system = []
    if mode=='guided':
        text = (DATA/'reading'/(t['lang']+'.txt')).read_bytes().decode('utf-8')
        system = [dict(role='system',content=text)]
    calls = {'normal':system+[dict(role='user',content=prompt)]}
    if t['swap']:
        calls['swap'] = system+[dict(role='user',content=flip(prompt))]
    return calls

def local_chat(port, model, messages):
    """Explicit opt-in. No proxy, credentials, external host or redirects."""
    if not model or type(port) is not int or not 1 <= port <= 65535:
        raise ValueError("Expected a local model name and TCP port")
    body = json.dumps(dict(model=model, messages=messages, temperature=0,
                           max_tokens=80, stream=False, seed=42), ensure_ascii=False).encode()
    conn = http.client.HTTPConnection("127.0.0.1", port, timeout=120)
    try:
        conn.request("POST", "/v1/chat/completions", body, {"Content-Type": "application/json"})
        response = conn.getresponse()
        if response.status != 200:
            raise RuntimeError(f"Local chat HTTP {response.status}")
        result = json.load(response)
        if result.get("model") != model:
            raise ValueError("Local server returned a different model")
        choice, = result["choices"]
        message = choice["message"]
        if (message["role"] != "assistant" or message.get("tool_calls")
                or message.get("function_call") or message.get("refusal")):
            raise ValueError("Expected one text reply")
        reason, text = choice["finish_reason"], message["content"]
        if reason == "length" and text is None:
            text = ""
        if not isinstance(reason, str) or not isinstance(text, str):
            raise ValueError("Expected a finish reason and a string")
        return [reason, text]
    finally:
        conn.close()



def run(uid, mode, source=None, port=None, local_model=None):
    if source is None:
        require(mode in ('guided','plain') and port and local_model, 'Expected local endpoint')
        trace = {k:local_chat(port,local_model,msgs) for k,msgs in requests(uid,mode).items()}
    else:
        require(port is None and local_model is None, 'Conflicting sources')
        trace = replay(source,mode)[uid]
    return json.dumps(trace,ensure_ascii=False,separators=(',',':'))
