"""beforeword 2.18. Python's independent encoder and comparator do not issue grants."""
import hashlib
import json

FIELDS = frozenset(('run', 'file', 'revision', 'actor', 'destination', 'generation',
                    'source', 'attribution', 'context', 'path'))
# ECMAScript WhiteSpace + LineTerminator, rather than Python's broader isspace().
TRIM = ('\t\n\v\f\r \u00a0\ufeff\u1680\u2000\u2001\u2002\u2003\u2004\u2005'
        '\u2006\u2007\u2008\u2009\u200a\u2028\u2029\u202f\u205f\u3000')


def _check(valid):
    if not valid:
        raise ValueError("Invalid local record")


def encode(local):
    """Serialize exact host-supplied labels and the local selection. Contains private text."""
    _check(type(local) is dict and len(local) == len(FIELDS))
    _check(all(type(k) is str for k in local) and local.keys() == FIELDS)
    for key in FIELDS - {'source', 'generation', 'path'}:
        v = local[key]
        _check(type(v) is str and 0 < len(v) <= 512 and v.strip(TRIM))
        _check(len(v.encode('utf8')) <= 512 and all(32 <= ord(c) != 127 for c in v))
    _check(type(local['path']) is str and local['path'] in ('source', 'checked'))
    generation = local['generation']
    _check(type(generation) is int and 0 <= generation <= 9007199254740991)
    source = local['source']
    _check(type(source) is str and len(source) <= 4096)
    raw = source.encode('utf8', 'strict')
    _check(raw.count(b'[') == raw.count(b']') == 1)
    start, end = raw.index(b'[') + 1, raw.index(b']')
    _check(start <= end)
    # Locate in bytes first. Count scalars in the independently decoded prefixes.
    record = {
        'format': 'beforeword-literal-217',
        'run': local['run'], 'file': local['file'], 'revision': local['revision'],
        'actor': local['actor'], 'destination': local['destination'], 'generation': generation,
        'sourceSHA256': hashlib.sha256(raw).hexdigest(),
        'byteStart': start, 'byteEnd': end,
        'scalarStart': len(raw[:start].decode('utf8')), 'scalarEnd': len(raw[:end].decode('utf8')),
        'utf8Hex': raw[start:end].hex()
    }
    wire = {'format': 'beforeword-literal-218', 'attribution': local['attribution'],
            'context': local['context'], 'path': local['path'], 'record': record}
    return json.dumps(wire, ensure_ascii=False, separators=(',', ':'), allow_nan=False)


def matches(local, incoming):
    """A match does not establish attribution, authorization, or receipt."""
    if type(incoming) is not str or len(incoming) > 65536:
        return False
    try:
        return encode(local) == incoming
    except (ValueError, TypeError, UnicodeError):
        return False
