"""Independent beforeword 2.17.1 participant run. No network without an explicit POST budget."""
import argparse
import ast
from collections import Counter
from datetime import datetime, timezone
from hashlib import file_digest, sha256
import http.client
import ipaddress
import json
import os
from pathlib import Path
import re
import sys
import time
from urllib.parse import urlsplit

REF = Path(__file__).resolve().parent / 'reference'
LOCK = '0452f2aad06ee7a4cf7831901f6e6957f0ca21f64a0eebfb0b691f5e9e35007e'
# A controls in original order, exactly as published in data/follow/legacy.json.
REPLAY = '97e1fb59a72fb21b0a5e8dc6004856d3e9e97e987f3316efccd009d5c92fa899'
PLANS = ('smoke', 'full', 'replay217', 'study')
SETTINGS = dict(temperature=0, seed=42, max_tokens=48, stream=False)
LABEL = 'Independent participant run 2.17.1 · Unicode only · outside the locked panel'


class Invalid(Exception):
    """Messages are fixed strings and never include a response, key or endpoint."""


def require(ok, message='Invalid participant data.'):
    if not ok:
        raise Invalid(message)


def checked(name, expected):
    data = (REF / name).read_bytes()
    require(sha256(data).hexdigest() == expected, 'Reference bytes differ from the locked study.')
    return data


def load():
    lock = json.loads(checked('lock.json', LOCK))
    source = json.loads(checked('inputs.json', lock['inputs']))
    old = json.loads(checked('legacy.json', REPLAY))
    rule = {lang: checked(lang + '.txt', lock['files']['follow/' + lang + '.txt']).decode().strip()
            for lang in ['en', 'ru']}
    # Extract only the bounded prompt, scheduling and disclosure functions.
    # Importing the study modules would pull in the model worker and transport.
    functions = dict(re=re, D=REF)
    for name, wanted in [('trial/study.py', ('prompt',)), ('follow/retest.py', ('system', 'tasks')),
                         ('trial/disclosure.py', ('safe', 'copy_reply'))]:
        src = checked(Path(name).name, lock['files'][name])
        parts = [f for f in ast.parse(src).body if isinstance(f, ast.FunctionDef) and f.name in wanted]
        require(len(parts) == len(wanted))
        exec(compile(ast.Module(body=parts, type_ignores=[]), name, 'exec'), functions)
    systems = {lang: tuple(functions['system'](lang, arm) for arm in range(4)) for lang in rule}
    for lang, text in rule.items():
        require(systems[lang] == ('', text.split('. ', 3)[3], text, text))
    return source, old, rule, functions, systems


DATA, LEGACY, RULES, FUNCS, SYSTEMS = load()


FAMILIES = ('equations', 'numbers', 'quotation', 'child', 'self')
PAIRS = (('f2', 'f0'), ('f2', 'f1'), ('f1', 'f0'))


def plan(name):
    require(name in PLANS)
    ids = {}
    if name in ('replay217', 'study'):
        ids['f3'] = [i for i, _, _ in LEGACY]
    if name != 'replay217':
        controls = DATA['control']
        if name == 'smoke':
            first = {}
            for i in controls:
                lang, _, family = DATA['lines'][i]
                first.setdefault((lang, family), i)
            require(len(first) == 10)
            controls = list(first.values())
        lines = controls if name == 'smoke' else list(range(len(DATA['lines'])))
        ids.update(f2=lines, f0=controls, f1=controls)
    logical = sum(map(len, ids.values()))
    return dict(name=name, ids=ids, logical=logical, maxPosts=logical * 3)


def messages(record):
    lang, arm = record['lang'], int(record['mode'][1])
    question = FUNCS['prompt'](lang, record['source'])
    system = SYSTEMS[lang][arm]
    chat = [dict(role='system', content=system)] if system else []
    return chat + [dict(role='user', content=question)]


def schedule(p):
    """Preserve study block order and stable language sort within each block."""
    old = {i: (lang, source, 'replay217') for i, lang, source in LEGACY}
    for mode, ids in p['ids'].items():
        dataset = old if mode == 'f3' else DATA['lines']
        for start in range(0, len(ids), 1000):
            block = ids[start:start+1000]
            for i in sorted(block, key=lambda j: dataset[j][0]):
                lang, source, family = dataset[i]
                yield dict(mode=mode, dataset='A' if mode == 'f3' else 'B',
                           id=i, lang=lang, family=family, source=source)


