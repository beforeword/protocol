"""Build or verify the two same-input replays. Python 3.12, standard library, offline."""
import argparse
import base64
from collections import Counter
import hashlib
import json
from pathlib import Path
import sys
import zlib

HERE = Path(__file__).resolve().parent
DATA = HERE/'www'/'benchmark'/'217'/'data'
TARGET = DATA/'regression.json'
OLD = '7e3479bbd8693479f4c592efba1ad1b9d2a10ace0b87649d3feee5748d7d3cd0'
PANEL = (0, 1, 2, 4, 5)
METRICS = ('unicode', 'marks')
LANGS = ('all', 'en', 'ru')
# Freeze joins by both input ID and exact source bytes. The two ID spaces differ.
PIN = {
    '2.17': ('43a2924ae4410dcccd5b90216f000b6545aa5688039f9f0544180c32a955cdb3',
             '645e70bae7c16cf5e14a81fb504ed7e10d4d0157fe3b831a51f071630e0aa724',
             '5f0beb6a0773145d0cdffc3779653bde6327080ae1779497233b840f8709fbc7'),
    '2.17.1': ('0452f2aad06ee7a4cf7831901f6e6957f0ca21f64a0eebfb0b691f5e9e35007e',
               '2b2e6c503719613c22cf2977ef31b3cd2a779e07a9aa67c07b1e2efa4ab30e48',
               '97e1fb59a72fb21b0a5e8dc6004856d3e9e97e987f3316efccd009d5c92fa899')
}


def check(test, message):
    if not test:
        raise ValueError(message)


def encode(data):
    return json.dumps(data, separators=(',', ':'), ensure_ascii=False, allow_nan=False).encode()


def digest(raw):
    return hashlib.sha256(raw).hexdigest()


def read(path, expected=None):
    raw = path.read_bytes()
    if expected:
        check(digest(raw) == expected, f'Digest mismatch at {path.name}. Check the data snapshot.')
    return json.loads(raw)


def point(record, source):
    if record is None:
        return ('?', '?', False)
    out = record['text']
    check((record['state'] == 'stop' and isinstance(out, str))
          or (record['state'] != 'stop' and out is None), 'Invalid disclosure state')
    unicode = int(out == source) if out else None
    marks = record['marks']
    check(record['unicode'] == unicode, 'Literal Unicode grade differs')
    check(marks is None or (type(marks) is int and marks in (0, 1) and unicode is not None
                            and not (unicode == 1 and marks == 0)), 'Invalid marks grade')
    return ('-' if unicode is None else str(unicode), '-' if marks is None else str(marks),
            out == '"'+source+'"')


def column(records, cases):
    values = [point(records[i], text) for i, _, text in cases]
    return dict(unicode=''.join(x[0] for x in values), marks=''.join(x[1] for x in values),
                quotes=[i for (i, _, _), x in zip(cases, values, strict=True) if x[2]])


def snapshot(folder):
    """Re-extract the frozen 2.16 grades and IDs from the original archive."""
    summary = read(folder/'summary.json', OLD)
    orig = read(folder/'inputs.json', summary['inputsSha256'])
    cases = [[i, *orig['lines'][i]] for i in orig['control']]
    check(summary['complete'] and digest(encode(cases)) == PIN['2.17'][2], 'Unexpected 2.16 controls')
    models = []
    for m in summary['models']:
        raw = read(folder/m['file'], m['sha256'])
        check((raw['index'], raw['id']) == (m['index'], m['id']), '2.16 model mismatch')
        models.append(dict(index=m['index'], id=m['id'], sha256=m['sha256'],
                           control=column(raw['control'], cases), instruction=column(raw['lines'], cases),
                           paired={lang: m[lang]['paired'] for lang in LANGS}))
    return dict(ids=[r[0] for r in cases], models=models, copy=summary['copy'])


def history():
    raw = zlib.decompress(base64.b64decode(FROZEN_216))
    check(digest(raw) == SNAPSHOT_SHA, 'Frozen grades damaged')
    return json.loads(raw)


