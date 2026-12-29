"""Offline integrity checks and regression tests. No network or model execution."""
import hashlib,json,runpy,subprocess,sys
from pathlib import Path

ROOT=Path(__file__).resolve().parent

def check(condition,message):
    if not condition:
        raise ValueError(message)

def main():
    check(sys.version_info>=(3,10),'Python 3.10+ required')
    check(__debug__,'Run without Python optimization flags')
    subprocess.run([sys.executable,'-B',str(ROOT/'all-words/score.py'),'--check'],check=True)
    names=set()
    for line in (ROOT/'SHA256SUMS').read_text('ascii').splitlines():
        digest,name=line.split('  ',1)
        f=ROOT/name
        check(name not in names and f.resolve().is_relative_to(ROOT) and not f.is_symlink(),name)
        check(f.is_file() and hashlib.sha256(f.read_bytes()).hexdigest()==digest,'missing or modified '+name)
        names.add(name)
    manifest=json.loads((ROOT/'manifest.json').read_bytes())
    langs=manifest['languages']
    check(len(set(langs))==len(langs)==25,'locale list')
    allids=set()
    for lang in langs:
        for sub,n in [('',180),('.responses',48)]:
            src=ROOT/'expanded/prompts'/(lang+sub+'.jsonl')
            items=[json.loads(x) for x in src.read_bytes().split(b'\n') if x]
            ids={x['id'] for x in items}
            check(len(items)==len(ids)==n and not (allids & ids),lang+' duplicate or missing id')
            allids.update(ids)
    parallel=[json.loads(x) for x in (ROOT/'parallel/prompts.jsonl').read_bytes().split(b'\n') if x]
    smallids={x['id'] for x in parallel}
    check(len(smallids)==len(parallel)==350 and not (allids&smallids),'parallel')
    check({x['lang'] for x in parallel}==set(langs),'parallel locales')
    for dir_,args in [('expanded',['build.py','--check']),('expanded',['check.py']),('parallel',['check.py']),('parallel',['transport.py'])]:
        subprocess.run([sys.executable,'-B',*args],cwd=ROOT/dir_,check=True)
    runner=runpy.run_path(str(ROOT/'run.py'))
    for track,n in [('machine',180),('responses',48),('parallel',14)]:
        files=runner['plan'](track,'all')
        runner['verify'](files)
        def mock(messages):
            if len(messages)>1:
                check(messages[-2]=={'role':'assistant','content':''},'wrong captured reply')
            return {'status':'ok','answer':''}
        samples=list(runner['batches'](files,mock))
        check(len(samples)==25*n,track+' sample count')
        check(all(s['status']=='ok' and s['answer']=='' for s in samples),track+' empty replies')
        check(all('history_sha256' in s for s in samples),track+' history')
        def broken(messages):
            if len(messages)==3:
                raise TimeoutError
            return {'status':'ok','answer':'a'}
        errors=list(runner['batches'](files,broken))
        count=25*{'machine':12,'responses':6,'parallel':1}[track]
        check(sum(s['status']=='timeout' for s in errors)==count,track+' timeouts')
        check(sum(s['status']=='skipped' for s in errors)==2*count,track+' skipped')
    print('PASS ·',len(names),'files · 25 editions · 5,700 full and 350 parallel positions · offline checks only')

if __name__=='__main__':
    main()