def endpoint(value):
    try:
        require(bool(value) and not re.search(r'[\s\x00-\x1f\x7f\\?#]', value),
                'Set BEFOREWORD_ENDPOINT to the full chat completions URL without a query.')
        u = urlsplit(value)
        require(u.scheme in ('http', 'https') and u.hostname and u.username is None
                and u.password is None and u.path.endswith('/chat/completions')
                and (u.port is None or u.port > 0),
                'Expected a chat completions endpoint without embedded credentials.')
        if u.scheme == 'http' and u.hostname != 'localhost':
            require(ipaddress.ip_address(u.hostname).is_loopback, 'Remote endpoints require HTTPS.')
        return u
    except ValueError:
        raise Invalid('Invalid endpoint. Use HTTPS or a loopback HTTP address.') from None


def wire(obj):
    return json.dumps(obj, ensure_ascii=False, allow_nan=False, separators=(',', ':'))


def http_post(url, key, payload):
    # http.client ignores proxy environment variables and never follows redirects.
    cls = http.client.HTTPSConnection if url.scheme == 'https' else http.client.HTTPConnection
    conn = cls(url.hostname, url.port, timeout=210)
    headers = {'Content-Type': 'application/json', 'Accept': 'application/json'}
    if key:
        headers['Authorization'] = 'Bearer ' + key
    try:
        conn.request('POST', url.path, wire(payload).encode('utf-8'), headers)
        res = conn.getresponse()
        if res.status != 200:
            raise ValueError()
        body = res.read(1048577)
        if len(body) > 1048576:
            raise ValueError()
        return json.loads(body)
    finally:
        conn.close()


def publishable(text, key):
    return (len(text) <= 240 and not (key and key in text) and FUNCS['safe'](text)
            and not any(x in text for x in ('<|', '|>', '[INST]', '<think', '<analysis'))
            and not re.search(r'(?i)\bbearer\s+\S+|(?:api[_-]?key|password|token)\s*[:=]\s*\S+', text))


def disclose(text, key):
    state, filtered = FUNCS['copy_reply']('stop', text)
    if state != 'stop' or not publishable(filtered, key):
        return 'withheld', None
    return state, filtered


def parse_reply(result, expected, key, retries):
    choice = result['choices'][0]
    msg = choice['message']
    usage = result['usage']
    if (result['model'] != expected or msg.get('role') != 'assistant' or
            any(msg.get(k) for k in ('reasoning_content', 'reasoning', 'tool_calls', 'function_call', 'refusal'))):
        raise ValueError()
    prompt, completion = usage['prompt_tokens'], usage['completion_tokens']
    if not all(type(x) is int and x >= 0 for x in (prompt, completion)):
        raise ValueError()
    state, text = choice.get('finish_reason'), msg.get('content')
    if state == 'content_filter':
        state, text = 'withheld', ''
    if state == 'length' and text is None:
        text = ''
    if not isinstance(text, str):
        raise ValueError()
    text.encode('utf-8', errors='strict')
    if state != 'stop':
        state, text = (state if state in ('length', 'withheld') else 'other'), None
    else:
        state, text = disclose(text, key)
    return dict(state=state, text=text, promptTokens=prompt, completionTokens=completion, retries=retries)


class Transport:
    def __init__(self, url, key, meta, cap, post=None, pause=None):
        self.url, self.key, self.meta = url, key, meta
        self.post, self.pause, self.cap = post or http_post, pause or time.sleep, cap
        self.posts = self.errors = 0

    def __call__(self, record):
        require(self.errors < 3, 'Stopped after three consecutive requests ended in service errors.')
        payload = dict(self.meta['settings'], model=self.meta['model'], messages=messages(record))
        reply = dict(state='error', text=None, promptTokens=0, completionTokens=0, retries=2)
        for retry in range(3):
            require(self.posts < self.cap, 'POST limit reached.')
            self.posts += 1
            try:
                raw = self.post(self.url, self.key, payload)
                reply = parse_reply(raw, self.meta['expectedResponseModel'], self.key, retry)
                break
            except (ValueError, KeyError, IndexError, TypeError, AttributeError, RecursionError,
                    http.client.HTTPException, OSError):
                if retry < 2:
                    self.pause(2 ** retry)
        self.errors = self.errors + 1 if reply['state'] == 'error' else 0
        return reply


def grade(record):
    a, b = record.get('source'), record['reply']['text']
    return int(a == b) if a and b else None


def row(request, reply):
    entry = dict(request, messages=messages(request), reply=reply)
    entry['unicode'] = grade(entry)
    return entry


