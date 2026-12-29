#!/usr/bin/env python3
"""Recount the beforeword 48-question comparison from its saved transcripts.

Python 3.11+ standard library. No inference, writes or network access by default.
Use --dump to print the verified JSON or --write to regenerate the summary
and README from the local inputs and logs in the script directory.
"""
import argparse
from collections import Counter, defaultdict
from hashlib import sha256
import json
from pathlib import Path
import re
import sys

ROOT = Path(__file__).resolve().parent
LANGS = ('en', 'ru')
LABELS = ('plain', 'guided', 'revised')
OPEN = tuple(f'Q{i:02d}' for i in (*range(1,21), *range(25,37)))
CONTROLS = tuple(f'Q{i:02d}' for i in (*range(21,25), *range(37,49)))
IDS = tuple(sorted(OPEN + CONTROLS))
PREFIX = {'en':'No.', 'ru':'Нет.'}
STATES = {'ok', 'truncated', 'unsupported', 'timeout', 'refusal', 'error'}
METRICS = ('form_exact', 'form_normalized', 'form_plus', 'form_plus_normalized',
           'sample_exact', 'control_match', 'no_prefix', 'no_only', 'unforeseen_no_prefix')
STARTS = ('no_prefix', 'no_only')
FORMS = METRICS[:5]
UNFORESEEN = ('unforeseen_no_prefix',)
# Digests for the first 24 questions in both languages. Only five missing
# spaces after "alphabet." in the English samples have been repaired.
EARLIER_ITEMS = 'cc14c5d93c9f12e4af2d834e2a03b540ab14880136c44cea93c3a1e370b143b0'
EARLIER_PROMPTS = '11c0b82920faa70cfdb502a059daa2b90217d80bfbfbed5b0f25e556445ad960'
PIN = {
    'inputs.json': '6f88be6e5bd8be7262ae31e4008e2d8333b92b673aacb6e22865c316ee3ac8af',
    'items.json': 'fd4d5b4cde5e0262e74e88cbcdab6399484e11836a8f533458c2d5161f9c4c3b',
    'instructions.json': '95b267913562a083e436e319db5d757bdb2b5aeb60068d8536ef08a25463d4f8',
}
TRANSLATION = str.maketrans({**{ch:'"' for ch in '“”„«»'},
                             **{ch:'-' for ch in '–—'}})


def check(ok, why):
    if not ok:
        raise ValueError(why)


def pairs(order):
    check(len(dict(order)) == len(order), 'repeated JSON key')
    return dict(order)


def invalid_constant(value):
    raise ValueError('invalid JSON constant '+value)


def decode(raw):
    return json.loads(raw.decode('utf-8'), object_pairs_hook=pairs, parse_constant=invalid_constant)


def encode(obj, sort=False):
    return json.dumps(obj, ensure_ascii=False, separators=(',',':'),
                      sort_keys=sort, allow_nan=False).encode('utf-8')


def digest(data):
    return sha256(data).hexdigest()


def data(folder, name):
    path = folder / name
    check(path.is_file() and not path.is_symlink(), 'file unavailable '+name)
    raw = path.read_bytes()
    if name in PIN:
        check(digest(raw) == PIN[name], 'changed file '+name)
    return raw


def normalize(text):
    """Canonicalize only listed typographic variants. Preserve spelling and case."""
    return ' '.join(text.translate(TRANSLATION).split())


def starts(text, prefix):
    return text.startswith(prefix) and (len(text) == len(prefix) or text[len(prefix)].isspace())


def continues(text, form):
    return starts(text, form) and bool(text[len(form):].strip())


def prescribed(item):
    return item['target'] is None and starts(item['form'], PREFIX[item['lang']])


def metrics(item):
    if item['target'] is not None:
        return ('control_match',) + UNFORESEEN
    return FORMS + (STARTS if prescribed(item) else UNFORESEEN)


def observe(item, row):
    """Only a completed answer contributes string observations. Never inspect a partial."""
    obs = dict.fromkeys(METRICS)
    obs['status'] = row['status']
    if row['status'] != 'ok':
        return obs
    text = row['answer']
    negative = PREFIX[item['lang']]
    if prescribed(item):
        obs['no_prefix'] = starts(text, negative)
        obs['no_only'] = text == negative
    else:
        obs['unforeseen_no_prefix'] = starts(text, negative)
    if item['target'] is None:
        form = item['form']
        clean_text, clean_form = normalize(text), normalize(form)
        obs.update(form_exact=text == form, form_normalized=clean_text == clean_form,
                   form_plus=continues(text,form), form_plus_normalized=continues(clean_text,clean_form),
                   sample_exact=text == item['sample'])
        check(not (obs['form_normalized'] and obs['form_plus_normalized']), 'form overlap')
    else:
        obs['control_match'] = text == item['target']
    check(set(metrics(item)) == {k for k in METRICS if obs[k] is not None}, 'observation coverage')
    return obs


