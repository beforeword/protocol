"""Offline Wave 68 first publication loader. No downloads, model calls or archive execution."""
import argparse
from collections import Counter
from hashlib import sha256
import json
from pathlib import Path
import stat
import sys
from zipfile import BadZipFile, ZipFile

MANIFEST = '6fcf7fbd413aaa4255877f78f38e2078f17b359563a2324c2e0e3cf39ebcca76'
PIN = '17485c667f7898ade390b6fd8a93c68bc577ade1ad9ab6c047154e15e9225f3d'
LIMIT = 1 << 20


def check(ok, label):
    if not ok:
        raise ValueError(label)


def read_file(file):
    check(stat.S_ISREG(file.lstat().st_mode) and file.stat().st_size <= LIMIT, 'unsafe or oversized file')
    with file.open('rb') as stream:
        return stream.read(LIMIT + 1)


def read_zip(path, names):
    with ZipFile(path) as z:
        entries = z.infolist()
        prefix = [e.filename.removesuffix('lock.json') for e in entries if e.filename == 'lock.json'
                  or e.filename.endswith('/research/wave68/lock.json')
                  or e.filename in ('wave68/lock.json', 'research/wave68/lock.json')]
        check(len(prefix) == 1, 'ambiguous or missing archive root')
        result = {}
        for name in names:
            matches = [e for e in entries if e.filename == prefix[0]+name]
            check(len(matches) == 1, 'duplicate or missing '+name)
            e = matches[0]
            check(e.file_size <= LIMIT and not stat.S_ISLNK(e.external_attr >> 16), 'unsafe '+name)
            with z.open(e) as stream:
                result[name] = stream.read(LIMIT + 1)
        return result


def load(path, pins):
    if path.is_dir():
        base = path / 'research' / 'wave68' if (path / 'research' / 'wave68').is_dir() else path
        data = {name:read_file(base / name) for name in pins}
    else:
        data = read_zip(path, pins)
    for name, pin in pins.items():
        check(sha256(data[name]).hexdigest() == pin, 'digest mismatch '+name)
    return data


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('snapshot', type=Path, help='local GitHub ZIP, checkout or wave68 directory')
    parser.add_argument('--inputs', type=Path, help='additional Wave 68 tree with all five committed inputs')
    parser.add_argument('--save', type=Path, help='write only verified files to a new directory')
    args = parser.parse_args()
    raw = read_file(Path(__file__).with_name('first-publication.json'))
    check(sha256(raw).hexdigest() == MANIFEST, 'changed manifest')
    manifest = json.loads(raw)
    original = manifest['first_publication_sha256']
    deferred = manifest['committed_by_digest_only']
    data = load(args.snapshot, original)
    check(sha256(data['lock.json']).hexdigest() == PIN, 'wrong study lock')
    lock = json.loads(data['lock.json'])
    check(lock['sha256'] == {k:v for k,v in (original | deferred).items() if k != 'lock.json'},
          'inconsistent commitments')
    report = dict(commit=manifest['commit'], verified_original_files=len(data),
                  lock_sha256=PIN, verified_additional_files=0, results_checked=False)
    if args.inputs:
        data.update(load(args.inputs, deferred))
        cases = [json.loads(line) for key in ('forms.jsonl','tasks.jsonl')
                 for line in data[key].splitlines()]
        prompts = json.loads(data['prompts.json'])
        check(len(cases) == lock['n'] and Counter(c['section'] for c in cases) == lock['sections'],
              'sections')
        check(len(prompts) == len(cases) + lock['earlier_en']
              and prompts[:len(cases)] == [[r['id'],r['prompt']] for r in cases], 'prompts')
        split = Counter(c['split'] for c in cases)
        check(split['heldout'] == lock['heldout'], 'reserved positions')
        report.update(verified_additional_files=len(deferred), main_positions=len(cases),
                      reserved_positions=split['heldout'], separate_positions=len(prompts)-len(cases))
    if args.save:
        args.save.mkdir(mode=0o700)
        for name, content in data.items():
            with (args.save / name).open('xb') as output:
                output.write(content)
    print(json.dumps(report, indent=2))


if __name__ == '__main__':
    try:
        main()
    except (OSError, BadZipFile, RuntimeError, ValueError, EOFError) as exc:
        sys.exit('Verification failed: '+str(exc))
