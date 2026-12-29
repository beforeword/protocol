"""Rebuild comparison48.parquet with Python 3.12 and pyarrow 27.0.0.

Usage from the unpacked study: python3 export_hf.py path/to/comparison48.parquet
Each request is present once. The paired baseline belongs to the main series.
"""
from pathlib import Path
import json
import subprocess
import sys

import pyarrow as pa
import pyarrow.parquet as pq

ROOT = Path(__file__).resolve().parent
FIELDS = [
    ('question_id', pa.string()), ('lang', pa.string()), ('question', pa.string()),
    ('model', pa.string()), ('mode', pa.string()), ('answer', pa.string()),
    ('partial', pa.string()), ('expected', pa.string()), ('matched', pa.bool_()),
    ('exact_match', pa.bool_()), ('status', pa.string()), ('track', pa.string()),
    ('series', pa.string()), ('paired', pa.bool_()), ('input', pa.string()),
    ('quant', pa.string()), ('revision', pa.string()), ('max_tokens', pa.int32()),
    ('prompt_tokens', pa.int32()), ('completion_tokens', pa.int32()),
    ('finish_reason', pa.string()), ('model_index', pa.int32()),
    ('id', pa.string()), ('transcript', pa.string()), ('transcript_sha256', pa.string()),
]


def records():
    for folder in (ROOT, ROOT/'followup'):
        subprocess.run([sys.executable, '-IB', 'audit.py'], cwd=folder, check=True)
    items = {(i['id'],i['lang']):i for i in json.loads((ROOT/'items.json').read_bytes())}
    follow = json.loads((ROOT/'followup/summary.json').read_bytes())
    paired = set(follow['paired_indices'])
    rows = []
    for series, folder in [('main', ROOT), ('followup', ROOT/'followup')]:
        report = json.loads((folder/'summary.json').read_bytes())
        prompts = {uid:p for _,uid,p in json.loads((folder/'inputs.json').read_bytes())}
        for run in report['runs']:
            path = folder/run['file']
            header, *output, footer = map(json.loads, path.read_bytes().splitlines())
            for r in output:
                q, lang, mode = r['id'].split('-')
                item = items[q,lang]
                obs = run['observations'][r['id']]
                control = item['target'] is not None
                rows.append(dict(
                    question_id=q, lang=lang, question=item['question'],
                    model=header['model'], model_index=run['index'], mode=mode,
                    answer=r.get('answer'), partial=r.get('partial'), expected=item['form'],
                    matched=obs['control_match' if control else 'form_normalized'],
                    exact_match=obs['control_match' if control else 'form_exact'],
                    status=r['status'], track='controls' if control else 'open', series=series,
                    paired=run['index'] in paired, input=prompts[r['id']], quant=run['quant'],
                    revision=header['revision'], max_tokens=header['max_tokens'],
                    prompt_tokens=r.get('prompt_tokens'), completion_tokens=r.get('completion_tokens'),
                    finish_reason=r.get('finish_reason'), id=r['id'],
                    transcript=str(path.relative_to(ROOT).as_posix()), transcript_sha256=run['sha256']))
    if len({(r['id'], r['model_index']) for r in rows}) != len(rows):
        raise ValueError('Repeated model and request ID')
    modes = ['plain','guided','revised','clarified']
    return sorted(rows,key=lambda r:(r['question_id'],r['lang'],r['model_index'],modes.index(r['mode'])))


if __name__ == '__main__':
    dest = Path(sys.argv[1])
    if dest.exists():
        raise FileExistsError(dest)
    rows = records()
    table = pa.Table.from_pylist(rows, schema=pa.schema(FIELDS))
    pq.write_table(table, dest, compression='zstd',compression_level=9,row_group_size=512)
    if rows != pq.read_table(dest).to_pylist():
        raise ValueError('Round-trip mismatch')
    print('Verified',len(rows),'rows and',len(FIELDS),'columns.')
