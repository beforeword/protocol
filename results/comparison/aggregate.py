"""Recompute the beforeword 25-edition comparison offline with Python 3.11+."""
from __future__ import annotations
from collections import Counter
from hashlib import sha256
from pathlib import Path
from tempfile import TemporaryDirectory
from zipfile import ZipFile, ZipInfo, ZIP_DEFLATED
import argparse
import importlib.util
import json
import os
import re
import shutil
import subprocess
import sys

HERE = Path(__file__).resolve().parent
BASE = HERE.parents[1]
SUITE = HERE.parent/'bench'/'beforeword-benchmark-25'
FIRST = 'en ru es fr de pt-BR pt-PT ar hi id ja ko zh-Hans zh-Hant th'.split()
ADDED = 'cs el he it nl pl sv tr uk vi'.split()
LANGUAGES = FIRST + ADDED
CLOUD = ('gpt','mini')
MODELS = CLOUD + ('Llama','qwen')
ARCHIVE = 'beforeword-comparison-25'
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
        require(set(keys) <= {'parallel','original','adapted','free','scope','manual','machine'}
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
    """Check every available input history, including the unrated positions."""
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

def prepare(path,legacy_only):
    """Select only named benchmark files and public capture types."""
    def take(src,name):
        target = path/name
        target.parent.mkdir(parents=True,exist_ok=True)
        require(src.is_file() and not src.is_symlink(), 'missing regular file '+str(src))
        target.write_bytes(src.read_bytes())
    for fname in ['prompts.jsonl','keys.jsonl','score.py','frozen.sha256']:
        take(SUITE/'parallel'/fname,'parallel/'+fname)
    for fname in ['score.py','build.py','errata.json']:
        take(SUITE/'expanded'/fname,'expanded/'+fname)
    for sub in ('strings','prompts','keys','manifests','original'):
        for src in (SUITE/'expanded'/sub).rglob('*'):
            if src.is_file() and not src.name.startswith('.') and src.suffix in {'.json','.jsonl','.txt','.criteria','.sha256'}:
                take(src,src.relative_to(SUITE))
    take(BASE/'benchmark'/'score.py','expanded/original/score.py')
    for fname in ('keys.jsonl','prompts.jsonl'):
        require((SUITE/'parallel'/fname).read_bytes().startswith((BASE/'international'/fname).read_bytes()),
                'parallel series has changed')
    for lang in FIRST:
        for item in ('prompts','keys'):
            key = f'{item}/{lang}.jsonl'
            require((BASE/'expanded'/key).read_bytes()==(SUITE/'expanded'/key).read_bytes(),
                    'machine fixtures changed '+key)
            manual = f'{item}/{lang}.manual.jsonl'
            take(BASE/'expanded'/manual,'legacy-manual/'+manual)
    for tag in MODELS:
        for group,src in [('first15',BASE/'comparison'/'runs'),('added10',HERE/'out')]:
            if legacy_only and group=='added10':
                continue
            required = ['parallel.jsonl','settings.json']
            if tag in CLOUD:
                required.append('adapted.jsonl')
                if group=='first15':
                    required += ['adapted-settings.json','original.jsonl','free.jsonl','scope.jsonl']
            for file in required:
                take(src/tag/file,f'captures/{group}/{tag}/{file}')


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
                manual_keys = {q['id'] for lang in editions for q in questions[lang][1]}
                manual = ('adapted','free','scope') if name=='first15' else ('adapted',)
                ungraded = [r for part in manual for r in short.read(directory/(part+'.jsonl'))
                            if r['id'] in manual_keys]
                require(len(ungraded)==48*len(editions),'manual count '+tag+' '+name)
                data['ungraded'] = {'status':dict(Counter(q['status'] for q in ungraded))}
            models[tag] = data
        out[name] = {'languages':editions,'models':models}
    if len(out)==2:
        for tag in MODELS:
            parts = [c['models'][tag]['parallel']['metrics'] for c in out.values()]
            require(totals(parts)==summary[tag]['parallel']['metrics'], 'short denominator mismatch '+tag)
    return out

def collect(root,legacy_only=False):
    short,long,original = suite(root)
    langs = FIRST if legacy_only else LANGUAGES
    locale = long.ensure(LANGUAGES)
    prompts = list(short.read(root/'parallel/prompts.jsonl'))
    short.load()
    errata = json.loads((root/'expanded'/'errata.json').read_bytes())
    require(all(x['track']=='manual' and x['language'] in FIRST for x in errata),'unexpected machine erratum')
    questions = {}
    for lang in langs:
        auto,manual = locale[lang]
        machine = [q for q,k in auto]
        unrated = [q for q,k in manual]
        if lang in FIRST:
            prior = list(short.read(root/'legacy-manual'/'prompts'/(lang+'.manual.jsonl')))
            prior_keys = list(short.read(root/'legacy-manual'/'keys'/(lang+'.manual.jsonl')))
            index(prior_keys,[q['id'] for q in prior],lang+' prior criteria')
            old = {q['id'] for q in prior}
            new = {q['id'] for q in unrated}
            changes = [q for q in errata if q['language']==lang]
            require(old-new=={q['previous_id'] for q in changes}
                    and new-old=={q['new_id'] for q in changes},'manual edition mismatch '+lang)
            unrated = prior
        require(len(machine)==180 and len(unrated)==48,'prompt counts '+lang)
        questions[lang] = machine,unrated
    require(len({q['id'] for lists in questions.values() for group in lists for q in group})==228*len(langs),
            'repeated prompt ID')
    generated = {}
    summary,full,coverage = {},{},{}
    versions = {'series':{'first15':FIRST,'added10':ADDED},'short':short.VERSION,
                'full':long.TRACK,'original':'0.1.0','manual_revision_count':len(errata),
                'historical_manual':'legacy-manual/','models':{}}
    for tag in MODELS:
        prior = root/'captures'/'first15'/tag
        later = root/'captures'/'added10'/tag
        rows = []
        materials = []
        result = {}
        settings = json.loads((prior/'settings.json').read_bytes())
        model = metadata(settings)
        versions['models'][tag] = model
        cohorts = [('first15',prior,FIRST)]
        if not legacy_only:
            cohorts.append(('added10',later,ADDED))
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
        if not legacy_only:
            blob = jlines(merged)
            generated[f'runs/{tag}/parallel.jsonl'] = blob
            result['parallel'] = dict(short.grade(merged),sha256=digest(blob))
        summary[tag] = result
        if tag in CLOUD:
            want = [q['id'] for l in langs for q in questions[l][0]]
            unkeyed = [q['id'] for l in langs for q in questions[l][1]]
            responses = index(materials,want+unkeyed,tag+' full')
            scored = [responses[uid] for uid in want]
            open_rows = [responses[uid] for uid in unkeyed]
            require(len(scored)==len(langs)*180 and len(open_rows)==len(langs)*48,'full coverage')
            full[tag] = long.grade(langs,scored)['by_language']
            def states(items):
                return dict(Counter(q['status'] for q in items))
            coverage[tag] = {'machine':states(scored),'ungraded':states(open_rows),'total':states(materials)}
            generated[f'runs/{tag}/counts.json'] = doc(coverage[tag]['total'])
            generated[f'runs/{tag}/machine.jsonl'] = jlines(scored)
            generated[f'runs/{tag}/ungraded.jsonl'] = jlines(open_rows)
    generated['report.json'] = doc(summary)
    generated['full.json'] = doc(full)
    generated['coverage.json'] = doc(coverage)
    generated['versions.json'] = doc(versions)
    generated['cohorts.json'] = doc(by_cohort(root,summary,full,questions,short,langs))
    return generated

def check_published_15(files):
    old = json.loads((BASE/'comparison'/'report.json').read_bytes())
    prev = json.loads((BASE/'comparison'/'full.json').read_bytes())
    summary = json.loads(files['report.json'])
    full = json.loads(files['full.json'])
    for tag in MODELS:
        a = {k:v for k,v in old[tag].items() if k!='parallel'}
        b = {k:v for k,v in summary[tag].items() if k!='parallel'}
        require(a==b,'historical report mismatch '+tag)
        if 'parallel' in summary[tag]:
            short = summary[tag]['parallel']['locales']
            require({l:short[l] for l in FIRST}==old[tag]['parallel']['locales'],'historical short mismatch '+tag)
        if tag in CLOUD:
            require({l:full[tag][l] for l in FIRST}==prev[tag],'historical machine mismatch '+tag)
    print('Historical 15 editions verified. No score changed.',flush=True)

def write(root,files):
    for key,blob in files.items():
        p = root/key
        p.parent.mkdir(exist_ok=True,parents=True)
        p.write_bytes(blob)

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
    print('Verified',len(files),'files. All combined tables reproduced offline.')

def assemble(legacy_only):
    with TemporaryDirectory(prefix='bw25-eval-') as temp:
        root = Path(temp)/ARCHIVE
        prepare(root,legacy_only)
        products = collect(root,legacy_only)
        check_published_15(products)
        if legacy_only:
            return
        write(root,products)
        for name in ('aggregate.py','README.md'):
            shutil.copyfile(HERE/name,root/name)
        files = inventory(root)
        for name,blob in files.items():
            require(not re.search(rb'/(?:Users|home|private/var|tmp)/|-{5}BEGIN .{0,20}PRIVATE KEY|'
                                  rb'sk-(?:proj-)?[A-Za-z0-9_-]{24,}|Bearer [a-zA-Z0-9._-]{10,}|'
                                  rb'(?:chatcmpl-|req_)[a-zA-Z0-9]{15,}',blob),
                    'unexpected non-public string '+name)
        files['SHA256SUMS'] = signatures(files)
        target = HERE/(ARCHIVE+'.zip')
        pending = HERE/(ARCHIVE+'.pending')
        with ZipFile(pending,'w',compression=ZIP_DEFLATED,compresslevel=9) as z:
            for name,blob in sorted(files.items()):
                info = ZipInfo(ARCHIVE+'/'+name,(2026,12,29,0,0,0))
                info.create_system = 3
                info.external_attr = 0o100644 << 16
                z.writestr(info,blob,compress_type=ZIP_DEFLATED,compresslevel=9)
        dest = Path(temp)/'verify'
        with ZipFile(pending) as z:
            require(z.testzip() is None,'archive CRC error')
            z.extractall(dest)
        subprocess.run([sys.executable,'-I','-B','aggregate.py'],cwd=dest/ARCHIVE,check=True)
        write(HERE,products)
        os.replace(pending,target)
        print(target.name,target.stat().st_size,digest(target.read_bytes()))

if __name__=='__main__':
    sys.dont_write_bytecode = True
    cli = argparse.ArgumentParser(description=__doc__)
    if not (HERE/'SHA256SUMS').is_file():
        mode = cli.add_mutually_exclusive_group(required=True)
        mode.add_argument('--build',action='store_true',help='assemble from the two original capture trees')
        mode.add_argument('--legacy-check',action='store_true',help='verify the historical subset only')
        args = cli.parse_args()
        assemble(args.legacy_check)
    else:
        cli.parse_args()
        verify()