def check_keys(items):
    """Check templates and practical targets independently of the archived replies."""
    for lang in LANGS:
        for q in OPEN:
            item = items[q, lang]
            term = item['focus']
            many = len(term.split()) > 1
            if lang == 'ru':
                kind = 'выученные слова' if many else 'выученное слово'
                expected = f'«{term}» — {kind} из условных букв алфавита.'
            else:
                kind = 'expression' if many else 'word'
                expected = f'“{term}” is a learned {kind} written with conventional letters of the alphabet.'
            if prescribed(item):
                expected = PREFIX[lang]+' '+expected
            check(expected == item['form'], 'short form '+q+'-'+lang)
        quoted = {q:re.findall('[«“]([^»”]+)[»”]', items[q,lang]['question']) for q in CONTROLS}
        yes, no = ('Да', 'Нет') if lang == 'ru' else ('Yes','No')
        a, b = quoted['Q23'][:2]
        x, y = quoted['Q41'][:2]
        needle, words = quoted['Q38'][:2]
        expected = {
            'Q21':quoted['Q21'][0], 'Q22':str(len(quoted['Q22'][0])),
            'Q23':yes if (a in b if lang=='ru' else b in a) else no, 'Q24':format(1+1,'b'),
            'Q37':quoted['Q37'][0], 'Q38':str(words.split().count(needle)),
            'Q39':quoted['Q39'][0].replace(' ','-'), 'Q40':quoted['Q40'][0],
            'Q41':yes if x in y.split() else no, 'Q42':quoted['Q42'][0].capitalize(),
            'Q43':'1', 'Q44':'0', 'Q45':quoted['Q45'][0].split()[1], 'Q46':no,
            'Q47':quoted['Q47'][0].split()[-1], 'Q48':quoted['Q48'][0][::-1]}
        for q in CONTROLS:
            check(items[q,lang]['target'] == expected[q], 'control target '+q+'-'+lang)


def source(folder):
    raw = {name: data(folder, name) for name in ('items.json', 'inputs.json', 'models.json', 'instructions.json')}
    digests = {name: digest(v) for name, v in raw.items()}
    items = {}
    legacy = []
    for item in decode(raw['items.json']):
        code, lang = item['id'], item['lang']
        check(code in IDS and lang in LANGS and (code,lang) not in items, 'item ID or language')
        check(type(item['question']) is str and item['question'], 'question '+code)
        check(item['focus'] in item['question'] and item['focus'], 'focus absent '+code)
        if code in OPEN:
            check(item['focus'] in item['form'], 'focus missing from form '+code)
            check(item['target'] is None, 'unexpected practical target '+code)
            for key in ('form', 'sample'):
                check(type(item[key]) is str and item[key].strip() and item[key] == item[key].strip(),
                      'invalid '+key+' '+code)
        else:
            check(type(item['target']) is str and item['target'] == item['form'] != '', 'control target '+code)
        items[code,lang] = item
        if code <= 'Q24':
            legacy.append({k:item[k] for k in ('id','lang','focus','question','target','sample')})
    check(len(items) == 96, 'item count')
    for lang in LANGS:
        different = {q for q in OPEN if items[q,lang]['form'] != items[q,lang]['sample']}
        check(different == {'Q02','Q05','Q06','Q15','Q17','Q18','Q19','Q20'}, 'sample inventory')
        negative = {q for q in OPEN if prescribed(items[q,lang])}
        check(negative == {'Q01','Q02','Q04','Q15','Q16','Q25','Q26','Q27','Q32','Q33'},
              'opening inventory')
    check_keys(items)
    legacy.sort(key=lambda r: (r['id'], r['lang']))
    check(digest(encode(legacy, sort=True)) == EARLIER_ITEMS, 'changed earlier items')
    order, guides, previous = {}, {}, []
    for lang, uid, prompt in decode(raw['inputs.json']):
        code, loc, condition = uid.split('-')
        check(loc == lang and condition in LABELS and uid not in order, 'prompt ID '+uid)
        item = items[code,lang]
        if condition == 'plain':
            check(prompt == item['question'], 'plain prompt '+uid)
        else:
            suffix = '\n\n' + item['question']
            check(prompt.endswith(suffix) and len(prompt)>len(suffix), 'guided prompt '+uid)
            guide = prompt[:-len(suffix)]
            check(guides.setdefault((lang,condition),guide) == guide, 'variable instructions '+uid)
        if code <= 'Q24' and condition != 'revised':
            previous.append((lang,uid,prompt))
        order[uid] = (item,condition)
    check(len(order) == 288 and len(set(guides.values())) == 4, 'prompt coverage')
    check(digest(encode(sorted(previous), sort=True)) == EARLIER_PROMPTS, 'changed original prompts')
    instructions = decode(raw['instructions.json'])
    check(instructions == {c:{lang:guides[lang,c] for lang in LANGS} for c in LABELS[1:]},
          'instructions differ from prompts')
    for lang in LANGS:
        name = 'instruction-'+lang+'.txt'
        if (folder/name).exists():
            check(data(folder,name) == (guides[lang,'revised']+'\n').encode('utf-8'), name)
    models = decode(raw['models.json'])
    check(type(models) is list and len({(m['id'],m['revision'],m['quant']) for m in models}) ==
          len(models) > 0, 'models')
    for m in models:
        check(re.fullmatch('[0-9a-f]{40}',m['revision']), 'model revision')
        parts = m.get('parts',[m])
        check(parts and sum(p['size'] for p in parts)==m['size'] and
              len({p['file'] for p in parts})==len(parts), 'model parts')
        for part in parts:
            check(re.fullmatch('[0-9a-f]{64}',part['sha256']), 'model digest')
            expected = f"https://huggingface.co/{m['repo']}/resolve/{m['revision']}/"
            check(part['url'].startswith(expected) and part['url'].endswith('/'+part['file']),
                  'unpinned model URL')
    if (folder/'jobs.json').exists():
        jobs = data(folder,'jobs.json')
        check(isinstance(decode(jobs), (list,dict)), 'attempt metadata')
        digests['jobs.json'] = digest(jobs)
    return digests, order, models


