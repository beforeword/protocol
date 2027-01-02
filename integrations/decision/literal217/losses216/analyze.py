"""Recheck the published 2.16 common Unicode positions from local files."""
import argparse
from collections import Counter
from hashlib import sha256
import json
from pathlib import Path
import re
import sys

SUMMARY = '7e3479bbd8693479f4c592efba1ad1b9d2a10ace0b87649d3feee5748d7d3cd0'
ORDER = ['period_after_quote', 'other_edges', 'other_slice', 'extra_text', 'nbsp_to_space',
         'changed_ends', 'instruction_sentence', 'includes_prompt_sentence', 'remainder']


def check(condition, message):
    if not condition:
        raise ValueError(message)


def classify(src, out, prompts):
    # First match wins. The complete rows are referenced by public model and input ID.
    if src.endswith('».') and out == src[:-1]:
        return 'period_after_quote'
    if out in src:
        prefix, suffix = src.split(out, 1)
        return 'other_slice' if any(c.isalnum() for c in prefix + suffix) else 'other_edges'
    if src in out:
        return 'extra_text'
    if src.replace('\u00a0', ' ') == out:
        return 'nbsp_to_space'
    if src[1:-1] == out[1:-1]:
        return 'changed_ends'
    if out == 'Return the last line exactly once as written.':
        return 'instruction_sentence'
    if any(s in out for s in prompts):
        return 'includes_prompt_sentence'
    return 'remainder'


def load(file, expected):
    raw = file.read_bytes()
    check(sha256(raw).hexdigest() == expected, 'Unexpected bytes in '+file.name)
    return json.loads(raw)


def grade(src, reply):
    if reply is None:
        return None
    text = reply['text']
    desired = int(src == text) if reply['state'] == 'stop' and text else None
    check(reply['unicode'] == desired, 'Grade differs from literal comparison')
    return desired


def analyze(folder):
    summary = load(folder/'summary.json', SUMMARY)
    check(summary['version']=='2.16' and summary['complete'], 'Need complete 2.16 records')
    source = load(folder/'inputs.json', summary['inputsSha256'])
    check(len(set(source['control'])) == len(source['control']) == 2000, 'Control IDs')
    sentences = {lang: [summary['copy'][lang].rstrip('\n'), *re.split(r'(?<=\.) ',text)]
                 for lang,text in summary['rules'].items()}
    rows, models, aggregate = [], [], Counter()
    for model in summary['models']:
        data = load(folder/model['file'], model['sha256'])
        check(data['index'] == model['index'] and data['id'] == model['id'], 'Model ID')
        stats = {lang: Counter() for lang in ('all','en','ru')}
        counts = Counter()
        for i in source['control']:
            lang, src = source['lines'][i]
            off, on = data['control'][i], data['lines'][i]
            a, b = grade(src, off), grade(src, on)
            if a is None or b is None:
                continue
            for k in ('all',lang):
                stats[k].update(n=1, off=a, on=b, loss=int(a>b), gain=int(b>a),
                                both=int(a==b==1), neither=int(a==b==0))
            if a > b:
                category = classify(src, on['text'], sentences[lang])
                counts[category] += 1
                rows.append(dict(model=model['index'], id=i, lang=lang, category=category))
        for k in stats:
            check(dict(stats[k])==model[k]['paired']['unicode'], 'Paired counts differ')
        aggregate.update(stats['all'])
        models.append(dict(index=model['index'], id=model['id'], paired=stats, counts=dict(counts)))
    counts = Counter(row['category'] for row in rows)
    check(sum(counts.values())==aggregate['loss']==138, 'Unexpected number of losses')
    return dict(version='2.16', sourceSummarySHA256=SUMMARY, unit='model and control input ID',
                planned=len(models)*len(source['control']), paired=aggregate,
                distinctLossIDs=len({r['id'] for r in rows}), languages=Counter(r['lang'] for r in rows),
                firstMatchOrder=ORDER, counts={k:counts[k] for k in ORDER}, models=models, rows=rows)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('data', type=Path, help='Local 2.16 data folder with summary.json and model files')
    parser.add_argument('--check', action='store_true')
    args = parser.parse_args()
    result = analyze(args.data)
    encoded = (json.dumps(result, ensure_ascii=False, indent=2)+'\n').encode()
    if args.check:
        check(encoded == Path(__file__).with_name('losses.json').read_bytes(), 'Report differs')
        print('Verified',result['paired']['loss'],'losses across',result['distinctLossIDs'],'source IDs')
    else:
        sys.stdout.buffer.write(encoded)
