// Kirill Shebetov · beforeword.xyz · synthetic local host, no model calls.
import assert from "node:assert/strict";
import {mkdtempSync,rmSync} from "node:fs";
import {tmpdir} from "node:os";
import {join} from "node:path";
import {initializeLedger,openProposalCopy} from "./index.mjs";
import {fixture,begin,take,reply} from "./fixture.mjs";

const directory = mkdtempSync(join(tmpdir(),"bw215-demo-"));
try {
  const ledger=join(directory,"ledger.db");
  initializeLedger(ledger);
  const host=openProposalCopy(ledger,()=>15);
  function attempt(d) {
    const ticket=begin(host,d);
    assert.ok(ticket);
    assert.equal(host.operation(ticket,reply("EXTRACT")).step,"DECISION");
    return take(host,ticket,d);
  }
  try {
    const first=fixture("comparison","«We».");
    first.proposal.reply.text="«We»";
    const outcome=attempt(first);
    assert.deepEqual(outcome,{step:"HALT",output:null,reason:"proposal_different"});
    assert.equal(first.proposal.reply.text,"«We»");
    console.log(first.selection);
    console.log(first.proposal.reply.text);
    console.log(JSON.stringify(outcome));

    first.permit.path=first.confirm.path="source";
    assert.equal(begin(host,first),null);

    // Independent new authorization, evidence and identity. No draft is passed.
    const second=fixture("separate-permit","«We».","source");
    const result=attempt(second);
    assert.equal(result.origin,"source");
    assert.equal(result.output,"«We».");
    console.log(JSON.stringify(result));
  } finally {host.close();}
} finally {rmSync(directory,{recursive:true,force:true});}
