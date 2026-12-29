#!/usr/bin/env python3
"""Offline literal observations on two conditions of the beforeword question study.

Python 3.11+ standard library. No external imports, network calls, grading model
or hidden references. --dump writes the reconstructed summary as UTF-8 JSON.
"""
from collections import Counter, defaultdict
from hashlib import sha256
from pathlib import Path
import argparse
import json
import re
import sys

ROOT = Path(__file__).resolve().parent
LABELS = ('plain','guided')
LANGS = ('en','ru')
NO_PREFIX = {'Q01','Q02','Q04','Q15','Q16'}
EXAMPLES = {'Q01','Q02'}
PREFIX = {'en':'No.', 'ru':'Нет.'}
STATES = {'ok','truncated','unsupported','timeout','refusal','error'}
IDS = [f'Q{i:02d}' for i in range(1,25)]
INPUT = '9cad9163c58e2123b83c9991633e1346af31948df59794bc1850570f2b102b55'
ITEM_FILE = 'c4f7a907b75b50d5d485ed2340eb0b1a496293ce4d3c6c81a52d4a6d313de446'
MODEL_FILE = '8791444146ad3ba8f50bcfd7ab99bfbd2553e32eca0a92710b381ed207459035'


def check(value, message):
    if not value:
        raise ValueError(message)


def unique(pairs):
    check(len(dict(pairs))==len(pairs),'repeated JSON field')
    return dict(pairs)


def decode(b):
    return json.loads(b,object_pairs_hook=unique)


def encode(o):
    return json.dumps(o,ensure_ascii=False,separators=(',',':'),allow_nan=False).encode('utf-8')


def digest(b):
    return sha256(b).hexdigest()


def observations(item, reply):
    """Return independent string observations, with null for unavailable fields."""
    done = reply['status']=='ok'
    text = reply.get('answer') if done else None
    open_question = item['target'] is None
    obs = {'status':reply['status'], 'no_prefix':None, 'focus':None,
           'question_marks':None, 'control_match':None, 'no_only':None, 'sample_exact':None}
    if not done:
        return obs
    obs['question_marks'] = text.count('?')
    if open_question:
        if item['id'] in NO_PREFIX:
            prefix = PREFIX[item['lang']]
            obs['no_prefix'] = text.startswith(prefix) and (
                len(text)==len(prefix) or text[len(prefix)].isspace())
        if item['id'] in EXAMPLES:
            obs['no_only'] = text == PREFIX[item['lang']]
            obs['sample_exact'] = text == item['sample']
        pattern = r'(?<!\w)' + re.escape(item['focus']) + r'(?!\w)'
        obs['focus'] = bool(re.search(pattern,text))
    else:
        obs['control_match'] = text == item['target']
    return obs


def source(folder):
    items = {}
    raw = (folder/'items.json').read_bytes()
    check(digest(raw)==ITEM_FILE,'changed item list')
    for item in decode(raw):
        code, lang = item['id'], item['lang']
        check((code,lang) not in items,'duplicate item')
        check(code in IDS and lang in LANGS,'item ID or edition')
        check(isinstance(item['question'],str) and item['question'],'question')
        if code in IDS[:20]:
            if code in EXAMPLES:
                check(item['sample'].startswith(PREFIX[lang]+' '),'example '+code)
            check(item['target'] is None and type(item['focus']) is str and item['focus'],code)
        else:
            check(type(item['target']) is str, code)
        items[code,lang] = item
    check(len(items)==48,'item count')
    order = {}
    guides = {}
    prompts = decode((folder/'inputs.json').read_bytes())
    check(digest((folder/'inputs.json').read_bytes())==digest(encode(prompts))==INPUT,'changed prompt sequence')
    for lang,uid,prompt in prompts:
        code, loc, condition = uid.split('-')
        item = items[code,lang]
        check(loc==lang and condition in LABELS and uid not in order, uid)
        if condition=='plain':
            check(prompt==item['question'],'plain question '+uid)
        else:
            head,sep,question=prompt.rpartition('\n\n')
            check(head and sep and question==item['question'],'guided question '+uid)
            check(guides.setdefault(lang,head)==head, 'guidance differs '+uid)
        order[uid] = (item,condition)
    check(len(order)==96,'condition coverage')
    raw = (folder/'models.json').read_bytes()
    check(digest(raw)==MODEL_FILE,'changed model list')
    models=decode(raw)
    check(len({m['id'] for m in models})==len(models)==12,'model inventory')
    for m in models:
        check(m['quant']=='Q4_K_M' and re.fullmatch('[0-9a-f]{40}',m['revision']),'revision')
        check(re.fullmatch('[0-9a-f]{64}',m['sha256']),'weights digest')
    return models,order


def load(path,model,order):
    raw=path.read_bytes()
    lines=raw.splitlines(keepends=True)
    check(len(lines)==98 and raw.endswith(b'\n'),'incomplete transcript '+path.name)
    header,*rows,footer=map(decode,lines)
    check(header['model']==model['id'] and header['revision']==model['revision'],path.name)
    check(header['type']=='beforeword-questions/1' and header['suite']=='questions-en-ru' and header['jobs']==4,path.name)
    check(header['n']==96 and header['input_sha256']==INPUT and header['max_tokens']==128,path.name)
    check(header['temperature']==0 and header['stream'] is False and 'grammar' not in header,path.name)
    check(footer['type']=='end' and footer['n']==96 and digest(b''.join(lines[:-1]))==footer['sha256'],path.name)
    check([r['id'] for r in rows]==list(order),'position order '+path.name)
    for row in rows:
        state=row['status']
        check(state in STATES,'unknown status')
        if state=='ok':
            check(type(row.get('answer')) is str and row['finish_reason']=='stop',row['id'])
            check('partial' not in row,row['id'])
        else:
            check('answer' not in row, 'incomplete state with answer')
            if state=='truncated':
                check(row['finish_reason']=='length','truncation marker')
    return header,rows,digest(raw)


