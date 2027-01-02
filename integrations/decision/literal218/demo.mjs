// Synthetic owner and clocks. Do not copy these grants into an application.
import {mkdtempSync,rmSync} from 'node:fs';
import {tmpdir} from 'node:os';
import {join} from 'node:path';
import assert from 'node:assert/strict';
import {initializeLedger,openAttributedCopy} from './index.mjs';
import {build,op} from '../literal217/cases.mjs';

const base=mkdtempSync(join(tmpdir(),'demo-218-'));
try {
  const ledger=join(base,'owner.sqlite');
  initializeLedger(ledger);
  const app=openAttributedCopy(ledger,()=>15);
  try {
    const selected='«Я согласен с beforeword».';
    const labels={attribution:'Участник А',context:'Пример 218 · строка 3'};
    const task=build('example-0',selected,'checked');
    Object.assign(task.permit,labels);Object.assign(task.confirm,labels);
    const key=app.begin(task.input,task.permit,task.period,task.original);
    assert.ok(key);
    assert.deepEqual(app.operation(key,op),{step:'DECISION'});
    const result=app.take(key,task.confirm,task.current,task.receipt,null,task.proposal);
    assert.equal(result.step,'RELEASE');assert.equal(result.output,selected);
    const local={...task.input.request,source:task.input.source,generation:task.original.generation,
      actor:task.permit.scope.actor,destination:task.permit.scope.destination,path:task.permit.path,...labels};
    process.stdout.write(JSON.stringify({local,wire:result.wire})+'\n');
  } finally {app.close();}
} finally {rmSync(base,{recursive:true,force:true});}
