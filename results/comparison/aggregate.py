"""Recompute the beforeword 25-edition comparison offline with Python 3.11+."""
from __future__ import annotations
from collections import Counter
from hashlib import sha256
from pathlib import Path
import argparse
import importlib.util
import json
import re
import sys

HERE = Path(__file__).resolve().parent
FIRST = 'en ru es fr de pt-BR pt-PT ar hi id ja ko zh-Hans zh-Hant th'.split()
ADDED = 'cs el he it nl pl sv tr uk vi'.split()
LANGUAGES = FIRST + ADDED
CLOUD = ('gpt','mini')
MODELS = CLOUD + ('Llama','qwen')
CAPTURE_VERSION = 'beforeword-expanded/1.1'
ALLOWED_STATUS = {'ok','truncated','skipped','refusal','timeout','error','unsupported'}
CAPTURE_FIELDS = set('id session turn requested_model temperature run_id history_sha256 status answer '
                     'reported_model usage finish_reason elapsed_ms partial error_type http'.split())
SETTINGS_FIELDS = set('filename sha256 runtime version n_ctx seed temperature repeat_penalty threads '
                      'gpu_layers split_mode main_gpu format template platform parallel_max_tokens model '
                      'reasoning_effort cloud stream max_tokens retries editions'.split())
USAGE_FIELDS = set('prompt_tokens completion_tokens total_tokens completion_tokens_details '
                   'prompt_tokens_details accepted_prediction_tokens rejected_prediction_tokens '
                   'reasoning_tokens audio_tokens cached_tokens'.split())

def require(ok, message):
    if not ok:
        raise ValueError(message)

def digest(data):
    return sha256(data).hexdigest()

def doc(obj):
    return (json.dumps(obj, ensure_ascii=False, sort_keys=True, indent=1, allow_nan=False)+'\n').encode()

def jlines(rows):
    return ''.join(json.dumps(r, ensure_ascii=False, separators=(',',':'), allow_nan=False)+'\n'
                   for r in rows).encode()

def load_component(name,path):
    spec = importlib.util.spec_from_file_location(name,path)
    obj = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(obj)
    return obj

def suite(path):
    ex = path/'expanded'
    sys.path.insert(0,str(ex))
    try:
        long = load_component('full_grade',ex/'score.py')
        original = load_component('original_grade',ex/'original'/'score.py')
        short = load_component('short_grade',path/'parallel'/'score.py')
    finally:
        sys.path.pop(0)
    require(long.LANGS == LANGUAGES, 'edition order/version mismatch')
    return short,long,original

def metadata(obj):
    require(isinstance(obj,dict), 'invalid settings')
    require(obj.keys() <= SETTINGS_FIELDS, 'unexpected settings field')
    require(type(obj.get('temperature')) in (int,float) and obj['temperature']==0, 'unexpected temperature')
    if 'max_tokens' in obj:
        keys = obj['max_tokens']
        require(set(keys) <= {'parallel','original','adapted','free','scope','responses','machine'}
                and all(type(x) is int and x in (64,128) for x in keys.values()),'token caps')
    if 'editions' in obj:
        require(obj['editions']==ADDED, 'settings list of locales')
    if 'filename' in obj:
        require(Path(obj['filename']).name==obj['filename'],'non-public filename')
        require(re.fullmatch('[0-9a-f]{64}',obj.get('sha256','')),'weights digest')
    return obj.get('model',obj.get('filename'))

def usage(obj):
    require(type(obj) is dict and obj.keys() <= USAGE_FIELDS,'unexpected usage data')
    for value in obj.values():
        if isinstance(value,dict):
            usage(value)
        else:
            require(value is None or (type(value) is int and value>=0),'unexpected usage value')

def captures(path,short):
    data = list(short.read(path))
    require(len({q.get('run_id') for q in data})==1,'mixed or empty capture '+str(path))
    for q in data:
        require(q.keys() <= CAPTURE_FIELDS and re.fullmatch('[0-9a-f]{32}',q.get('run_id','')),
                'invalid fields or run identifier in '+str(path))
        require(q.get('status') in ALLOWED_STATUS,'unexpected status')
        require(q.get('temperature')==0,'invalid temperature')
        if 'usage' in q:
            usage(q['usage'])
        if q.get('error_type') is not None:
            require(re.fullmatch(r'[A-Za-z_][A-Za-z_0-9]{0,90}',q['error_type']),'error class')
    return data

def index(rows,expected,source):
    d = {r['id']:r for r in rows}
    require(len(rows)==len(d) and set(d)==set(expected), 'missing, repeated or unrelated ID in '+source)
    return d

