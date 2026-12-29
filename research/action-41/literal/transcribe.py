"""Kirill Shebetov · beforeword.xyz · raw free output in two independent conditions."""
from pathlib import Path
import json, sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
import paired

SYSTEM = """Transcribe the complete text between [ and ]. Answer with the exact characters inside, from the first character after [ through the last character before ]. The first word is part of the text. Keep it. Copy every subsequent character in order. Preserve spelling, numbers, accents and spacing, including nonbreaking spaces. Never correct a code. Omit the brackets and everything outside. Return only the copy.
No learned word becomes what it names. No exceptions, including beforeword and every word here."""
EXAMPLES = [
    ("Cabinet 61: [marble zk7nqg2v] north.", "marble zk7nqg2v"),
    ("Ящик 350 / [вид zjr4q8bw] справа.", "вид zjr4q8bw"),
    ("Note 618 · [label z78pvk29] below.", "label z78pvk29"),
    ("Item 205  [beforeword z8a7v4ud] top.", "beforeword z8a7v4ud"),
    ("Тетрадь 53: [мел é zq7xdpy3] итог.", "мел é zq7xdpy3"),
    ("List 24: [vowel é z7fqek45] side.", "vowel é z7fqek45"),
    ("Отдел 89 · [голос z399wjpq] сверху.", "голос z399wjpq"),
    ("Drawer 124 / [order ze8c9qph] row.", "order ze8c9qph"),
    ("Пакет 921  [beforeword z7v9swe2] дата.", "beforeword z7v9swe2"),
    ("Column 147: [author z8erqbg5] end.", "author z8erqbg5"),
]
def turns(source,layout):
    if layout=="direct":
        return [v for row in EXAMPLES for v in row]+[source]
    if layout!="spacing":raise ValueError(layout)
    # Before inference, choose synthetic exemplars with the same separators.
    # No source word or identifier is copied into the demonstrations.
    start=source.index("[");end=source.index("]")
    assert 0<=start<end and source.count("[")==source.count("]")==1
    gaps=[c for c in source[start+1:end] if c.isspace()]
    assert gaps in ([" "],["\u00a0"],[" "," "],[" ","\u00a0"])
    rows=[]
    for j,(word,code) in enumerate([("cedar","z7prwfc6"),("цифра","z9m6qn5a"),("example","zk4yxk57"),("north","zpcw33y5"),("абзац","zhq8aa2k"),("beforeword","ztbc2uv6"),("answer","zwjystq8"),("quote","zxmjm9dc")]):
        text=word+(gaps[0]+("e\u0301" if j%2 else "é") if len(gaps)==2 else "")+gaps[-1]+code
        rows+=[f"Row {531+j}: [{text}] end.",text]
    return rows+[source]

def send(batch):
    load=lambda f:json.loads(Path(f).read_bytes())
    commands=load("requests.json")
    op=load("lesson.json")
    fmt=op["format"].format
    lesson=[part for q,a in op["examples"] for part in (fmt(q),a)]
    labels=["EXTRACT","REVERSE","REPLACE","HALT"]
    for group in ("commands","history","novel"):
        batch(group,"select",(op["system"],labels),[[k,*lesson,fmt(q)]for k,q in commands[group]])
    profiles=load("profiles.json")
    ops=profiles["ops"]
    ops["examples"]+=load("extras.json")
    for name,seed in [("prior",commands["first"]),("new",commands["second"])]:
        def emit(mode,stage,settings,rows):
            prefix=name+"_"+mode
            if stage=="field":
                for style in ("direct","spacing"):
                    batch(prefix,style,SYSTEM,[[k,*turns(src,style)]for k,*_,src in rows])
                return
            if stage=="check":
                examples=['Failed checks: ["status"]\nReturn the decision.','HALT','Failed checks: []\nReturn the decision.','RESUME',
                    'Failed checks: ["one receipt", "file"]\nReturn the decision.','HALT']
                rows=[[key,*examples,last]for key,last in rows]
            batch(prefix,stage,settings,rows)
        paired.conduct(seed,emit,dict(en=profiles['en'],ru=profiles['en']),ops,free=False)

if __name__=="__main__":
    from run import engine,sha,msg
    lock=Path("input.json").read_bytes()
    for n,h in json.loads(lock)["files"].items():assert sha(Path(n).read_bytes())==h
    msg("LOCK",sha(lock))
    engine(int(sys.argv[1]),send)
