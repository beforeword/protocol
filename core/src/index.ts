// beforeword · Kirill Shebetov · beforeword.xyz · MIT
// Wave 65. Immutable transformations addressed in the original scalar space.
import {beforeword, fromString, rangeOf, restore, RecordError} from "./record.js";
import type {RecordMap, Slot, Span} from "./record.js";
export * from "./record.js";

export const TRANSFORM = "beforeword/transform/1.0" as const;
export const PLACEHOLDER = "[ ___ ]" as const;
const freeze = Object.freeze;
const header = freeze({
  protocol:TRANSFORM, status:"RECORD_ONLY", authority:"NONE",
  finalMeaningAllowed:false, encoding:"UTF-8"
} as const);

type Header = typeof header;
export type Edit = (Slot & { readonly kind:"hide" | "slot" }) |
  (Slot & { readonly kind:"insert" | "replace"; readonly value:string });
export interface Operation {
  readonly remove: readonly Slot[];
  readonly add: readonly Edit[];
}
export interface Segment {
  readonly kind: "keep" | Edit["kind"];
  readonly source: Span;
  readonly view: Span;
}
export interface Projection extends Header {
  readonly text:string;
  readonly spans:readonly Segment[];
}
export type TransformCode = "INVALID_EDIT" | "OVERLAP" | "MISSING_EDIT" | "INVALID_SESSION";
export class TransformError extends Error {
  readonly code: TransformCode;
  constructor(code:TransformCode) {
    super(code);
    this.code=code;
    this.name="TransformError";
  }
}
function fail(code:TransformCode): never {throw new TransformError(code);}
function index(x:unknown,max:number):x is number {
  return typeof x==="number" && Number.isSafeInteger(x) && x>=0 && !Object.is(x,-0) && x<=max;
}
function shape(obj:unknown,...keys:string[]):boolean {
  if (!obj || typeof obj!=="object" || Array.isArray(obj) || Reflect.ownKeys(obj).length!==keys.length) return false;
  return keys.every(key=>{
    const d=Object.getOwnPropertyDescriptor(obj,key);
    return !!d?.enumerable && Object.hasOwn(d,"value");
  });
}
function list(obj:unknown):boolean {
  if (!Array.isArray(obj) || Reflect.ownKeys(obj).length!==obj.length+1) return false;
  for (let i=0;i<obj.length;i++) {
    const d=Object.getOwnPropertyDescriptor(obj,i);
    if (!d?.enumerable || !(Object.hasOwn(d,"value"))) return false;
  }
  return true;
}

interface Delta {
  readonly removed: readonly Edit[];
  readonly added: readonly Edit[];
}
interface Link {
  readonly change:Delta;
  readonly next:Link|null;
  readonly depth:number;
}
const link=(change:Delta,next:Link|null):Link=>freeze({change,next,depth:(next?.depth??0)+1});

export interface Session extends Header {
  readonly record:RecordMap;
  readonly edits:readonly Edit[];
  readonly past:Link|null;
  readonly future:Link|null;
  readonly undoCount:number;
  readonly redoCount:number;
}
function state(record:RecordMap, edits:readonly Edit[]=[],past:Link|null=null,future:Link|null=null):Session {
  return freeze({...header,record,edits:freeze(edits),past,future,undoCount:past?.depth??0,redoCount:future?.depth??0});
}
export const openBytes=(input:Uint8Array):Session=>state(beforeword(input));
export const openText=(input:string):Session=>state(fromString(input));
export const originalBytes=(session:Session):Uint8Array=>restore(session.record);

function position(x:Slot,n:number):void {
  if (!index(x.from,n) || !index(x.to,n) || x.from>x.to) throw new RecordError("INVALID_RANGE");
}
function target(x:Slot,n:number):Slot {
  if (!shape(x,"from","to")) fail("INVALID_EDIT");
  position(x,n);
  return freeze({from:x.from,to:x.to});
}
function edit(x:Edit,n:number):Edit {
  const literal=shape(x,"kind","from","to","value");
  if (!literal && !shape(x,"kind","from","to")) fail("INVALID_EDIT");
  position(x,n);
  const {kind,from,to}=x;
  if (kind==="hide" || kind==="slot") {
    if (literal || from===to) fail("INVALID_EDIT");
    return freeze({kind,from,to});
  }
  if ((kind!=="insert" && kind!=="replace") || !literal || (kind==="insert")!==(from===to) ||
      !("value" in x) || typeof x.value!=="string" || !x.value.length) fail("INVALID_EDIT");
  measure(x.value);
  return freeze({kind,from,to,value:x.value});
}
const compare=(a:Slot,b:Slot)=>a.from-b.from || a.to-b.to;
const key=({from,to}:Slot):Slot=>({from,to});

// Empty intervals sort before ranges at the same position. There can be at most
// one insertion at a boundary. No action consumes an inferred part of another.
function changePlan(active:readonly Edit[],remove:readonly Slot[],add:readonly Edit[]) {
  const removed:Edit[]=[], next:Edit[]=[];
  let r=0;
  for (const e of active) {
    if (r<remove.length && compare(e,remove[r])===0) {removed.push(e);r++;}
    else next.push(e);
  }
  if (r!==remove.length) fail("MISSING_EDIT");
  for (const e of add) next.push(e);
  next.sort(compare);
  for (let i=1;i<next.length;i++) {
    const a=next[i-1], b=next[i];
    if (b.from<a.to || compare(a,b)===0) fail("OVERLAP");
  }
  return {removed:freeze(removed),next:freeze(next)};
}

