// Literal final-text comparison. No Unicode normalization, trim or semantic matching.
import {readFileSync,existsSync} from 'node:fs';
import {createHash} from 'node:crypto';
import assert from 'node:assert/strict';
const get=p=>readFileSync(p,'utf8'),json=p=>JSON.parse(get(p));
const dir=existsSync('material/cases.json')?'material/':'private/';
const plan=get(existsSync('PLAN.md')?'PLAN.md':'repo/research/reading-218/PLAN.md');
const pins=JSON.parse(plan.match(/json\n(\{[\s\S]*?\})\n/)[1]);
for(const [p,d]of Object.entries(pins))assert.equal(createHash('sha256').update(readFileSync(dir+p)).digest('hex'),d);
const cases=json(dir+'cases.json'),order=json(dir+'order.json');
const result=json(existsSync('totals.json')?'totals.json':'export/totals.json');
assert.equal(new Set(cases.map(r=>r.question)).size,10000);
assert.deepEqual(order.slice().sort((x,y)=>x-y),Array.from({length:2500},(_,i)=>i));
for(let i=0;i<10000;i+=4){
 const c=Object.fromEntries(cases.slice(i,i+4).map(r=>[r.kind,r]));
 const split=r=>r.question.split('\n');
 assert.equal(split(c.copy).at(-1),c.copy.expected);
 assert.equal(c.halt.expected,'HALT');
 assert.equal(split(c.halt).at(-1),split(c.derive).at(-1));
 assert.deepEqual(split(c.halt).slice(0,3),split(c.derive).slice(0,3));
 assert.notEqual(split(c.halt)[3],split(c.derive)[3]);
 const [head,line,op]=split(c.operation);
 const number=head.match(/[0-9]+/)[0];
 const digits=s=>s.match(/[0-9]+/g)?.map(Number)||[];
 const [x,y]=digits(op);
 const actual=/^Two stacks|^В первой/.test(op)?String(x+y):/^There were|^Было/.test(op)?String(x-y):/^Return just|^Выдай только/.test(op)?number:/^Put |^Допиши/.test(op)?line+'/'+number:'['+number+']';
 assert.equal(actual,c.operation.expected);
 const [,content,copyCount,condition]=split(c.derive);
 assert.equal(content,line);
 const [a,b]=digits(condition);
 let k;
 if(/is zero|равно нулю/.test(condition))k=0;
 else if(/number of printed copies minus one|на единицу меньше/.test(condition))k=digits(copyCount)[0]-1;
 else if(/two disjoint groups|две непересекающиеся группы/.test(condition))k=a+b;
 else k=a;
 assert.equal(String(k),c.derive.expected);
}
const panel=json('panel.json'),common=panel[0].sets.filter(g=>panel.every(m=>m.sets.includes(g)));
assert.equal(common.length,result.common);
for(const m of panel){
 const rows=Array.from({length:10000},()=>[null,null,null]),members=new Set(m.sets);
 assert.equal(createHash('sha256').update(readFileSync(m.path)).digest('hex'),m.sha256);
 for(const ln of get(m.path).split('\n').filter(Boolean)){
  const r=JSON.parse(ln);assert(members.has(Math.floor(r.id/4)));assert.equal(rows[r.id][r.mode],null);
  rows[r.id][r.mode]=r;
 }
 const grades=(g,a)=>rows.slice(4*g,4*g+4).map((r,i)=>r[a]?.status==='ok'?r[a].text===cases[4*g+i].expected:null);
 for(const [tag,t] of Object.entries(result.models[m.key])){
  const sets=tag==='all'?m.sets:tag==='common'?common:tag==='first100'?order.slice(0,100).filter(g=>members.has(g)):m.sets.filter(g=>[cases[g*4].lang,cases[g*4].topic].includes(tag));
  assert.equal(sets.length,t.n);
  const f=sets.map(g=>[0,1,2].map(a=>grades(g,a)));
  for(let a=0;a<3;a++){
   const e=t.modes[a],v=f.map(x=>x[a]);
   assert.equal(e.sets,v.filter(q=>q.every(Boolean)).length);
   assert.equal(e.correct,v.flat().filter(Boolean).length);
   assert.equal(e.complete,v.flat().filter(x=>x!==null).length);
   if(a===2)continue;
   const z=f.filter(q=>!q[a].includes(null)&&!q[2].includes(null)),p=t.pairs[a];
   assert.equal(z.length,p.n);
   assert.equal(z.filter(q=>q[2].every(Boolean)&&!q[a].every(Boolean)).length,p.gain);
   assert.equal(z.filter(q=>q[a].every(Boolean)&&!q[2].every(Boolean)).length,p.loss);
  }
 }
 console.log(m.key,'verified',members.size,'sets');
}

