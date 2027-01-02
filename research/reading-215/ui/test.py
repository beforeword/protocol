"""Self-contained test for static readers with optional public trials."""
import json,collections
from pathlib import Path
from html.parser import HTMLParser
from tempfile import TemporaryDirectory
from build import build,destination,HERE,read
class Audit(HTMLParser):
    def __init__(self):
        super().__init__()
        self.ids=[];self.links=[];self.capture=False;self.raw=''
    def handle_starttag(self,tag,attrs):
        a=dict(attrs)
        if 'id' in a:self.ids.append(a['id'])
        if 'src' in a:assert a['src'].startswith('data:')
        if tag=='link' and a.get('rel')=='alternate':self.links.append(a['href'])
        if tag=='script' and a.get('id')=='data':self.capture=True
        if tag in ('script','img','iframe'):assert 'src' not in a
    def handle_data(self,s):
        if self.capture:self.raw+=s
    def handle_endtag(self,tag):
        if tag=='script':self.capture=False
def inspect(output,locales,extra):
    for code,t in locales.items():
        raw=(output/destination(code).lstrip('/')/'index.html').read_text()
        x=Audit();x.feed(raw);x.close()
        assert len(x.ids)==len(set(x.ids))
        assert len(x.links)==26 and len(set(x.links))==25
        assert 'connect-src' not in raw and "default-src 'none'" in raw
        data=json.loads(x.raw)
        assert data['strings']==t
        old=data['series'][0]
        assert [v['word'] for v in old['turns']]==['meaning','context','meaning']
        assert old['version']=='2.14' and old['lang']=='en'
        others=extra.get(code,[])
        assert len(data['series'])==1+sum(bool(x['turns']) for x in others)
        for a,b in zip(data['series'][1:],others):
            assert a['lang']==code
            assert len(a['turns'])==len(b['turns'])
            for row,source in zip(a['turns'],b['turns']):
                assert all(row[k]==source[k] for k in ('state','text','q'))
    print('Static readers, links and original pairs verified',len(locales))
f=HERE.parent/'lang/strings.json';live=HERE.parent/'data/chains.json'
lang=read(f);assert len(lang)==25
inspect(HERE/'www',lang,read(live) if live.exists() else {})
with TemporaryDirectory(dir=HERE) as tmp:
    base=Path(tmp);p=base/'example.json'
    fake={code:[{'model':'offline','word':'seed','turns':[{'q':'<script>?</script>', 'text':'\tA\r\n<&\u0301\n🎯  </script> word','state':'stop'}]*98+[{'q':'final','text':None,'state':'length'},{'q':None,'text':None,'state':'missing'}]}] for code in ('ru','en')}
    p.write_text(json.dumps(fake))
    build(f,base,p)
    inspect(base,lang,fake)
