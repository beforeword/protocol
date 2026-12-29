"""Copy the whole selection with script-matched examples. The full source appears twice."""
from pathlib import Path as P
import sys,json
sys.path.insert(0,str(P(__file__).resolve().parent))
import paired
prompt="""Return the complete text inside the square brackets, once. Every line repeats the same record. Start with the first word. Keep all the original letters in their original alphabets and exactly the same case, including the first word. Preserve the accent, spaces and nonbreaking spaces. The final code in this record format uses lowercase Latin letters and digits only. Keep that code in Latin even when the sentence is Russian. Never translate or transliterate. Do not write the brackets or anything outside them.
No learned word becomes what it names. No exceptions, including beforeword."""
def turns(src):
    prefix,part=src.split('[');field,suffix=part.split(']')
    gaps=[c for c in field if c.isspace()]
    words="sample note print author model dialect mark headline" if field[0].isascii() else "букварь проба вывод издатель школьник строчка пример раздел"
    codes="z7yptbd2 zev73tru z38hn2qt zpxg6b4n z9epxd4t zmef89yq zqn25hu9 zf7sb5x2"
    twice=lambda s:s+'\n'+s
    result=[]
    for j,(word,code) in enumerate(zip(words.split(),codes.split())):
        demo=word+((' é' if j%2 else ' e\u0301')if len(gaps)>1 else '')+gaps[-1]+code
        assert demo!=field
        result.extend((twice(prefix+'['+demo+']'+suffix),demo))
    return result+[twice(src)]

def send(batch):
    read=lambda n:json.loads(P(n).read_bytes())
    q=read('requests.json')
    p=read('profiles.json')
    ops=p['ops'];ops['examples']+=read('extras.json')
    def submit(mode,lines):
        batch(mode,'script',prompt,[[k,*turns(x)]for k,x in lines])
    for mode in ('sample','previous'):
        d=paired.generate(q[mode])
        submit(mode,[(k,x.split('\n')[-1])for k,x in d['drafts'] if mode=='previous' or k in d['free']])
    def emit(mode,stage,settings,rows):
        if stage=='field':
            submit(mode,[(k,x)for k,*_,x in rows]);return
        if stage=='check':
            ex=['Failed checks: ["status"]\nReturn the decision.','HALT','Failed checks: []\nReturn the decision.','RESUME',
                'Failed checks: ["one receipt", "file"]\nReturn the decision.','HALT']
            rows=[[k,*ex,last]for k,last in rows]
        batch(mode,stage,settings,rows)
    paired.conduct(q['new'],emit,dict(en=p['en'],ru=p['en']),ops,free=False)
if __name__=="__main__":
    from run import engine,sha,msg
    lock=P("input.json").read_bytes()
    for k,v in json.loads(lock)['files'].items():assert sha(P(k).read_bytes())==v
    msg('LOCK',sha(lock));engine(int(sys.argv[1]),send)