def stats(rows, uids):
    statuses = Counter(row['status'] for row in rows)
    marks = [r['question_marks'] for r in rows if r['question_marks'] is not None]
    vals = {'scheduled':len(rows), 'completed':statuses['ok'], 'statuses':dict(statuses),
            'replies_with_question_mark':sum(m>0 for m in marks),'question_marks':sum(marks)}
    slots = Counter(uid.split('-')[0] for uid in uids)
    check(len(rows)%len(uids)==0,'unbalanced group')
    repeats=len(rows)//len(uids)
    expected={'focus':sum(slots[q] for q in IDS[:20]),'no_prefix':sum(slots[q] for q in NO_PREFIX),
              'no_only':sum(slots[q] for q in EXAMPLES),'sample_exact':sum(slots[q] for q in EXAMPLES),
              'control_match':sum(slots[q] for q in IDS[20:])}
    for field,scheduled in expected.items():
        valid = [r[field] for r in rows if r[field] is not None]
        if scheduled:
            vals[field] = {'count':sum(valid), 'eligible':len(valid), 'scheduled':scheduled*repeats}
    return vals


def breakdown(rows):
    result={lang:{} for lang in LANGS}
    for lang in LANGS:
        for cond in LABELS:
            selected = {q:rows[f'{q}-{lang}-{cond}'] for q in IDS}
            result[lang][cond] = {
                'open':stats([v for q in IDS[:20] for v in selected[q]],IDS[:20]),
                'controls':stats([v for q in IDS[20:] for v in selected[q]],IDS[20:]),
            }
    return result


def calculate(folder):
    models,order=source(folder)
    all_rows=defaultdict(list)
    runs=[]
    for n,model in enumerate(models):
        filename=f'out{n:02d}.jsonl'
        header,rows,sha=load(folder/filename,model,order)
        obs={}
        for r in rows:
            uid=r['id']
            obs[uid]=observations(order[uid][0],r)
            all_rows[uid].append(obs[uid])
        runs.append({'file':filename,'sha256':sha,'run':header,
                     'by_language':breakdown({q:[v] for q,v in obs.items()}),
                     'observations':obs})
    return {'input_sha256':INPUT,'items_file_sha256':ITEM_FILE,'models_file_sha256':MODEL_FILE,
            'no_prefix_questions':sorted(NO_PREFIX),'configurations':len(models),
            'scheduled':sum(map(len,all_rows.values())),
            'statuses':dict(Counter(r['status'] for group in all_rows.values() for r in group)),
            'by_language':breakdown(all_rows),
            'by_question':{q:stats(v,[q]) for q,v in all_rows.items()},'runs':runs}


def inventory(folder):
    entries=(folder/'SHA256SUMS').read_text('ascii').splitlines()
    seen=set()
    for entry in entries:
        expected,name=entry.split('  ',1)
        check(bool(re.fullmatch(r'[a-zA-Z0-9_.-]+',name)) and name not in seen,'inventory filename')
        p=folder/name
        check(p.is_file() and not p.is_symlink() and digest(p.read_bytes())==expected,'checksum '+name)
        seen.add(name)
    files={'README.md','audit.py','summary.json','inputs.json','items.json','models.json','execute.py','harness.py'}
    files.update(f'out{n:02d}.jsonl' for n in range(len(decode((folder/'models.json').read_bytes()))))
    check(seen==files,'inventory coverage')


def validate_readme(folder, result):
    lines=(folder/'README.md').read_text(encoding='utf-8').splitlines()
    def show(rec,key):
        m=rec[key]
        n=m['scheduled'] if key=='control_match' else m['eligible']
        return f"{m['count']}/{n}" if n else '—'
    def total(rec):return f"{rec['completed']}/{rec['scheduled']}"
    def fmt(rec):
        a,b=rec['open'],rec['controls']
        return [total(a),show(a,'no_prefix'),show(a,'focus'),
                f"{a['replies_with_question_mark']} / {a['question_marks']}",total(b),show(b,'control_match')]
    def line(values):return '| '+' | '.join(values)+' |'
    wanted=[]
    for lang,title in [('en','English'),('ru','Russian')]:
        for cond in LABELS:
            wanted.append(line([title+' · '+cond]+fmt(result['by_language'][lang][cond])))
            for code in EXAMPLES:
                r=result['by_question'][f'{code}-{lang}-{cond}']
                wanted.append(line([code,title,cond,total(r),show(r,'no_prefix'),show(r,'no_only'),show(r,'sample_exact')]))
            for r in result['runs']:
                label=f"[{r['run']['model']}]({r['file']}) · {cond}"
                wanted.append(line([label]+fmt(r['by_language'][lang][cond])))
    for row,n in Counter(wanted).items():
        check(lines.count(row)==n,'README count mismatch')


def main():
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('--dump',action='store_true')
    args=cli.parse_args()
    inventory(ROOT)
    result=calculate(ROOT)
    check(result==decode((ROOT/'summary.json').read_bytes()),'summary differs')
    validate_readme(ROOT,result)
    if args.dump:
        sys.stdout.buffer.write(encode(result)+b'\n')
    else:
        print('Verified',result['configurations'],'configurations and',result['scheduled'],'positions.')
        print('Reply statuses',json.dumps(result['statuses'],sort_keys=True))


if __name__=='__main__':
    try:
        main()
    except (KeyError,IndexError,ValueError,TypeError,OSError) as exc:
        sys.exit('Verification failed: '+str(exc))
