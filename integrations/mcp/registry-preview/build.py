"""Reproduce the MCP-only npm candidate. No network or publication commands."""
import argparse
import gzip
import hashlib
import io
import json
from pathlib import Path
import tarfile

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
VERSION = '1.0.0-rc.3'
NAME = 'beforeword-mcp'
ARCHIVE = f'{NAME}-{VERSION}.tgz'
ENTRY = 'integrations/mcp/server.mjs'
SCHEMA_URL = 'https://static.modelcontextprotocol.io/schemas/2025-12-11/server.schema.json'


def require(condition, message):
    if not condition:
        raise ValueError(message)


def match(server, package):
    require(server['$schema'] == SCHEMA_URL, 'schema')
    require(server['name'] == package['mcpName'] and server['name'].startswith('io.github.beforeword/'), 'namespace')
    require(server['version'] == package['version'] == VERSION, 'version')
    require(server['description'] == package['description'] and 0 < len(server['description']) <= 100, 'description')
    require(server['packages'] == [{'registryType':'npm', 'identifier':NAME,
                                     'version':VERSION, 'transport':{'type':'stdio'}}], 'npm transport')
    require(package['name'] == NAME and package['bin'] == {NAME:ENTRY}, 'executable')
    require(package['repository']['directory'] == server['repository']['subfolder'], 'source directory')
    require(package['repository']['url'] == 'git+' + server['repository']['url'] + '.git', 'repository')
    require(not set(package).intersection(('scripts','dependencies','private')), 'unexpected package settings')


def sources():
    files = {'package.json': (HERE/'package-manifest.json').read_bytes(),
             'README.md': (HERE/'PACKAGE.md').read_bytes(), 'LICENSE': (ROOT/'core/LICENSE').read_bytes()}
    match(json.loads((HERE/'server.json').read_bytes()), json.loads(files['package.json']))
    for path in [ENTRY,'integrations/mcp/tools.mjs','core/dist/index.js','core/dist/record.js','core/reading/index.mjs']:
        files[path] = (ROOT/path).read_bytes()
    old = b'serverInfo:{name:"beforeword-mcp",version:"1.0.0-rc.2"}'
    require(files[ENTRY].count(old) == 1, 'review runtime version before building')
    files[ENTRY] = files[ENTRY].replace(old,old.replace(b'1.0.0-rc.2',VERSION.encode()))
    return files


def build():
    payload = io.BytesIO()
    with tarfile.open(fileobj=payload,mode='w',format=tarfile.USTAR_FORMAT) as tar:
        for key,data in sorted(sources().items()):
            member = tarfile.TarInfo('package/'+key)
            member.size = len(data)
            member.mode = 0o755 if key == ENTRY else 0o644
            tar.addfile(member,io.BytesIO(data))
    output = io.BytesIO()
    with gzip.GzipFile(fileobj=output,mode='wb',mtime=0,filename='',compresslevel=9) as gz:
        gz.write(payload.getvalue())
    return output.getvalue()


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--out',type=Path,help='Optional output directory outside the checkout')
    folder=parser.parse_args().out
    data=build()
    print(hashlib.sha256(data).hexdigest(),ARCHIVE)
    if folder is not None:
        target=(folder/ARCHIVE).resolve()
        require(not target.is_relative_to(ROOT),'choose a directory outside this checkout')
        target.parent.mkdir(parents=True,exist_ok=True)
        if target.exists():
            require(target.read_bytes()==data,'refusing to overwrite a different archive')
        else:
            with target.open('xb') as stream:
                stream.write(data)


if __name__=='__main__':
    main()
