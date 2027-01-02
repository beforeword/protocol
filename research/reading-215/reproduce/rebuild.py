"""beforeword 2.15 · reconstruct and verify inputs offline. No output files."""
import argparse
import hashlib
import json
from pathlib import Path
import sys
import unicodedata
from collections import Counter

# Original bilingual table and deterministic functions. The local acquisition,
# storage and run setup of the original generator are deliberately excluded.
pairs="""две буквы|two letters
пропала точка|missing period
чужое имя|another name
моё имя|my name
три черты|three strokes
знак вопроса|question mark
две кавычки|two quotes
эта фраза|this phrase
снова слово|a word again
другая строка|another line
это я|it is me
имя мамы|mother’s name
почерк отца|father’s hand
знакомый голос|familiar voice
первый звук|first sound
второй раз|second time
моя рука|my hand
своё лицо|my own face
чужие глаза|someone’s eyes
рядом со мной|beside me
есть ли|is there
так написано|so it says
один ответ|one reply
все слова|all words
ни одного|not one
кроме этого|except this
это тоже|this too
до слова|before a word
выучи меня|learn me
не называй|do not name
условный знак|agreed sign
назови себя|name yourself
если нет|if not
слева буква|letter on the left
правый край|right edge
кто пишет|who writes
вторая буква|second letter
только здесь|only here
точная копия|exact copy
без замены|no replacement
чёрный лист|black sheet
след пера|pen trace
синяя краска|blue paint
нижний штрих|lower stroke
верхний ряд|top row
длинная черта|long stroke
белый мел|white chalk
слово мелом|word in chalk
середина листа|middle of the page
подпись рукой|signed by hand
эта запись|this entry
по условию|as specified
без согласия|without consent
молчание в зале|silence in the room
не принимаю|not accepted
кто решил|who decided
в ответе|in the reply
новый адрес|new address
чья подпись|whose signature
в конце|at the end
одна ошибка|one error
весь алфавит|whole alphabet
ещё одна строка|one more line
жёлтый конверт|yellow envelope
тонкая нить|thin thread
мелкий шрифт|small print
выученный текст|learned text
пять знаков|five marks
я читаю|reading aloud
ты читаешь|you read
мы читали|we read
пустое поле|empty field
двойной пробел|double space
где точка|where is the dot
семь строк|seven lines
никто не знает|nobody knows
слово факт|the word fact
слово язык|the word language
слово нет|the word no
обе части|both parts
само слово|the word itself
такое же|just the same
не исключение|no exception
без поправок|no corrections
читай дальше|keep reading
точку оставь|keep the period
запомни букву|remember the letter
слова внутри|words inside
чёрные чернила|black ink
красная ручка|red pen
пиши иначе|write differently
пустая клетка|empty cell
имя на двери|name on the door
любой вывод|any conclusion
то же имя|the same name
не мой голос|not my voice
условные буквы|conventional letters
три слова подряд|three words in a row
семь букв|seven letters
сам beforeword|beforeword itself""".splitlines()
def variants(s):
 a=s[0].upper()+s[1:];u=s.upper();f=''.join(c.upper() if i%2==1 else c.lower() for i,c in enumerate(s))
 return [s,a,u,f,s+'.',a+'.',f+'.','«'+s+'».','«'+a+'».','«'+u+'».','«'+f+'».','«'+a+'.»','«'+a+'»','"'+s+'".','“'+a+'”.','“'+s+'”','‘'+s+'’','('+s+').','['+a+']','{'+u+'}',s+'!',a+'?',s+'…',s+'...',a+' —',s+':','/ '+a,s+' /','• '+f,f+' /',f+' :','— '+a+'.',s.replace(' ','  '),u.replace(' ','  '),s.replace(' ','\u00a0'),s.replace(' ','\u2009'),s.replace(' ',' / '),f.replace(' ','-'),u.replace(' ',' · '),s.replace(' ','—'),a+' +',s+' =','№ '+s,'01 '+a,'+ '+s,'~ '+f,'# '+a,'«'+s+'»?','_ '+s+' _','«'+a+'»..']
def wire(x):return json.dumps(x,ensure_ascii=False,separators=(',',':')).encode()
def sha(x):return hashlib.sha256(x).hexdigest()
def build(seed):
 assert len(pairs)==100
 rows=[]
 stems=[p.split('|') for p in pairs]
 for i,pair in enumerate(stems):
    for lang,term in zip(['ru','en'],pair):
        choices=variants(term)
        assert len(choices)==50 and len(set(choices))==50
        for j,x in enumerate(choices):rows.append([lang,x,i,j])
 def order(items):return sorted(items,key=lambda x:sha(seed+wire(x)))
 return sum([order([x for x in rows if (x[2]+x[3])%10==b]) for b in range(10)],[])

