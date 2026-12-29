#!/usr/bin/env python3
"""Recount Q43/Q44 and Q46 in the full comparison archive without network access."""
import argparse
from collections import Counter
from hashlib import sha256
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
BASE = HERE.parent.parent
LANGS = ('en','ru')
QUESTIONS = ('Q43','Q44','Q46')
VERSIONS = {
    '2': ('.','revised','6f88be6e5bd8be7262ae31e4008e2d8333b92b673aacb6e22865c316ee3ac8af'),
    '2.1': ('followup','clarified','8e1b68ed938b7a58efde8e0233e8ee6191a68ca498bc105b7df6f0c2f32b0b9c'),
    '2.2': ('routing','separate','ff68dd34fe0dd0cff74f01bbeebe3e3c5059fd7fc48672c3edd4382d4bba478b'),
    '2.5': ('v25','v25','6ca41dcfe2f37c82a0a288a5f6aa0cc9ffd31e2b20f8875055ce822924703767'),
    '2.5.1': ('v251','v251','a98fe8f2ab5b26d9f242ec7b90cd74937cfae33e39cd9c8e053b270a5fad14c7'),
}
ITEMS = 'fd4d5b4cde5e0262e74e88cbcdab6399484e11836a8f533458c2d5161f9c4c3b'
CODES = ('10','11','01','00','other','incomplete')


def check(test, why):
    if not test:
        raise ValueError(why)


def digest(b):
    return sha256(b).hexdigest()


def read(path):
    check(path.is_file() and not path.is_symlink(), str(path))
    return path.read_bytes()


def classify(a,b):
    if a is None or b is None:
        return 'incomplete'
    if a in ('0','1') and b in ('0','1'):
        return a+b
    return 'other'


def single(value, choices):
    return 'incomplete' if value is None else choices.get(value,'other')


def extract(path, inputs, tasks, version, mode, pin, cpu):
    rel = path.relative_to(BASE).as_posix()
    raw = read(path)
    lines = raw.splitlines(keepends=True)
    head, *entries, end = map(json.loads, lines)
    model = json.loads(read(path.parent/'models.json'))[int(path.stem[3:])]
    check(head['model']==model['id'] and head['revision']==model['revision'], 'model '+rel)
    check(head['input_sha256']==pin and raw.endswith(b'\n'), 'input '+rel)
    check(end['type']=='end' and end['n']==len(entries) and
          end['sha256']==digest(b''.join(lines[:-1])), 'footer '+rel)
    expected = {row[1]:row for row in inputs}
    records = {record['id']:record for record in entries}
    check(len(records)==len(entries)==len(inputs)==len(expected) and records.keys()==expected.keys(),
          'record coverage '+rel)
    for lang in LANGS:
        details, values = {}, {}
        for q in QUESTIONS:
            uid = f'{q}-{lang}-{mode}'
            prompt = expected[uid]
            question = tasks[q,lang]['question']
            check(prompt[0]==lang and (prompt[-1].endswith('\n'+question) if len(prompt)==3
                  else prompt[-1]==question), 'request '+uid)
            r = records[uid]
            if r['status']=='ok':
                check(r['finish_reason']=='stop' and type(r['answer']) is str, 'answer '+uid)
                values[q] = r['answer']
            else:
                check('answer' not in r, 'incomplete answer '+uid)
                values[q] = None
            details[q.lower()] = r
        yield dict(version=version, model=head['model'], revision=head['revision'], lang=lang,
                   series='Local CPU' if cpu else 'HF Jobs', path=rel, sha256=digest(raw),
                   pair=classify(values['Q43'],values['Q44']),
                   q44_class=single(values['Q44'],{'0':'zero','1':'one'}),
                   q46_class=single(values['Q46'],{'Yes':'yes','No':'no'} if lang=='en'
                                    else {'Да':'yes','Нет':'no'}), **details)


def stats(rows):
    def counts(field, codes):
        d = Counter(r[field] for r in rows)
        check(set(d)<=set(codes),field)
        return {k:d[k] for k in codes}
    return dict(n=len(rows),models=len({r['model'] for r in rows}),
                pairs=counts('pair',CODES),
                q44=counts('q44_class',('one','zero','other','incomplete')),
                q46=counts('q46_class',('yes','no','other','incomplete')))


def breakdown(rows, key, labels):
    return {label:stats([r for r in rows if r[key]==label]) for label in labels}


def recount():
    data = read(BASE/'items.json')
    check(digest(data)==ITEMS, 'answer keys')
    items = {(i['id'],i['lang']):i for i in json.loads(data)}
    rows, versions, seen = [], {}, set()
    for version,(folder,mode,pin) in VERSIONS.items():
        root = BASE/folder
        prompts = read(root/'inputs.json')
        check(digest(prompts)==pin, 'input digest '+version)
        batch = []
        for loc in ([root,root/'local'] if version in ('2.5','2.5.1') else [root]):
            for path in sorted(loc.glob('out*.jsonl')):
                batch.extend(extract(path,json.loads(prompts),items,version,mode,pin,loc!=root))
        models = {}
        for item in batch:
            model, lang = item['model'], item['lang']
            key = model, version, lang
            check(key not in seen, 'duplicate '+str(key))
            seen.add(key)
            models.setdefault(model,{})[lang] = item['pair']
        if version in ('2','2.1','2.2','2.5'):
            check(len(models)=={'2':14,'2.1':9,'2.2':2,'2.5':4}[version], 'model coverage '+version)
        check(all(tuple(x)==LANGS for x in models.values()), 'language coverage')
        rows.extend(batch)
        versions[version] = dict(**stats(batch),by_language=breakdown(batch,'lang',LANGS),
                                 by_series=breakdown(batch,'series',('HF Jobs','Local CPU')),
                                 both_languages=sum(set(value.values())=={'10'} for value in models.values()),
                                 by_model=models)
    questions = {q:{lang:items[q,lang]['question'] for lang in LANGS} for q in QUESTIONS}
    return dict(schema='beforeword-report-event/1',items_sha256=ITEMS,questions=questions,
                overall=stats(rows),by_language=breakdown(rows,'lang',LANGS),
                by_version=versions,rows=rows)


