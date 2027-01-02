// Node implementation of four public draft-00 exercise operations.
// Only UTF-8 JSON Lines on stdin. No imports from the Python fixture builder.
import {createInterface} from 'node:readline';
import {once} from 'node:events';

const header = {
  protocol:'beforeword/1.0', status:'RECORD_ONLY', authority:'NONE',
  finalMeaningAllowed:false, encoding:'UTF-8'
};
const bad = {error:'INVALID_RANGE'};
const index = x => Number.isSafeInteger(x) && x>=0 && !Object.is(x,-0);

function locate(widths) {
  if (typeof widths!=='string'||/[^1-4]/u.test(widths)) return null;
  const byte=[0], utf16=[0];
  for (const digit of widths) {
    byte.push(byte.at(-1)+Number(digit));
    utf16.push(utf16.at(-1)+(digit==='4'?2:1));
  }
  return {byte,utf16};
}

function span(p,i,j) {
  if (!p || !index(i) || !index(j) || i>j || j>=p.byte.length) return bad;
  return {from:i,to:j,byteStart:p.byte[i],byteEnd:p.byte[j],
          utf16Start:p.utf16[i],utf16End:p.utf16[j]};
}
function boundary(p,axis,offset) {
  if (!p || !index(offset) || !['byte','utf16'].includes(axis) || offset>p[axis].at(-1)) return bad;
  const i=p[axis].indexOf(offset);
  return i<0?{error:'NOT_BOUNDARY',offset}:{index:i};
}
function encode(units) {
  let text='';
  for (let i=0;i<units.length;i++) {
    const u=units[i], badUnit={error:'INVALID_UTF16',offset:i};
    if (!index(u)||u>65535||(u>=0xdc00 && u<=0xdfff)) return badUnit;
    if (u>=0xd800 && u<0xdc00) {
      const v=units[i+1];
      if (!index(v)||v<0xdc00||v>0xdfff) return badUnit;
      text+=String.fromCharCode(u,v);
      i++;
    } else text+=String.fromCharCode(u);
  }
  return {hex:Buffer.from(text).toString('hex')};
}
function maps(hex) {
  if (hex.length%2 || /[^a-f0-9]/iu.test(hex)) throw Error('invalid hex');
  const raw=Buffer.from(hex,'hex'), slots=[], cells=[], plain=[];
  const dec=new TextDecoder('utf-8',{fatal:true,ignoreBOM:true});
  let source='',widths='';
  for (let b=0;b<raw.length;) {
    const lead=raw[b], w=lead<128?1:lead<224?2:lead<240?3:4;
    let value;
    try { value=dec.decode(raw.subarray(b,b+w)) }
    catch { return {error:'INVALID_UTF8',offset:b} }
    const id=cells.length;
    const cell={id,byteStart:b,byteEnd:b+w,utf16Start:source.length,utf16End:source.length+value.length};
    cells.push({...cell,value,codePoint:'U+'+value.codePointAt(0).toString(16).toUpperCase().padStart(4,'0')});
    plain.push(cell);
    slots.push({from:id,to:id+1});
    source+=value; widths+=String(w); b+=w;
  }
  const points=locate(widths);
  const expanded=slots.map(({from,to})=>{
    const {byteStart,byteEnd,utf16Start,utf16End}=span(points,from,to);
    return {id:from,byteStart,byteEnd,utf16Start,utf16End};
  });
  return {record:{...header,source,cells,slots}, structure:{...header,cells:plain,slots},
          compact:{...header,widths},expanded:{...header,cells:expanded,slots},
          recovered:Buffer.from(cells.map(x=>x.value).join('')).toString('hex')};
}
function run(r) {
  switch (r.op) {
    case 'map':return maps(r.hex);
    case 'utf16':return encode(r.units);
    case 'span':return span(locate(r.widths),r.from,r.to);
    case 'boundary':return boundary(locate(r.widths),r.axis,r.offset);
    default:throw Error('unsupported operation');
  }
}
for await (const line of createInterface({input:process.stdin,crlfDelay:Infinity})) {
  const r=JSON.parse(line);
  const out=JSON.stringify({id:r.id,result:run(r)})+'\n';
  if (!process.stdout.write(out)) await once(process.stdout,'drain');
}