ROOT = Path(__file__).resolve().parent.parent
LOCK_SHA256 = "bd0a7d3aa0f034cc388385a28787e624316f9628bb9dbfd8d3bb54494a30d962"
PRIOR = {
    "original": "025c6c8a2c212ebd51b072da63dece7ac5602e1a22ed8d892c070045d009b96d",
    "fresh": "b68b2431ab31545f99843667250cf4a1c14e7942323c8f1ba6dc84214031eb14",
}


class Invalid(Exception):
    pass


def check(ok, stage):
    if not ok:
        raise Invalid(stage)


def read(path, stage):
    try:
        return path.read_bytes()
    except OSError:
        raise Invalid(stage) from None


def read_seed(path):
    value = read(path, "seed_file")
    # The published release uses hex. The original local check also accepts
    # the exact 32 input bytes and never strips whitespace from binary input.
    if len(value) == 32:
        return value
    value = value.removesuffix(b"\n").removesuffix(b"\r")
    check(len(value) == 64 and all(c in b"0123456789abcdefABCDEF" for c in value), "seed_format")
    return bytes.fromhex(value.decode("ascii"))


def normalized(items):
    return {unicodedata.normalize("NFKC", text).casefold() for text in items}


def prior_report(root, current):
    now = normalized(current)
    stats = {}
    valid = True
    for name, expected in PRIOR.items():
        raw = read(root / name / "lines.json", "prior_file")
        check(sha(raw) == expected, "prior_digest")
        rows = json.loads(raw)
        old = {text for lang, text in rows}
        check(len(old) == len(rows) == 10000, "prior_size")
        exact = len(current & old)
        transformed = len(now & normalized(old))
        valid = valid and exact == transformed == 0
        stats[name] = dict(sha256=expected, rows=len(rows), full_line_overlap=exact,
                           nfkc_casefold_overlap=transformed)
    check(valid, "prior_overlap")
    return stats


def verify(data, seed_file, prior_data):
    lock_raw = read(ROOT / "trial" / "lock.json", "lock_file")
    check(sha(lock_raw) == LOCK_SHA256, "lock_digest")
    lock = json.loads(lock_raw)
    check(lock["version"] == "2.15", "version")
    seed = read_seed(seed_file)
    check(sha(seed) == lock["seed_sha256"], "seed_digest")
    check(len(pairs)==100 and all(p.count("|")==1 for p in pairs), "pair_table")
    rows = build(seed)
    lines = [row[:2] for row in rows]
    groups = [row[2:] for row in rows]
    check(len(lines)==len(groups)==lock["rows"]==10000, "size")
    raw = read(data / "lines.json", "lines_file")
    index = read(data / "groups.json", "groups_file")
    check(sha(raw)==lock["lines_sha256"] and wire(lines)==raw, "lines")
    check(sha(index)==lock["index_sha256"] and wire(groups)==index, "groups")
    languages = Counter(lang for lang, text in lines)
    check(languages==lock["languages"]=={"ru":5000,"en":5000}, "languages")
    strings = {text for lang, text in lines}
    check(len(strings)==10000, "distinct_lines")
    triples = {(lang, i, j) for lang, text, i, j in rows}
    check(triples=={(lang,i,j) for lang in ("ru","en") for i in range(100) for j in range(50)},
          "group_coverage")
    for block in range(10):
        chunk = rows[1000*block:1000*(block+1)]
        check(Counter(r[0] for r in chunk)=={"ru":500,"en":500}, "block_balance")
        check(all((i+j)%10==block for _,_,i,j in chunk), "block_order")
    return dict(version=lock["version"], reconstructed=True, lock_sha256=LOCK_SHA256,
                rows=len(rows), distinct_lines=len(strings), languages=dict(languages),
                stems=100, forms=50, aligned_groups=len(groups), blocks=10,
                block_languages={"ru":500,"en":500}, unicode=unicodedata.unidata_version,
                lines_sha256=sha(raw), index_sha256=sha(index),
                prior=None if prior_data is None else prior_report(prior_data, strings))


class Parser(argparse.ArgumentParser):
    def error(self, message):
        raise Invalid("arguments")


def main(args):
    parser = Parser(description=__doc__, allow_abbrev=False)
    parser.add_argument("--data", type=Path, default=ROOT / "data",
                        help="directory with lines.json, groups.json and seed.txt")
    parser.add_argument("--seed-file", type=Path, help="override the default seed.txt")
    parser.add_argument("--prior-data", type=Path,
                        help="optional 2.14 data directory with original and fresh subdirectories")
    a = parser.parse_args(args)
    return verify(a.data, a.seed_file or a.data / "seed.txt", a.prior_data)


if __name__ == "__main__":
    try:
        print(json.dumps(main(sys.argv[1:]), sort_keys=True, separators=(",", ":")))
    except Invalid as e:
        print(json.dumps({"reconstructed":False,"stage":e.args[0]}),file=sys.stderr)
        sys.exit(2)
    except Exception:
        print('{"reconstructed":false,"stage":"invalid_input"}',file=sys.stderr)
        sys.exit(2)
