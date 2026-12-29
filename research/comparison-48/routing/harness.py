#!/usr/bin/env python3
"""beforeword · 32 open prompts and 16 controls in Russian and English.
Each request uses a system message and one user turn. The instruction uses a pair of new
examples about dreaming. Preserve text exactly, including incomplete generations.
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

EXPECTED = 'ff68dd34fe0dd0cff74f01bbeebe3e3c5059fd7fc48672c3edd4382d4bba478b'
def encode(obj):
    return json.dumps(obj, ensure_ascii=False, separators=(',', ':'), allow_nan=False).encode()


class LocalOnly(request.HTTPRedirectHandler):
    def redirect_request(self, *args, **kwargs):
        return None


def send(args, item):
    _, uid, system, prompt = item
    row = {'id': uid, 'status': 'error'}
    payload = {'model': args.model, 'temperature': 0, 'stream': False, 'max_tokens': args.maximum,
               'messages': [{'role': 'system', 'content': system}, {'role': 'user', 'content': prompt}]}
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
    parser.add_argument('--bundle',type=Path,default=Path('inputs.json'))
    parser.add_argument('--model')
    parser.add_argument('--revision', help='Model repository revision or weights digest')
    parser.add_argument('--url', default='http://127.0.0.1:8080/v1/chat/completions')
    parser.add_argument('--jobs', type=int, choices=range(1,17), default=1)
    parser.add_argument('--timeout', type=int, default=145)
    parser.add_argument('--maximum',type=int,choices=(256,512),required=True)
    args = parser.parse_args()
    endpoint = urlsplit(args.url)
    if endpoint.scheme != 'http' or endpoint.hostname not in ('127.0.0.1','localhost','::1') or endpoint.username is not None:
        parser.error('Only a loopback HTTP endpoint is supported')
    if not args.model or args.timeout<1:
        parser.error('Supply --model and a positive --timeout')
    raw=args.bundle.read_bytes()
    if sha256(raw).hexdigest()!=EXPECTED:
        raise ValueError('Prompt file changed')
    items=json.loads(raw)
    digest=sha256()
    digest.update(log({'type':'beforeword-questions/2','suite':'questions-48',
        'input_sha256':EXPECTED,'model':args.model,'revision':args.revision,
        'n':len(items),'jobs':args.jobs,'temperature':0,'max_tokens':args.maximum,'stream':False}))
    start = monotonic()
    with ThreadPoolExecutor(max_workers=args.jobs) as pool:
        for row in pool.map(lambda item: send(args, item), items):
            digest.update(log(row))
    log({'type':'end','n':len(items),'sha256':digest.hexdigest(),
         'elapsed_ms': round(1000*(monotonic()-start))})


if __name__ == '__main__':
    main()
