"""Export one frozen English condition into a fresh standalone test directory."""
from argparse import ArgumentParser
from hashlib import sha256
import json
from pathlib import Path
from shutil import copyfile

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
PIN = '17485c667f7898ade390b6fd8a93c68bc577ade1ad9ab6c047154e15e9225f3d'

def checked(name, digest):
    data = (ROOT/name).read_bytes()
    if sha256(data).hexdigest() != digest:
        raise ValueError('changed source '+name)
    return data

def write(path, value):
    with path.open('x',encoding='utf-8') as out:
        json.dump(value,out,ensure_ascii=False,indent=2)
        out.write('\n')

def build(folder, mode, replay=None, fixture=False):
    lock = json.loads(checked('lock.json',PIN))
    def read(name):
        return checked(name,lock['sha256'][name])
    if mode not in lock['order'] or (fixture and replay):
        raise ValueError('condition')
    system = '' if mode=='plain' else read('instruction-'+mode+'.txt').decode().strip()
    data = read('forms.jsonl')+read('tasks.jsonl')
    cases = [json.loads(b) for b in data.splitlines()]
    prompts = json.loads(read('prompts.json'))
    if len(cases)!=1000 or [[t['id'],t['prompt']] for t in cases]!=prompts[:1000]:
        raise ValueError('English prompt order')
    provider = 'fixture' if fixture else 'replay' if replay else 'loopback'
    plan = dict(wave=68,condition=mode,provider=provider,lock_sha256=PIN,
                cases_sha256=sha256(data).hexdigest(),system=system,
                system_sha256=sha256(system.encode()).hexdigest(),
                temperature=lock['temperature'],seed=lock['seed'],max_tokens=lock['max_tokens'])
    if replay:
        if replay not in {f'm{m}-{mode}-r{r}.jsonl' for m in (0,1) for r in (1,2,3)}:
            raise ValueError('expected the basename of a matching Wave 68 log')
        raw = (ROOT/'logs'/replay).read_bytes()
        replies = [json.loads(line) for line in raw.splitlines()]
        if len(replies)!=1048 or [r[0] for r in replies]!=[p[0] for p in prompts]:
            raise ValueError('reply order')
        plan.update(log=replay,log_sha256=sha256(raw).hexdigest())
    tests = [dict(description=t['id'],vars=dict(uid=t['id'],question=t['prompt']),
                  metadata={k:t[k] for k in ['family','section','split']}) for t in cases]
    config = dict(description=f'beforeword Wave 68 EN • {mode} • {provider}',
                  prompts=['{{question}}'],providers=['file://provider.cjs'],
                  tests=tests)
    config['defaultTest']={'assert':[dict(type='javascript',value='file://exact.cjs',metric='exact')]}
    folder.mkdir(parents=True,exist_ok=False)
    (folder/'cases.jsonl').write_bytes(data)
    if replay:
        (folder/'replay.jsonl').write_bytes(raw)
    write(folder/'manifest.json',plan)
    write(folder/'promptfooconfig.json',config)
    for name in ['provider.cjs','exact.cjs','bundle.cjs','beforeword_inspect.py','test_inspect.py','test.cjs']:
        copyfile(HERE/name,folder/name)

if __name__=='__main__':
    cli=ArgumentParser(description=__doc__)
    cli.add_argument('output',type=Path)
    cli.add_argument('--mode',required=True,choices=('2.6','2.5','plain'))
    mode=cli.add_mutually_exclusive_group()
    mode.add_argument('--replay',metavar='LOG',help='matching filename from ../logs')
    mode.add_argument('--fixture',action='store_true',help='synthetic exact replies for Promptfoo wiring checks only')
    options=cli.parse_args()
    build(options.output,options.mode,options.replay,options.fixture)