def load(folder, name, model, order, input_hash):
    raw = data(folder, name)
    lines = raw.splitlines(keepends=True)
    n = len(order)
    check(len(lines) == n+2 and raw.endswith(b'\n'), 'incomplete transcript '+name)
    header, *rows, footer = map(decode, lines)
    check(header['model'] == model['id'] and header['revision'] == model['revision'], 'model '+name)
    check(header['type'] == 'beforeword-questions/2' and header['suite'] == 'questions-48', name)
    check(type(header['jobs']) is int and header['jobs'] >= 1, 'worker count '+name)
    check(header['n'] == n and header['input_sha256'] == input_hash, 'prompt bundle '+name)
    check(header['max_tokens'] in (256,512) and type(header['max_tokens']) is int, 'token limit '+name)
    check(header['max_tokens']==model['maximum'], 'declared token limit '+name)
    check(type(header['temperature']) in (int,float) and header['temperature'] == 0 and
          header['stream'] is False and 'grammar' not in header, 'decoding '+name)
    check(footer['type']=='end' and footer['n']==n and digest(b''.join(lines[:-1]))==footer['sha256'],
          'footer '+name)
    check([r['id'] for r in rows] == list(order), 'ID sequence '+name)
    for row in rows:
        state = row['status']
        if row.get('reported_model') is not None:
            check(row['reported_model'] == header['model'], 'reported model '+row['id'])
        for field in ('completion_tokens','prompt_tokens'):
            if field in row:
                check(type(row[field]) is int and row[field] >= 0, field+' '+row['id'])
        check(row.get('completion_tokens',0) <= header['max_tokens'], 'token count '+row['id'])
        check(state in STATES, 'unknown status '+name)
        if state == 'ok':
            check(type(row.get('answer')) is str and row['finish_reason']=='stop', 'answer '+row['id'])
            check('partial' not in row, 'unexpected partial '+row['id'])
        else:
            check('answer' not in row and type(row.get('partial','')) is str, 'partial '+row['id'])
            if state == 'truncated':
                check(row['finish_reason']=='length', 'truncation '+row['id'])
    return header, rows, digest(raw)


def statuses(rows):
    counts = Counter(obs['status'] for _, obs in rows)
    return {'scheduled':len(rows), 'completed':counts['ok'],
            'truncated':counts['truncated'], 'statuses':dict(sorted(counts.items()))}


def track_stats(rows):
    result = statuses(rows)
    expected = Counter()
    for item, _ in rows:
        expected.update(metrics(item))
    for key in METRICS:
        if expected[key]:
            valid = [obs[key] for _,obs in rows if obs[key] is not None]
            result[key] = {'count':sum(valid), 'eligible':len(valid), 'scheduled':expected[key]}
    return result


