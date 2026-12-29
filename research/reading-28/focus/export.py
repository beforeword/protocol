"""Rebuild focus28.parquet and compare paired first passes with the primary study."""
import argparse
from collections import Counter
import json
from pathlib import Path
import sys
from tempfile import TemporaryDirectory

import pyarrow as pa
import pyarrow.parquet as pq

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent)]
import check
import export_data as base
from export_data import ev, require

BLOCKS = ('copy', *ev.KINDS)
SCHEMA = pa.schema([*base.TURNS, ('path_passed', pa.bool_()), ('group_passed', pa.bool_())])


def summarize(turns, digest):
    """Recover the full score record from a single row group."""
    last = {k: sum(t['exact'] for t in turns if t['block'] == k) for k in BLOCKS}
    branches = {k: sum(t['path_passed'] for t in turns if t['block'] == k) for k in ev.KINDS}
    return dict(sha256=digest, last=last, branches=branches, paths=sum(branches.values()),
                groups=sum(t['group_passed'] for t in turns if t['block'] == 'copy'),
                finish=dict(Counter(t['finish'] for t in turns)))


def export_run(i, repeat, path, system, expected):
    require(check.count(path) == expected, 'summary mismatch ' + path.name)
    rows = ev.records(path)
    require(ev.sha(path) == expected['sha256'], 'transcript changed ' + path.name)
    common = dict(model=base.MODELS[i]['id'], model_index=i,
                  model_revision=base.MODELS[i]['revision'], condition='focus', repeat=repeat,
                  log_file='focus/logs/' + path.name, log_sha256=expected['sha256'])
    turns = list(base.turn_rows(rows, common, {}))
    index = {(t['block'], t['group']): t for t in turns}
    require(len(index) == len(turns) == 1250, path.name)
    paths = list(base.session_rows(rows, common, {}, index))
    for p in paths:
        index[p['kind'], p['group']]['path_passed'] = p['path_passed']
        index[p['kind'], p['group']]['group_passed'] = p['group_passed']
        if p['kind'] == 'valid':
            index['copy', p['group']].update(path_passed=None, group_passed=p['group_passed'])
    for t in turns:
        t['system_instruction'] = system
    require(summarize(turns, common['log_sha256']) == expected, 'row totals ' + path.name)
    return turns


def transitions(pairs):
    counts = Counter(pairs)
    both, gain, loss, neither = (counts[a, b] for a, b in
                                [(True, True), (False, True), (True, False), (False, False)])
    return dict(primary=both+loss, focus=both+gain, gain=gain, loss=loss, both=both, neither=neither)


def compare(i, turns):
    """Pair by the shared prompt and task key. Earlier model responses may differ."""
    path = ev.path(i, '2.8', 1)
    if not path.is_file():
        return dict(model=i, comparison='no primary log')
    main = base.export_run(i, '2.8', 1, path)
    left = {(t['block'], t['group']): t for t in main['reading28'] if t['block'] in BLOCKS}
    right = {(t['block'], t['group']): t for t in turns}
    require(left.keys() == right.keys(), path.name)
    for key in left:
        require(all(left[key][k] == right[key][k] for k in
                    ('prompt', 'target', 'scenario_id', 'model_revision', 'repeat')), str(key))
    paths = {(p['kind'], p['group']): p for p in main['sessions28']}
    require(paths.keys() == {k for k in right if k[0] != 'copy'}, path.name)
    def metric(source, name, kind=None):
        return transitions((t[name], right[k][name]) for k, t in source.items()
                           if kind is None or k[0] == kind)
    return dict(model=base.MODELS[i]['id'], turns=metric(left, 'exact'),
                paths=metric(paths, 'path_passed'), groups=metric(paths, 'group_passed', 'valid'),
                branches={k: metric(paths, 'path_passed', k) for k in ev.KINDS})


def dump(destination):
    ev.verify()
    summary = json.loads((HERE / 'summary.json').read_bytes())
    instruction = HERE / 'instruction.txt'
    system = instruction.read_text(encoding='utf-8').strip()
    require(summary['instruction'] == ev.sha(instruction), 'instruction mismatch')
    runs = summary['runs']
    require([r['model'] for r in runs] == list(range(4)) and
            all(len(r['passes']) == 3 for r in runs), 'summary inventory')
    todo = [(i, j, HERE / f'logs/m{i}-focus-r{j}.jsonl', runs[i]['passes'][j-1])
            for i in range(4) for j in (1, 2, 3)]
    require(set((HERE / 'logs').glob('*.jsonl')) == {v[2] for v in todo}, 'expected 12 logs')
    destination.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(dir=destination) as tmp:
        path = Path(tmp) / 'focus28.parquet'
        hashes = []
        with pq.ParquetWriter(path, SCHEMA, compression='zstd', compression_level=6,
                              write_statistics=False) as writer:
            for i, j, log, expected in todo:
                rows = export_run(i, j, log, system, expected)
                hashes.append(base.checksum(rows))
                writer.write_table(pa.Table.from_pylist(rows, schema=SCHEMA))
        with pq.ParquetFile(path) as table:
            require(table.schema_arrow == SCHEMA and table.num_row_groups == 12 and
                    table.metadata.num_rows == 15000, 'Parquet schema or size')
            for n, (i, j, log, expected) in enumerate(todo):
                restored = table.read_row_group(n).to_pylist()
                require(base.checksum(restored) == hashes[n], 'round trip ' + log.name)
                require(summarize(restored, restored[0]['log_sha256']) == expected, log.name)
                if j == 1:
                    print(base.encode(compare(i, restored)))
        output = destination / path.name
        path.replace(output)
        print(output.name, 15000, 'rows', len(SCHEMA), 'columns', output.stat().st_size,
              'bytes', ev.sha(output))


if __name__ == '__main__':
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('destination', type=Path)
    dump(ap.parse_args().destination)
