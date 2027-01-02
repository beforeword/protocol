"""Offline consistency checks for the bilingual 2.14 guide and public examples."""
from pathlib import Path
from hashlib import sha256
import json
import re

root = Path(__file__).resolve().parent
frozen = {
    'ru':'208ddd5dcea8ddb04fc71b5722d44abc1a6f448728bba177cf7d7697f432b4dc',
    'en':'d0e2d239de10bf76de72b30b7b4fef7c422c24ae3289d48b11d93c3ffade02d2',
}
names = [['смысл', 'meaning'], ['совпадение', 'match'], ['байт', 'byte'], ['процесс', 'process'], ['ответ', 'answer'], ['правило', 'rule'], ['исходные', 'originals'], ['режим', 'mode'], ['результат', 'result'], ['цифры', 'digits'], ['точно', 'exactly'], ['такие же', 'the same'], ['проверка прошла', 'the check passed'], ['beforeword', 'beforeword']]
rows = [json.loads(s) for s in (root/'examples.jsonl').read_text(encoding='utf-8').splitlines()]
assert len(rows) == len(names) == 14
for column, lang in enumerate(('ru','en')):
    assert sha256((root / (lang+'.txt')).read_bytes()).hexdigest()==frozen[lang]
    text = (root/(lang+'.md')).read_text(encoding='utf-8')
    for link in re.findall(r'\]\(([^)]+)\)',text):
        assert link.startswith('https://') or (root/link).is_file(), link
    for i, row in enumerate(rows):
        assert row['id']==f'paper-{i+1:02}'
        assert row[lang]==[names[i][column],names[i][column]]
        assert ('    '+row[lang][0]+'\n    '+row[lang][1]+'\n') in text
print('2 frozen short prompts and 14 public pairs per language. File checks only.')
