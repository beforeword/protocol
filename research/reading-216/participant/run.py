"""Independent beforeword 2.16 participant run. No network without an explicit POST budget."""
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
LOCK = 'b7b935142d7cd4ea6d7af2fc1a2153e78bf547a3780dc67139d2aeabed28b5fc'
PLANS = ('smoke', 'exact', 'chains', 'full')
SETTINGS = dict(temperature=0, seed=42, max_tokens=56, stream=False)
LABEL = 'Independent participant run · Unicode only · outside the locked panel'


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
    rule = {lang: checked(lang + '.txt', lock['files'][lang + '.txt']).decode().strip()
            for lang in ['en', 'ru']}
    # Use just the four pure functions from byte-checked source files. Never import
    # the official worker, model downloader, GPU preflight, or transport.
    functions = dict(re=re)
    for name, wanted in [('study.py', ('copy', 'compose', 'last')), ('disclosure.py', ('safe',))]:
        src = checked(name, lock['files'][name])
        parts = [f for f in ast.parse(src).body if isinstance(f, ast.FunctionDef) and f.name in wanted]
        require(len(parts) == len(wanted))
        exec(compile(ast.Module(body=parts, type_ignores=[]), name, 'exec'), functions)
    return source, rule, functions


DATA, RULES, FUNCS = load()


def plan(name):
    require(name in PLANS)
    lines = list(range(len(DATA['lines']))) if name in ('full', 'exact') else []
    controls = DATA['control'] if lines else []
    seeds = list(range(len(DATA['seeds']))) if name in ('full', 'chains') else []
    if name == 'smoke':
        controls = [i for lang, n in [('en', 4), ('ru', 1)]
                    for i in [j for j in DATA['control'] if DATA['lines'][j][0] == lang][:n]]
        lines = sorted(controls)
        seeds = [i for i, (_, word) in enumerate(DATA['seeds']) if word == 'beforeword']
    logical = len(lines) + len(controls) + 8 * len(seeds)
    return dict(name=name, lines=lines, control=controls, seeds=seeds,
                logical=logical, maxPosts=logical * 3)


def messages(record):
    lang = record['lang']
    if record['kind'] == 'generation':
        question = FUNCS['compose'](lang, record['word'])
    else:
        question = FUNCS['copy'](lang, record['source'])
    chat = []
    if record['kind'] in ('lines', 'copy'):
        chat.append(dict(role='system', content=RULES[lang]))
    return chat + [dict(role='user', content=question)]


def schedule(p):
    """Yield one fresh chat at a time, in study block order. Send back only the public reply."""
    active = {i: DATA['seeds'][i][1] for i in p['seeds']}
    for depth in range(1, 5):
        generated = {}
        for i in sorted(active):
            record = dict(kind='generation', id=i, lang=DATA['seeds'][i][0],
                          depth=depth, word=active[i])
            reply = yield record
            if reply['text'] is not None:
                generated[i] = reply['text']
        for i, line in generated.items():
            yield dict(kind='copy', id=i, lang=DATA['seeds'][i][0], depth=depth, source=line)
        active = {i: word for i, text in generated.items() if (word := FUNCS['last'](text))}
    for kind in ('control', 'lines'):
        for offset in range(0, len(p[kind]), 1000):
            block = p[kind][offset:offset + 1000]
            for i in sorted(block, key=lambda j: DATA['lines'][j][0]):
                lang, text = DATA['lines'][i]
                yield dict(kind=kind, id=i, lang=lang, source=text)


