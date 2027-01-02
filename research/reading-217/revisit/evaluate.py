"""Offline post hoc comparison of the 2.17.1 instruction on the 2.16 control IDs."""
import argparse
from collections import Counter
import json
from pathlib import Path
import re
import sys
import zlib

ROOT = Path(__file__).resolve().parents[1]
HERE = ROOT / 'revisit'
sys.dont_write_bytecode = True
sys.path.insert(0, str(ROOT))
from regression import (OLD, SNAPSHOT_SHA, PANEL, PIN, LANGS, METRICS, history, check,
                        digest, read, encode, pair, joint, subset, column)

TARGET = ROOT/'www'/'benchmark'/'217'/'data'/'revisit.json'
TASK = '76ac86f067329978510974e8cfc13f5622890bdc5b97d8d44c1fe7c902d53fc0'
FONT = '7da195a74c55bef988d0d48f9508bd5d849425c1770dba5d7bfc6ce9ed848954'


def verify_inputs():
    old = history()
    trial = read(ROOT/'trial/lock.json', PIN['2.17'][0])
    follow = read(ROOT/'follow/lock.json', PIN['2.17.1'][0])
    check(digest((HERE/'task.py').read_bytes()) == TASK, 'Unexpected revisit task')
    for file, h in follow['files'].items():
        check(digest((ROOT/file).read_bytes()) == h, 'Changed follow-up source '+file)
    check(digest((ROOT/'ink/pack.py').read_bytes()) == trial['scorer'], 'Marks scorer changed')
    check(trial['files']['legacy.json'] == PIN['2.17'][2], 'Reference to earlier inputs changed')
    cases = read(ROOT/'trial/legacy.json', PIN['2.17'][2])
    check(len(cases)==len(set(old['ids']))==2000 and old['ids']==[i for i,_,_ in cases],
          'Control IDs differ from the frozen 2.16 snapshot')
    check(Counter(l for _,l,_ in cases)=={'en':1600, 'ru':400}, 'Wrong language partition')
    panel = read(ROOT/'trial/panel.json', trial['files']['panel.json'])
    check(tuple(trial['models'])==tuple(m['index'] for m in old['models'])==PANEL, 'Panel differs')
    check(all(panel[m['index']]['id']==m['id'] for m in old['models']), 'Model name differs')
    rules = {l:(ROOT/'follow'/(l+'.txt')).read_text(encoding='utf-8').strip() for l in ('en','ru')}
    return old,cases,rules


def load_block(blob, expected, name, compare, disclosure):
    # A single compressed JSON array in the worker's exact order. Never echo raw replies on failure.
    parser = zlib.decompressobj()
    raw = parser.decompress(blob, 4*1024*1024)
    check(parser.eof and not parser.unused_data and not parser.unconsumed_tail, 'Bad zlib frame in '+name)
    rows = json.loads(raw.decode('utf-8'))
    check(type(rows) is list and len(rows)==len(expected)==1000, 'Wrong block length in '+name)
    records = {}
    for row, (i, lang, source) in zip(rows,expected,strict=True):
        check(type(row) is list and len(row)==6 and type(row[0]) is int and row[0]==i,
              'Wrong record ID or order in '+name)
        _,state,text,prompt,completion,retries = row
        check(state is None or (type(state) is str and re.fullmatch('[a-z_]{1,32}',state)),
              'Invalid finish state in '+name)
        check(all(type(n) is int and n>=0 for n in [prompt,completion,retries])
              and retries<=2 and (state!='error' or retries==2), 'Invalid usage in '+name)
        check((state=='stop' and isinstance(text,str)) or (state!='stop' and text is None),
              'Invalid disclosure in '+name)
        check(disclosure(state,text)==(state,text), 'Output fails the disclosure check in '+name)
        if text:
            text.encode('utf-8',errors='strict')
        records[i] = dict(state=state,text=text,unicode=int(text==source) if text else None,
                          marks=compare(source,text) if text else None,promptTokens=prompt,
                          completionTokens=completion,retries=retries)
    return records


