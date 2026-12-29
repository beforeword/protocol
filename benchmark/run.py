"""Capture one local model's replies to the machine, responses, or parallel track.
Uses only the prompt files and the published checksums. No answer keys are read.
A model is never contacted by any of the package verification commands.
"""
import argparse, json, sys
from pathlib import Path
from uuid import uuid4
from hashlib import sha256

ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT/'parallel'))
from run import endpoint, request, batches

def plan(track,lang):
    manifest=json.loads((ROOT/'manifest.json').read_text('utf-8'))
    languages=manifest['languages']
    if lang!='all' and lang not in languages:
        raise ValueError('unknown locale '+lang)
    if track=='parallel':
        if lang!='all':
            raise ValueError('use --lang all for the parallel track')
        return [ROOT/'parallel/prompts.jsonl']
    suffix='.responses.jsonl' if track=='responses' else '.jsonl'
    return [ROOT/'expanded/prompts'/(locale+suffix) for locale in (languages if lang=='all' else [lang])]

def verify(files):
    checks={}
    for line in (ROOT/'SHA256SUMS').read_text('ascii').splitlines():
        digest,name=line.split('  ',1)
        if name in checks:
            raise ValueError('duplicate inventory entry')
        checks[name]=digest
    for f in [ROOT/'manifest.json',*files]:
        name=f.relative_to(ROOT).as_posix()
        if not f.is_file() or f.is_symlink() or sha256(f.read_bytes()).hexdigest()!=checks.get(name):
            raise ValueError('missing or changed '+name)

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--track',required=True,choices=('machine','responses','parallel'))
    p.add_argument('--lang',required=True,help='locale code or all')
    p.add_argument('--model',required=True)
    p.add_argument('--url',default='http://127.0.0.1:8080/v1/chat/completions')
    p.add_argument('--timeout',type=int,default=90)
    p.add_argument('--out',type=Path,required=True)
    a=p.parse_args()
    if a.timeout<1 or not a.model.strip():p.error('positive timeout and model name required')
    try:
        endpoint(a.url)
        verify([])
        files=plan(a.track,a.lang)
        verify(files)
        uid=uuid4().hex
        def ask(messages):
            return request(a.url,dict(model=a.model,messages=messages,stream=False,temperature=0),a.timeout)
        count=0
        with a.out.open('x',encoding='utf-8',newline='\n') as out:
            for row in batches(files,ask):
                row.update(requested_model=a.model,temperature=0,run_id=uid,track=a.track)
                out.write(json.dumps(row,ensure_ascii=False,allow_nan=False)+'\n')
                out.flush()
                count+=1
        print(count,'positions recorded. Inspect the statuses before scoring.')
    except (OSError,ValueError,KeyError) as exc:
        p.error(str(exc))
if __name__=='__main__':
    main()