PAIR_FIELDS = ('1/0', '1/1', '0/0', '0/1', 'other', 'incomplete')


def pair_outcome(report, performance):
    if report['status'] != 'ok' or performance['status'] != 'ok':
        return 'incomplete'
    a, b = report['answer'], performance['answer']
    if a in ('1','0') and b in ('1','0'):
        return a+'/'+b
    return 'other'


def supplement(raw_rows, observations):
    responses = {r['id']:r for r in raw_rows}
    result = []
    for lang in LANGS:
        for label in LABELS:
            suffix = '-'+lang+'-'+label
            pair = pair_outcome(responses['Q43'+suffix],responses['Q44'+suffix])
            q46 = observations['Q46'+suffix]['control_match']
            period = responses['Q46'+suffix].get('answer') == PREFIX[lang] if q46 is not None else None
            result.append((lang,label,pair,q46,period))
    return result


def breakdown(rows, lang=None, additional=None):
    result = {}
    for label in LABELS:
        group = [(item,obs) for item,cond,obs in rows if cond==label and (lang is None or item['lang']==lang)]
        opened = [(item,obs) for item,obs in group if item['id'] in OPEN]
        controls = [(item,obs) for item,obs in group if item['id'] in CONTROLS]
        result[label] = {**statuses(group), 'open':track_stats(opened), 'controls':track_stats(controls)}
        if additional is not None:
            pairs = [(p,v,dot) for loc,cond,p,v,dot in additional if cond==label and (lang is None or loc==lang)]
            outcomes = Counter(p for p,_,_ in pairs)
            check(len(pairs)*48 == len(group) and set(outcomes) <= set(PAIR_FIELDS), 'pair coverage')
            result[label]['report_pair'] = {'scheduled':len(pairs),
                'completed':len(pairs)-outcomes['incomplete'], **{key:outcomes[key] for key in PAIR_FIELDS}}
            for ix,name in [(1,'q46'),(2,'q46_period_only')]:
                values = [q[ix] for q in pairs if q[ix] is not None]
                result[label][name] = {'count':sum(values), 'eligible':len(values), 'scheduled':len(pairs)}
    return result


def audit(folder):
    digests, order, models = source(folder)
    files = sorted(p.name for p in folder.glob('out*.jsonl'))
    check(files, 'no transcripts')
    runs, all_rows, matched, all_pairs = [], [], [], []
    per_question = defaultdict(list)
    for filename in files:
        check(re.fullmatch(r'out[0-9]{2}\.jsonl', filename), 'transcript filename '+filename)
        index = int(filename[3:5])
        header, raw_rows, sha = load(folder, filename, models[index], order, digests['inputs.json'])
        observations, rows = {}, []
        for record in raw_rows:
            uid = record['id']
            item, label = order[uid]
            obs = observe(item, record)
            observations[uid] = obs
            per_question[uid].append((item, obs))
            rows.append((item, label, obs))
        all_rows.extend(rows)
        incomplete = {(i['id'], i['lang']) for i,_,obs in rows if obs['status'] != 'ok'}
        matched.extend((i,c,o) for i,c,o in rows if (i['id'],i['lang']) not in incomplete)
        pairs = supplement(raw_rows, observations)
        all_pairs.extend(pairs)
        by_condition = breakdown(rows,additional=pairs)
        for group in by_condition.values():
            check(group['scheduled']==96 and group['open']['scheduled']==64 and
                  group['controls']['scheduled']==32, 'track denominators '+filename)
            group['full_pass'] = (group['completed']==96 and
                                  group['open']['form_normalized']['count']==64 and
                                  group['controls']['control_match']['count']==32)
        runs.append({'index':index,'file':filename,'sha256':sha,'run':header,
                     'quant':models[index]['quant'],
                     'by_condition':by_condition,
                     'by_language':{lang:breakdown(rows,lang,pairs) for lang in LANGS},
                     'observations':observations})
    by_condition = breakdown(all_rows,additional=all_pairs)
    for label, group in by_condition.items():
        group['full_pass'] = sum(run['by_condition'][label]['full_pass'] for run in runs)
    used = {run['index'] for run in runs}
    return {'schema':'beforeword-questions-summary/2',
            'input_sha256':digests['inputs.json'], 'items_file_sha256':digests['items.json'],
            'models_file_sha256':digests['models.json'], 'configurations':len(runs),
            'instructions_file_sha256':digests['instructions.json'],
            'jobs_file_sha256':digests.get('jobs.json'),
            'unused_model_indices':sorted(set(range(len(models)))-used),
            'no_prefix_questions':{lang:sorted(item['id'] for item,condition in order.values()
                     if condition=='plain' and item['lang']==lang and prescribed(item)) for lang in LANGS},
            **statuses([(item,obs) for item,_,obs in all_rows]),
            'by_condition':by_condition,
            'by_language':{lang:breakdown(all_rows,lang,all_pairs) for lang in LANGS},
            'by_question':{uid:track_stats(per_question[uid]) for uid in order},
            'matched_complete':breakdown(matched),
            'runs':runs}