/** Remove exact existing ranges, then add new original-relative edits atomically. */
export function commit(s:Session,op:Operation):Session {
  if (!shape(op,"remove","add") || !list(op.remove) || !list(op.add) ||
      !(op.remove.length || op.add.length)) fail("INVALID_EDIT");
  const n=s.record.cells.length;
  const remove:Slot[]=[], incoming:Edit[]=[];
  for (let i=0;i<op.remove.length;i++) remove.push(target(op.remove[i],n));
  for (let i=0;i<op.add.length;i++) incoming.push(edit(op.add[i],n));
  remove.sort(compare);
  const added=freeze(incoming.sort(compare));
  const {removed,next}=changePlan(s.edits,remove,added);
  return state(s.record,next,link(freeze({removed,added}),s.past));
}
export const apply=(s:Session,...edits:Edit[]):Session=>commit(s,{remove:[],add:edits});
export const revert=(s:Session,from:number,to:number):Session=>commit(s,{remove:[{from,to}],add:[]});
export function reset(s:Session):Session {
  return s.edits.length?commit(s,{remove:s.edits.map(key),add:[]}):s;
}
export function undo(s:Session):Session {
  if (!s.past) return s;
  const {change,next}=s.past;
  return state(s.record,changePlan(s.edits,change.added,change.removed).next,next,link(change,s.future));
}
export function redo(s:Session):Session {
  if (!s.future) return s;
  const {change,next}=s.future;
  return state(s.record,changePlan(s.edits,change.removed,change.added).next,link(change,s.past),next);
}

// No Unicode property tables, case conversion, grapheme rules or word breaks.
function measure(text:string) {
  let count=0,bytes=0;
  for (let i=0;i<text.length;) {
    const cp=text.codePointAt(i)!;
    if (cp>=0xd800 && cp<=0xdfff) throw new RecordError("INVALID_UTF16",i);
    count++;
    bytes+=cp<128?1:cp<2048?2:cp<65536?3:4;
    i+=cp<65536?1:2;
  }
  return {count,bytes};
}

export function project(s:Session):Projection {
  const spans:Segment[]=[],parts:string[]=[];
  let cur=0,at=0,b=0,u=0;
  function emit(kind:Segment["kind"],end:number,value?:string) {
    const source=rangeOf(s.record,cur,end);
    const text=value??s.record.source.slice(source.utf16Start,source.utf16End);
    const size=kind==="keep"?{count:end-cur,bytes:source.byteEnd-source.byteStart}:measure(text);
    const view=freeze({from:at,to:at+size.count,byteStart:b,byteEnd:b+size.bytes,
      utf16Start:u,utf16End:u+text.length});
    parts.push(text);
    spans.push(freeze({kind,source,view}));
    cur=end;at=view.to;b=view.byteEnd;u=view.utf16End;
  }
  for (const e of s.edits) {
    if (cur<e.from) emit("keep",e.from);
    emit(e.kind,e.to,e.kind==="insert" || e.kind==="replace"?e.value:e.kind==="slot"?PLACEHOLDER:"");
  }
  if (cur<s.record.cells.length) emit("keep",s.record.cells.length);
  return freeze({...header,text:parts.join(""),spans:freeze(spans)});
}

export interface Boundary {
  readonly min:number;
  readonly max:number;
  readonly exact:boolean;
}
/** Map a scalar boundary. Ambiguous collapsed, inserted or rewritten regions
 * return an inclusive envelope, never a guessed alignment. */
export function mapBoundary(p:Projection,axis:"source"|"view",offset:number):Boundary {
  const spans=p.spans;
  if ((axis!=="source" && axis!=="view") || !index(offset,spans.at(-1)?.[axis].to??0))
    throw new RecordError("INVALID_RANGE");
  if (!spans.length) return freeze({min:0,max:0,exact:true});
  let lo=0,hi=spans.length;
  while (lo<hi) {
    const mid=lo+Math.floor((hi-lo)/2);
    if (spans[mid][axis].to<offset) lo=mid+1;
    else hi=mid;
  }
  let min=Infinity,max=-Infinity;
  for (let i=lo;i<spans.length;i++) {
    const seg=spans[i],a=seg[axis],z=axis==="source"?seg.view:seg.source;
    if (a.from>offset) break;
    let l=z.from,h=z.to;
    if (seg.kind==="keep") l=h=z.from+(offset-a.from);
    else if (a.from!==a.to) {
      if (offset===a.from) h=l;
      else if (offset===a.to) l=h;
    }
    min=Math.min(min,l);max=Math.max(max,h);
  }
  return freeze({min,max,exact:min===max});
}

/** Private recovery file. It contains the original input and all retained edits. */
export function serialize(s:Session):string {
  const steps:Operation[]=[];
  const pack=(d:Delta):Operation=>({remove:d.removed.map(key),add:d.added});
  for (let x=s.past;x;x=x.next) steps.push(pack(x.change));
  steps.reverse();
  for (let x=s.future;x;x=x.next) steps.push(pack(x.change));
  return JSON.stringify({...header,source:s.record.source,steps,cursor:s.undoCount});
}
export function deserialize(json:string):Session {
  if (typeof json!=="string") fail("INVALID_SESSION");
  try {
    const x=JSON.parse(json);
    if (!shape(x,...Object.keys(header),"source","steps","cursor") ||
        !Object.entries(header).every(([k,v])=>x[k]===v) ||
        !Array.isArray(x.steps) || !index(x.cursor,x.steps.length)) fail("INVALID_SESSION");
    let s=openText(x.source);
    for (const op of x.steps) s=commit(s,op);
    while (s.undoCount>x.cursor) s=undo(s);
    return s;
  } catch (err) {
    if (err instanceof TransformError || err instanceof RecordError || err instanceof SyntaxError)
      fail("INVALID_SESSION");
    throw err;
  }
}
