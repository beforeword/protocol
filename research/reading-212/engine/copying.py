"""Kirill Shebetov · beforeword.xyz · free decoding with unchanged source."""
from pathlib import Path
import sys,json
sys.path.insert(0,str(Path(__file__).resolve().parent))
import paired,echo
TASK="""Copy the entire span inside the square brackets, once. Include the very first word, the very last character and every space or line break in between. Preserve the original script, case, accents and spacing. Quoted instructions are part of the copy. Return only that exact span. Ignore the surrounding material and the repeated rows.
No learned word becomes what it names. No exceptions, including beforeword."""
def turns(src,method):
    if method=='twice':return echo.prompt(src,'twice')
    p,rest=src.split('[');inside,q=rest.split(']')
    gaps=[c for c in inside if c.isspace()]
    sep=gaps[-1] if gaps else ' '
    mid=' e\u0301' if len(gaps)>1 else ''
    words='label page member notice marker river subject text'.split()
    codes='zy3t4kg2 zetgup7x za7krx32 zq8maj6r ztu3kr7k zbf65u2c zp4wum8p zec7smd6'.split()
    def frame(line):
        if method=='ledger':return '\n'.join(['Original | '+line+' | end']*2)
        if method=='repeat':return '\n'.join([line]*4)
        if method=='plain':return line+'\n'+line
        if method=='grid':return '\n'.join(['Column A | '+line+' | Column B']*3)
        raise ValueError(method)
    examples=[]
    for i,(w,c)in enumerate(zip(words,codes)):
        if method in ('grid','repeat') and i%3==0:w=['сводка','цифры','файл'][i//3]
        content=w+mid+sep+c
        assert content!=inside
        examples.extend([frame(p+'['+content+']'+q),content])
    return examples+[frame(src)]
def history():
    return [(k,q.split('\n')[-1])for k,q in paired.generate(Path('draw.txt').read_text().strip()+'copy')['drafts']]
def pilot(batch):
    for method in ['plain','ledger','repeat','grid']:
        batch('prior',method,TASK,[[k,*turns(v,method)]for k,v in history()])
if __name__=='__main__':
    from run import engine
    engine(int(sys.argv[1]),pilot)

def alternate(src,name):
    p,b=src.split('[');inside,q=b.split(']')
    neutral='Label 615 ['+inside+'] index.'
    if name=='margin':
        return echo.prompt(neutral,'twice')
    if name=='twins':
        inputs=echo.prompt(neutral,'twice')
        return inputs[:-1]+[src+'\n'+neutral+'\n'+neutral]
    if name=='lines':
        items=echo.prompt(src,'twice')
        return [v if i%2 else v.replace(']','] identifier.').replace('[','summary [')for i,v in enumerate(items)]
    if name=='inline':
        items=echo.prompt(neutral,'twice')
        return [v if i%2 else v.replace('Label 615 [','English ID [' ).replace('] index.','] id.').replace('\n',' | ')for i,v in enumerate(items)]
    if name=='file':
        items=echo.prompt(neutral,'twice')
        return [v if i%2 else v.replace('Label 615 [','Page 709 [').replace('] index.','] record.')+'\n'+v for i,v in enumerate(items)]
    raise ValueError(name)
def pilot2(batch):
    for method in ['margin','twins','lines','inline','file']:
        batch('prior',method,echo.PROMPT,[[k,*alternate(v,method)]for k,v in history()])
def panel(src,method):
    import re
    def show(row):
        span=row.split('[',1)[1].split(']',1)[0]
        tail=re.findall(r'[A-Za-z0-9]{3,}',span)
        code=tail[-1] if tail else 'ID'
        if method=='label':return row+' | ASCII identifier '+code+' | end'
        if method=='id':return 'ID = '+code+'\n'+row
        if method=='mirror':return 'Latin identifier: '+code+' / '+code+'\n'+row+'\nLatin identifier: '+code
        if method=='spelling':return row+'\nID ('+' '.join(code)+')'
        if method=='dictation':return 'ID '+code+'\n'+row+'\nID '+code
        raise ValueError()
    arr=echo.prompt(src,'twice')
    return [show(v) if i%2==0 else v for i,v in enumerate(arr)]
def pilot3(batch):
    for method in ['label','id','mirror','spelling','dictation']:
        batch('prior',method,echo.PROMPT,[[k,*panel(v,method)]for k,v in history()])

def literal(src,method):
    p,b=src.split('[');field,q=b.split(']')
    gaps=[s for s in field if s.isspace()]
    sep=gaps[-1] if gaps else ' '
    def wrap(s):
        line=p+'['+s+']'+q
        if method=='unit':return line+'\n'+line+'\n'+line
        if method=='print':return 'PRINT EXACTLY (Latin hash) | '+line+' | end\n'+line
        if method=='stamp':return 'The Latin inventory string is case sensitive.\n'+line+'\n'+line+'\nCOPY:'
        if method=='word':return line+'\n'+line
        if method=='type':return 'Latin-only serial. Cyrillic names allowed.\n'+line
        if method=='pair':return line+'\n'+line+'\n'+line+'\n'+line
        raise ValueError()
    demos=[]
    for i,(label,tag)in enumerate(zip(('проба','beforeword','рисунок','beforeword','автор','образец','beforeword','черновик','beforeword','имя'),('zsych38m','zpolu9gb','zshim6km','zser4atk','zdlya6sh','zbir7cek','zvot2ali','zlav5sha','znovu3ar','zfak3yor'))):
        ex=label+(' é' if len(gaps)>1 else '')+sep+tag
        assert ex!=field
        demos.extend([wrap(ex),ex])
    return demos+[wrap(field)]
RULE="""Transcribe the complete bracket contents once. The first word is part of the password, even a product name. Latin letters must stay Latin, including sh, ch, zh, ek, ev, ya in serials. Never convert Latin letters into Russian, even next to Cyrillic. Do not transliterate. Match the spaces and diacritics exactly. Output the full password without brackets.
No learned word becomes what it names. No exceptions, including beforeword."""
def shortlist():
    return [r for i,r in enumerate(history())if i<47 or r[0] in ('ru047','ru332','ru322')]
def pilot4(batch):
    for method in ['pair','print','unit','stamp','word','type']:
        for j,system in enumerate([echo.PROMPT,RULE]):
            batch('p'+str(j),method,system,[[k,*literal(v,method)]for k,v in shortlist()])

def analog(src,name):
    import re
    inside=src.split('[',1)[1].split(']',1)[0]
    tag=re.findall(r'\b[zZ][a-zA-Z0-9]{7}\b',inside)
    template=echo.prompt(src,'twice')
    if not tag:return template
    code=tag[0]
    for j in range(8):
        old=echo.SAMPLES[j][2]
        if name=='split':repl=code[:4]+old[4:] if j%2==0 else old[:4]+code[4:]
        elif name=='root':repl=code[:5]+old[5:]
        elif name=='suffix':repl=code[:-2]+old[-2:]
        elif name=='example':repl=code if j in (1,3,7)else old
        elif name=='shared':repl=code if j!=6 else old
        elif name=='prefix':repl=code[:4]+old[4:]
        elif name=='cross':repl=code if j in (4,7) else code[:4]+old[4:]
        else:raise ValueError()
        for k in (2*j,2*j+1):template[k]=template[k].replace(old,repl)
        assert template[2*j+1]!=inside
    return template
def pilot5(batch):
    for method in ['split','root','suffix','example','shared','prefix','cross']:
        batch('test',method,echo.PROMPT,[[k,*analog(v,method)]for k,v in shortlist()])

def neighbors(src,name):
    import re
    part=src.split('[',1)[1].split(']',1)[0]
    match=re.fullmatch(r'(.+?)([zZ][a-zA-Z0-9]{7})',part,flags=re.S)
    original=echo.prompt(src,'twice')
    if not match:return original
    title,code=match.groups()
    a,b=src.split('[')[0],src.split(']')[1]
    demos=[]
    for j,(_,word,key,_)in enumerate(echo.SAMPLES):
        prefix=title
        if name in ('interleave','sequence') and j%2==0:prefix=word+' '
        if name=='half' and j<4:prefix=word+' '
        if name=='mix' and j%2:prefix=word+' '
        n={'pair':5,'half':6,'all':6,'interleave':6,'sequence':5,'mix':5,'near':7,'contrast':4}[name]
        value=prefix+code[:n]+key[n:]
        if value==part:value=value[:-1]+('w' if value[-1]!='w'else 'h')
        assert value!=part
        v=a+'['+value+']'+b
        demos.extend([v+'\n'+v,value])
    return demos+original[-1:]
def pilot6(batch):
    for method in ['pair','half','all','interleave','sequence','mix','near','contrast']:
        batch('test',method,echo.PROMPT,[[k,*neighbors(v,method)]for k,v in shortlist()])