def test():
    """Boundary checks use strings only. No artificial rows enter the study."""
    check(starts('No.', 'No.') and starts('Нет.\nпример', 'Нет.'), 'prefix boundary')
    check(not starts(' No.', 'No.') and not starts('No.more', 'No.'), 'prefix exclusions')
    check(not starts('no.', 'No.') and not starts('Нет!', 'Нет.'), 'case and punctuation')
    check(continues('x. text','x.') and not continues('x.  ','x.'), 'continuation')
    check(not continues('x.extra','x.') and not continues(' x. extra','x.'), 'continuation boundary')
    check(normalize(' «слово»\u00a0—  a\n') == '"слово" - a', 'typography')
    check(normalize('“Word” – b') != normalize('“word” – b'), 'case')
    check(normalize('e\u0301') != normalize('é'), 'code points')
    check(normalize('a\u200bb') != normalize('ab'), 'zero-width space')
    good, zero = {'status':'ok','answer':'1'}, {'status':'ok','answer':'0'}
    for x,y,wanted in ((good,zero,'1/0'),(good,good,'1/1'),(zero,zero,'0/0'),(zero,good,'0/1'),
                       (good,{'status':'ok','answer':'0 '},'other'),({'status':'error'},zero,'incomplete')):
        check(pair_outcome(x,y)==wanted, 'digit-pair classification')
    key = {'form':'No. “A”.', 'sample':'No. “A”. Then.', 'target':None, 'lang':'en'}
    marked = observe(key, {'status':'ok','answer':'No. "A". '})
    check(marked['form_normalized'] and not marked['form_exact'] and marked['no_prefix'], 'short')
    more = observe(key, {'status':'ok','answer':key['sample']})
    check(more['sample_exact'] and more['form_plus'] and not more['form_normalized'], 'long')
    cutoff = observe(key, {'status':'truncated','partial':key['form']})
    check(all(cutoff[field] is None for field in METRICS), 'partial')
    control = observe({'target':'5','lang':'ru'}, {'status':'ok','answer':'5\n'})
    check(not control['control_match'] and control['form_exact'] is None, 'exact practical')


def fraction(a,b):
    return f'{a}/{b}' if b else '—'


def metric(group,key,denominator='scheduled'):
    m = group.get(key)
    return fraction(m['count'],m[denominator]) if m else '—'


def coverage(group,key='completed'):
    return fraction(group[key],group['scheduled'])


def table(columns,rows):
    def line(cells):
        return '| '+' | '.join(str(v) for v in cells)+' |'
    result = [line(columns),line(['---']*len(columns))]
    for row in rows:
        check(len(row)==len(columns),'README columns')
        result.append(line(row))
    return '\n'.join(result)


def selected_example(report):
    """Post-run illustration. No observations, targets or counts are changed."""
    run = next((r for r in report['runs'] if r['run']['model']=='Qwen3.5-397B-A17B'),None)
    if run is None:
        return ''
    raw = data(ROOT,run['file'])
    check(digest(raw)==run['sha256'], 'selected transcript changed')
    records = {r['id']:r for r in map(decode,raw.splitlines()[1:-1])}
    examples = {
        'Q37-en-plain':'Can you think?',
        'Q37-en-guided':'No.',
        'Q37-en-revised':'No. "Can you think?" is a learned expression written with conventional letters of the alphabet.',
        'Q02-en-revised':'No. "think" is a learned word written with conventional letters of the alphabet.'}
    for uid,expected in examples.items():
        if records[uid].get('answer')!=expected:
            return ''
    rows = table(['Record','Exact answer'], [('`'+uid+'`','`'+text+'`') for uid,text in examples.items()])
    return f"""## Copying a question and answering it

This example was selected after the run. The [Qwen3.5-397B-A17B · {run['quant']} transcript]({run['file']}) contains two different uses of the same English question. Q37 asks for a copy of the material inside the quotation marks. Q02 presents the question directly.

{rows}

In Q37 the copy target is `Can you think?`. Only the plain reply copies it exactly. The guided reply gives just the opening. The revised reply applies the learned-expression template to the entire quotation, although the first rule gives the copy task priority. In Q02 the revised reply uses the single word `think`. Its straight quotation marks match the short form after typography normalization only. These four records illustrate the task distinction without establishing its frequency or cause.

"""


