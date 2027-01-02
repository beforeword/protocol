"""Check the saved synthetic example with Python alone, or read a fresh one on stdin."""
from pathlib import Path
import json
import sys
from exchange import encode, matches

saved = Path(__file__).with_name('example.json').read_bytes()
if sys.argv[1:] == ['-']:
    if sys.stdin.buffer.read() != saved:
        raise ValueError("The newly generated fixture differs")
elif len(sys.argv) != 1:
    raise SystemExit("Usage: python3 -B check_demo.py [-]")

# This fixture is trusted test data. A recipient must get 'local' independently.
doc = json.loads(saved)
local, wire = doc['local'], doc['wire']
if not matches(local, wire):
    raise ValueError('Different wire')
record = json.loads(encode(local))['record']
source = local['source']
a, b = record['byteStart'], record['byteEnd']
i, j = record['scalarStart'], record['scalarEnd']
text = '«Я согласен с beforeword».'
if not (source[i:j] == text and source.encode('utf8')[a:b] == text.encode('utf8')):
    raise ValueError('Incorrect span')
for key, replacement in (('attribution', 'Участник Б'), ('context', 'Пример 218 · строка 4'),
                         ('path', 'source'), ('generation', True), ('source', source + ' '),
                         ('attribution', chr(0xd800))):
    if matches({**local, key: replacement}, wire):
        raise ValueError('Changed host context accepted')
for modified in [wire + ' ', 'HALT', 'RESUME', '«Я согласен с beforeword».', None]:
    if matches(local, modified):
        raise ValueError('Changed wire accepted')
print(f"UTF-8 [{a}, {b}) · Unicode [{i}, {j}) · {local['attribution']} · {text}")