def files(directory, allowed):
    found = {p.name for p in directory.iterdir() if p.is_file() and not p.name.startswith('.')} if directory.is_dir() else set()
    check(found<=allowed,'Unexpected files in revisit/'+directory.name)
    return found


def load_model(index, cases, blocks, runs, partial):
    expected = [f'{index}_o3_{j}' for j in (0,1)]
    receipts,verified,evidence = {},[],{}
    filename = f'{index}-0.json'
    finished = False
    runhash = None
    if filename in runs:
        raw = (HERE/'runs'/filename).read_bytes()
        runhash = digest(raw)
        metadata = json.loads(raw)
        check(type(metadata['model_index']) is int and metadata['model_index']==index,
              'Wrong model in '+filename)
        finished = metadata['stage']=='COMPLETED'
        check(type(metadata['receipts']) is list, 'Bad receipt list in '+filename)
        for receipt in metadata['receipts']:
            check(type(receipt) is list and len(receipt)==3, 'Malformed receipt in '+filename)
            name,h,count = receipt
            check(name in expected and name not in receipts and type(count) is int and count==1000
                  and isinstance(h,str) and re.fullmatch('[0-9a-f]{64}',h),
                  'Unexpected or repeated receipt in '+filename)
            receipts[name] = h
    records = {i:None for i,_,_ in cases}
    for j,name in enumerate(expected):
        if name not in blocks:
            continue
        from ink.pack import compare, FONT_SHA256
        from trial.disclosure import copy_reply
        check(FONT_SHA256==FONT,'Unexpected font')
        raw = (HERE/'evidence'/name).read_bytes()
        evidence[name] = digest(raw)
        if name in receipts:
            check(receipts[name]==evidence[name], 'Receipt differs for '+name)
            if finished:
                verified.append(name)
        # The offset applies before the stable sort by language in task.py.
        order = sorted(cases[j*1000:(j+1)*1000],key=lambda r:r[1])
        records.update(load_block(raw,order,name,compare,copy_reply))
    complete = finished and set(verified)==set(expected)
    check(partial or complete, f'Missing evidence or completed receipts for model {index}. Use --partial for development.')
    return records,dict(complete=complete,received=sum(x is not None for x in records.values()),
                        verifiedBlocks=verified,missing=[n for n in expected if n not in evidence],
                        unverified=[n for n in evidence if n not in verified],evidenceSHA256=evidence,
                        runSHA256=runhash)


def tally(records):
    present=[r for r in records if r is not None]
    result=dict(planned=len(records),received=len(present))
    reasons=Counter()
    for row in present:
        if row['unicode'] is None:
            state=row['state']
            reasons['empty' if state=='stop' else state if state in ('length','withheld','missing','error') else 'other']+=1
        elif row['marks'] is None:
            reasons['unsupported']+=1
    result['excluded']={k:reasons[k] for k in ('length','withheld','missing','empty','unsupported','error','other')}
    for key in METRICS:
        scores=[r[key] for r in present if r[key] is not None]
        result[key]=dict(n=len(scores),same=sum(scores),different=len(scores)-sum(scores))
        excluded=sum(reasons.values())-(reasons['unsupported'] if key=='unicode' else 0)
        check(excluded+len(scores)==len(present),'Inconsistent exclusion counts')
    return result


def analyze(rows, metric, with_ids):
    ids=[r[0] for r in rows]
    def vector(key):
        return [row[2][key][metric][row[3]] for row in rows]
    control=vector('control')
    original=vector('instruction')
    latest=vector('p3')
    def group(start,end,keep=False):
        positions=[j for j,(a,b) in enumerate(zip(control,original,strict=True)) if (a,b)==(start,end)]
        return subset(latest,positions,ids,keep and with_ids)
    values = dict(original=pair(control,original), controlP3=pair(control,latest), p3=pair(original,latest),
                  lost216=group('1','0',True), gained216=group('0','1',True), both216=group('1','1'),
                  neither216=group('0','0'), common216=joint(dict(control=control,instruction=original,p3=latest)),
                  arms={label:subset(arm,range(len(rows)),ids) for label,arm in
                        [('control216',control),('instruction216',original),('p3',latest)]})
    for key,expected in [('planned',values['original']['n']),('n',values['common216']['n']),
                         ('same',values['common216']['p3'])]:
        check(sum(values[k][key] for k in ['lost216','gained216','both216','neither216'])==expected,
              'Inconsistent three-way partition')
    return values