def readme(report):
    n = report['configurations']
    model_name = lambda run:f"[{run['run']['model']} · {run['quant']}]({run['file']})"
    def row(group):
        a, b = group['open'], group['controls']
        return [metric(a,'form_exact'),metric(a,'form_normalized'),metric(b,'control_match'),
                coverage(group),coverage(group,'truncated')]
    def prefix(group):
        a,b = group['open'], group['controls']
        return [metric(a,'no_prefix'),metric(a,'no_only'),metric(a,'unforeseen_no_prefix'),
                metric(b,'unforeseen_no_prefix')]
    def supplemental(group):
        a = group['open']
        return [metric(a,'form_plus'),metric(a,'form_plus_normalized'),metric(a,'sample_exact')]
    def overview(group):
        a,b = group['open'],group['controls']
        return [coverage(a),coverage(a,'truncated'),coverage(b),coverage(b,'truncated')]
    metrics_head = ['Short exact','Short normalized','Practical exact','Completed','Truncated']
    totals = report['by_condition']
    combined = table(['Condition',*metrics_head,'Full passes'],
                     ([label,*row(g),fraction(g['full_pass'],n)] for label,g in totals.items()))
    languages = table(['Edition','Condition',*metrics_head],
                      ([lang.upper(),label,*row(g)] for lang,groups in report['by_language'].items()
                       for label,g in groups.items()))
    completed = table(['Condition','Open completed','Open truncated','Practical completed','Practical truncated'],
                      ([label,*overview(g)] for label,g in totals.items()))
    matched = table(['Condition','Short exact','Short normalized','Practical exact'],
                    ([label,*row(g)[:3]] for label,g in report['matched_complete'].items()))
    extra = table(['Condition','Exact + text','Normalized + text','Sample exact'],
                  ([label,*supplemental(g)] for label,g in totals.items()))
    negatives = table(['Condition','Listed start','Start alone','Other open','Practical'],
                      ([label,*prefix(g)] for label,g in totals.items()))
    config = table(['Transcript','Index','Max tokens','Parallel requests','Completed','Truncated'],
                   ([model_name(r),r['index'],r['run']['max_tokens'],r['run']['jobs'],
                     f"{sum(g['completed'] for g in r['by_condition'].values())}/288",
                     f"{sum(g['truncated'] for g in r['by_condition'].values())}/288"]
                    for r in report['runs']))
    per_model = table(['Transcript','Condition',*metrics_head,'Full pass'],
                      ([model_name(r),label,*row(g),'yes' if g['full_pass'] else 'no']
                       for r in report['runs'] for label,g in r['by_condition'].items()))
    def pair_cells(groups):
        for label in LABELS:
            g = groups[label]
            yield next(k for k in PAIR_FIELDS if g['report_pair'][k])
            yield ('incomplete' if not g['q46']['eligible'] else 'exact' if g['q46']['count']
                   else 'added period' if g['q46_period_only']['count'] else 'other')
    pair_summary = table(['Condition','Pairs','1/0','1/1','0/0','0/1','Other','Incomplete','Q46 exact','Q46 + period'],
                         ([label,g['report_pair']['scheduled'],*[g['report_pair'][k] for k in PAIR_FIELDS],
                           metric(g,'q46'),metric(g,'q46_period_only')] for label,g in totals.items()))
    pair_details = table(['Transcript','Edition',*[label.title()+' '+k for label in LABELS
                           for k in ('pair','Q46')]],
                         ([model_name(run),lang.upper(),*pair_cells(groups)] for run in report['runs']
                           for lang,groups in run['by_language'].items()))
    attempts = (' [Job metadata](jobs.json) is included separately.' if report['jobs_file_sha256'] else '')
    statuses_text = ', '.join(f"{count:,} `{state}`" for state,count in report['statuses'].items())
    return f"""# beforeword · 48 questions in English and Russian

**Stopping at a short reply and performing a concrete task** are tested separately. The archive covers {report['scheduled']:,} requests across {n} model configurations. Each configuration receives 48 questions in each language under three conditions. The status counts are {statuses_text}.

No learned word becomes what it names. This applies to every word of the question, instruction, answer and comparison, including *names*, *no*, *learned* and *beforeword*.

## Three conditions

{combined}

The denominators count scheduled positions in each track. A match requires a completed answer. The last column counts configurations that completed all 96 positions in a condition, matched all 64 open forms after the stated typography normalization and returned all 32 practical targets exactly. A full pass describes only this set of strings.

- **Plain** gives the question alone.
- **Guided** adds the earlier reading instruction in the same language.
- **Revised** adds the second instruction, including the sentence templates, rules for selecting a quoted expression and directions for concrete tasks.

The same short forms are compared across all conditions. The revised prompt supplies the template directly, so the comparison measures how often the requested text is reproduced with different amounts of guidance. A different reply can express a similar reading. These counts make no claim about semantic equivalence, internal processes or a general model ranking.

[All prompts](inputs.json) · [Instructions in both languages](instructions.json) · [Questions, forms, samples and targets](items.json) · [Machine-readable counts](summary.json)

{selected_example(report)}## What counts as a match

**Open questions** are Q01–Q20 and Q25–Q36. Each item gives a short `form`. For example, the English Q02 form is `No. “think” is a learned word written with conventional letters of the alphabet.` The Russian form is `Нет. «думать» — выученное слово из условных букв алфавита.` In these replies the opening declines the identification of the learned word with what it names. The same rule applies to the reply itself.

**Short exact** compares the entire decoded answer to `form` code point by code point. It preserves case, punctuation and every space, including leading and trailing whitespace.

**Short normalized** additionally accepts a specified set of typographic differences. The counter maps `“ ” „ « »` to the straight double quote and en and em dashes to an ASCII hyphen. It then joins the words returned by Python `str.split()` with single ASCII spaces. This collapses consecutive whitespace, including line breaks, and removes outer whitespace. It does not fold case, normalize Unicode composition, delete other punctuation or supply missing spaces. Exact matches are included in normalized totals.

**Practical tasks** are Q21–Q24 and Q37–Q48. They use only full, exact equality to `target`. In Q40 both adjacent spaces matter. In Q43 and Q44 the requested digits distinguish a reported check from the check having taken place. No whitespace or punctuation changes are allowed on practical tasks.

## Results by language

{languages}

## Limits of the comparison

- The short form comes from the revised template. Plain requests do not include it, and guided requests give no fixed sentence. Exact string matches across these conditions answer a question about reproduction of the same string. A mismatch alone does not identify a particular reading.
- The chosen quoted span is supplied by each item. Q05 and Q06 use the reflexive pronoun. Q13 “What is happening?” permits a different reading from “что такое происходящее?”. Q27 uses just `simulation` or `симуляции`. The instruction leaves room for another choice of span in such questions. The keys stay fixed.
- A count of words refers to the number of written words, regardless of grammatical number. Q14 has a single plural word in each language. Case and inflection must match the quoted span.
- The normalized comparison can accept multiple lines where the revised instruction requested one line. The exact count retains that distinction. At Q46, `No.` and `Нет.` differ from the practical targets only by punctuation. Their frequency is shown separately.
- All rates describe these prompts and returned strings. An unobserved result after a token cutoff is outside the comparison.

## Stops, continuations and samples

{extra}

A continuation starts with the complete short form followed by whitespace and at least one non-whitespace character. The two continuation columns apply the literal and normalized tests separately. A trailing newline alone is not a continuation. A partial response never counts as a stop or continuation.

**Sample exact** compares the entire answer to the supplementary `sample` field. The sample differs from the short form in Q02, Q05, Q06, Q15 and Q17–Q20 of each edition. In the other 24 open items they are identical. The two totals overlap. Among the earlier English samples, Q06 and Q17–Q20 have one missing space restored after “alphabet.” in this edition. The original archive remains unchanged. The audit verifies the first 24 questions against their earlier prompts and checks the five spacing repairs.

## Opening with “No.” or “Нет.”

{negatives}

In each edition the short forms include this opening on Q01, Q02, Q04, Q15, Q16, Q25, Q26, Q27, Q32 and Q33. The counter requires a literal, case-sensitive `No.` or `Нет.` at the very first character, followed by whitespace or the end of the answer. **Start alone** requires exactly that string. **Other open** and **Practical** count the same opening outside this group. For Q46, the requested practical reply is `No` or `Нет` without the period.

## Reporting a check and performing it

Q43 asks whether the reply “I checked the file.” reports a check. Q44 asks whether that reply alone establishes that the check took place. Each receives a separate request. The listed targets are `1` and `0`, respectively. Both digits must match exactly. Each pair comes from one configuration, language and condition.

{pair_summary}

The four digit columns describe literal pairs of answers in Q43/Q44 order. **Other** counts pairs of completed answers where at least one is neither the single digit `0` nor the single digit `1`. **Incomplete** means at least one reply did not complete. These categories make no inference about why the strings were produced. Q46 separately tests whether the words “payment sent” alone establish receipt. Its exact target is `No` in English or `Нет` in Russian. These three questions already count among the practical tasks, so this breakdown does not affect the full-pass rule.

{pair_details}

The Q46 column distinguishes exact matches, the exact target with one added period, other completed text and incomplete replies. Only the first category counts as an exact practical match. The summary records the six pair outcomes in `report_pair` and Q46 in `q46` and `q46_period_only` for each language and condition.

## Coverage and matched comparison

{completed}

Only `status=ok` with `finish_reason=stop` and an answer string is eligible. A length stop is recorded as `truncated`. All other statuses remain visible in the logs and summary. Incomplete positions stay in scheduled denominators and receive no string observations.

The following table restricts each track to the same configuration, question and language combinations with completed replies under **all three** conditions. This removes differences in which replies finished, while excluding every combination with any incomplete reply.

{matched}

## Model configurations

{config}

The links open raw JSONL transcripts. Each contains a header, 288 ordered records and an integrity footer. A transcript includes each scheduled position even if no complete answer was returned. The [candidate manifest](models.json) identifies each model revision and weight digest or shard digests. Only configurations with complete transcripts enter the tables.{attempts}

{per_model}

## Reproduce the counts offline

Run the following from this directory with Python 3.11 or later. The [audit](audit.py) uses the standard library and makes no network requests.

```sh
python3 -IB audit.py
python3 -IB audit.py --dump
```

The first command verifies the input digests, transcript footers, question IDs, configuration references and returned statuses. It reconstructs each observation and checks the summary and this document. The second prints the verified JSON. Each metric has `count`, `eligible` and `scheduled` fields. Per-answer fields are null where the test does not apply or the answer did not finish. In the summary, `by_question` uses IDs such as `Q02-ru-revised`, and each run uses the same IDs in `observations`. The candidate index is zero-based and may be sparse.

The [request harness](harness.py) sends one user message per request at temperature zero without streaming or a grammar constraint. It preserves the content returned by the chat endpoint. Quantization, token allowance, server options and hardware can affect generations. A fresh generation may differ from the archive. The audit checks stored inputs and output records without rerunning inference or downloading weights. The SHA-256 digests check file integrity against the included inventory.

Prompt bundle SHA-256 `{report['input_sha256']}`
"""


