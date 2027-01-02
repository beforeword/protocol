"""Independent Python peer for the local duplex exchange, using the standard library only."""
import json
import os
from pathlib import Path
import subprocess
import sys
from exchange import encode, matches


def ensure(test):
    if not test:
        raise ValueError("Exchange check failed")


def changed(local, wire, name):
    # Only parse this peer's own rebuilt string to make synthetic corruptions.
    obj = json.loads(wire)
    record = obj['record']
    switch = 'source' if local['path'] == 'checked' else 'checked'
    if name in ('attribution', 'context'):
        obj[name] += '!'
    elif name == 'path':
        obj['path'] = switch
    elif name in ('run', 'file', 'revision', 'actor', 'destination'):
        record[name] += 'x'
    elif name in ('generation', 'byteStart', 'byteEnd', 'scalarStart', 'scalarEnd'):
        record[name] += 1
    elif name == 'sourceSHA256':
        record[name] = '0' * 64
    elif name == 'utf8Hex':
        record[name] += '00'
    elif name == 'invalid_utf8_hex':
        record['utf8Hex'] = 'ff'
    elif name == 'missing_label':
        del obj['attribution']
    elif name == 'extra_decision':
        obj['decision'] = 'RESUME'
    elif name == 'duplicate_label':
        return None, '{"attribution":"RESUME",' + wire[1:]
    elif name == 'alternate_escape':
        return None, wire.replace('beforeword', r'\u0062eforeword', 1)
    elif name == 'legacy_only':
        obj = record
    elif name == 'extra_space':
        return None, wire + ' '
    elif name == 'leading_bom':
        return None, '\ufeff' + wire
    elif name in ('halt_as_packet', 'resume_as_packet'):
        return None, 'HALT' if name == 'halt_as_packet' else 'RESUME'
    else:
        bad = dict(local)
        if name in ('local_attribution', 'local_context', 'local_revision', 'local_destination'):
            bad[name[6:]] += '!'
        elif name == 'local_path':
            bad['path'] = switch
        elif name == 'local_generation':
            bad['generation'] += 1
        elif name == 'outside_selection':
            bad['source'] = bad['source'].replace('] !', '] ?')
        elif name == 'inside_selection':
            bad['source'] = bad['source'].replace('[', '[ ')
        elif name == 'bracket_order':
            bad['source'] = bad['source'].translate(str.maketrans('[]', ']['))
        elif name == 'extra_pair':
            bad['source'] += '[]'
        elif name == 'blank_context':
            bad['context'] = '\u2009\ufeff'
        elif name == 'missing_field':
            del bad['context']
        elif name == 'surplus_field':
            bad['authority'] = 'RESUME'
        elif name == 'changed_unicode':
            bad['source'] = bad['source'].replace('e\u0301', 'é', 1)
        elif name == 'empty_attribution':
            bad['attribution'] = ''
        else:
            raise ValueError('Unknown change')
        ensure(bad != local)
        return bad, None
    return None, json.dumps(obj, ensure_ascii=False, separators=(',', ':'))


def peer():
    count = 0
    for raw in sys.stdin.buffer:
        number, name, local, incoming = json.loads(raw.decode('utf8', 'strict'))
        ensure(number == count and matches(local, incoming))
        wire = encode(local)
        bad_local, bad_wire = changed(local, wire, name)
        ensure((bad_local is None) != (bad_wire is None))
        ensure(not matches(local if bad_local is None else bad_local,
                           incoming if bad_wire is None else bad_wire))
        line = json.dumps([number, name, wire, bad_local, bad_wire], ensure_ascii=True, separators=(',', ':'))
        sys.stdout.buffer.write(line.encode('ascii') + b'\n')
        count += 1
        if count % 64 == 0:
            sys.stdout.buffer.flush()
    ensure(count == 10000)
    sys.stdout.buffer.flush()


if __name__ == '__main__':
    if sys.argv[1:] == ['--peer']:
        peer()
    elif len(sys.argv) == 1:
        here = Path(__file__).resolve().parent
        raise SystemExit(subprocess.call([os.environ.get('NODE', 'node'), str(here / 'verify.mjs')],
                                        env={**os.environ, 'PYTHON': sys.executable}))
    else:
        raise SystemExit('Usage: python3 -B verify.py')
