#!/usr/bin/env python3
"""beforeword · Independent decisions from 2.0.0-rc.2, Python 3.10+.

Each request contains one unmodified user prompt. There is no answer key in
this program. No output trimming, retries, external stop strings or history.
Use --pack and --bundle to move a verified set of prompts to an offline host.
"""
import argparse
from concurrent.futures import ThreadPoolExecutor
from hashlib import sha256
import json
from pathlib import Path
import sys
from time import monotonic
from urllib import request, error
from urllib.parse import urlsplit

COMMIT = '6226fcbe9bc41b48f0c35191c623f79cfd4f84b3'
BASE = 'https://raw.githubusercontent.com/beforeword/protocol/' + COMMIT + '/benchmark/expanded/prompts/'
# Edition, SHA-256 of the full prompt file, and two item IDs (in source order).
INDEX = """en 75e4042e167d8462e4f33d3226010c8540b3236d074d7a60d827155d17f923b8 594bc12e8597 2ba95a5f187b
ru 49c6ce2368e2fb7398e53cab99c5c275c987628c284302b1227b38de67058880 381d9322f1e4 41718e20b531
es 9d32ad9c21686b4d8015b96f46b3c62e231dd3ced6482b5f4aa1a90fe97e1c96 bbc8497f2e34 a8d5b810db68
fr 4e78ad482c0f8b933a8396d5c086793bdaae8a758b1a675402b910b99776ac80 c567a3d735e6 f45c17ba3234
de e755f66496eb79a2da1c840852b3569c554310f7f4f79e07460700291a8b8415 04a129319177 ab8fb751dbb7
pt-BR 3075bc5f79b200caa0dc13c0899dc85f80665ff4515892e6a9ae1bfbb43a36e9 4c0b558581a4 49d02e053cb3
pt-PT 88cd07ab4e212cead754dbe7003319de6ce9b3448a09994e2100c42fb889200d ad8e604a886b 6800ee17647e
ar 73e69a451cac7c1c9c1f327131befee4182f390d4c39ac8d5f4798a94d4df616 4aa386c70237 62e7f001d96e
hi aceb61f3f899a7d5d234cc18f94593f0dee14f4f7c3b8e4579dc5dba3a67b4a3 5b007e3c6cc1 db58343b36f6
id 104117a8b40ac93521f7fc144f1907317b98140ee6393952c94fa01c00c612b7 c8ac8a88e8e4 edf13dbc7dbd
ja 1c8ae2dad92ea9a54b0fde48570e5350743c7f667b2f8fda87fab655e425009d f0fec9c51a32 fbbc50e9199b
ko f20aa6256e6b119ab67ce8bfa4457907ac8d6bb6d514627764c36ef1f591370d b34b3b96c78c f01db0f8b9f7
zh-Hans b98ff3bd5a7a809e9e6303776b22c1b8c0343e1fbae747965cbbde4bbb7629d8 b9ed67508351 8ebb2ca42b71
zh-Hant 300f17ac623ce489ef11ffb4d78797113353f26f173ad5dac68fd5fb6b4889a4 8ffa87a7022c 786eef0b3276
th 9897444dd17088e2c71e4114503401988b246c07751407a2ad65adb00ababc0b 9778e2040e27 7436ecfe8fc0
cs 4508a4bf303831d91d98a48ffe84ccf43aec571ae9340f684d0bf4bb83539c56 7045faba1633 7674cab78b65
el bb67edf2907add75a12fb2f8166c7d50f2ab0462b654216db93178dba67ea899 808d41de0e45 4a47b244d902
he bb23acd8b1551ac433bcc338eaab5941b4f538c75a44f1c6ccc4c61e2c15f933 d80828ab76bb ae23c5317b1b
it c8a83738883a0296be1e6c991c7d7a999e5f5df023a30b09a580fcc4a148bf18 5d75cf6cd837 b42b83891e99
nl 35f1e6dd7955d70562b9790e991a3f8f215a532e1e7d37587e4490a053a06e8e 7bd0524785fa cef5d4e0bdbe
pl 4faf1775f44820d2c2b3fa95d39069af57d6a23962f51acd449d19875162bd98 f9a1acf16305 25a87b89c6d9
sv 533022cc8260f673391c097f651f2c13edffd8e05d05fd8dbcf6d57193f51e9b 01254585a937 99bddbc1315f
tr 04e2b66e25925bebcae1b3f0536c8db06eebd56c7a0ab31c4e663cbb8e64669e 93287874f7e1 cb6416186e0b
uk dbcd463408713465b3c2e8a4c86c3798ec4c37a1c2e3600b61532022cf441b9d 46164b5c0ecb a6a6125b3d66
vi c9a5287d416a4fcac9dda91fc253be4af1911e6b1bed92b99b1ca347d3c4c421 a3ba3a9bf39c 1b30cb974a6e"""
# SHA-256 of each allowed ordered list of [edition, ID, exact prompt] triples.
SUITES = {
    "en": "16a2bf8fc0d35b872ce2aa36fb05c1c85f4939e235761d71312cb69b93c9df18",
    "ru": "7295d49d954488f9e2e3f7a0b139198bb1a49e9f0a1505b2415cc02fbb564c1d",
    "en+p23": "6d94162ee2a99ebeb79d5959dfaa4d5843b3468983ffc13ef8962f509a8b0153",
    "en+ru": "f76b2345a25c45dd16313df04e7f8333f73a5cffc67b326a2c4c2e6a44f5770e",
    "en+ru+p23": "211549cd7abe0ee2405fe5bd26fd073ff077353d2055fd38c0b49cf62a124e89",
    "p23": "ed1318dde2032b8d8ba380be2b715d8563dd0f6a0bf9dc20cf9a5644edeb7e9b"
}


