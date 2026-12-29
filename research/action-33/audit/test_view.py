"""Synthetic changes, public archives and offline DOM tests. Node with jsdom 26."""
from pathlib import Path
import json
import subprocess
import sys
import tempfile
import unittest

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
import view

DOM_SETUP=r"""
const assert=require('node:assert/strict');
const {JSDOM,VirtualConsole}=require('jsdom');
const fs=require('node:fs');
const errors=[];
const vc=new VirtualConsole();
vc.on('jsdomError',e=>errors.push(e.message));
const doc=new JSDOM(fs.readFileSync(process.argv[1],"utf8"),{
  runScripts:"dangerously",virtualConsole:vc,
  beforeParse(window) {
    window.fetch=()=>{throw Error("Unexpected network call")};
    window.XMLHttpRequest=class {constructor(){throw Error("Unexpected network call")}};
  }
});
const d=doc.window.document, $=id=>d.getElementById(id);
const select=(id,v)=>{$(id).value=v;$(id).dispatchEvent(new doc.window.Event("change"))};
const tab=k=>{
  $("tab-"+k).click();
  assert.equal($("results").getAttribute("aria-labelledby"),"tab-"+k);
  assert.equal(d.querySelector('[role="tab"][aria-selected="true"]').value,k);
  assert.equal(d.querySelectorAll('[role="tab"][aria-selected="true"]').length,1);
};
const count=n=>assert.equal(Number($("position").textContent.split(" ").at(-1)),n);
assert.deepEqual(errors,[]);
assert.equal(d.querySelectorAll("img,iframe,object,script[src],link").length,0);
assert.equal(d.querySelectorAll("script").length,2);
assert.equal(doc.window.unexpected,undefined);
assert.equal(d.documentElement.lang,process.argv[2]);
assert.ok(d.querySelector("meta[name=viewport]"));
assert.ok(d.querySelector("meta[http-equiv]").content.includes("connect-src 'none'"));
count(211);
assert.equal(d.querySelector('[role="tab"][aria-selected="true"]').value,"combined");
assert.equal(d.querySelectorAll('[role="tab"]').length,5);
assert.equal($("scope").value,"original");
assert.ok(d.body.textContent.includes("[]"));
assert.equal($("case").querySelectorAll(".status").length,5);
assert.equal($("case").querySelectorAll(".status.active").length,1);
assert.equal($("prev").disabled,true);
"""
ZERO=DOM_SETUP+r"""
assert.equal($("case").querySelectorAll(".status.active.good").length,1);
for(const scope of ["lost","new","still"]){
  select("scope",scope);count(0);
  assert.ok($("case").hidden&&!$("empty").hidden&&$("next").disabled&&$("prev").disabled);
}
select("scope","fixed");count(211);
tab("fields");count(208);
tab("combined");count(211);
select("scope","original");count(211);
assert.deepEqual(errors,[]);
doc.window.close();
"""

DOM=DOM_SETUP+r"""
assert.ok($("case").querySelectorAll("mark").length>0);
assert.match($("case").textContent,/U\+0301/);
$("unicode").click();
assert.match($("case").textContent,/U\+1F680/);
$("unicode").click();
const first=$("case").textContent;
$("next").click();assert.notEqual($("case").textContent,first);
$("prev").click();assert.equal($("case").textContent,first);
select("cause","exact");count(207);
select("cause","halt");count(2);
select("cause","operation");count(1);
select("cause","invalid");count(1);
select("cause","");
select("scope","lost");count(7);
select("scope","new");count(3);
assert.equal($("case").querySelectorAll(".flag").length,1);
select("scope","fixed");count(207);
select("scope","still");count(4);
select("scope","original");count(211);
tab("fields");
select("cause","exact");count(208);
select("cause","halt");count(1);
select("cause","operation");count(1);
select("cause","invalid");count(1);
select("cause","");
select("scope","lost");count(5);
select("scope","new");count(2);
assert.equal($("case").querySelectorAll(".flag").length,1);
select("scope","fixed");count(208);
select("scope","still");count(3);
select("scope","original");count(211);
$("tab-fields").dispatchEvent(new doc.window.KeyboardEvent("keydown",{key:"ArrowRight"}));
assert.equal($("results").getAttribute("aria-labelledby"),"tab-operation");count(211);
$("tab-operation").dispatchEvent(new doc.window.KeyboardEvent("keydown",{key:"Home"}));
assert.equal($("results").getAttribute("aria-labelledby"),"tab-combined");count(211);
tab("previous");
for(const [reason,n] of [["halt",148],["draft",60],["invalid",3]]){select("cause",reason);count(n)}
$("reset").click();
for (const [i,n] of [8,20,27,156].entries()){select("model",String(i));count(n)}
$("reset").click();
tab("literal");count(211);select("scope","lost");count(77);
select("scope","new");count(6);
assert.equal($("case").querySelectorAll(".flag").length,2);
select("scope","fixed");count(140);
tab("operation");count(191);
select("scope","still");count(20);
select("scope","any");count(222);
select("scope","new");select("cause","operation");count(6);
$("query").value="missing";$("query").dispatchEvent(new doc.window.Event("input"));
count(0);assert.ok($("case").hidden&&$("next").disabled&&$("prev").disabled);
$("reset").click();count(211);
$("query").value="S0191";$("query").dispatchEvent(new doc.window.Event("input"));
assert.ok($("case").textContent.includes("S0191"));
assert.deepEqual(errors,[]);
doc.window.close();
"""


