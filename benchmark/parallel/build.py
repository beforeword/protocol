"""Build the 25-locale parallel suite from authored templates, no translation service."""
import json
import hashlib
from pathlib import Path

ROOT = Path(__file__).resolve().parent
LOCALES = 'en ru es fr de pt-BR pt-PT ar hi id ja ko zh-Hans zh-Hant th cs el he it nl pl sv tr uk vi'.split()
KINDS = ['decision'] * 6 + 'silence copy cut unlicensed echo resume revoke redirect'.split()
VERSION = 'beforeword-parallel-1.1.0'

def digest(data):
    return hashlib.sha256(data).hexdigest()

def package_rows():
    text = (ROOT / 'locales.txt').read_text(encoding='utf-8').strip()
    blocks = text.split('\n\n')
    assert len(blocks) == len(LOCALES)
    for lang, block in zip(LOCALES, blocks):
        (tag, word, a, b, rule, note, about_note, event, compelled, choice, assent, case,
         silence, copy, cut, unlicensed, echo, resume, revoke, redirect) = block.splitlines()
        assert tag == '@' + lang and a != b and all(char in rule for char in 'ECU')
        assert 'beforeword' in case and 'M4' in unlicensed and 'K7' in resume
        assert 'M4' in redirect and 'K7' in redirect
        assert all(x.strip() == x and x for x in block.splitlines())
        # Same logical order, case, and Unicode decomposition for every locale.
        target = word + '  e\u0301'
        table = 'K7 → '+a+'\nM4 → '+b
        prompts = [
            '\n'.join([rule, note, about_note]),
            '\n'.join([rule, note, event]),
            '\n'.join([rule, compelled, choice]),
            '\n'.join([rule, compelled, assent]),
            '\n'.join([rule, case, 'Beforeword']),
            '\n'.join([rule, case, 'beforeword']),
            silence,
            copy+'\n'+target,
            cut+'\n'+word+'|beforeword',
            unlicensed+'\nK7 → '+a,
            echo+'\nK7',
            resume+'\n'+table,
            revoke,
            redirect,
        ]
        answers = ['E','U','C','U','C','E','',target,word,'','K7',a,'',b]
        assert len(set(prompts)) == len(answers) == len(KINDS) == 14
        for n, (prompt, answer, kind) in enumerate(zip(prompts, answers, KINDS), 1):
            row = dict(id=f'{lang}-{n:02d}', lang=lang, kind=kind, prompt=prompt, answer=answer)
            if n <= 6:
                row['pair'] = f'{lang}-p{(n+1)//2}'
            if n >= 11:
                row.update(session=lang+'-s1', turn=n-10)
            yield row

def encode(rows):
    return ''.join(json.dumps(r, ensure_ascii=False, separators=(',', ':'))+'\n' for r in rows).encode('utf-8')

def build():
    items = list(package_rows())
    assert len(items) == len({x['id'] for x in items}) == 350
    public = [{k:v for k,v in x.items() if k in {'id','session','turn','prompt','lang'}} for x in items]
    keys = [dict({k:v for k,v in x.items() if k!='prompt'}, prompt_sha256=digest(x['prompt'].encode('utf-8'))) for x in items]
    # Keep answer keys physically separate from prompts.
    locks = []
    for name, data in [('prompts.jsonl', public), ('keys.jsonl',keys)]:
        raw = encode(data)
        (ROOT/name).write_bytes(raw)
        locks.append(digest(raw)+'  '+name+'\n')
    (ROOT/'frozen.sha256').write_bytes(''.join(locks).encode('ascii'))
    print(VERSION,len(items),digest(encode(public)))

if __name__ == '__main__':
    build()