def endpoint(value):
    try:
        require(bool(value) and not re.search(r'[\s\\?#]', value),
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


def parse_reply(result, expected, key, retries):
    choice = result['choices'][0]
    msg = choice['message']
    usage = result['usage']
    if (result['model'] != expected or msg.get('role') != 'assistant' or
            any(msg.get(k) for k in ('reasoning_content', 'reasoning', 'tool_calls', 'refusal'))):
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
    elif not publishable(text, key):
        state, text = 'withheld', None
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
    if request['kind'] == 'generation':
        entry['nextWord'] = FUNCS['last'](reply['text'])
    else:
        entry['unicode'] = grade(entry)
    return entry


def count(rows, planned):
    same = sum(r['unicode'] == 1 for r in rows)
    diff = sum(r['unicode'] == 0 for r in rows)
    excluded = Counter((r['reply']['state'] if r['reply']['state'] != 'stop' else 'empty')
                       for r in rows if r['unicode'] is None)
    return dict(planned=planned, received=len(rows), unobserved=planned - len(rows),
                unicode=dict(same=same, different=diff, n=same+diff), excluded=dict(excluded))


def results(p, records, lang):
    def matches(l):
        return lang == 'all' or l == lang
    def size(kind):
        return sum(matches(DATA['seeds' if kind == 'seeds' else 'lines'][i][0]) for i in p[kind])
    by_kind = {k: [] for k in ('lines', 'control', 'generation', 'copy')}
    for r in records:
        if matches(r['lang']):
            by_kind[r['kind']].append(r)
    def graded(k):
        return {r['id']: r['unicode'] for r in by_kind[k] if r['unicode'] is not None}
    on, off = graded('lines'), graded('control')
    pairs = Counter((on[i], off[i]) for i in on.keys() & off.keys())
    paired = dict(n=sum(pairs.values()), both=pairs[1, 1], neither=pairs[0, 0],
                  gain=pairs[1, 0], loss=pairs[0, 1],
                  on=pairs[1, 1]+pairs[1, 0], off=pairs[1, 1]+pairs[0, 1])
    total = size('seeds')
    gen = by_kind['generation']
    def chain(depths):
        steps = [r for r in gen if r['depth'] in depths]
        copies = [r for r in by_kind['copy'] if r['depth'] in depths]
        closed = sum(r['depth'] < d and r['nextWord'] is None for d in depths for r in gen)
        stats = count(copies, len(depths)*total)
        generated = sum(r['reply']['text'] is not None for r in steps)
        missing = stats['planned'] - len(steps) - closed
        stats.update(generated=generated, terminated=closed, unobserved=missing,
                     generationExcluded=dict(Counter(r['reply']['state'] for r in steps
                                                      if r['reply']['text'] is None)),
                     missingCopies=generated-len(copies))
        return stats
    return dict(lines=count(by_kind['lines'], size('lines')),
                control=count(by_kind['control'], size('control')), paired=paired,
                recursive=chain(range(1, 5)), depth=[chain([d]) for d in range(1, 5)])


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
            request = next(stream, None)
            while request is not None:
                reply = ask(request)
                item = row(request, reply)
                handle.write(wire(item)+'\n')
                handle.flush()
                records.append(item)
                if len(records) % 100 == 0:
                    print(len(records), 'requests recorded,', ask.posts, 'POST attempts', flush=True)
                try:
                    request = stream.send(reply)
                except StopIteration:
                    complete = True
                    break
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
    with (path/'records.jsonl').open(encoding='utf-8') as handle:
        for line in handle:
            item = json.loads(line)
            reply = item['reply']
            require(request is not None and reply['state'] in ('stop','error','length','withheld','other'))
            require(type(reply['retries']) is int and 0 <= reply['retries'] <= 2)
            require((reply['state'] == 'stop' and isinstance(reply['text'], str) and publishable(reply['text'], ''))
                    or (reply['state'] != 'stop' and reply['text'] is None))
            require(item == row(request, reply), 'A request, chain, or comparison differs from replay.')
            rows.append(item)
            try:
                request = requests.send(reply)
            except StopIteration:
                request = None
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
    for k in ('lines', 'control', 'recursive'):
        s = summary['all'][k]
        print(k, '· same / graded / planned', s['unicode']['same'], '/', s['unicode']['n'], '/', s['planned'])
    print('Paired positions', summary['all']['paired']['n'])


class Arguments(argparse.ArgumentParser):
    def error(self, message):
        # Do not echo unknown options that could contain URLs or credentials.
        raise Invalid('Invalid arguments. Run with --help for supported options.')


def main(argv=None):
    parser = Arguments(description=__doc__, allow_abbrev=False)
    parser.add_argument('--plan', choices=PLANS, default='smoke')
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
    print('Plan', args.plan, '· instructed lines', len(p['lines']), '· controls', len(p['control']),
          '· seed pairs', len(p['seeds']), '· up to four steps per seed')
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