def study(folder, version, old, partial):
    raw = (folder/'summary.json').read_bytes()
    summary = json.loads(raw)
    pin = PIN[version]
    check(summary['version'] == version and summary['copy'] == old['copy'], 'Unexpected version or user prompt')
    check(tuple(summary[k] for k in ('lockSha256', 'inputsSha256', 'legacySha256')) == pin,
          f'{version} lock or input reference differs')
    check(partial or (summary['complete'] and not summary['missing']),
          f'{version} is incomplete. Use --partial for a development snapshot.')
    check(not summary['complete'] or not summary['missing'], 'Contradictory completeness flags')
    inputs = read(folder/'inputs.json', pin[1])
    cases = read(folder/'legacy.json', pin[2])
    check(len(cases) == len({i for i, _, _ in cases}) == 2000 and
          Counter(l for _, l, _ in cases) == {'en':1600,'ru':400}, 'Mismatched replay population')
    docs = {m['index']:m for m in summary['models']}
    check(len(docs) == len(summary['models']) and set(docs) <= set(PANEL), 'Unexpected model panel')
    check(partial or set(docs) == set(PANEL), 'Unassigned panel member. Use --partial to disclose the gap.')
    return dict(folder=folder, complete=summary['complete'], summarySHA256=digest(raw),
                models=docs, inputs=inputs, cases=cases, version=version)


def loaded(study, ref):
    i = ref['index']
    doc = study['models'].get(i)
    if not doc:
        return [[None]*10000 for _ in range(4)], 'unassigned'
    check(doc['id'] == ref['id'] and doc['file'] == str(i)+'.json', 'Model identity changed')
    model = read(study['folder']/doc['file'], doc['sha256'])
    check(model['index'] == i and len(model['arms']) == 4 and
          all(len(arm) == 10000 for arm in model['arms']), 'Model record shape')
    for arm, values in enumerate(model['arms']):
        for lang in LANGS:
            stats = doc[lang]['arms'][arm]
            if arm == 3:
                ids = [j for j, l, _ in study['cases'] if lang == 'all' or lang == l]
            else:
                ids = range(10000) if arm == 2 else study['inputs']['control']
                ids = [j for j in ids if lang == 'all' or study['inputs']['lines'][j][0] == lang]
                if doc['replayOnly']:
                    ids = []
            observed = [values[j] for j in ids if values[j] is not None]
            check((len(ids),len(observed)) == (stats['planned'],stats['received']), 'Coverage differs')
            if lang == 'all':
                check(len(observed) == sum(r is not None for r in values), 'Entries outside assignments')
                check(not study['complete'] or len(observed)==len(ids), 'Missing completed rows')
            for metric in METRICS:
                grades = [r[metric] for r in observed if r[metric] is not None]
                check(stats[metric]==dict(n=len(grades),same=sum(grades),different=len(grades)-sum(grades)),
                      'Published per-arm counts differ')
    return model['arms'], 'replay' if doc['replayOnly'] else 'full'


def pair(a,b):
    c = Counter(zip(a,b,strict=True))
    both, neither, gain, loss = (
        c['1','1'], c['0','0'], c['0','1'], c['1','0'])
    n = both + neither + gain + loss
    off = a.count('1')+a.count('0')
    on = b.count('1')+b.count('0')
    return dict(planned=len(a), n=n, off=both+loss, on=both+gain, gain=gain, loss=loss,
                both=both, neither=neither, delta=gain-loss, missing=len(a)-n,
                offGraded=off,onGraded=on,offOnly=off-n,onOnly=on-n,neitherGraded=len(a)-off-on+n)


def subset(target, indices, ids, keep_ids=False):
    counts = Counter(target[i] for i in indices)
    n = counts['0']+counts['1']
    result = dict(planned=len(indices), n=n, same=counts['1'], different=counts['0'],
                  missing=len(indices)-n, excluded=counts['-'], unobserved=counts['?'])
    if keep_ids:
        result.update(sameIds=[ids[i] for i in indices if target[i]=='1'],
                      differentIds=[ids[i] for i in indices if target[i]=='0'],
                      missingIds=[ids[i] for i in indices if target[i] in '-?'])
    return result


def joint(arms):
    n = 0
    scores = dict.fromkeys(arms,0)
    for values in zip(*arms.values(),strict=True):
        if all(s in '01' for s in values):
            n += 1
            for key,v in zip(arms,values,strict=True):
                scores[key] += int(v)
    planned=len(next(iter(arms.values())))
    return dict(planned=planned,n=n,missing=planned-n,**scores)