def grouped(rows, with_ids):
    result={}
    for lang in LANGS:
        chosen=[row for row in rows if lang=='all' or row[1]==lang]
        arm=tally([row[4] for row in chosen])
        group=dict(arm=arm,quotedP3=sum(row[5] for row in chosen))
        for key in METRICS:
            values=analyze(chosen,key,with_ids)
            values['quotedP3']=group['quotedP3']
            check(arm[key]['same']==values['arms']['p3']['same'] and arm[key]['n']==values['arms']['p3']['n'],
                  'Inconsistent revisit coverage')
            group[key]=values
        result[lang]=group
    return result


def generate(partial):
    old,cases,rules=verify_inputs()
    blocks=files(HERE/'evidence',{f'{index}_o3_{j}' for index in PANEL for j in [0,1]})
    runs=files(HERE/'runs',{f'{index}-0.json' for index in PANEL})
    models=[]
    combined=[]
    for ref in old['models']:
        index=ref['index']
        records,meta=load_model(index,cases,blocks,runs,partial)
        latest=column(records,cases)
        arms=dict(control=ref['control'],instruction=ref['instruction'],p3=latest)
        quotes=set(latest['quotes'])
        rows=[(i,lang,arms,j,records[i],i in quotes) for j,(i,lang,_) in enumerate(cases)]
        model=dict(index=index,id=ref['id'],records=records,**meta,**grouped(rows,True))
        for lang in LANGS:
            for key in METRICS:
                check(all(model[lang][key]['original'][k]==v for k,v in ref['paired'][lang][key].items()),
                      '2.16 count mismatch')
        models.append(model)
        combined.extend(rows)
    totals=grouped(combined,False)
    check(totals['all']['unicode']['lost216']['planned']==138 and
          totals['all']['marks']['lost216']['planned']==127,'Wrong historical loss partition')
    complete=all(m['complete'] for m in models)
    return dict(version='2.17.1',experiment='revisit-216',postHoc=True,complete=complete,
                planned=10000,received=sum(m['received'] for m in models),
                verifiedBlocks=sum(len(m['verifiedBlocks']) for m in models),
                missing=[k for m in models for k in m['missing']],unverified=[k for m in models for k in m['unverified']],
                ids216=old['ids'],sourceSummarySHA256=OLD,snapshot216SHA256=SNAPSHOT_SHA,
                legacySHA256=PIN['2.17'][2],followLockSHA256=PIN['2.17.1'][0],
                taskSHA256=TASK,fontSHA256=FONT,rules=rules,copy=old['copy'],models=models,totals=totals)


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--partial',action='store_true',help='Allow missing evidence and pending receipts')
    parser.add_argument('--check',action='store_true',help='Compare the saved report byte for byte without writing')
    args=parser.parse_args()
    report=generate(args.partial)
    raw=encode(report)+b'\n'
    if args.check:
        check(TARGET.read_bytes()==raw,'Saved revisit.json differs')
    else:
        TARGET.parent.mkdir(parents=True,exist_ok=True)
        TARGET.write_bytes(raw)
    print('Verified' if args.check else 'Wrote', TARGET.name,'· complete',report['complete'],
          '· received',report['received'],'/ 10000 · verified blocks',report['verifiedBlocks'],'/ 10')
    for m in report['models']:
        x=m['all']['unicode']
        print(m['index'],'received',m['received'],'· old losses, matched/graded/planned',
              *(x['lost216'][k] for k in ('same','n','planned')),
              '· control/revisit/common',*(x['controlP3'][k] for k in ('off','on','n')))


if __name__=='__main__':
    try:
        main()
    except (OSError,ValueError,KeyError,TypeError,RuntimeError,ImportError,zlib.error) as err:
        sys.exit(str(err))
