"""Generate and check a finite, public subset of the draft-00 exercise."""
from collections import Counter
from pathlib import Path
import argparse
import hashlib
import json
import platform
import struct
import subprocess
import sys

HERE = Path(__file__).resolve().parent
CASES = json.loads((HERE / 'cases.json').read_bytes())
HEADER = dict(protocol='beforeword/1.0', status='RECORD_ONLY', authority='NONE',
              finalMeaningAllowed=False, encoding='UTF-8')
BAD = {'error':'INVALID_RANGE'}
GO = 'b32b5fd60b00adcbdbb0e85c9e076eb3c3588c6470df7e8a69f7d298a2ce1d72'

def require(ok, what):
    if not ok:
        raise ValueError(what)

def digest(b):
    return hashlib.sha256(b).hexdigest()

def wire(row):
    return (json.dumps(row, ensure_ascii=False, allow_nan=False, sort_keys=True,
                       separators=(',', ':')) + '\n').encode('utf-8')

def source_rows():
    for row in CASES['locales']:
        tag, q, word = row['tag'], row['question'], row['seed']
        yield tag, q, word
        yield tag+'-frame', CASES['prefix']+q+CASES['separator']+word, word
    for key, value, widths in CASES['examples']:
        require(''.join(str(len(c.encode())) for c in value)==widths, key)
        yield key, value, None

def lengths(s):
    return len(s.encode('utf-8')), len(s.encode('utf-16-le'))//2

def fixture(key, s, word):
    raw, u = s.encode('utf-8'), s.encode('utf-16-le')
    size = len(s)
    points = [lengths(s[:i]) for i in range(size+1)]
    widths = ''.join(str(len(c.encode())) for c in s)
    def span(i, j):
        a, p = points[i]
        b, q = points[j]
        require(raw[a:b].decode('utf-8')==u[2*p:2*q].decode('utf-16-le')==s[i:j], key)
        return {'from':i, 'to':j, 'byteStart':a, 'byteEnd':b, 'utf16Start':p, 'utf16End':q}
    plain, cells, slots = [], [], []
    for i, scalar in enumerate(s):
        part = span(i,i+1)
        slots.append({'from':part.pop('from'), 'to':part.pop('to')})
        plain.append(dict(id=i, **part))
        cells.append(dict(id=i, **part, value=scalar, codePoint=f'U+{ord(scalar):04X}'))
    structure = dict(**HEADER,cells=plain,slots=slots)
    result = dict(record=dict(**HEADER,cells=cells,slots=slots,source=s),structure=structure,
                  compact=dict(**HEADER,widths=widths),expanded=structure,recovered=raw.hex())
    yield key+'/map', dict(op='map',hex=raw.hex()), result
    units = [v for v, in struct.iter_unpack('<H',u)]
    yield key+'/units', dict(op='utf16',units=units), {'hex':raw.hex()}
    for axis, col in [('byte',0),('utf16',1)]:
        valid = {pair[col]:i for i,pair in enumerate(points)}
        for offset in range(max(valid)+2):
            if offset in valid:
                expected = dict(index=valid[offset])
            elif offset > points[-1][col]:
                expected = BAD
            else:
                expected = dict(error='NOT_BOUNDARY',offset=offset)
            spec = dict(op='boundary',axis=axis,offset=offset,widths=widths)
            yield f'{key}/{axis}/{offset}', spec, expected
    spans = [(i,i) for i in range(size+1)]+[(i,i+1) for i in range(size)]+[(0,size)]
    if word:
        require(word in s,key)
        spans += [(i,i+len(word)) for i in range(size) if s.startswith(word,i)]
    for label,i,j,b0,b1,u0,u1,text in CASES['anchors']:
        if label==key:
            require((points[i],points[j],s[i:j])==((b0,u0),(b1,u1),text),key)
            spans.append((i,j))
    for i,j in sorted(set(spans)):
        yield f'{key}/span/{i}-{j}', {'op':'span','widths':widths,'from':i,'to':j}, span(i,j)
    for label,i,j in [('past',0,size+1),('reversed',1,0)]:
        yield f'{key}/{label}', {'op':'span','widths':widths,'from':i,'to':j}, BAD

def requests():
    for key,s,word in source_rows():
        yield from fixture(key,s,word)
    for i,(h,pos) in enumerate(CASES['invalidUTF8']):
        try:
            bytes.fromhex(h).decode('utf-8')
        except UnicodeDecodeError as exc:
            require(exc.start==pos,h)
        else:
            raise ValueError('well-formed counterexample')
        yield f'bad/utf8/{i}',dict(op='map',hex=h),dict(error='INVALID_UTF8',offset=pos)
    for i,(units,pos) in enumerate(CASES['invalidUTF16']):
        yield f'bad/utf16/{i}',dict(op='utf16',units=units),dict(error='INVALID_UTF16',offset=pos)
    for i,n in enumerate(CASES['invalidIndices']):
        yield f'bad/offset/{i}',dict(op='boundary',widths='141',axis='byte',offset=n),BAD
        yield f'bad/span/{i}',{'op':'span','widths':'141','from':n,'to':2},BAD
    for i,widths in enumerate(['0','15','４','1\n',42]):
        yield f'bad/widths/{i}',dict(op='boundary',widths=widths,axis='utf16',offset=0),BAD
    yield 'bad/axis',dict(op='boundary',widths='141',axis='UTF16',offset=1),BAD

