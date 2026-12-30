import echo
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
