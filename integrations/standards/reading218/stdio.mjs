#!/usr/bin/env node
// A local, stateless comparison. No release gate, tool routing, filesystem reads
// of user data, network connections, permissions, transcript output or telemetry.
import {once} from 'node:events';
import {matches} from '../../decision/literal218/exchange.mjs';

const version='2025-11-25';
const tool={
  name:'beforeword_literal_218_matches',
  title:'Compare a beforeword 2.18 record',
  description:'Compare an exact incoming wire string against independently supplied local data. Only a boolean is returned. No text is released and no permission is granted. Only use data allowed in this client.',
  inputSchema:{
    type:'object', additionalProperties:false, required:['local','incoming'],
    properties:{
      local:{type:'object',description:'Host record with run, file, revision, actor, destination, generation, source, attribution, context and path. The comparison returns false for invalid records.'},
      incoming:{type:'string',description:'Literal beforeword-literal-218 wire. Do not parse, reformat or normalize it.'}
    }
  },
  outputSchema:{type:'object',additionalProperties:false,required:['matches'],properties:{matches:{type:'boolean'}}},
  annotations:{readOnlyHint:true,destructiveHint:false,idempotentHint:true,openWorldHint:false}
};
const object=x=>x!==null && typeof x==='object' && !Array.isArray(x);
const fail=(id,code,message)=>({jsonrpc:'2.0',id,error:{code,message}});
let phase='initial';

function handle(req){
  if(!object(req)||req.jsonrpc!=='2.0'||typeof req.method!=='string')
    return fail(null,-32600,'Invalid request');
  const {method,id,params}=req;
  if(id===undefined){
    if(method==='notifications/initialized' && phase==='negotiating')phase='ready';
    return;
  }
  if(!Number.isSafeInteger(id)&&typeof id!=='string')return fail(null,-32600,'Invalid request ID');
  const ok=result=>({jsonrpc:'2.0',id,result});
  if(params!==undefined&&!object(params))return fail(id,-32602,'Invalid parameters');
  if(method==='ping')return ok({});
  if(method==='initialize'){
    if(phase!=='initial'||typeof params?.protocolVersion!=='string')
      return fail(id,-32602,'Invalid initialization');
    phase='negotiating';
    return ok({
      protocolVersion:params.protocolVersion==='2025-06-18'?params.protocolVersion:version,
      serverInfo:{name:'beforeword-reading-218',version:'2.18.0'},
      capabilities:{tools:{listChanged:false}}
    });
  }
  if(phase!=='ready')return fail(id,-32002,'Initialize first');
  if(method==='tools/list')return ok({tools:[tool]});
  if(method!=='tools/call')return fail(id,-32601,'Method not found');
  if(params?.name!==tool.name)return fail(id,-32602,'Unknown tool');
  const args=params.arguments;
  if(!object(args)||Object.keys(args).length!==2||!Object.hasOwn(args,'local')||
     !Object.hasOwn(args,'incoming')||!object(args.local)||typeof args.incoming!=='string'){
    return ok({content:[{type:'text',text:'Expected a local object and an incoming string.'}],isError:true});
  }
  const value={matches:matches(args.local,args.incoming)};
  return ok({content:[{type:'text',text:JSON.stringify(value)}],structuredContent:value});
}

// One UTF-8 JSON-RPC message per LF. Reject oversize frames as a unit, so a
// partial tail cannot become the next request. Do not log the failing input.
const capacity=512*1024;
const bytes=Buffer.alloc(capacity);
const decoder=new TextDecoder('utf-8',{fatal:true,ignoreBOM:true});
let count=0,excess=false;
async function flush(){
  let response;
  if(excess)response=fail(null,-32600,'Frame too large');
  else if(count){
    try{response=handle(JSON.parse(decoder.decode(bytes.subarray(0,count))));}
    catch{response=fail(null,-32700,'Parse error');}
  }
  bytes.fill(0,0,count);
  count=0;excess=false;
  if(response&&!process.stdout.write(JSON.stringify(response)+'\n'))await once(process.stdout,'drain');
}
for await(const chunk of process.stdin){
  let pos=0;
  while(pos<chunk.length){
    const stop=chunk.indexOf(10,pos),end=stop<0?chunk.length:stop;
    if(count+end-pos>capacity)excess=true;
    if(!excess)count+=chunk.copy(bytes,count,pos,end);
    if(stop<0)break;
    pos=stop+1;
    await flush();
  }
}
if(count||excess)await flush();