def unique(pairs):
    obj = dict(pairs)
    require(len(obj)==len(pairs),'duplicate member')
    return obj

def verify(raw, expected):
    require(raw.endswith(b'\n'), 'final LF missing')
    lines = raw[:-1].split(b'\n')
    require(len(lines)==len(expected),f'expected {len(expected)} lines, received {len(lines)}')
    for line, row in zip(lines, expected):
        require(len(line)<65536, 'reply exceeds line limit')
        item = json.loads(line.decode('utf-8'),object_pairs_hook=unique)
        require(wire(item)==wire(row),'first discrepancy at '+row['id'])

def run(argv):
    p = argparse.ArgumentParser(description=__doc__)
    modes = p.add_mutually_exclusive_group()
    modes.add_argument('--inputs',action='store_true')
    modes.add_argument('--expected',action='store_true')
    modes.add_argument('--verify',metavar='FILE',help='read JSON Lines, or - for stdin')
    p.add_argument('--go-binary',type=Path,help='compiled public Go command')
    p.add_argument('--go-source',type=Path,help='pinned main.go used for that build')
    p.add_argument('--strings',type=Path,help='optional published UI translation file')
    p.add_argument('--check',action='store_true',help='compare counts and digests with report.json')
    args=p.parse_args(argv)
    require(len({v['tag'] for v in CASES['locales']})==len(CASES['locales'])==25,'locale count')
    require(len({a for a, *_ in CASES['anchors']} - {k for k, *_ in CASES['examples']})==0,'unknown anchor')
    if args.strings:
        tr=json.loads(args.strings.read_bytes())
        require([{k:t[k] for k in ('tag','question','seed')} for t in tr.values()]==CASES['locales'],'translations')
    examples=list(requests())
    require(len({i for i,_,_ in examples})==len(examples),'duplicate id')
    inp=b''.join(wire(dict(id=i,**r)) for i,r,_ in examples)
    expected=[dict(id=i,result=v) for i,_,v in examples]
    out=b''.join(map(wire,expected))
    if args.inputs or args.expected:
        sys.stdout.buffer.write(inp if args.inputs else out)
        return
    if args.verify:
        actual=sys.stdin.buffer.read() if args.verify=='-' else Path(args.verify).read_bytes()
        verify(actual,expected)
        print(f'Verified {len(examples)} responses')
        return
    verify(out,expected)
    first,tail=out.split(b'\n',1)
    mutations=[tail,out+first+b'\n',out[:-1],first.replace(b'false',b'0')+b'\n'+tail,
               b'{"id":0,'+first[1:]+b'\n'+tail, out.replace(b'NOT_BOUNDARY',b'INVALID_RANGE',1),
               out.replace(b'"offset":1}',b'"offset":0}',1)]
    for sample in mutations:
        try:
            verify(sample,expected)
        except ValueError:
            continue
        raise ValueError('verifier accepted a corrupted response')
    require(bool(args.go_source)==bool(args.go_binary),'supply both Go paths')
    tools={'node':['node',str(HERE/'check.mjs')]}
    versions={'python':platform.python_version(),'node':subprocess.check_output(['node','--version'],text=True).strip()}
    if args.go_binary:
        require(digest(args.go_source.read_bytes())==GO,'unexpected Go source')
        tools['go']=[str(args.go_binary.resolve())]
        versions['go']=subprocess.check_output(['go','version',str(args.go_binary.resolve())],text=True).strip().split()[-1]
    streams={'python':digest(out)}
    for key,cmd in tools.items():
        actual=subprocess.check_output(cmd,input=inp)
        verify(actual,expected)
        streams[key]=digest(actual)
    counts=Counter(r['op'] for _,r,_ in examples)
    refused=Counter(v['error'] for _,_,v in examples if 'error' in v)
    interiors=Counter(r['axis'] for _,r,v in examples if v.get('error')=='NOT_BOUNDARY')
    tests=dict(interior_cuts=dict(interiors),locales=25,sources=sum(1 for _ in source_rows()),requests=len(examples),
               operations=dict(counts),accepted=len(examples)-sum(refused.values()),
               rejected=dict(refused),verifier_rejections=len(mutations),
               inputs_sha256=digest(inp),sorted_responses_sha256=digest(out))
    files={name:digest((HERE/name).read_bytes()) for name in ('audit.py','check.mjs','cases.json')}
    result=dict(experiment='2.15',format='beforeword/1.0',draft='draft-shebetov-beforeword-protocol-00',
                tests=tests,versions=versions,checked=['python',*tools],
                files_sha256=files,raw_output_sha256=streams)
    if args.strings:
        result['strings_file_sha256']=digest(args.strings.read_bytes())
    if args.go_source:
        result['go_commit']='b85edeb86377f6d90afe001dacd60788bf82127a'
        result['files_sha256']['go/main.go']=GO
    if args.check:
        old=json.loads((HERE/'report.json').read_bytes())
        require(old['tests']==tests,'reported totals or stream digests differ')
        for key,value in files.items():
            require(old['files_sha256'][key]==value,'file changed: '+key)
    print(json.dumps(result,indent=2,sort_keys=True))

if __name__=='__main__':
    run(sys.argv[1:])
