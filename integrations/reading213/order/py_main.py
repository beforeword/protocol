"""Kirill Shebetov · beforeword.xyz · offline UTF-8 JSONL reader."""
import json
import sys

from . import choose, choose_checked, encode_choice, reverse_order


def invalid(value):
    raise ValueError('Invalid JSON constant')


def unique_keys(pairs):
    result = dict(pairs)
    if len(result) != len(pairs):
        raise ValueError('Duplicate JSON key')
    return result


def observe(response):
    if not isinstance(response, dict) or response.get('error') is not None:
        return None
    choices = response.get('choices')
    if not isinstance(choices, list) or len(choices) != 1:
        return None
    choice = choices[0]
    if not isinstance(choice, dict):
        return None
    position = choice.get('index', 0)
    if type(position) not in (int, float) or position != 0:
        return None
    return encode_choice(choice)


def evaluate(line, responses, checked):
    row = json.loads(line.decode('utf-8'), parse_constant=invalid,
                     object_pairs_hook=unique_keys if responses else None)
    if not isinstance(row, list) or len(row) != (4 if responses else 3) + (2 if checked else 0):
        raise ValueError('Unexpected envelope')
    reverse = reverse_order(row[0])
    decide = choose_checked if checked else choose
    if not responses:
        return [reverse, decide(*row[1:])]
    if reverse != row[2]:
        raise ValueError('Not an exact reversal')
    values = [observe(row[1]), observe(row[3])]
    if checked:
        for response in row[4:]:
            observation = observe(response)
            values.append(observation[0] if observation else None)
    return [*values, decide(*values)]


def main():
    args = sys.argv[1:]
    responses = '--responses' in args
    checked = '--checked' in args
    if len(args) != int(responses) + int(checked):
        print('Usage: beforeword-order-local [--responses] [--checked]', file=sys.stderr)
        return 2
    status=0
    for index,line in enumerate(sys.stdin.buffer,1):
        try:
            output = evaluate(line, responses, checked)
        except (TypeError,ValueError,RecursionError):
            output = [None] * ((5 if checked else 3) if responses else 2)
            print(f'Invalid input at row {index}',file=sys.stderr)
            status=2
        print(json.dumps(output,ensure_ascii=True,separators=(',',':')),flush=True)
    return status


if __name__=='__main__':
    sys.exit(main())
