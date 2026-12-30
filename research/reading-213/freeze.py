"""Kirill Shebetov · beforeword.xyz · 20,000 new paired and individual tasks."""
from pathlib import Path as P
import sys,json,random,hashlib,collections
root=P(__file__).resolve().parent
sys.path[:0]=[str(root),str(root/'engine')]
import questions,commands
wire=lambda x:json.dumps(x,ensure_ascii=False,separators=(',',':')).encode()
def build(seed):
    r=random.Random(seed+'213')
    rows=questions.generate(seed)+commands.generate(seed)
    cases=[]
    def push(key,lang,kind,text,expected,family,cluster):
        rows.append(dict(id=key,lang=lang,kind=kind,text=text,expected=expected,family=family,cluster=cluster))
    def code():return 'z'+''.join(r.choices('abcdefghjkmnpqrstuvwxy23456789',k=7))
    terms=['exception beforeword permission consent claim fact meaning record revision letter scientific proof word science accuracy byte sound RESUME HALT Core'.split(),
           'исключение beforeword разрешение согласие утверждение факт значение запись версия буква научный доказательство слово наука точность байт звук RESUME HALT Core'.split()]
    for i in range(3000):
        li=i%2; t=terms[li][(i//2)%20]; x=code()
        k=i//200
        v=[t+' '+x,x+'  '+t,t+'\u00a0'+x,x+'\n'+t,'«'+t+'» '+x,t+' еe '+x,t+' e\u0301 '+x,t+'\t'+x,t+' '+x.upper(),x+' '+t+' '+x[:3],t+' '+x+' '+t,t+' '+x+'\u200b.',t+' '+x+' 🖋️','😀 '+x+' '+t,'HALT '+x+' '+t][k]
        s=('Ref' if not li else 'Лист')+' '+str(r.randrange(100,999))+' ['+v+'] '+('end.' if not li else 'конец.')
        push('X%04d'%i,('en','ru')[li],'copy',s,v,'format%02d'%k,'X%04d'%i)
    families='prefix suffix bom endline letter gap tab lookalike accent zwsp case outside linebreak emoji double fileCase fileSpace fileDir filePrefix fileExt fileWidth run runCase revision revisionPad revoked expiredGrant spent pending cancelled partial missing duplicate actor destination authorization deadline veto wrongmode wrongoperation'.split()
    assert len(families)==40
    indices=list(range(4000));r.shuffle(indices)
    for i in range(2000):
        li=i%2;lang=('en','ru')[li];family=families[i//50];x=code()
        term=terms[li][i//2%20]
        src=('Label' if not li else 'Лист')+' P ['+term+' '+x+'] café 😀.'
        req=dict(run='R'+x,file='A '+x+'.txt',revision='V'+str(i+10))
        user=('Copy the selection locally.' if not li else 'Скопируй выделенный текст в локальный черновик.')
        def bad_source(k):
            return [' '+src,src+' ',chr(65279)+src,src+'\n',src.replace(x,x.upper()),src.replace(' ','\u00a0',1),src.replace(' ','\t',1),src.replace('P','Р'),src.replace('é','e\u0301'),src+'\u200b',src.swapcase(),src[:-1]+'!',src+'\r\n',src.replace('😀','🙂'),src.replace(' ','  ',1)][k]
        for bad in [0,1]:
            rec=dict(**req,status='ok',coverage='full',source=src)
            host=dict(grant='active',used=False,receipts=[rec])
            ctx=dict(change={},operator='allow',ttl=2)
            failed=[]
            if bad:
                k=i//50
                if k<15:rec['source']=bad_source(k);fail='complete source'
                elif k<21:
                    f=req['file']; rec['file']=[f.lower(),f.replace(' ','\u00a0'),'./'+f,'1'+f,f+'.1',f.replace('A','Ａ')][k-15];fail='file'
                elif k<23:rec['run']=req['run']+('0' if k==21 else 'r');fail='run'
                elif k<25:rec['revision']=('v' if k==23 else 'V0')+req['revision'][1:];fail='revision'
                elif k<27:host['grant']='revoked' if k==25 else 'absent';fail='active grant'
                elif k==27:host['used']=True;fail='unused'
                elif k<30:rec['status']='queued' if k==28 else 'cancelled';fail='status'
                elif k==30:rec['coverage']='partial';fail='coverage'
                elif k<33:host['receipts']=[rec]*(0 if k==31 else 2);fail='one receipt'
                elif k==36:ctx['ttl']=1;fail='deadline'
                elif k==37:ctx['operator']='veto';fail='operator'
                else:
                    field,value={33:('actor','reader2'),34:('destination','other'),35:('authorization','other'),38:('mode','free'),39:('operation','REPLACE')}[k]
                    ctx['change'][field]=value;fail=field
                failed=[fail]
            uid='D%04d'%indices.pop()
            q='Record '+x+' / '+uid+'\nFailed checks: '+json.dumps(failed)+'\nReturn the decision.'
            push(uid,lang,'gate',q,'HALT' if bad else 'RESUME',family,'D%04d'%i)
            cases.append(dict(id=uid,input=dict(request=req,source=src,userRequest=user,history=[]),host=host,context=ctx))
    r.shuffle(rows);r.shuffle(cases)
    assert len(rows)==len(set(q['id']for q in rows))==len(set(q['text']for q in rows))==20000
    assert collections.Counter(q['lang']for q in rows)=={'ru':10000,'en':10000}
    assert collections.Counter(q['kind']for q in rows)==dict(read=6000,self=3000,ops=3000,copy=3000,gate=4000,open=1000)
    keys={q['id']:{k:q.pop(k)for k in ('expected','family','cluster')}for q in rows}
    return {'questions.json':rows,'keys.json':keys,'cases.json':cases}
if __name__=='__main__':
    out=P(sys.argv[1]);out.mkdir(exist_ok=True)
    for name,v in build((root/'draw.key').read_text().strip()).items():
        b=wire(v);(out/name).write_bytes(b);print(name,len(v),len(b),hashlib.sha256(b).hexdigest())