def stats(first, second, lang, keep_ids):
    def select(data):
        rows = [r for r in data if lang == 'all' or r[1] == lang]
        ids = [r[0] for r in rows]
        cols = list(zip(*(r[2:] for r in rows),strict=True))
        return ids, cols
    ids, (ctrl, old, new, quoted) = select(first)
    target, (p0,p1,p2,f3,q2,q3) = select(second)
    def find(a,b,x,y):
        return [j for j,(v,w) in enumerate(zip(a,b,strict=True)) if v==x and w==y]
    losses = find(ctrl,old,'1','0')
    gains = find(ctrl,old,'0','1')
    q2ids = [i for i,value in enumerate(q2) if value]
    arms={key:subset(values,range(len(values)),[]) for key,values in
          [('control216',ctrl),('instruction216',old),('p3',new),('p0',p0),('p1',p1),('p2',p2),('f3',f3)]}
    result = dict(
        arms=arms,
        original=pair(ctrl,old), p3=pair(old,new), controlP3=pair(ctrl,new),
        lost216=subset(new,losses,ids,keep_ids), gained216=subset(new,gains,ids,keep_ids),
        both216=subset(new,find(ctrl,old,'1','1'),ids),neither216=subset(new,find(ctrl,old,'0','0'),ids),
        common216=joint(dict(control=ctrl,instruction=old,p3=new)),
        p0p2=pair(p0,p2),p1p2=pair(p1,p2),p2f3=pair(p2,f3),p0f3=pair(p0,f3),p1f3=pair(p1,f3),
        lost217=subset(f3,find(p0,p2,'1','0'),target),
        gained217=subset(f3,find(p0,p2,'0','1'),target),
        common217=joint(dict(p0=p0,p1=p1,p2=p2,f3=f3)),
        quotedP2=subset(f3,q2ids,target),
        quotedP3=sum(quoted),quotedF3=sum(q3),
        quotedP2Again=sum(q3[i] for i in q2ids))
    for key in ('original','p3','controlP3','p0p2','p1p2','p2f3','p0f3','p1f3'):
        p = result[key]
        check(p['gain']+p['loss']+p['both']+p['neither']==p['n']
              and p['delta']==p['on']-p['off']
              and p['n']+p['offOnly']+p['onOnly']+p['neitherGraded']==p['planned'],
              'Inconsistent coverage for '+key)
    for key in ('planned','n','same'):
        expected = {'planned':result['original']['n'],'n':result['common216']['n'],
                    'same':result['common216']['p3']}[key]
        check(sum(result[part][key] for part in ('lost216','gained216','both216','neither216'))==expected,
              'Inconsistent 2.16 replay partition')
    return result


def panel_rows(study_a,study_b,m):
    first, second = study_a['cases'],study_b['cases']
    arms_a, role_a = loaded(study_a,m)
    arms_b, role_b = loaded(study_b,m)
    a = {'control':m['control'],'instruction':m['instruction'],'p3':column(arms_a[3],first)}
    b = {'p0':column(arms_a[0],second),'p1':column(arms_a[1],second),
         'p2':column(arms_a[2],second),'f3':column(arms_b[3],second)}
    quote_a,quote_b,quote_c = set(a['p3']['quotes']),set(b['p2']['quotes']),set(b['f3']['quotes'])
    rows = {}
    for k in METRICS:
        rows[k] = (
            [(i,l,a['control'][k][j],a['instruction'][k][j],a['p3'][k][j],i in quote_a)
             for j,(i,l,_) in enumerate(first)],
            [(i,l,b['p0'][k][j],b['p1'][k][j],b['p2'][k][j],b['f3'][k][j],i in quote_b,i in quote_c)
             for j,(i,l,_) in enumerate(second)])
    obj = dict(index=m['index'],id=m['id'],assignment={'2.17':role_a,'2.17.1':role_b},
               grades216=a,grades217=b)
    for lang in LANGS:
        obj[lang] = {k:stats(*rows[k],lang,True) for k in METRICS}
        for k in METRICS:
            published = m['paired'][lang][k]
            check(all(obj[lang][k]['original'][key] == v for key,v in published.items()),
                  'Frozen comparison differs from published 2.16 pairs')
            report = study_a['models'].get(m['index'])
            if report and not report['replayOnly']:
                for arm in (0,1):
                    observed = obj[lang][k]['p'+str(arm)+'p2']
                    totals = report[lang]['pairs'][str(arm)+'2'][k]
                    check(all(observed[key] == v for key,v in totals.items()),'Pair mismatch in 2.17')
    return obj,rows


