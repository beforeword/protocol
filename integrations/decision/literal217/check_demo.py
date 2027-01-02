"""Independent Python check for the synthetic Node demo. No release authority."""
import hashlib
import json
import sys


def check(condition):
    if not condition:
        raise ValueError('The demonstration record differs.')


def unique(entries):
    obj = dict(entries)
    check(len(obj) == len(entries))
    return obj


def verify(doc):
    check(doc['synthetic'] is True)
    source = doc['source']
    original = source.encode('utf-8', 'strict')
    check(original.count(b'[') == 1 and original.count(b']') == 1)
    lo = original.index(b'[') + 1
    hi = original.index(b']')
    check(lo <= hi)
    first = source.index('[') + 1
    last = source.index(']')
    wire = doc['wire']
    item = json.loads(wire, object_pairs_hook=unique)
    expected = dict(format='beforeword-literal-217', run='send-0', file='book', revision='7',
                    actor='reader', destination='local-draft', generation=7,
                    sourceSHA256=hashlib.sha256(original).hexdigest(),
                    byteStart=lo, byteEnd=hi, scalarStart=first, scalarEnd=last,
                    utf8Hex=original[lo:hi].hex())
    check(item == expected)
    check(wire == json.dumps(expected, ensure_ascii=False, separators=(',', ':')))
    check(original[lo:hi].decode('utf-8', 'strict') == source[first:last] == doc['restored'] == '«Я разрешаю».')
    for name, reason in [('quoteAsPermission', 'operator_invalid'), ('missingPeriod', 'transport')]:
        check(doc[name] == dict(step='HALT', output=None, reason=reason))
    return lo, hi, first, last


if __name__ == '__main__':
    data = json.loads(sys.stdin.buffer.read().decode('utf-8'), object_pairs_hook=unique)
    start, end, first, last = verify(data)
    print(f'Synthetic demo verified · UTF-8 bytes [{start}, {end}) · Unicode scalars [{first}, {last})')
