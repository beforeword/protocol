"""Build two reproducible dependency-free archives for Node.js."""
import gzip,hashlib,io,json,sys,tarfile
from pathlib import Path as P
here=P(__file__).resolve().parent
root=here.parents[1]
dest=P(sys.argv[1])
dest.mkdir(exist_ok=True,parents=True)
version="1.0.0-rc.2"
for name,entry in [('beforeword','cli.mjs'),('beforeword-mcp','server.mjs')]:
    config=dict(name=name,version=version,type='module',description='Local UTF-8 reader with exact quotes, record comparisons and an MCP stdio server',
                author='Kirill Shebetov',homepage='https://beforeword.xyz/protocol/',license='MIT',engines={'node':'>=22'},
                repository={'type':'git','url':'git+https://github.com/beforeword/protocol.git','directory':'integrations/mcp'},
                bin={name:'integrations/mcp/'+entry})
    files={'package.json':(json.dumps(config,indent=2)+'\n').encode(),'README.md':(here/'README.md').read_bytes(),
           'LICENSE':(root/'core/LICENSE').read_bytes()}
    for path in ('integrations/mcp/cli.mjs','integrations/mcp/server.mjs','integrations/mcp/tools.mjs','core/dist/index.js','core/dist/record.js','core/reading/index.mjs'):
        files[path]=(root/path).read_bytes()
    files['SHA256SUMS']=''.join(f'{hashlib.sha256(x).hexdigest()}  {n}\n' for n,x in sorted(files.items())).encode()
    out=io.BytesIO()
    with tarfile.open(fileobj=out,mode='w',format=tarfile.USTAR_FORMAT)as z:
        for n,b in sorted(files.items()):
            member=tarfile.TarInfo('package/'+n)
            member.size=len(b)
            member.mode=0o755 if n.endswith(('server.mjs','cli.mjs')) else 0o644
            z.addfile(member,io.BytesIO(b))
    path=dest/f'{name}-{version}.tgz'
    with path.open('wb')as f,gzip.GzipFile(filename='',mode='wb',fileobj=f,mtime=0)as gz:gz.write(out.getvalue())
    print(path.name,hashlib.sha256(path.read_bytes()).hexdigest())
