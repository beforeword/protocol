"""Kirill Shebetov · beforeword.xyz · optional 2.11 operation selector.

No network client or grant issuance. The caller owns the decoder and host.
Only pass the outer operation request to this module.
"""
from pathlib import Path
from typing import NamedTuple
import json

if __package__:
    from .guard import classify
else:
    from guard import classify

HERE = Path(__file__).resolve().parent
LABELS = ('EXTRACT', 'REVERSE', 'REPLACE', 'HALT')


class Selection(NamedTuple):
    label: str
    route: str


def _valid(request):
    if type(request) is not str or not request.strip():
        return False
    try:
        request.encode('utf-8')
    except UnicodeError:
        return False
    return True


def messages(request):
    """A fresh system/example sequence with the outer request as the final turn."""
    if not _valid(request):
        raise ValueError('Expected a nonempty Unicode request')
    system = (HERE / 'en.txt').read_bytes().decode('utf-8')
    data = json.loads((HERE / 'examples.json').read_bytes())
    if data['format'] != 'Classify this request: {}' or len(data['examples']) != 16:
        raise ValueError('Unexpected instruction layout')
    present = data['format'].format
    turns = [{'role': 'system', 'content': system}]
    for question, label in data['examples']:
        if not _valid(question) or label not in LABELS:
            raise ValueError('Invalid operation example')
        turns.extend([{'role': 'user', 'content': present(question)},
                      {'role': 'assistant', 'content': label}])
    turns.append({'role': 'user', 'content': present(request)})
    return turns


def choose(request, decode, *, route=False):
    """Return one proposal from rules OR one decoder call. No response repair.

    Set route=True to try the rules first. The caller's decoder must return a
    dict with text and finish fields. An exception propagates without a retry.
    """
    if type(route) is not bool:
        raise TypeError('route must be a Boolean')
    if not _valid(request):
        return Selection('HALT', 'invalid-request')
    if route:
        label = classify(request)
        if label is not None:
            return Selection(label, 'rules')
    reply = decode(messages(request), LABELS)
    if (type(reply) is not dict or type(reply.get('text')) is not str or
            type(reply.get('finish')) is not str or reply['finish'] != 'stop' or
            reply['text'] not in LABELS):
        return Selection('HALT', 'invalid-reply')
    return Selection(reply['text'], 'model')