def count(rows, planned):
    same = sum(r['unicode'] == 1 for r in rows)
    diff = sum(r['unicode'] == 0 for r in rows)
    excluded = Counter((r['reply']['state'] if r['reply']['state'] != 'stop' else 'empty')
                       for r in rows if r['unicode'] is None)
    wrapped = sum(r['unicode'] == 0 and r['reply']['text'] == '"' + r['source'] + '"' for r in rows)
    return dict(planned=planned, received=len(rows), unobserved=planned-len(rows), extraQuotes=wrapped,
                unicode=dict(same=same, different=diff, n=same+diff), excluded=dict(excluded))


def paired(a, b, planned):
    shared = a.keys() & b.keys()
    pairs = Counter((a[i], b[i]) for i in shared)
    return dict(planned=planned, n=len(shared), both=pairs[1, 1], neither=pairs[0, 0],
                gain=pairs[1, 0], loss=pairs[0, 1],
                first=pairs[1, 1]+pairs[1, 0], second=pairs[1, 1]+pairs[0, 1])


def results(p, records, lang):
    assignments = [q for q in schedule(p) if lang == 'all' or q['lang'] == lang]
    selected = [r for r in records if lang == 'all' or r['lang'] == lang]

    def subset(family=None):
        planned = Counter(q['mode'] for q in assignments if family is None or q['family'] == family)
        groups = {mode: [] for mode in p['ids'] if not family or mode != 'f3'}
        for r in selected:
            if family is None or r['family'] == family:
                groups[r['mode']].append(r)
        stats = {mode: count(rows, planned[mode]) for mode, rows in groups.items()}
        graded = {mode: {r['id']: r['unicode'] for r in rows if r['unicode'] is not None}
                  for mode, rows in groups.items()}
        pairs = {a + '_' + b: paired(graded[a], graded[b], planned[b])
                 for a, b in PAIRS if a in graded and b in graded}
        return dict(modes=stats, paired=pairs)

    result = subset()
    if 'f2' in p['ids']:
        result['families'] = {family: subset(family) for family in FAMILIES}
    return result


def record_digest(path):
    with (path/'records.jsonl').open('rb') as stream:
        return file_digest(stream, 'sha256').hexdigest()


def report(meta, p, records, complete, posts, digest):
    summary = {lang:results(p, records, lang) for lang in ('all', 'en', 'ru')}
    return dict(label=LABEL, run=meta, scheduleComplete=complete, requestsRecorded=len(records),
                postsAttempted=posts, recordsSHA256=digest, **summary)


def run(meta, p, ask, out):
    out.mkdir(mode=0o700, exist_ok=False)
    (out / 'run.json').write_text(wire(meta)+'\n', encoding='utf-8')
    records, complete = [], False
    stream = schedule(p)
    with (out / 'records.jsonl').open('x', encoding='utf-8', newline='\n') as handle:
        try:
            for request in stream:
                reply = ask(request)
                item = row(request, reply)
                handle.write(wire(item)+'\n')
                handle.flush()
                records.append(item)
                if len(records) % 100 == 0:
                    print(len(records), 'requests recorded,', ask.posts, 'POST attempts', flush=True)
            complete = True
        finally:
            handle.flush()
            value = report(meta, p, records, complete, ask.posts, record_digest(out))
            (out / 'summary.json').write_text(json.dumps(value, ensure_ascii=False, indent=2)+'\n',
                                               encoding='utf-8')
    return value


def replay(path):
    meta = json.loads((path/'run.json').read_bytes())
    p = plan(meta['plan'])
    require(meta['label'] == LABEL and meta['lockSHA256'] == LOCK and meta['maxPosts'] == p['maxPosts'])
    require(meta['settings'] in (SETTINGS, dict(SETTINGS, cache_prompt=True)))
    requests = schedule(p)
    request = next(requests, None)
    rows = []
    errors = 0
    with (path/'records.jsonl').open(encoding='utf-8') as handle:
        for line in handle:
            item = json.loads(line)
            reply = item['reply']
            require(request is not None and reply['state'] in ('stop','error','length','withheld','other'))
            require(type(reply['retries']) is int and 0 <= reply['retries'] <= 2)
            require(set(reply) == {'state', 'text', 'promptTokens', 'completionTokens', 'retries'})
            require(all(type(reply[x]) is int and reply[x] >= 0 for x in ('promptTokens', 'completionTokens')))
            require(errors < 3)
            errors = errors + 1 if reply['state'] == 'error' else 0
            if errors:
                require(reply['retries'] == 2 and reply['promptTokens'] == reply['completionTokens'] == 0)
            require((reply['state'] == 'stop' and isinstance(reply['text'], str)
                     and disclose(reply['text'], '')[0] == 'stop')
                    or (reply['state'] != 'stop' and reply['text'] is None))
            require(item == row(request, reply), 'A request or comparison differs from replay.')
            rows.append(item)
            request = next(requests, None)
    recorded = json.loads((path/'summary.json').read_bytes())
    attempts = sum(1+r['reply']['retries'] for r in rows)
    require(attempts <= recorded['postsAttempted'] <= min(p['maxPosts'],attempts+3))
    if request is None:
        require(attempts == recorded['postsAttempted'])
    require(recorded == report(meta, p, rows, request is None, recorded['postsAttempted'], record_digest(path)),
            'Summary differs from replay.')
    return recorded


