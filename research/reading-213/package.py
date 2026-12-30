"""Deterministic beforeword 2.13 public kit, run inside the protocol checkout."""
import hashlib,io,json,sys,re,zipfile,subprocess
from pathlib import Path as P
here=P(__file__).resolve().parent
root=here.parents[1]
sha=lambda b:hashlib.sha256(b).hexdigest()
exclude=re.compile(rb'(?i)(?:\b(?:hf_|github_pat_|gh[pousr]_|sk-(?:proj-)?)[a-z0-9_\-]{20,}|BEGIN [A-Z0-9 ]*PRIVATE KEY|\bBearer\s+[A-Za-z0-9_.=-]{20,}|https?://[^/\s\x22\x27]{1,80}:[^/\s\x22\x27]{4,80}@|(?:X-Amz-Credential|X-Amz-Signature|access_token|[?&]token)=[a-z0-9_%./+-]{12,}|-----BEGIN (?:PGP (?:SIGNATURE|SIGNED MESSAGE)|SSH SIGNATURE|CMS|PKCS7|SIGNATURE)-----|/Use[r]s/|/privat[e]/tmp/|/tmp/b[w]-)')
def collect(data,hub,pages,packages):
    files={}
    def add(name,b):
        assert not P(name).is_absolute()and '..'not in P(name).parts and not name.startswith('.')and name not in files
        assert not name.endswith(('.asc','.sig','.p7s','.pem','.pyc','.DS_Store','.key.bak'))
        assert name not in ['.env']and not exclude.search(b),name
        files[name]=b
    scopes=['research/reading-213','integrations/reading213','integrations/decision','integrations/wasm','integrations/editor','integrations/gateway','integrations/mcp','integrations/standards','core','LICENSE.md','integrations/reading212/bridge.py','research/reading-212/public','research/action-41/operations/history.json','research/action-41/public/commands.json','research/action-41/literal/public/commands.json','research/action-41/literal/ops/draw.py']
    paths=subprocess.check_output(['git','ls-files','-z','--',*scopes],cwd=root).decode().strip('\0').split('\0')
    for name in paths:
        if any(part.startswith('.') for part in P(name).parts):continue
        path=root/name
        assert path.is_file()and not path.is_symlink()
        add(name,path.read_bytes())
    for directory,names in [(pages,['en.html','ru.html']),(data,['subjects.json','summary.json','review.json','review.jsonl'])]:
        for k in names:add('report/'+k,(directory/k).read_bytes())
    prev=(data/'subjects-212.json').read_bytes()
    assert sha(prev)=='c9957f5e4600a152bd6a3b9963dab4a18b6c5a00802725a490a419ff3fe8caa4'
    add('report/subjects-212.json',prev)
    for path in sorted(hub.glob('reading213-*.jsonl')):add('data/'+path.name,path.read_bytes())
    for path in sorted(packages.iterdir()):
        if path.suffix in ('.tgz','.whl'):add('packages/'+path.name,path.read_bytes())
    assert len([k for k in files if k.startswith('packages/')])==2
    assert len([k for k in files if k.startswith('data/')])==7
    for req in ('draw.key','summary.json','score.py','review/summary.json','observations/jobs.json','README.ru.md',*[f'observations/m{i}.txt' for i in range(4)]):
        assert 'research/reading-213/'+req in files,req
    assert files['research/reading-213/summary.json']==files['report/summary.json']
    assert files['research/reading-213/review/summary.json']==files['report/review.json']
    assert sha(files['report/subjects.json'])==json.loads(files['report/summary.json'])['subjects_sha256']
    assert sha(files['report/review.jsonl'])==json.loads(files['report/review.json'])['sha256']
    add('README.md',(here/'README.md').read_bytes())
    add('metadata.json',b'{"author":"Kirill Shebetov","homepage":"https://beforeword.xyz/"}\n')
    add('SHA256SUMS',''.join(sha(files[k])+'  '+k+'\n'for k in sorted(files)).encode())
    return files
def main(data,hub,pages,packages,path):
    files=collect(data,hub,pages,packages)
    stream=io.BytesIO()
    with zipfile.ZipFile(stream,'w')as z:
        for name,b in sorted(files.items()):
            info=zipfile.ZipInfo('beforeword-213/'+name,(2026,12,30,0,0,0))
            info.external_attr=0o100644<<16
            info.create_system=3
            z.writestr(info,b,compress_type=zipfile.ZIP_DEFLATED,compresslevel=9)
    data=stream.getvalue()
    with zipfile.ZipFile(io.BytesIO(data))as check:
        assert check.testzip()is None and not check.comment
        for item in check.infolist():
            assert not item.extra and not item.comment and check.read(item)==files[item.filename.split('/',1)[1]]
    path.write_bytes(data)
    print('PASS',len(files),len(data),sha(data))
if __name__=='__main__':main(*map(P,sys.argv[1:]))