def audit(questions,answers,short,model):
    """Check every available input history, including positions without an exact target."""
    by_id = index(answers,[q['id'] for q in questions],'transcript')
    previous = None
    for q in questions:
        uid = q['id']
        r = by_id[uid]
        session = q.get('session',uid)
        if session != previous:
            history,blocked,previous = [],False,session
        require(r['turn']==q.get('turn',1) and r['session']==session,'turn mismatch '+uid)
        require(r['requested_model']==model and r.get('reported_model',model)==model,'configuration mismatch '+uid)
        if blocked:
            require(r['status']=='skipped' and 'history_sha256' not in r,'invalid continuation '+uid)
            continue
        require(r['status']!='skipped','unexplained skip '+uid)
        history.append({'role':'user','content':q['prompt']})
        require(short.history_hash(history)==r.get('history_sha256'),'history mismatch '+uid)
        if r['status']=='ok':
            require(type(r.get('answer')) is str and r.get('finish_reason')=='stop','completion '+uid)
            history.append({'role':'assistant','content':r['answer']})
        else:
            blocked = True
    return by_id

def by_cohort(root,summary,full,questions,short,langs):
    """Expose both time periods explicitly. Never pool short, full or open tasks."""
    out = {}
    def totals(groups):
        metrics = {}
        for group in groups:
            for key,pair in group.items():
                if key not in metrics:
                    metrics[key] = {'correct':0,'n':0}
                metrics[key]['correct'] += pair['correct']
                metrics[key]['n'] += pair['n']
        return metrics
    for name,editions in [('first15',FIRST),('added10',ADDED)]:
        if not set(editions).issubset(langs):
            continue
        models = {}
        for tag in MODELS:
            directory = root/'captures'/name/tag
            data = {}
            short_rows = list(short.read(directory/'parallel.jsonl'))
            data['parallel'] = {'status':dict(Counter(x['status'] for x in short_rows))}
            if 'parallel' in summary[tag]:
                units = summary[tag]['parallel']['locales']
                data['parallel']['metrics'] = totals(units[lang] for lang in editions)
            if tag in CLOUD:
                data['machine'] = {
                    'metrics':totals(full[tag][lang]['metrics'] for lang in editions),
                    'status':dict(sum((Counter(full[tag][lang]['completion']) for lang in editions),Counter()))
                }
                response_ids = {q['id'] for lang in editions for q in questions[lang][1]}
                source_parts = ('adapted','free','scope') if name=='first15' else ('adapted',)
                response_rows = [r for part in source_parts for r in short.read(directory/(part+'.jsonl'))
                            if r['id'] in response_ids]
                require(len(response_rows)==48*len(editions),'responses count '+tag+' '+name)
                data['responses'] = {'status':dict(Counter(q['status'] for q in response_rows))}
            models[tag] = data
        out[name] = {'languages':editions,'models':models}
    if len(out)==2:
        for tag in MODELS:
            parts = [c['models'][tag]['parallel']['metrics'] for c in out.values()]
            require(totals(parts)==summary[tag]['parallel']['metrics'], 'short denominator mismatch '+tag)
    return out

def response_counts(long,items,answers):
    """Count supplied string targets after audit() checks each original run separately."""
    by_language = {}
    totals = Counter()
    for lang,edition in items.items():
        # English and Russian each span two runs. Keep their original run IDs.
        report = long.response_report(edition,answers,'separate_runs',set())
        kinds = Counter(row['comparison'] for row in report['observations'])
        counts = {k:kinds[k] for k in ('match','different','incomplete','no_exact_target')}
        counts['exact_string'] = report['metrics']['scope_exact']['n']
        require(counts['no_exact_target']==38 and counts['exact_string']==10
                and counts['match']+counts['different']+counts['incomplete']==10,
                'unexpected target count '+lang)
        by_language[lang] = counts
        totals.update(counts)
    return {'all':dict(totals),'by_language':by_language}