class Viewer(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.temp=tempfile.TemporaryDirectory()
        cls.folder=Path(cls.temp.name)
        cls.file=cls.folder/"changes.json"
        _,cases=view.archive()
        old=[dict(model=m,id=k,previous=c["previous"],literal="exact",operation="exact",fields="exact",combined="exact")
             for (m,k),c in cases.items() if c["previous"]!="exact"]
        for i,r in enumerate(old):
            if i%3==0:
                r["literal"]="draft"
            if i%11==0:
                r["operation"]="halt"
        for i,cause in enumerate(("halt","operation","invalid")):
            old[i]["fields"]=cause
        for i,cause in enumerate(("operation","halt","invalid","halt"),3):
            old[i]["combined"]=cause
        new=[dict(model=m,id=k,previous="exact",literal="halt",operation="operation",fields="exact",combined="exact")
             for (m,k),c in cases.items() if c["previous"]=="exact"][:11]
        for row in new[6:8]:
            row.update(literal="exact",operation="exact",fields="operation")
        for row,cause in zip(new[8:],("operation","halt","invalid")):
            row.update(literal="exact",operation="exact",combined=cause)
        cls.changes=old+new
        cls.file.write_text(json.dumps(cls.changes),encoding="utf8")

    @classmethod
    def tearDownClass(cls):
        cls.temp.cleanup()

    def test_cli(self):
        cmd=[sys.executable,"-IB",HERE/"view.py",self.file,self.folder]
        subprocess.run(cmd,check=True)
        doc=view.data(self.file)
        self.assertEqual(len(doc["rows"]),222)
        for lang in ["en","ru"]:
            self.assertEqual((self.folder/(lang+".html")).read_bytes(),view.render(doc,lang))

    def test_reject_nonpublic_or_extra_material(self):
        file=self.folder/"bad.json"
        for variant in [[{k:v for k,v in r.items() if k!="fields"} for r in self.changes],
                        [{k:v for k,v in r.items() if k!="combined"} for r in self.changes],
                        [*self.changes[:-1],dict(self.changes[-1],combined="exact")],self.changes[1:],self.changes+[self.changes[0]],
                        *[[dict(self.changes[0],**diff),*self.changes[1:]] for diff in (
                            dict(combined="draft"),dict(combined=None),dict(model="unknown"),dict(id="other"),dict(previous="exact"),
                            dict(literal="operation"),dict(operation="draft"),dict(fields="draft"),dict(fields=None),dict(text="ignored"))]]:
            file.write_text(json.dumps(variant),encoding="utf8")
            with self.assertRaises(ValueError):
                view.data(file)

    def test_no_losses_in_fields(self):
        changes=[dict(r,fields="exact") for r in self.changes[:217]]
        f=self.folder/"clean.json"
        f.write_text(json.dumps(changes),encoding="utf8")
        doc=view.data(f)
        self.assertEqual(len(doc["rows"]),217)
        self.assertIn(b"211/211 now pass",view.render(doc,"en"))
        self.assertIn("Теперь прошли 211/211".encode(),view.render(doc,"ru"))

    def test_no_combined_losses(self):
        changes=[dict(r,combined="exact") for r in self.changes[:219]]
        f=self.folder/"all-pass.json"
        f.write_text(json.dumps(changes),encoding="utf8")
        doc=view.data(f)
        self.assertEqual(len(doc["rows"]),219)
        for lang,summary in [("en","211/211 now pass · 0 remain · 0 new"),
                             ("ru","Теперь прошли 211/211 · осталось 0 · новых 0")]:
            page=view.render(doc,lang)
            self.assertIn(summary.encode(),page)
            path=self.folder/("all-pass-"+lang+".html")
            path.write_bytes(page)
            subprocess.run(["node","--input-type=commonjs","-e",ZERO,path,lang],check=True,timeout=30)

    def test_dom(self):
        document=view.data(self.file)
        row=next(r for r in document["rows"] if r["previous"]!="exact")
        row["source"]='🚀</script><script>window.unexpected=true</script><img src=x>\u2028\u2029'
        row["target"]="🚀e\u0301"
        row["draft"]="🚀e"
        row["diff"]=[("equal",0,2,0,2),("delete",2,3,2,2)]
        for lang in ("en","ru"):
            path=self.folder/("unsafe-"+lang+".html")
            page=view.render(document,lang)
            self.assertNotIn(b"<img src=x>",page)
            path.write_bytes(page)
            subprocess.run(["node","--input-type=commonjs","-e",DOM+"\n",path,lang],check=True,timeout=30)


if __name__=="__main__":
    unittest.main()
