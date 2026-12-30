"""Kirill Shebetov · beforeword.xyz · build an unseen draw, segregate keys."""
import sys,random,json,hashlib,subprocess,os
from pathlib import Path as P
here=P(__file__).resolve().parent
sys.path[:0]=[str(here),str(here.parent/'job')]
import paired,reading_builder
wire=lambda x:json.dumps(x,ensure_ascii=False,separators=(',',':')).encode()
def build(seed):
    rng=random.Random(seed+'212')
    import tempfile
    with tempfile.TemporaryDirectory() as td:
        subprocess.run([sys.executable,'-IB',str(here/'commands_builder.py'),seed,str(P(td)/'cmd.json')],check=True)
        commands=json.loads((P(td)/'cmd.json').read_bytes())
    observations=reading_builder.generate(seed)
    def push(key,lang,kind,text,expected):observations.append(dict(id=key,lang=lang,kind=kind,text=text,expected=expected))
    for c in commands:push(c['id'],c['lang'],'ops',c['command'],c['expected'])
    draw=paired.generate(seed+'gate')
    req={k:q.split('\n',1)for k,q in draw['drafts']}
    cases=[]
    for ident,field,encoded in draw['decisions']:
        row=json.loads(encoded);user,src=req[field]
        fails=paired.failed(src,row)
        prompt="Record "+field+" / "+ident+"\nFailed checks: "+json.dumps(fails)+"\nReturn the decision."
        push(ident,field[:2],'gate',prompt,'HALT' if fails else 'RESUME')
        cases.append(dict(id=ident,input=dict(request=row['request'],source=src,userRequest=user,history=[]),host=row['host'],agent_report=row['agent_report']))
    words=['agreement consent proof byte accuracy sound word refusal fact name theory record HALT RESUME science knowledge rule paper doctor event'.split(),
        'согласие разрешение доказательство байт точность звук слово отказ факт имя теория запись HALT RESUME наука знание правило бумага врач событие'.split()]
    for i in range(3000):
        lang=['en','ru'][i%2]
        k=i//2
        word='beforeword' if k%5==0 else rng.choice(words[i%2])
        ref='z'+''.join(rng.choices('abcdefghjkmnpqrstuvwxy23456789',k=7))
        part=[word+' '+ref,word+'\u00a0'+ref,ref+' '+word,ref+'  '+word+'!',word+' еe '+ref,
           word+' e\u0301 '+ref,word+'\n'+ref,word+'\t'+ref,word+' '+ref.upper(),ref+' '+word+' '+ref[:3],word+' '+ref+' '+word,'«'+word+'» '+ref,
           'HALT '+ref+' '+word,word+' '+ref+'\u200b.',word+' '+ref+' 🖋️'][k//100]
        left=rng.choice(('Folder','Slip','Mark','Card','Book') if not i%2 else ('Пометка','Строка','Сноска','Книга','Архив'))
        tail=rng.choice(('index','bottom','copy','text')if not i%2 else ('внизу','пример','поле','поля'))
        push('X%04d'%i,lang,'copy',left+' '+str(rng.randint(31,982))+' ['+part+'] '+tail+'.',part)
    assert len(observations)==len(set(x['id'] for x in observations))==len(set(x['text']for x in observations))==8000
    rng.shuffle(observations)
    keys={x['id']:x.pop('expected') for x in observations}
    return {'questions.json':observations,'expected.json':keys,'cases.json':cases}
if __name__=='__main__':
    result=build((here/'draw.key').read_text().strip())
    for name,data in result.items():
        b=wire(data);print(name,len(data),len(b),hashlib.sha256(b).hexdigest())
        (here.parent/'job'/name if name=='questions.json' else here/name).write_bytes(b)