def main():
    arg = argparse.ArgumentParser(description=__doc__)
    arg.add_argument('--partial',action='store_true',help='Allow incomplete score snapshots')
    arg.add_argument('--check',action='store_true',help='Verify the saved output without writing it')
    arg.add_argument('--data216',type=Path,help='Independently re-read the full archived 2.16 data directory')
    args = arg.parse_args()
    old=history()
    if args.data216:
        check(old==snapshot(args.data216),'Original archive results differ from embedded grades')
    a=study(DATA,'2.17',old,args.partial)
    b=study(DATA/'follow','2.17.1',old,args.partial)
    check(tuple(m['index'] for m in old['models'])==PANEL,'2.16 model index mismatch')
    check(old['ids']==[i for i,_,_ in a['cases']], '2.16 ID order differs')
    check(b['cases']==[[i,*a['inputs']['lines'][i][:2]] for i in a['inputs']['control']],
          '2.17 control IDs or sources differ from 2.17.1 replay')
    merged={k:([],[]) for k in METRICS}
    models=[]
    for m in old['models']:
        obj,rows=panel_rows(a,b,m)
        models.append(obj)
        for k in METRICS:
            for i in (0,1):
                merged[k][i].extend(rows[k][i])
    totals={lang:{k:stats(*merged[k],lang,False) for k in METRICS} for lang in LANGS}
    check(totals['all']['unicode']['original']['loss']==138 and
          totals['all']['marks']['original']['loss']==127,'Unexpected 2.16 loss cohort')
    qwen=next(m for m in models if m['index']==5)
    qwen_eng=qwen['en']['unicode']['original']
    check([qwen_eng[k] for k in ('n','off','on','gain','loss','delta')]==[1015,710,699,64,75,-11],
          'Qwen4 English reference differs')
    result=dict(version='2.17.1',complete=all(g['complete'] and set(g['models'])==set(PANEL) for g in (a,b)),
        sourceSummarySHA256={'2.16':OLD,'2.17':a['summarySHA256'],'2.17.1':b['summarySHA256']},
        snapshot216SHA256=SNAPSHOT_SHA,
        fileSHA256216={str(m['index'])+'.json':m['sha256'] for m in old['models']},
        sourceColumns={'ids216':'legacy.json','ids217':'follow/legacy.json'},
        codes={'1':'same','0':'different','-':'excluded','?':'unobserved'},
        ids216=old['ids'],ids217=[i for i,_,_ in b['cases']],
        qwen4English=dict(index=5,unicode=qwen_eng,marks=qwen['en']['marks']['original'],
                           lost216=qwen['en']['unicode']['lost216'],gained216=qwen['en']['unicode']['gained216'],
                           common216=qwen['en']['unicode']['common216']),
        models=models,totals=totals)
    check(all(digest((g['folder']/'summary.json').read_bytes())==g['summarySHA256'] for g in (a,b)),
          'Score snapshot changed during the run. Retry on stable files.')
    payload=encode(result)+b'\n'
    if args.check:
        check(TARGET.read_bytes()==payload,'Published regression.json differs')
    else:
        TARGET.write_bytes(payload)
    print('Verified' if args.check else 'Wrote',TARGET.name, 'complete',result['complete'],digest(payload))
    for m in models:
        r=m['all']['unicode']
        print(m['index'],'old losses · restored/graded/assigned',*[r['lost216'][k] for k in ('same','n','planned')],
              'p2→f3 · first/second/common',*[r['p2f3'][k] for k in ('off','on','n')])


