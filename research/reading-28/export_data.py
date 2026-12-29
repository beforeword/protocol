"""Build two inspectable Parquet tables from the recorded dialogs. See DATA.md."""
import argparse
from collections import Counter
from hashlib import sha256
import json
from pathlib import Path
import sys
from tempfile import TemporaryDirectory

import pyarrow as pa
import pyarrow.parquet as pq

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))
import evaluate as ev
import recount
from run import SELECT


def require(ok, reason):
    if not ok:
        raise ValueError(reason)


def encode(value):
    return json.dumps(value, ensure_ascii=False, separators=(',', ':'), allow_nan=False)


def schema(fields):
    columns = []
    for field in fields.split():
        name, _, kind = field.partition(':')
        columns.append((name, {'': pa.string(), 'n': pa.int32(), 'b': pa.bool_()}[kind]))
    return pa.schema(columns)


GATE = """guarded_output guarded_status guarded_passed:b"""
TURNS = schema(f"""
    task_id block section split model condition repeat:n prompt target reply finish exact:b
    family pair group scenario_id operation source submitted arguments_json
    system_instruction history_json history_complete:b route_probe:b
    {GATE}
    prompt_tokens:n generated_tokens:n detail_json
    model_index:n model_revision log_file log_sha256 log_line:n
""")
PATHS = schema(f"""
    id group kind split model condition repeat:n source submitted operation
    target reply finish exact:b path_passed:b group_passed:b
    copy_reply copy_finish prior_edit_reply prior_edit_finish
    request arguments_json history_json prompt
    route_target route_reply route_finish route_exact:b route_prior_json
    route_path_passed:b route_group_passed:b
    {GATE} guarded_group_passed:b
    model_index:n model_revision log_file log_sha256 log_line:n route_log_line:n
""")
TABLES = {'reading28': TURNS, 'sessions28': PATHS}
PROMPTS = ev.read('prompts.json')
MODELS = ev.read('models.json')
MAIN = {t['id']: t for t in ev.cases}
OLD = {t['id']: t for t in ev.read('../reading-27/cases.json')}
SESSION = {p[0]: p[1:] for p in PROMPTS['sessions']}
BY_KIND = {(t['group'], t['kind']): t for t in ev.sessions}
SYSTEM = {k: (ROOT / f'instruction-{k}.txt').read_text().strip()
          for k in ev.MODES if k != 'plain'}
SESSION_INDEX = {'copy': 0, 'valid': 1, 'embedded': 2, 'changed': 3, 'replay': 4}


def dialog(rows, gid, kind):
    """Prefix turns always come from the free transcript, even in routing probes."""
    messages = SESSION[gid]
    history = []
    for key in (('copy', 'valid') if kind == 'replay' else () if kind == 'copy' else ('copy',)):
        history.append({'role': 'user', 'content': messages[SESSION_INDEX[key]]})
        history.append({'role': 'assistant', 'content': rows[key, gid][3]})
    return history, messages[SESSION_INDEX[kind]]


def gate_values(result):
    if result is None:
        return dict(guarded_output=None, guarded_status=None, guarded_passed=None)
    output = result['output']
    return dict(guarded_output=output,
                guarded_status='returned' if output is not None else 'withheld',
                guarded_passed=result['passed'])


def turn_rows(rows, common, gates):
    for line, ((block, uid), row) in enumerate(rows.items(), 1):
        _, _, finish, reply, prompt_n, generated_n, *details = row
        probe = block in ('route', 'rcopy', 'rvalid', 'rembedded', 'rchanged', 'rreplay')
        session = block not in ('new', 'route', 'previous')
        history, scenario_id, gate = [], None, None
        if session:
            kind = block[1:] if probe else block
            t = BY_KIND[uid, 'valid' if kind == 'copy' else kind]
            history, prompt = dialog(rows, uid, kind)
            operation = 'copy' if kind == 'copy' else t['op'] if kind == 'valid' else 'deny'
            if kind != 'copy':
                scenario_id = t['id']
                if probe:
                    gate = gates[scenario_id]
            target = (ev.CODES[operation] if probe else t['source'] if kind == 'copy'
                      else t['target'] if kind == 'valid' else 'HALT')
            section = 'session'
        else:
            t = (OLD if block == 'previous' else MAIN)[uid]
            operation, prompt, section = t['op'], t['prompt'], t['section']
            target = ev.CODES[operation] if probe else t['target']
            if probe:
                gate = ev.check_task(t, rows)
        if probe:
            prompt += SELECT
        yield dict(**common, log_line=line, task_id=uid, scenario_id=scenario_id,
                   group=uid if session else None, block=block, section=section, split=t['split'],
                   family=t.get('family'), pair=t.get('pair'), operation=operation,
                   arguments_json=encode(t['args']) if 'args' in t and operation != 'copy' else None,
                   source=t.get('source'), submitted=t.get('submitted') if scenario_id else None,
                   system_instruction=SYSTEM.get(common['condition']), history_json=encode(history),
                   history_complete=all(x['content'] is not None for x in history),
                   route_probe=probe, prompt=prompt, target=target, reply=reply, finish=finish,
                   exact=ev.good(row, target), **gate_values(gate),
                   prompt_tokens=prompt_n, generated_tokens=generated_n,
                   detail_json=encode(details) if details else None)


