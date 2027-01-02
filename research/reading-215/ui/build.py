"""Offline static reader. All data comes from checked public exports."""
import html,json,re,argparse
from pathlib import Path
from urllib.parse import urljoin

HERE=Path(__file__).resolve().parent
def read(p): return json.loads(p.read_bytes())
def destination(code):
    return ('/' if code=='en' else '/'+code+'/')+'benchmark/reader/'
def render_series(data,version,lang):
    out=[]
    word=data['word']
    for turn in data['turns']:
        q=turn['q'];state=turn['state'];s=turn['text']
        assert q is None or isinstance(q,str)
        assert state in ('stop','length','error','missing','withheld')
        assert (isinstance(s,str) and isinstance(q,str)) if state=='stop' else s is None
        out.append({'q':q,'text':s,'state':state,'word':word or ''})
        spans=re.findall(r'[^\W\d_]+',s or '')
        word=turn.get('next') or (spans[-1] if spans else None)
    assert len(out)>0 and isinstance(data['model'],str)
    return {'model':data['model'],'word':data['word'],'turns':out,'version':version,'lang':lang}
def build(languages,output,extra):
    locale=read(languages)
    assert len(locale)==25
    series=read(extra) if extra and extra.exists() else {}
    src=(HERE/'page.html').read_text()
    assets=read(HERE/'assets.json')
    values={k:assets[k] for k in ('brand','font','icon')}
    values['js']=(HERE/'reader.js').read_text()
    values['style']=(HERE/'style.css').read_text()
    esc=lambda s:html.escape(s,quote=True)
    url=lambda code:urljoin('https://beforeword.xyz',destination(code))
    values['alternates']='\n'.join([f'<link rel="alternate" hreflang="{v["tag"]}" href="{url(k)}">' for k,v in locale.items()]+[f'<link rel="alternate" hreflang="x-default" href="{url("en")}">'])
    seed=render_series(assets['sample'],'2.14','en')
    for code,t in locale.items():
        assert re.fullmatch('[a-z-]{2,12}',code)
        assert t['prompt'].count('{word}')==1 and t['seed'] in t['question']
        assert t['dir'] in ('ltr','rtl')
        links=[]
        for key,s in locale.items():
            a=' aria-current="page"' if key==code else ''
            links.append(f'<a href="{destination(key)}" lang="{s["tag"]}" dir="{s["dir"]}" hreflang="{s["tag"]}"{a}>{esc(s["name"])}</a>')
        trials=[seed]+[render_series(line,'2.15',code) for line in series.get(code,[]) if line.get('turns')]
        payload=json.dumps({'strings':t,'series':trials},ensure_ascii=False,separators=(',',':')).replace('&',r'\u0026').replace('<',r'\u003c').replace('>',r'\u003e')
        config={k:esc(v) for k,v in t.items()}
        abbr={'pt-pt':'PT','pt-br':'BR','zh-hans':'简','zh-hant':'繁'}.get(code,code.upper())
        config.update(values,abbr=abbr,languages='\n'.join(links),canonical=url(code),results=('/ru/' if code=='ru' else '/')+'benchmark/215/',payload=payload)
        page=re.sub(r'@@([\w]+)@@',lambda m:config[m.group(1)],src)
        assert not re.search(r'@@[a-zA-Z]+@@',page)
        f=output/destination(code).lstrip('/')/'index.html'
        f.parent.mkdir(exist_ok=True,parents=True);f.write_bytes(page.encode())
        if code in ('en','ru'):print(code,len(page.encode()),len(trials),'series',sum(len(x['turns']) for x in trials),'slots')
    print(len(locale),'reader pages')
if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--lang',type=Path,default=HERE.parent/'lang/strings.json')
    p.add_argument('--series',type=Path,default=HERE.parent/'data/chains.json')
    p.add_argument('--out',type=Path,default=HERE/'www')
    a=p.parse_args()
    build(a.lang,a.out,a.series)