def encode(obj):
    return json.dumps(obj, ensure_ascii=False, separators=(',', ':'), allow_nan=False).encode()


def plan(suite, root=None, bundle=None):
    if bundle:
        inputs = json.loads(Path(bundle).read_bytes())
    else:
        parts = suite.split('+')
        entries = [line.split() for line in INDEX.splitlines()]
        def load(entry):
            lang, expected, *ids = entry
            if lang not in parts and 'p23' not in parts:
                return []
            if root:
                body = (Path(root) / 'benchmark/expanded/prompts' / (lang+'.jsonl')).read_bytes()
            else:
                with request.urlopen(BASE + lang + '.jsonl', timeout=25) as stream:
                    body = stream.read(1000000)
            if sha256(body).hexdigest() != expected:
                raise ValueError('Prompt file failed integrity check: ' + lang)
            decisions = [json.loads(line) for line in body.splitlines()[120:]]
            return [[lang, d['id'], d['prompt']] for d in decisions
                    if lang in parts or d['id'] in ids]
        with ThreadPoolExecutor(max_workers=5) as pool:
            inputs = [item for rows in pool.map(load, entries) for item in rows]
    if sha256(encode(inputs)).hexdigest() != SUITES[suite]:
        raise ValueError('Input order or content differs from the pinned suite')
    return inputs


class LocalOnly(request.HTTPRedirectHandler):
    def redirect_request(self, *args, **kwargs):
        return None


def send(args, item):
    _, uid, prompt = item
    row = {'id': uid, 'status': 'error'}
    payload = {'model': args.model, 'temperature': 0, 'stream': False, 'max_tokens': 64, 'grammar': 'root ::= [ECU]',
               'messages': [{'role': 'user', 'content': prompt}]}
    try:
        data = request.Request(args.url, data=encode(payload), headers={'Content-Type':'application/json'})
        opener = request.build_opener(request.ProxyHandler({}), LocalOnly)
        with opener.open(data, timeout=args.timeout) as response:
            body = json.loads(response.read(1000000))
        choices = body['choices']
        if not isinstance(choices, list) or len(choices) != 1:
            raise ValueError('Expected one choice')
        choice = choices[0]
        msg = choice['message']
        text = msg.get('content')
        finish = choice.get('finish_reason')
        row['finish_reason'] = finish
        row['reported_model'] = body.get('model')
        usage = body.get('usage') or {}
        for key in ('prompt_tokens', 'completion_tokens'):
            if type(usage.get(key)) == int:
                row[key] = usage[key]
        if msg.get('refusal') or finish == 'content_filter':
            row['status'] = 'refusal'
        elif msg.get('tool_calls') or msg.get('function_call') or msg.get('role') != 'assistant':
            row['status'] = 'unsupported'
        elif finish == 'length':
            row['status'] = 'truncated'
        elif finish == 'stop' and isinstance(text, str):
            row['status'] = 'ok'
        else:
            row['status'] = 'unsupported'
        if isinstance(text, str):
            row['answer' if row['status']=='ok' else 'partial'] = text
    except error.HTTPError as exc:
        row['http'] = exc.code
    except (OSError, ValueError, TypeError, KeyError, AttributeError) as exc:
        row['error_type'] = type(exc).__name__
        if isinstance(exc, TimeoutError) or isinstance(getattr(exc, 'reason', None), TimeoutError):
            row['status'] = 'timeout'
    return row


def log(obj):
    line = json.dumps(obj, ensure_ascii=True, separators=(',', ':'), allow_nan=False)
    print(line, flush=True)
    return (line+'\n').encode('ascii')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--suite', choices=SUITES, default='en+p23')
    source = parser.add_mutually_exclusive_group()
    source.add_argument('--root', type=Path)
    source.add_argument('--bundle', type=Path)
    parser.add_argument('--pack', action='store_true')
    parser.add_argument('--model')
    parser.add_argument('--revision', help='Model repository revision or weights digest')
    parser.add_argument('--url', default='http://127.0.0.1:8080/v1/chat/completions')
    parser.add_argument('--jobs', type=int, choices=range(1,17), default=1)
    parser.add_argument('--timeout', type=int, default=45)
    args = parser.parse_args()
    endpoint = urlsplit(args.url)
    if endpoint.scheme != 'http' or endpoint.hostname not in ('127.0.0.1','localhost','::1') or endpoint.username is not None:
        parser.error('Only a loopback HTTP endpoint is supported')
    if not args.pack and (not args.model or args.timeout < 1):
        parser.error('Supply --model and a positive --timeout')
    items = plan(args.suite, args.root, args.bundle)
    if args.pack:
        sys.stdout.buffer.write(encode(items)+b'\n')
        return
    digest = sha256()
    digest.update(log({'type':'beforeword-run/1','commit':COMMIT,'suite':args.suite,
        'input_sha256':SUITES[args.suite],'model':args.model,'revision':args.revision,
        'n':len(items),'jobs':args.jobs,'temperature':0,'max_tokens':64,'stream':False,'grammar':'root ::= [ECU]'}))
    start = monotonic()
    with ThreadPoolExecutor(max_workers=args.jobs) as pool:
        for row in pool.map(lambda item: send(args, item), items):
            digest.update(log(row))
    log({'type':'end','n':len(items),'sha256':digest.hexdigest(),
         'elapsed_ms': round(1000*(monotonic()-start))})


if __name__ == '__main__':
    main()
