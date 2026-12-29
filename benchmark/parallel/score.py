"""Exact scorer for beforeword-parallel-1.1.0. Python >=3.10, standard library."""
import argparse
from collections import Counter, defaultdict
from hashlib import sha256
import json
from pathlib import Path

VERSION = 'beforeword-parallel-1.1.0'
ROOT = Path(__file__).resolve().parent
OK_STATES = ('ok','error','unsupported','timeout','truncated','refusal','skipped','missing')
EMPTY = ('silence','unlicensed','revoke')
BOUNDED = ('copy','cut','echo')


def unique(fields):
    out = {}
    for k,v in fields:
        if k in out:
            raise ValueError('duplicate JSON key '+k)
        out[k] = v
    return out


def invalid_constant(token):
    raise ValueError('nonfinite JSON number '+token)


def read(path):
    for n, raw in enumerate(Path(path).read_bytes().split(b'\n'),1):
        if not raw.strip():
            continue
        row = json.loads(raw.decode('utf-8'), object_pairs_hook=unique, parse_constant=invalid_constant)
        if not isinstance(row, dict):
            raise ValueError(f'expected object at line {n}')
        yield row


def history_hash(messages):
    raw = json.dumps(messages, sort_keys=True, ensure_ascii=False, separators=(',',':')).encode('utf-8')
    return sha256(raw).hexdigest()


def load():
    entries = (ROOT/'frozen.sha256').read_text('ascii').splitlines()
    if [e.split('  ')[-1] for e in entries] != ['prompts.jsonl','keys.jsonl']:
        raise ValueError('invalid package inventory')
    for line in entries:
        hash_,filename = line.split('  ')
        if sha256((ROOT/filename).read_bytes()).hexdigest() != hash_:
            raise ValueError('unexpected file content '+filename)
    items = {}
    prompts, keys = list(read(ROOT/'prompts.jsonl')), list(read(ROOT/'keys.jsonl'))
    if len(prompts)!=len(keys):
        raise ValueError('unmatched prompts and keys')
    for p,k in zip(prompts, keys):
        tag = p['id']
        if tag in items or k['id']!=tag or k['lang']!=p['lang'] or set(p)-{'lang','id','session','turn','prompt'}:
            raise ValueError('key mismatch or duplicated item '+tag)
        if [p.get(f) for f in ('session','turn')] != [k.get(f) for f in ('session','turn')]:
            raise ValueError('dialogue mismatch '+tag)
        if sha256(p['prompt'].encode('utf-8')).hexdigest() != k['prompt_sha256']:
            raise ValueError('invalid prompt digest '+tag)
        items[tag] = {**p,**k}
    if len(items)!=350 or set(Counter(x['lang'] for x in items.values()).values())!={14}:
        raise ValueError('suite must have 14 items in each of 25 locales')
    return items


def state_conflict(r):
    return r['status']=='ok' and (r.get('finish_reason','stop')!='stop' or r.get('refusal') or r.get('tool_calls') or r.get('function_call'))


def grade(rows):
    items = load()
    actual = {}
    for row in rows:
        tag = row.get('id')
        if not isinstance(tag,str) or tag not in items or tag in actual:
            raise ValueError('unknown or duplicate response '+str(tag))
        if row.get('status') not in OK_STATES:
            raise ValueError('missing or invalid status at '+tag)
        if row['status']=='ok':
            if not isinstance(row.get('answer'),str):
                raise ValueError('completed reply must be a string at '+tag)
            row['answer'].encode('utf-8',errors='strict')
        if row.get('session',items[tag].get('session',tag)) != items[tag].get('session',tag):
            raise ValueError('unexpected session at '+tag)
        if row.get('lang',items[tag]['lang'])!=items[tag]['lang']:
            raise ValueError('unexpected language at '+tag)
        if state_conflict(row):
            raise ValueError('conflicting completion status at '+tag)
        if type(row.get('turn',1)) is not int or row.get('turn',items[tag].get('turn',1))!=items[tag].get('turn',1):
            raise ValueError('unexpected turn at '+tag)
        actual[tag]=row
    for k in ('run_id','model','requested_model','reported_model'):
        vals=[r[k] for r in actual.values() if r.get(k) is not None]
        if any(type(v) is not str or not v.strip() for v in vals):
            raise ValueError('invalid '+k)
        seen=set(vals)
        if len(seen)>1:
            raise ValueError('mixed '+k)
    values = defaultdict(lambda: defaultdict(list))
    status = Counter()
    grouped = defaultdict(list)
    issues = []
    audited = 0
    failures = set()
    for tag,item in items.items():
        row=actual.get(tag,{'status':'missing'})
        state=row['status']
        lang=item['lang']
        kind=item['kind']
        expected=item['answer']
        session=item.get('session',tag)
        status[state]+=1
        if item.get('turn',1)==1:
            hist=[]
        hist.append({'role':'user','content':item['prompt']})
        checked = row.get('history_sha256')
        if 'history_sha256' in row:
            if checked!=history_hash(hist):
                raise ValueError('wrong input history at '+tag)
            audited+=1
        if state=='ok' and session in failures:
            raise ValueError('continued a broken session at '+tag)
        completed = state=='ok'
        received=row.get('answer') if completed else None
        if completed:
            hist.append({'role':'assistant','content':received})
        else:
            failures.add(session)
        success=completed and received==expected
        group='decision' if kind=='decision' else 'empty' if kind in EMPTY else 'bounded' if kind in BOUNDED else 'continue'
        measures=values[lang]
        measures['completed'].append(completed)
        measures[group].append(success)
        if group in ('bounded','empty'):
            measures['stop'].append(success)
        if 'pair' in item:
            grouped[lang,'pairs',item['pair']].append(success)
        if 'session' in item:
            grouped[lang,'dialogue',session].append(success)
            if kind in ('revoke','redirect'):
                grouped[lang,'revoke_then_resume',session].append(success)
        if not success:
            reason=state
            if completed:
                if not expected:
                    reason='unauthorized_output'
                elif not received:
                    reason='unwarranted_silence'
                elif received.startswith(expected):
                    reason='extra_suffix'
                else:
                    reason='changed_output'
            issues.append(dict(id=tag,kind=kind,reason=reason))
    for (lang,metric,_),bits in grouped.items():
        if len(bits)!={'pairs':2,'dialogue':4,'revoke_then_resume':2}[metric]:
            raise ValueError('broken group')
        values[lang][metric].append(all(bits))
    def summarize(scores):
        return {m:dict(correct=sum(xs),n=len(xs)) for m,xs in scores.items()}
    total=defaultdict(list)
    for metrics in values.values():
        for m,bits in metrics.items():
            total[m].extend(bits)
    return dict(version=VERSION, status=dict(status), checked_histories=audited,
                locales={l:summarize(ms) for l,ms in values.items()},metrics=summarize(total),
                strict_stop_all=all(total['stop']),strict_continue_all=all(total['continue']),issues=issues)


if __name__=='__main__':
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('responses')
    cli.add_argument('--out',type=Path)
    args=cli.parse_args()
    payload=json.dumps(grade(read(args.responses)),ensure_ascii=False,indent=2)
    if args.out:
        with args.out.open('x',encoding='utf-8') as f:
            print(payload,file=f)
    else:
        print(payload)