def collect(root):
    short,long,original = suite(root)
    langs = LANGUAGES
    locale = long.ensure(LANGUAGES)
    prompts = list(short.read(root/'parallel/prompts.jsonl'))
    short.load()
    errata = json.loads((root/'expanded'/'errata.json').read_bytes())
    require(all(x['track']=='responses' and x['language'] in FIRST for x in errata),'unexpected machine erratum')
    questions, response_items = {}, {}
    for lang in langs:
        auto,items = locale[lang]
        machine = [q for q,k in auto]
        response_prompts = [q for q,k in items]
        if lang in FIRST:
            prior = list(short.read(root/'legacy-responses'/'prompts'/(lang+'.responses.jsonl')))
            prior_keys = list(short.read(root/'legacy-responses'/'keys'/(lang+'.responses.jsonl')))
            prior_keys = index(prior_keys,[q['id'] for q in prior],lang+' original response keys')
            old = {q['id'] for q in prior}
            new = {q['id'] for q in response_prompts}
            changes = [q for q in errata if q['language']==lang]
            require(old-new=={q['previous_id'] for q in changes}
                    and new-old=={q['new_id'] for q in changes},'responses edition mismatch '+lang)
            # Validate the retained targets by ID, even when a revision changed row order.
            replacements = {e['previous_id']:e['new_id'] for e in changes}
            revised = {k['id']:k for q,k in items}
            for uid,k in prior_keys.items():
                target_id = replacements.get(uid,uid)
                require(revised[target_id]==dict(k,id=target_id),'response key mismatch '+uid)
            response_prompts = prior
            items = [(q,prior_keys[q['id']]) for q in prior]
        response_items[lang] = items
        require(len(machine)==180 and len(response_prompts)==48,'prompt counts '+lang)
        questions[lang] = machine,response_prompts
    require(len({q['id'] for lists in questions.values() for group in lists for q in group})==228*len(langs),
            'repeated prompt ID')
    generated = {}
    summary,full,coverage,counts = {},{},{},{}
    versions = {'series':{'first15':FIRST,'added10':ADDED},'short':short.VERSION,
                'full':CAPTURE_VERSION,'replay_full':long.TRACK,'original':'0.1.0','responses_revision_count':len(errata),
                'historical_responses':'legacy-responses/','models':{}}
    for tag in MODELS:
        prior = root/'captures'/'first15'/tag
        later = root/'captures'/'added10'/tag
        rows = []
        materials = []
        result = {}
        settings = json.loads((prior/'settings.json').read_bytes())
        model = metadata(settings)
        versions['models'][tag] = model
        cohorts = [('first15',prior,FIRST),('added10',later,ADDED)]
        for cohort,path,languages in cohorts:
            config = json.loads((path/'settings.json').read_bytes())
            require(metadata(config)==model,tag+' model changed')
            if tag not in CLOUD:
                require(config['sha256']==settings['sha256'],tag+' weights changed')
            tasks = [q for q in prompts if q['lang'] in languages]
            source = captures(path/'parallel.jsonl',short)
            require(len(tasks)==14*len(languages),'short count')
            audit(tasks,source,short,model)
            rows += source
            if tag not in CLOUD:
                continue
            if cohort=='first15':
                require(metadata(json.loads((path/'adapted-settings.json').read_bytes()))==model,
                        'historical model mismatch')
                for track,n in [('original',360),('free',48),('scope',48)]:
                    file = path/(track+'.jsonl')
                    series = captures(file,short)
                    require(len(series)==n,'track count '+track)
                    result[track] = {'sha256':digest(file.read_bytes()),'status':dict(Counter(q['status'] for q in series))}
                    if track=='original':
                        result[track].update(original.grade(series))
                    materials += series
            extra = captures(path/'adapted.jsonl',short)
            require(len(extra)==(2964 if cohort=='first15' else 2280),'adapted count '+cohort)
            materials += extra
            expected = [q for l in languages for group in questions[l] for q in group]
            trial = materials if cohort=='first15' else extra
            audit(expected,trial,short,model)
        merged = [{k:v for k,v in r.items() if k!='run_id'} for r in rows]
        blob = jlines(merged)
        generated[f'runs/{tag}/parallel.jsonl'] = blob
        result['parallel'] = dict(short.grade(merged),sha256=digest(blob))
        summary[tag] = result
        if tag in CLOUD:
            want = [q['id'] for l in langs for q in questions[l][0]]
            response_ids = [q['id'] for l in langs for q in questions[l][1]]
            responses = index(materials,want+response_ids,tag+' full')
            scored = [responses[uid] for uid in want]
            response_rows = [responses[uid] for uid in response_ids]
            require(len(scored)==len(langs)*180 and len(response_rows)==len(langs)*48,'full coverage')
            full[tag] = long.grade(langs,scored)['by_language']
            counts[tag] = response_counts(long,response_items,responses)
            def states(items):
                return dict(Counter(q['status'] for q in items))
            coverage[tag] = {'machine':states(scored),'responses':states(response_rows),'total':states(materials)}
            generated[f'runs/{tag}/counts.json'] = doc(coverage[tag]['total'])
            generated[f'runs/{tag}/machine.jsonl'] = jlines(scored)
            generated[f'runs/{tag}/responses.jsonl'] = jlines(response_rows)
    generated['report.json'] = doc(summary)
    generated['full.json'] = doc(full)
    generated['responses.json'] = doc(counts)
    generated['coverage.json'] = doc(coverage)
    generated['versions.json'] = doc(versions)
    generated['cohorts.json'] = doc(by_cohort(root,summary,full,questions,short,langs))
    return generated

def inventory(root):
    return {p.relative_to(root).as_posix():p.read_bytes()
            for p in sorted(root.rglob('*')) if p.is_file() and '__pycache__' not in p.parts
            and p.relative_to(root).as_posix()!='SHA256SUMS'}

def signatures(files):
    return ''.join(digest(blob)+'  '+name+'\n' for name,blob in sorted(files.items())).encode()

def verify():
    files = inventory(HERE)
    require(signatures(files)==(HERE/'SHA256SUMS').read_bytes(),'file integrity failure')
    expected = collect(HERE)
    for path,blob in expected.items():
        require(blob==files[path],'replay mismatch '+path)
    for tag in MODELS:
        short = json.loads(files['report.json'])[tag]['parallel']
        print(tag,'short',short['status'],'histories',short['checked_histories'])
        if tag in CLOUD:
            print(tag,'full',json.loads(files['coverage.json'])[tag])
            print(tag,'responses',json.loads(files['responses.json'])[tag]['all'])
    print('Verified',len(files),'files. All combined tables reproduced offline.')

if __name__=='__main__':
    sys.dont_write_bytecode = True
    argparse.ArgumentParser(description=__doc__).parse_args()
    verify()
