"""Compare the source examples to the reference module, optionally render both formats."""
import argparse
import json
from pathlib import Path
import subprocess
from tempfile import TemporaryDirectory
from xml.etree import ElementTree as ET

HERE = Path(__file__).resolve().parent
DRAFT = HERE / 'draft-shebetov-beforeword-protocol-00.xml'


def check():
    root = ET.parse(DRAFT).getroot()
    if root.get('version') != '3' or root.get('docName') != DRAFT.stem:
        raise ValueError('Wrong document name or RFCXML version')
    if root.find('.//email') is not None or root.find('.//boilerplate') is not None:
        raise ValueError('Unexpected contact or boilerplate')
    for element in root.iter():
        if {'pn', 'prepTime', 'slugifiedName', 'scripts'} & element.attrib.keys():
            raise ValueError('Use the unprocessed XML source')
    examples = {node.get('anchor'): json.loads(node.text)
                for node in root.findall('.//sourcecode[@type="json"]')}
    subprocess.run(['node', '--input-type=module', '-e', r"""
import assert from 'node:assert/strict'
import {readFileSync} from 'node:fs'
import * as core from '../../core/dist/record.js'
const examples=JSON.parse(readFileSync(0,'utf8'))
const read=hex=>Uint8Array.from(Buffer.from(hex,'hex'))
const one=read('D0AF'), sample=read('D0AF20F09F8D800D0A')
const record=examples['record-example']
assert.deepEqual(record,core.beforeword(one))
assert.deepEqual(core.restore(record),one)
assert.deepEqual(core.structureOnly(one),examples['structure-example'])
assert.deepEqual(core.compactStructure(sample),examples['compact-example'])
const map=core.expandStructure(examples['compact-example'])
assert.deepEqual(map,core.structureOnly(sample))
assert.deepEqual(core.rangeOf(map,2,3),{from:2,to:3,byteStart:3,byteEnd:7,utf16Start:2,utf16End:4})
assert.deepEqual(core.rangeOf(map,5,5),{from:5,to:5,byteStart:9,byteEnd:9,utf16Start:6,utf16End:6})
for(const [axis,offset] of [['byte',4],['utf16',3]]){
  assert.throws(()=>core.boundaryAt(map,axis,offset),{code:'NOT_BOUNDARY',offset})
}
record.cells[0].byteEnd=1
assert.equal(core.isRecordMap(record),false)
assert.throws(()=>core.restore(record),{code:'INVALID_MAP'})
for(const [hex,widths] of examples.vectors.valid){
  const bytes=read(hex)
  assert.equal(core.compactStructure(bytes).widths,widths)
  assert.deepEqual(core.restore(core.beforeword(bytes)),bytes)
}
for(const [hex,offset] of examples.vectors.invalid){
  assert.throws(()=>core.beforeword(read(hex)),{code:'INVALID_UTF8',offset})
}
console.log('Verified three wire maps, ranges, rejection cases and all embedded vectors.')
"""], cwd=HERE, input=json.dumps(examples), text=True, check=True)


def render():
    with TemporaryDirectory(dir=HERE) as directory:
        execution = subprocess.run([
            'xml2rfc', '--no-network', '--date', '2026-12-29', '--cache', directory,
            '--text', '--html', '--path', directory, DRAFT.name
        ], cwd=HERE, capture_output=True, text=True)
        if execution.returncode or 'Warning:' in execution.stderr:
            raise RuntimeError(execution.stderr)
        for ext in ('txt', 'html'):
            rendered = (Path(directory) / f'{DRAFT.stem}.{ext}').read_text(encoding='utf-8')
            if not all(k in rendered for k in ('beforeword/1.0', '21411', 'Security Considerations')):
                raise ValueError(f'Incomplete {ext} rendering')
            print(f'Rendered {ext} offline, {len(rendered.encode())} bytes.')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--render', action='store_true')
    args = parser.parse_args()
    check()
    if args.render:
        render()