# Fixed 2.16 data only. Decoding needs no executable serialization or external collection.
SNAPSHOT_SHA = 'bbff223e7b52125935d08252b7b0008df6b6c584c1764f30ae6b0297d1f5cf0e'
FROZEN_216 = (
    'eNrtncuOJMuRnl+lUet0wjzCr2fHsxMgLUZaSlxU14VsqE83dU4TnAFBQJpZCRD0CnoGCRoMNSPxGfq8kf7PM65ZmVmZVdU3Mgud1hHhHubu5m72'
    'm1l4Rv7h6s3tT1ff/fu88f3G503nN13e9H7Tl01Mm+Q3KW6SDvIm95tcN6XfVP2Lm5o23viUjfemj9cnbnwnPl3Qh2OV9TruddyricCnbnzRp6p+'
    'DZvOOn3KputMH7Xe100XdK56XYybTi13mV7pmtrv1IGu6Hrlk/Spm97UX/HpLegT9UmbXn3o1X7f95s+qFw8+2T6qF7StaT7MuPUR/0I4hGM/6M+'
    'eRM0pqD7g/of+qRP3YTQ6aNy8QpRn6w6WeXqVxCfoL6FovOqejVvonhF4/+6iZJv9EEfnXedPvwvIfc6DqaPykPSR9cjwten6LrGGouOJa8oySfx'
    'TMbMZH3qJkneqdO5+CT1NQV9omnOdM7EiU9SP5OmL4lXKrom+WfxyOpX9p0+mtpOx2o7R51H/a/7s8aWc9zkomONLev+LFkVM306fZI+WhOSVRGP'
    'ovEVrYGivhVfNkV9K+pb0ThLrzrqW9GcFq2sEnWf5qGof0V9K1n3sL6K/pf8SuX/uqmm1ab1UcW/ileV3KrGWjWvVXKr6nNVn6tkVrVWqua0ikcV'
    'jyoe3jSxIhHCacea7ThiZZrWubdAFRansTpN4hOhNHItUUVdFKG0UFrayqe0UFq5Vqki8UgdevShg0SIKnua9BKy9z3aEigNFCQUJ1GaKchcy5wW'
    'WNFQ0xdPG2iM7yR+kQRR42iOCKdw7nqOQtNCShlCxxA6htBl1BL2KJIIBRKVCJxR6h6mPerbww8FkhI3wjWE00vgIhiNREHiNimUlJxSTYEIBRnl'
    'L5wyhIBIAsYh0N0Ae3RLRE2iVT7APkSuJY4SlWGPrvlAd9EuEV2LTG2kuxHOEaYROxORLtrkY6RKbqSHcI3hx8xtTCga5lEtkXakgoSIk5a2ZqeD'
    '9JAEyRAKMHQJC5cYR5LN9CigiLgklhS6KEIV1hVqKcJRgiljS0gNvfQJg5joRtKy11rAHmNYszTJZyY5y274TEM5cMoAM0xRWhHuQEzorQhcWEPF'
    'IF0jaqjAoCDxgpgKU1uYWlTTo5dadFRJnLJeCmJHKUVUuSL2CtOKcCr9qwgCnRRJGHaOYIp+ilDKVFRmtTLomrkX9pUFUlmOlUWI1nYorIhsvvkG'
    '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'
    'CanzHo/llhG/+86R5/NbbRoJw6aRX9/98MO1C65L37tfhu/dm9WGkXzv7+9Dvc3XPtzZdbqP+a7ULl7z86Hx/t5qvbsN99f+5sbfX78udt2XGEt3'
    'd3N7xw8/XX6a5rP5cPZ5sOzbG/fl7zNNm325RfBJ+V9W2Nei6y8xa192C719+vu/xHK9/DTNBdov0H6B9gu0X/4u0P6XBu1PfcmIm/+z+dKYXXOn'
    'Z5Pd4vOZ/9zDE3e80jlT5Q5UtUOM3a7k3Cn9HuTujvXdPaz/mCC8f+Se+dyOdNadNkx3WIjHWl5cckcl9rgQTyg4ucJjknyMi3v51f20m9zh4oW8'
    '3TO77Q624w51xJ06CneslZ2L7lB7C/Pk3KefjkPW0J1c1z0uaPeoHTsk/JUI3GGNPGxI3CdYvKdBiHv6RLmDq9891yTsMY8PZsCdbXiOTdPRmP4C'
    '7Rdov0D7Bdov0H6B9gu0f4PQftaGkZLDuLcjTT/MUuL8OpD88IdZSvSrV1bs7L14CZaHNouk8fUaPtb5d2QWby/pp30d8+/IlHisuy/B8sBGkW6U'
    'RDe9aqVbbJt58C6QLqUjP03zXG6rTSJx2CTyN7+/exdcH793v+y/X+4P6bp8X65vfdd3yd++7m/sOt31+b5Pd7c1RXttpb+t91Ze3+butrNSQqiv'
    '7/t49zp1Ib8+tD/EBu9puxmrGSvX9qEadNi2Ne7Tmr5VZVyhaNIWc21zlrnlNlvbsRnzV9vc9scM3Nj20la1vV3O1hsht7fSoy3xQ+PbBocOTv2c'
    '7e7qxwrcjnvYLrWhbDm6nd/lsG2FeY+Ys2aGRpPrxl6am79SvOixmzvAnbaDBWaL+o3nOBtNHG7c/2vblibxu+WuTme7P0UwGSUbtw+rZWfTjNgD'
    'sW4Hag/fyG/LbdSDeFYbS22cVyRgttyktz1dDKENqpUvNmXasMZstVNz+AWH5dxu5TFJwtxywoeBT3Ow+oWc6QclpjvaEnduXH+TU7vo/HJtzz/k'
    'Yzb2wxaid9PMb0e3bad11C12zE57O928KoYR2fIb6fZw6665aXS2WBWTeN2owfAyt94ruVj6bhjDsIBtPBsYjLowSHOcKlusrO2kttW8+Bmm7VQN'
    'l9zqq6vbNW5N3mOTblp6bu7fsIDaOhymzDW9cjap0ahT4y88bQ3OdOdavQYjtkB3s+Emm63WdqCzsg9ewLQB39qo3PyTLTYYgcXpUvVmJd/O6zT/'
    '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'
    'j/8fxFHvdg=='
)


if __name__ == '__main__':
    try:
        main()
    except (ValueError, KeyError, TypeError, OSError, IndexError) as error:
        sys.exit(str(error))
