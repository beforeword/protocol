#!/usr/bin/env python3
"""Offline checks for beforeword fragment metadata. Python 3.9 or newer."""
import argparse
from collections import Counter, defaultdict
import hashlib
import json
from pathlib import Path
import re
import unicodedata
from urllib.parse import urlsplit

ROOT = Path(__file__).resolve().parent
WAVES = range(53, 68)
LOCALES = dict.fromkeys('ru es fr de pt-BR pt-PT ar hi id ja ko zh-Hans zh-Hant th'.split(), 36)
LOCALES['en'] = 496
FIELDS = set('wave index locale url section utf8_bytes code_points fragment_sha256 source_sha256 byte_start byte_end'.split())
HEX = re.compile('[0-9a-f]{64}')
DIGEST = '168bae280ff03ee17e29a265cc935ee96eb7be6e1f38525e0ca7fc7c7ceb3c7b'


def check(condition, message):
    if not condition:
        raise ValueError(message)


def sha(data):
    return hashlib.sha256(data).hexdigest()


def parse(data):
    def unique(pairs):
        result = dict(pairs)
        check(len(result) == len(pairs), 'Duplicate JSON field')
        return result
    return json.loads(data.decode('utf-8'), object_pairs_hook=unique)


def load():
    data = (ROOT / 'fragments.jsonl').read_bytes()
    check(sha(data) == DIGEST, 'Fragment file digest mismatch')
    lines = data.split(b'\n')
    check(len(lines) == 15001 and lines[-1] == b'', 'Expected 15000 LF-terminated lines')
    rows = []
    for k, line in enumerate(lines[:-1]):
        row = parse(line)
        msg = f'Invalid row at line {k + 1}'
        wave, index = divmod(k, 1000)
        wave += 53
        check(set(row) == FIELDS, msg)
        check(all(type(row[t]) is int for t in ('wave','index','code_points','utf8_bytes')), msg)
        check(row['wave'] == wave and row['index'] == index, msg)
        check(0 < row['code_points'] <= row['utf8_bytes'] <= 4 * row['code_points'], msg)
        check(row['locale'] in LOCALES and HEX.fullmatch(row['fragment_sha256']), msg)
        url = urlsplit(row['url'])
        check(url.scheme == 'https' and url.hostname and url.username is None and not url.fragment, msg)
        check(isinstance(row['section'], str) and row['section'], msg)
        src, start, end = [row[t] for t in ('source_sha256', 'byte_start', 'byte_end')]
        if wave < 64:
            check(src is None and start is None and end is None, msg)
        else:
            check(HEX.fullmatch(src) and type(start) is int and type(end) is int, msg)
            check(0 <= start < end and end - start == row['utf8_bytes'], msg)
        rows.append(row)
    return rows


def counts(items, earlier):
    hashes = {r['fragment_sha256'] for r in items}
    urls = {r['url'] for r in items}
    sources = [r['source_sha256'] for r in items if r['source_sha256']]
    return dict(rows=len(items), locales=dict(sorted(Counter(r['locale'] for r in items).items())),
                distinct_urls=len(urls), hosts=len({urlsplit(url).hostname for url in urls}),
                distinct_fragment_sha256=len(hashes), repeated_rows=len(items)-len(hashes),
                hashes_seen_in_earlier_waves=len(hashes & earlier),
                rows_with_byte_spans=len(sources), distinct_source_sha256=len(set(sources)),
                utf8_bytes=sum(r['utf8_bytes'] for r in items),
                min_code_points=min(r['code_points'] for r in items),
                max_code_points=max(r['code_points'] for r in items))


def coverage(rows):
    seen = set()
    by_wave = {}
    for i in WAVES:
        batch = rows[(i-53)*1000:(i-52)*1000]
        stats = counts(batch, seen)
        check(stats['locales'] == LOCALES, f'Invalid quota for wave {i}')
        by_wave[str(i)] = stats
        seen.update(r['fragment_sha256'] for r in batch)
    total = counts(rows, set())
    del total['hashes_seen_in_earlier_waves']
    check(len(seen) == 15000, 'Repeated fragment hash')
    return dict(total=total, by_wave=by_wave)