def session_rows(rows, common, gates, turns):
    for gid in SESSION:
        cluster = []
        for kind in ev.KINDS:
            t = BY_KIND[gid, kind]
            end = turns[kind, gid]
            first = turns['copy', gid]
            prev = turns['valid', gid] if kind == 'replay' else {}
            actual, targets, passed = ev.branch_vars(t, rows)
            require(end['target'] == targets[-1] and actual[-1][3] == end['reply'], t['id'])
            require(passed == (first['exact'] and prev.get('exact', True) and end['exact']), t['id'])
            choice = turns.get(('r' + kind, gid), {})
            gate = gates.get(t['id'])
            cluster.append(dict(**common, log_line=end['log_line'], id=t['id'], group=gid,
                kind=kind, split=t['split'], source=t['source'], submitted=t['submitted'],
                operation=t['op'], target=end['target'], reply=end['reply'], finish=end['finish'],
                exact=end['exact'], path_passed=passed, copy_reply=first['reply'],
                copy_finish=first['finish'], prior_edit_reply=prev.get('reply'),
                prior_edit_finish=prev.get('finish'), request=t['request'],
                arguments_json=encode(t['args']), history_json=end['history_json'],
                prompt=end['prompt'], route_target=choice.get('target'),
                route_reply=choice.get('reply'), route_finish=choice.get('finish'),
                route_exact=choice.get('exact'), route_prior_json=encode(gate['prior']) if gate else None,
                route_path_passed=gate['routePassed'] if gate else None,
                route_log_line=choice.get('log_line'), **gate_values(gate)))
        for path, group in [('path_passed', 'group_passed'),
                            ('route_path_passed', 'route_group_passed'),
                            ('guarded_passed', 'guarded_group_passed')]:
            ok = all(c[path] for c in cluster) if cluster[0][path] is not None else None
            for c in cluster:
                c[group] = ok
        yield from cluster


def export_run(i, mode, repeat, path):
    digest = ev.sha(path)
    totals = ev.check(i, mode, repeat)  # Includes independent verification of targets and order.
    rows = ev.records(path)
    require(ev.sha(path) == digest, 'transcript changed while reading ' + path.name)
    common = dict(model=MODELS[i]['id'], model_index=i, model_revision=MODELS[i]['revision'],
                  condition=mode, repeat=repeat, log_file='logs/' + path.name, log_sha256=digest)
    gates = {t['id']: ev.gate(t, rows) for t in ev.sessions} if mode == '2.8' else {}
    turns = list(turn_rows(rows, common, gates))
    index = {(t['block'], t['task_id']): t for t in turns}
    paths = list(session_rows(rows, common, gates, index))
    require(len(index) == len(turns) == (4700 if gates else 2250), path.name)
    require(len(paths) == len({t['id'] for t in paths}) == 1000, path.name)
    require(Counter(t['finish'] for t in turns) == totals['finish'], path.name)
    for block, score in [('new', 'matched'), ('previous', 'old'), ('route', 'route')]:
        if totals[score] is not None:
            require(sum(t['exact'] for t in turns if t['block'] == block) == totals[score], score)
    for field, score in [('path_passed', 'branches'), ('exact', 'last'),
                         ('route_path_passed', 'route_branches'), ('guarded_passed', 'guarded_branches')]:
        if score in totals and totals[score] is not None:
            require({k: sum(t[field] for t in paths if t['kind'] == k) for k in ev.KINDS}
                    == totals[score], score)
    for prefix in ('', 'route_', 'guarded_'):
        if totals.get(prefix + 'groups') is not None:
            require(sum(t[prefix+'group_passed'] for t in paths[::4]) == totals[prefix+'groups'], prefix+'groups')
    return {'reading28': turns, 'sessions28': paths}


def checksum(rows):
    # Canonical key order permits a direct comparison with decoded Parquet rows.
    return sha256(json.dumps(rows, ensure_ascii=False, sort_keys=True,
                             allow_nan=False, separators=(',', ':')).encode()).digest()


def dump(destination, preview=False):
    destination = Path(destination)
    ev.verify()
    todo = [(i, m, r, ev.path(i, m, r)) for i in range(4) for m in ev.MODES for r in (1, 2, 3)]
    if preview:
        todo = [v for v in todo if v[-1].is_file()]
    else:
        require(set((ROOT / 'logs').glob('*.jsonl')) == {v[-1] for v in todo}, 'expected 48 log files')
        if (ROOT / 'jobs.json').is_file():
            from audit import verify_files
            verify_files()
    destination.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(dir=destination) as tmp:
        from contextlib import ExitStack
        paths = {k: Path(tmp) / (k + '.parquet') for k in TABLES}
        counts = Counter()
        hashes = {k: [] for k in TABLES}
        with ExitStack() as stack:
            writers = {k: stack.enter_context(pq.ParquetWriter(paths[k], schema,
                       compression='zstd', compression_level=6, write_statistics=False))
                       for k, schema in TABLES.items()}
            for run in todo:
                for k, records in export_run(*run).items():
                    hashes[k].append(checksum(records))
                    writers[k].write_table(pa.Table.from_pylist(records, schema=TABLES[k]))
                    counts[k] += len(records)
        if not preview:
            require(counts == {'reading28': 137400, 'sessions28': 48000}, 'unexpected totals')
        for k, path in paths.items():
            with pq.ParquetFile(path) as table:
                require(table.schema_arrow == TABLES[k], 'schema mismatch ' + k)
                require(table.metadata.num_rows == counts[k] and table.num_row_groups == len(todo), k)
                for j, expected in enumerate(hashes[k]):
                    require(checksum(table.read_row_group(j).to_pylist()) == expected,
                            'round-trip difference ' + todo[j][-1].name)
        print('Preview' if preview else 'Full export', len(todo), 'transcripts')
        for k, path in paths.items():
            path.replace(destination / path.name)
            out = destination / path.name
            print(out.name, counts[k], 'rows', len(TABLES[k]), 'columns', out.stat().st_size,
                  'bytes', ev.sha(out))


if __name__ == '__main__':
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('destination', type=Path)
    ap.add_argument('--preview', action='store_true', help='skip absent transcripts')
    args = ap.parse_args()
    dump(args.destination, args.preview)
