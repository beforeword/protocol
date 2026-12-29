"""Validate the pinned schema, inspect the built npm archive and exercise installed stdio."""
import argparse
from copy import deepcopy
import hashlib
import io
import json
import os
from pathlib import Path
import subprocess
import sys
import tarfile
from tempfile import TemporaryDirectory

from jsonschema import Draft7Validator, FormatChecker

sys.path.insert(0,str(Path(__file__).resolve().parent))
from build import ARCHIVE, ENTRY, HERE, NAME, VERSION, build, match, require, sources

SCHEMA_SHA = '3fba09590c99f61735d234822279f4223fab9e300c0a81e81c91ab62a4114de0'


def metadata(blob, schema_path):
    schema_bytes=schema_path.read_bytes()
    require(hashlib.sha256(schema_bytes).hexdigest()==SCHEMA_SHA,'schema differs from reviewed snapshot')
    schema=json.loads(schema_bytes)
    server=json.loads((HERE/'server.json').read_bytes())
    require(server['$schema']==schema['$id'],'schema identifier')
    Draft7Validator.check_schema(schema)
    validator=Draft7Validator(schema,format_checker=FormatChecker())
    validator.validate(server)
    expected=sources()
    with tarfile.open(fileobj=io.BytesIO(blob),mode='r:gz') as tar:
        members=tar.getmembers()
        require([m.name for m in members]==['package/'+name for name in sorted(expected)],'inventory')
        for m in members:
            require(m.isfile() and tar.extractfile(m).read()==expected[m.name[8:]],'unexpected archive member')
        require(tar.getmember('package/'+ENTRY).mode==0o755,'entry point is not executable')
        package=json.load(tar.extractfile('package/package.json'))
    match(server,package)
    bad=deepcopy(server)
    bad['packages'][0]['transport']['type']='unknown'
    require(not validator.is_valid(bad),'invalid transport accepted')
    for key,val in [('mcpName','io.github.invalid/other'),('version','1.0.0-rc.2')]:
        try:
            match(server,{**package,key:val})
        except ValueError:
            continue
        raise ValueError('invalid package accepted')
    return package


def installed(folder, blob, package):
    env={'PATH':os.environ['PATH'],'HOME':str(folder),'TMPDIR':str(folder),
         'npm_config_offline':'true','npm_config_audit':'false','npm_config_fund':'false',
         'npm_config_cache':str(folder/'cache'),'npm_config_userconfig':str(folder/'no-user-config'),
         'npm_config_globalconfig':str(folder/'no-global-config'),'npm_config_update_notifier':'false'}
    def run(argv, content=b''):
        result=subprocess.run(argv,cwd=folder,env=env,input=content,capture_output=True,timeout=45)
        require(result.returncode==0,result.stderr.decode(errors='replace')[-1000:])
        return result.stdout
    require(int(run(['node','-p','process.versions.node']).split(b'.')[0])>=22,'Node.js 22+ required')
    archive=folder/ARCHIVE
    archive.write_bytes(blob)
    (folder/'package.json').write_text('{"private":true}\n')
    run(['npm','install','--offline','--ignore-scripts','--no-audit','--no-fund','--no-save',str(archive)])
    root=folder/'node_modules'/NAME
    actual=json.loads((root/'package.json').read_bytes())
    require(actual==package,'installed metadata differs')
    exe=folder/'node_modules/.bin'/NAME
    packets=[
        dict(id=1,method='initialize',params=dict(protocolVersion='2025-11-25',capabilities={},
                                                  clientInfo=dict(name='offline-check',version='1'))),
        dict(method='notifications/initialized'),
        dict(id=2,method='tools/list'),
        dict(id=3,method='tools/call',params=dict(name='beforeword_quote',arguments=dict(source='🐚 beforeword',quote='beforeword'))),
        dict(id=4,method='tools/call',params=dict(name='beforeword_record',arguments=dict(source='\ufeffЯ\r\n'))),
        dict(id=5,method='tools/call',params=dict(name='beforeword_compare',arguments=dict(source='e\u0301',candidate='é'))),
        dict(id=6,method='tools/call',params=dict(name='grant',arguments={}))
    ]
    wire=''.join(json.dumps({'jsonrpc':'2.0',**p},ensure_ascii=False)+'\n'for p in packets).encode()
    replies=[json.loads(line)for line in run([str(exe)],wire).splitlines()]
    require([x['id']for x in replies]==list(range(1,7)),'stdio responses')
    init,listing,quote,record,compare=[x['result']for x in replies[:5]]
    require(init['serverInfo']==dict(name=NAME,version=VERSION),'runtime name/version')
    require(sorted(t['name']for t in listing['tools'])==['beforeword_compare','beforeword_quote','beforeword_record'],'tools')
    require(quote['structuredContent']['range']==dict(**{'from':2,'to':12},byteStart=5,byteEnd=15,utf16Start=3,utf16End=13),'quotation coordinates')
    require(record['structuredContent']['source']=='\ufeffЯ\r\n','BOM or line break lost')
    require(compare['structuredContent']['equal'] is False,'unexpected normalization')
    require(replies[-1]['error']['code']==-32602,'grant should be unavailable')


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--schema',type=Path,default=HERE/'schema/server.schema.json')
    parser.add_argument('--archive',type=Path,help='An existing candidate tarball to compare before installing')
    options=parser.parse_args()
    built=build()
    data=options.archive.read_bytes() if options.archive else build()
    require(built==data,'archive differs from deterministic build')
    package=metadata(data,options.schema)
    print('Schema and package metadata match',package['mcpName'],VERSION)
    with TemporaryDirectory(dir=HERE)as temp:
        installed(Path(temp),data,package)
    print('Offline npm install, stdio initialization, three tools and negative controls passed')
    print(hashlib.sha256(data).hexdigest(),ARCHIVE)