def replay_inputs(folder, rows, audit):
    folded = set()
    for i in WAVES:
        p = folder / f'wave{i}.json'
        if not p.exists():
            p = folder / f'wave{i}' / ('run/inputs/fresh.json' if i <= 63 else 'run/cases.json')
        data = p.read_bytes()
        check(sha(data) == audit['files'][str(i)]['input_sha256'], f'Input file mismatch for wave {i}')
        original = parse(data)
        check(len(original) == 1000, f'Input count mismatch for wave {i}')
        for index, item in enumerate(original):
            r = rows[(i-53)*1000+index]
            text = item['text']
            body = text.encode('utf-8')
            check(item['locale'] == r['locale'] and sha(body) == r['fragment_sha256']
                  and len(text) == r['code_points'] and len(body) == r['utf8_bytes'],
                  f'Fragment mismatch in wave {i}, index {index}')
            folded.add(''.join(c for c in unicodedata.normalize('NFKC', text).casefold() if c.isalnum()))
    print(f'Exact original inputs checked: {len(rows)}. Folded forms: {len(folded)} (Unicode {unicodedata.unidata_version}).')
    if unicodedata.unidata_version == audit['unicode_version']:
        check(len(folded) == audit['distinct_folded_forms'], 'Folded count mismatch')


def replay_sources(dirs, rows):
    wanted = defaultdict(list)
    for r in rows:
        if r['source_sha256']:
            wanted[r['source_sha256']].append(r)
    found = set()
    for folder in dirs:
        for p in folder.iterdir():
            if p.is_symlink() or not p.is_file():
                continue
            content = p.read_bytes()
            digest = sha(content)
            if digest in found or digest not in wanted:
                continue
            for row in wanted[digest]:
                fragment = content[row['byte_start']:row['byte_end']]
                check(sha(fragment) == row['fragment_sha256'], f'Byte range mismatch for {digest}')
                check(len(fragment.decode('utf-8')) == row['code_points'], f'UTF-8 mismatch for {digest}')
            found.add(digest)
    matched = sum(len(wanted[s]) for s in found)
    print(f'Original files matched: {len(found)}/{len(wanted)}. Byte spans checked: {matched}/4000.')
    check(len(found) == len(wanted), 'Incomplete source coverage')


def main():
    args = argparse.ArgumentParser(description=__doc__)
    args.add_argument('--inputs', type=Path, help='Directory containing wave53.json through wave67.json')
    args.add_argument('--sources', type=Path, action='append', help='Flat directory with original source bytes, repeatable')
    options = args.parse_args()
    for line in (ROOT / 'SHA256SUMS').read_text('ascii').splitlines():
        digest, name = line.split('  ')
        check(Path(name).name == name and sha((ROOT / name).read_bytes()) == digest, f'Mismatch in {name}')
    rows = load()
    audit = parse((ROOT / 'audit.json').read_bytes())
    check(audit['coverage'] == coverage(rows) and audit['jsonl_sha256'] == DIGEST, 'Coverage mismatch')
    check(set(audit['files']) == {str(i) for i in WAVES}, 'Unexpected file roster')
    for entry in audit['files'].values():
        check(set(entry) == {'input_sha256','metadata_sha256'} and all(HEX.fullmatch(s) for s in entry.values()), 'File digest mismatch')
    print('Metadata checked: 15000 rows, 15 waves, 15 locale labels, 15000 distinct fragment digests.')
    if options.inputs:
        replay_inputs(options.inputs, rows, audit)
    if options.sources:
        replay_sources(options.sources, rows)
    if not options.inputs and not options.sources:
        print('No input files or source bytes replayed.')


if __name__ == '__main__':
    try:
        main()
    except (OSError, ValueError, KeyError, TypeError) as exc:
        raise SystemExit(f'Validation failed: {exc}')