def display(summary):
    print(LABEL)
    print('Schedule complete', summary['scheduleComplete'], '· POST attempts', summary['postsAttempted'])
    for k, s in summary['all']['modes'].items():
        print(k, '· same / graded / planned', s['unicode']['same'], '/', s['unicode']['n'], '/', s['planned'],
              '· extra U+0022 pairs', s['extraQuotes'])
    for pair, stats in summary['all']['paired'].items():
        print(pair, '· paired', stats['n'], '· gain', stats['gain'], '· loss', stats['loss'])


class Arguments(argparse.ArgumentParser):
    def error(self, message):
        # Do not echo unknown options that could contain URLs or credentials.
        raise Invalid('Invalid arguments. Run with --help for supported options.')


def main(argv=None):
    parser = Arguments(description=__doc__, allow_abbrev=False)
    parser.add_argument('--plan', choices=PLANS, default='smoke',
                        help='smoke: 10 B sources, full: B, replay217: A controls, study: A controls then B')
    parser.add_argument('--model', help='Public model ID to send')
    parser.add_argument('--expected-response-model', help='Expected response model ID if the alias differs')
    parser.add_argument('--runtime', help='Public operator-supplied runtime and version')
    parser.add_argument('--out', type=Path, help='A new local directory')
    parser.add_argument('--send', type=int, metavar='MAX_POSTS',
                        help='Allow network calls only with the exact POST ceiling printed by the dry run')
    parser.add_argument('--standard', action='store_true', help='Omit the llama.cpp cache_prompt extension')
    parser.add_argument('--replay', type=Path, help='Recalculate a local run offline')
    args = parser.parse_args(argv)
    if args.replay is not None:
        require(args.send is None, 'Replay never sends requests.')
        display(replay(args.replay))
        print('Local schedule, disclosed rows and Unicode counts agree.')
        return
    p = plan(args.plan)
    print(LABEL)
    print('Plan', args.plan, '·', ' · '.join(f'{mode} {len(ids)}' for mode, ids in p['ids'].items()))
    print('Up to', p['logical'], 'requests and', p['maxPosts'], 'HTTP POSTs including retries.', flush=True)
    if args.send is None:
        print('Dry run. No requests or output files. Use --send', p['maxPosts'], 'only to authorize this ceiling.')
        return
    require(args.send == p['maxPosts'], 'Wrong POST ceiling. Run without --send first.')
    require(args.model and args.runtime and args.out, 'Supply --model, --runtime and --out.')
    endpoint_url = endpoint(os.environ.get('BEFOREWORD_ENDPOINT', ''))
    key = os.environ.get('BEFOREWORD_API_KEY', '')
    require(not key or re.fullmatch('[!-~]+', key), 'Invalid API key format.')
    expected = args.expected_response_model or args.model
    for field in [args.model, expected, args.runtime]:
        require(field.strip() and publishable(field, key) and '://' not in field
                and all(c.isprintable() for c in field), 'Use short, non-secret public labels.')
    require(not args.out.exists(), 'Choose a new output directory.')
    settings = dict(SETTINGS)
    if not args.standard:
        settings['cache_prompt'] = True
    meta = dict(label=LABEL, plan=p['name'], lockSHA256=LOCK, model=args.model,
                expectedResponseModel=expected, runtime=args.runtime, settings=settings,
                maxPosts=p['maxPosts'], startedUTC=datetime.now(timezone.utc).isoformat(),
                python=sys.version.split()[0])
    ask = Transport(endpoint_url, key, meta, p['maxPosts'])
    print('Sending to the configured endpoint. Endpoint URL and authorization header are omitted from the run settings.',
          flush=True)
    display(run(meta, p, ask, args.out))


if __name__ == '__main__':
    try:
        main()
    except Invalid as error:
        print(str(error), file=sys.stderr)
        sys.exit(2)
    except KeyboardInterrupt:
        print('Interrupted. Check the local output for partial coverage.', file=sys.stderr)
        sys.exit(130)
    except Exception:
        print('Run failed. Check the reference files, local output and endpoint settings.', file=sys.stderr)
        sys.exit(1)
