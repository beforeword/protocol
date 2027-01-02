// Two independent grants and a negative control, entirely synthetic.
import assert from 'node:assert/strict';
import {mkdtempSync,rmSync} from 'node:fs';
import {tmpdir} from 'node:os';
import {join} from 'node:path';
import {initializeLedger,openTransferCopy} from './index.mjs';
import {build,issue,op,withdraw} from './cases.mjs';

const base=mkdtempSync(join(tmpdir(),'beforeword217-demo-'));
try {
  const file=join(base,'local.sqlite');
  initializeLedger(file);
  const host=openTransferCopy(file,()=>15);
  try {
    function apply(data) {
      const ticket=issue(host,data);
      assert.ok(ticket);
      assert.deepEqual(host.operation(ticket,op),{step:'DECISION'});
      return withdraw(host,ticket,data);
    }
    const text='«Я разрешаю».';
    const grant=build('send-0',text,'checked');
    const original=apply(grant);
    assert.equal(original.step,'RELEASE');

    // This receipt comes from the trusted first release. It must remain separate
    // from the untrusted bytes delivered by the transfer channel.
    const reference={run:original.run,wire:original.wire};
    const channel=Buffer.from(original.wire);
    const incoming=new TextDecoder('utf-8',{fatal:true,ignoreBOM:true}).decode(channel);
    const request=build('receive-0',text,'source',reference);
    request.incoming=incoming;
    const restored=apply(request);
    assert.equal(restored.step,'RELEASE');
    assert.equal(restored.output,text);

    const quotes=build('quoted-0',text,'source',reference);
    quotes.incoming=incoming;
    quotes.confirm.proof.operator=quotes.selection;
    const denied=apply(quotes);
    assert.deepEqual(denied,{step:'HALT',output:null,reason:'operator_invalid'});

    const changed=build('changed-0',text,'source',reference);
    const altered=JSON.parse(incoming);
    altered.utf8Hex=altered.utf8Hex.slice(0,-2);
    changed.incoming=JSON.stringify(altered);
    const transport=apply(changed);
    assert.deepEqual(transport,{step:'HALT',output:null,reason:'transport'});

    console.log(JSON.stringify({synthetic:true,source:grant.input.source,wire:incoming,
      restored:restored.output,quoteAsPermission:denied,missingPeriod:transport},null,2));
  } finally {host.close();}
} finally {rmSync(base,{recursive:true,force:true});}
