"""Recount 2.11 versus 2.12 on identical items and separate gains from losses."""
import argparse
import json
from collections import Counter
from pathlib import Path

base = Path(__file__).resolve().parent
tasks = dict(read=2000, self=500, copy=3000, ops=1000, gate=1500)


def compare(path):
    data = json.loads(path.read_bytes())
    summary = json.loads((base / 'summary.json').read_bytes())
    rows = data['rows']
    assert summary['tasks'] == len(set(r['id'] for r in rows)) == len(rows) == 8000
    assert data['models'] == [m['name'] for m in summary['models']]
    assert Counter(r['kind'] for r in rows) == tasks
    counts = {}
    for i, m in enumerate(summary['models']):
        by_category = {}
        for k, limit in tasks.items():
            c = Counter()
            for row in rows:
                if row['kind'] != k:
                    continue
                expected = row['expected']
                _, before, after, _ = row['answers'][i]
                if before == expected:
                    key = 'kept' if after == expected else 'lost'
                else:
                    key = 'recovered' if after == expected else 'missed_both'
                c[key] += 1
            assert sum(c.values()) == limit
            assert c['kept'] + c['lost'] == m['v211'][k]
            assert c['kept'] + c['recovered'] == m['v212'][k]
            by_category[k] = {key: c[key] for key in ('kept','recovered','lost','missed_both')}
        counts[m['name']] = by_category
    combined = {k: {j: sum(r[k][j] for r in counts.values())
                    for j in ('kept','recovered','lost','missed_both')} for k in tasks}
    return dict(author='Kirill Shebetov', comparison=['v211', 'v212'], combined=combined, models=counts)


if __name__ == '__main__':
    assert __debug__
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('subjects', type=Path)
    parser.add_argument('--check', action='store_true')
    args = parser.parse_args()
    result = compare(args.subjects)
    raw = (json.dumps(result, ensure_ascii=False, indent=2)+'\n').encode()
    target = base / 'paired_counts.json'
    if args.check or target.exists():
        assert target.read_bytes() == raw
    else:
        target.write_bytes(raw)
    print('Paired changes, recorded model replies', result['combined'])
