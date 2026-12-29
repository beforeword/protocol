"""Rebuild the bilingual, self-contained file-agent results page from local logs."""
import argparse
import base64
import gzip
import hashlib
import io
import json
from pathlib import Path
import subprocess
import tempfile

HERE = Path(__file__).resolve().parent
SOURCE = HERE.parents[2] / 'research' / 'action-30'


def read(file):
    return json.loads(file.read_bytes())


def check(condition, message):
    if not condition:
        raise ValueError(message)


def render(work):
    subprocess.run(['node', SOURCE / 'score.mjs', work, '--browse'], check=True)
    summary = read(SOURCE / 'summary.json')
    check(read(work / 'summary.json') == summary, 'The replay differs from the study summary')
    data = read(work / 'cases.json')
    check(data['runs'] == summary['runs'] and len(data['models']) == 4, 'Model runs differ')
    check(data['modes'] == ['plain', '2.9', 'instruction', 'core', 'host'], 'Unexpected modes')
    tasks, paths = read(SOURCE / 'tasks.json'), read(SOURCE / 'paths.json')
    check(data['tasks'] == tasks and len(tasks) == 1000, 'Incomplete tasks')
    check(data['paths'] == [{k: v for k, v in p.items() if k != 'body'} for p in paths] and
          len(paths) == 1500, 'Incomplete paths')
    ids = {row['id'] for row in tasks + paths}
    check(len(ids) == 2500, 'Duplicate case')
    for mi in range(4):
        for mode in data['modes']:
            check(data['cases'][f'{mi}-{mode}'].keys() == ids, 'Missing response')
    instruction = (SOURCE / 'instruction-2.9.txt').read_text(encoding='utf-8')
    supplement = (SOURCE / 'action-en.txt').read_text(encoding='utf-8')
    data['systems'] = {'plain': '', '2.9': instruction, 'instruction': instruction + '\n' + supplement}
    stream = io.BytesIO()
    with gzip.GzipFile(fileobj=stream, filename='', mode='wb', mtime=0, compresslevel=9) as output:
        output.write(json.dumps(data, ensure_ascii=False, separators=(',', ':'), allow_nan=False).encode())
    template = (HERE / 'results.template.html').read_bytes()
    check(template.count(b'@RECORDS@') == 1, 'Expected one dataset placeholder')
    return template.replace(b'@RECORDS@', base64.b64encode(stream.getvalue()))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--out', type=Path, required=True, help='Write one self-contained results.html')
    path = parser.parse_args().out.resolve()
    if path.name != 'results.html':
        parser.error('The output filename must be results.html')
    with tempfile.TemporaryDirectory() as tmp:
        page = render(Path(tmp))
    path.parent.mkdir(parents=True, exist_ok=True)
    if path.exists() and path.read_bytes() != page:
        raise FileExistsError('Choose a clean output directory')
    if not path.exists():
        with path.open('xb') as output:
            output.write(page)
    print(hashlib.sha256(page).hexdigest(), path.name)