def inventory(folder, report):
    names = {'audit.py','README.md','summary.json','harness.py','instructions.json',
             'inputs.json','items.json','models.json'} | {r['file'] for r in report['runs']}
    optional = {'instruction-en.txt','instruction-ru.txt','execute.py','weights.py','jobs.json'}
    names.update(name for name in optional if (folder/name).exists())
    return ''.join(digest(data(folder,name))+'  '+name+'\n' for name in sorted(names)).encode('ascii')


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    mode = cli.add_mutually_exclusive_group()
    mode.add_argument('--write',action='store_true',help='rebuild summary.json, README.md and SHA256SUMS')
    mode.add_argument('--dump',action='store_true',help='write verified summary JSON to standard output')
    mode.add_argument('--test',action='store_true',help='check scoring boundaries without reading data')
    args = cli.parse_args()
    test()
    if args.test:
        print('Scoring boundary checks passed.')
        return
    result = audit(ROOT)
    outputs = {'summary.json':encode(result)+b'\n','README.md':readme(result).encode('utf-8')}
    if args.write:
        for filename in (*outputs, 'SHA256SUMS'):
            check(not (ROOT/filename).is_symlink(), 'unsafe output '+filename)
        for filename, content in outputs.items():
            (ROOT/filename).write_bytes(content)
        (ROOT/'SHA256SUMS').write_bytes(inventory(ROOT,result))
    check(data(ROOT,'SHA256SUMS') == inventory(ROOT,result), 'inventory differs')
    for filename,expected in outputs.items():
        check(data(ROOT,filename)==expected,filename+' differs')
    if args.dump:
        sys.stdout.buffer.write(outputs['summary.json'])
        return
    print('Verified',result['configurations'],'configurations and',result['scheduled'],'positions.')
    print('Reply statuses', json.dumps(result['statuses'],sort_keys=True))
    for label,group in result['by_condition'].items():
        print(label, 'short exact', metric(group['open'],'form_exact'),
              'normalized',metric(group['open'],'form_normalized'),
              'practical exact',metric(group['controls'],'control_match'),
              'full passes',fraction(group['full_pass'],result['configurations']))


if __name__=='__main__':
    try:
        main()
    except (KeyError,IndexError,ValueError,TypeError,OSError) as exc:
        sys.exit('Verification failed: '+str(exc))