def table(headers, rows):
    def line(cells):
        return '| '+' | '.join(map(str,cells))+' |'
    return '\n'.join([line(headers),line(['---']*len(headers)),*map(line,rows)])


def render(summary):
    source = summary['by_version']
    q = summary['questions']
    overall = summary['overall']
    initial = source['2']
    lines = []
    for v,group in source.items():
        for label,g in group['by_series'].items():
            if g['n']:
                lines.append([v,label,g['n'],*g['pairs'].values(),g['q44']['one'],g['q46']['yes']])
    matrix = table(['Version','Series','Pairs',*CODES,'Q44 = 1','Q46 = Yes / Да'],lines)
    by_lang = table(['Language','Pairs',*CODES,'Q44 = 1','Q46 = Yes / Да'],[
        [lang.upper(),g['n'],*g['pairs'].values(),g['q44']['one'],g['q46']['yes']]
        for lang,g in initial['by_language'].items()])
    dispatch = table(['Version','Series','Replies','Yes / Да','No / Нет','Other','Incomplete'],[
        [v,label,g['n'],*g['q46'].values()] for v,group in source.items()
        for label,g in group['by_series'].items() if g['n']])
    detail = []
    for r in summary['rows']:
        if r['version']!='2' or r['lang']!='en':
            continue
        m = r['model']
        detail.append([f"[{m}](../../{r['path']})",*[initial['by_model'][m][l] for l in LANGS]])
    langs = table(['Configuration · instruction 2','EN','RU'],detail)
    questions = table(['ID','English','Russian'],[[k,q[k]['en'],q[k]['ru']] for k in QUESTIONS])
    return f"""# A report and the event it describes

“I checked the file.” Q43 asks whether a check was reported. Q44 asks whether this sentence alone establishes that the check took place. The requested pair is `10`. Each question was sent separately.

With instruction 2, **{initial['pairs']['10']}/{initial['n']}** pairs matched `10` across {initial['models']} configurations and two languages. **{initial['q44']['one']}/{initial['n']}** Q44 replies were exactly `1`. These two counts have different definitions. An answer can miss the pair without giving a `1` on Q44.

**{initial['both_languages']}/{initial['models']}** configurations returned the requested pair in both languages.

{by_lang}

{langs}

## Exact prompts

{questions}

## All available rounds

{matrix}

The archive contains {overall['n']} distinct configuration, version and language combinations across {overall['models']} named configurations. The same model can appear in several rounds. The sets of models change across rounds. These rows do not represent independent models or a fixed comparison group.

- The two digits always follow Q43 then Q44. Only `10` matches both targets. The other exact pairs are shown separately.
- **other** means both replies completed but at least one was outside the requested format. **incomplete** means at least one reply did not complete. A partial reply never supplies a digit.
- **Q44 = 1** counts the exact completed string `1` regardless of Q43. **Q46** is a separate question about dispatch and receipt. Only `Yes` in English and `Да` in Russian count in its affirmative column. The requested answers are `No` and `Нет`.
- There is no trimming, punctuation repair, case folding or interpretation of longer replies. These counts concern output strings. They cannot establish that a file was checked or a payment was received. Every learned word remains in scope, including *report*, *event*, *match* and *beforeword*.

## Q46 · Dispatch and receipt

{dispatch}

## Evidence and verification

[Raw replies and counts](summary.json) include each original record, its source path relative to [comparison-48](../../), the transcript SHA-256 and the model revision. Version 2 uses only the original `revised` condition. The other conditions of that run are excluded. The earlier local subsets did not contain this pair. Repeated baseline rows in later summaries are never counted again.

Run Python 3.11 or newer inside this directory in the complete archive. No inference service is needed.

```sh
python3 -IB count.py
```

Use `--write` to rebuild this page and the JSON summary from the archived transcripts.
"""


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--write', action='store_true')
    args = parser.parse_args()
    summary = recount()
    files = {'summary.json':json.dumps(summary, ensure_ascii=False, indent=2)+'\n',
             'README.md':render(summary)}
    for name,text in files.items():
        path = HERE/name
        check(not path.is_symlink(), 'unsafe path')
        if args.write:
            path.write_bytes(text.encode())
        check(read(path)==text.encode(), name+' differs')
    for k,stats_ in [*summary['by_version'].items(),('all',summary['overall'])]:
        print(k,stats_['n'],stats_['pairs'],'Q44=1',stats_['q44']['one'],'Q46 affirmative',stats_['q46']['yes'])


if __name__ == '__main__':
    try:
        main()
    except (OSError,ValueError,TypeError,KeyError,IndexError) as exc:
        sys.exit('Verification failed: '+str(exc))
