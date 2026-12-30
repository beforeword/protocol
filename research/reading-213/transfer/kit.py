"""Kirill Shebetov · beforeword.xyz · release kit from an indexed checkout."""
import sys,re,json,subprocess,hashlib,zipfile,io,tarfile
from pathlib import Path as P
here=P(__file__).resolve().parent
root=here.parents[2]
sys.path.insert(0,str(here.parent))
from package import exclude
sha=lambda b:hashlib.sha256(b).hexdigest()

def scan(n,b):
    if P(n).is_absolute() or '..' in P(n).parts or n.endswith(('.pem','.sig','.p7s','.asc','.pyc','.DS_Store')) or exclude.search(b):
        raise ValueError('Review '+n)

def archive(data,hub,report,packages,previous,target):
    files={}
    def add(name,p):
        if name in files or p.is_symlink():raise ValueError(name)
        b=p.read_bytes()
        scan(name,b)
        files[name]=b
    scopes=['research/reading-213/transfer','research/reading-213/replay.mjs','research/reading-213/engine',
            'research/reading-213/instruction','research/reading-213/revision/count/counts.py','research/reading-213/revision/project.py','research/reading-213/package.py','integrations/reading213/order',
            'integrations/decision','integrations/wasm','core','LICENSE.md']
    scopes.extend(json.loads((here.parent/"engine/lock.json").read_bytes())["host"])
    indexed=subprocess.check_output(['git','ls-files','-z','--',*scopes],cwd=root).decode().strip('\0').split('\0')
    for name in indexed:
        if any(c.startswith('.')for c in P(name).parts):continue
        add(name,root/name)
    for name in ['checked.json','checked.jsonl','reading.json','blind.json','summary.json','gate-report.json','decisions.jsonl','proposals.json','forced.json']:
        add('report/'+name,data/name)
    for name in ['en.html','ru.html']:add('report/'+name,report/name)
    add('report/subjects.json',previous)
    for f in hub.glob('order213-*.jsonl'):add('data/'+f.name,f)
    for f in packages.iterdir():
        if f.suffix=='.whl':
            with zipfile.ZipFile(f)as z:
                assert not z.comment and z.testzip()is None
                for key in z.namelist():scan(key,z.read(key))
        elif f.suffix=='.tgz':
            with tarfile.open(f,'r:gz')as tar:
                for m in tar:
                    assert m.isfile()
                    scan(m.name,tar.extractfile(m).read())
        else:continue
        add('packages/'+f.name,f)
    assert len([n for n in files if n.startswith('packages/')])==2
    assert len([n for n in files if n.startswith('data/')])==11
    base='research/reading-213/transfer/'
    assert files[base+'summary.json']==files['report/summary.json']
    assert sha(files['report/subjects.json'])==json.loads(files[base+'lock.json'])['historical']
    for f in ['confirm/generate.py','confirm/observations/jobs.json','confirm/reader.py','blind/generate.py','observations/fresh/jobs.json','observations/repeat/jobs.json','gate/replay.py','sealed/audit.py','verify.py','gate/generate.py','sealed/generate.py','observations/jobs.json',*[f'observations/m{i}.txt'for i in range(4)]]:
        assert base+f in files,f
    add('README.md',here/'README.md')
    add('README.ru.md',here/'README.ru.md')
    files['metadata.json']=b'{"author":"Kirill Shebetov","homepage":"https://beforeword.xyz/"}\n'
    files['SHA256SUMS']=''.join(sha(files[k])+'  '+k+'\n'for k in sorted(files)).encode()
    buf=io.BytesIO()
    with zipfile.ZipFile(buf,'w')as z:
        for name,b in sorted(files.items()):
            item=zipfile.ZipInfo('beforeword-213-order/'+name,(2026,12,30,0,0,0))
            item.external_attr=0o100644<<16
            item.create_system=3
            z.writestr(item,b,compress_type=zipfile.ZIP_DEFLATED,compresslevel=7)
    raw=buf.getvalue()
    with zipfile.ZipFile(io.BytesIO(raw))as z:
        assert z.testzip()is None and not z.comment
        for info in z.infolist():
            assert not info.extra and not info.comment and z.read(info)==files[info.filename.split('/',1)[1]]
    target.write_bytes(raw)
    print('PASS',len(files),len(raw),sha(raw))
if __name__=='__main__':archive(*map(P,sys.argv[1:]))
