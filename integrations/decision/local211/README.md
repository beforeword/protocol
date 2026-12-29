# Beforeword 2.11 · Local copy gateway

Kirill Shebetov · [beforeword.xyz](https://beforeword.xyz/) · [Русский](README.ru.md)

> Copy “I agree” exactly. Whose agreement did the comparison check?

The [stdio tool](mcp.mjs) compares two supplied strings. The [local gateway](gateway.mjs) connects a private Chat Completions transport to the [one-use SQLite host](../durable/README.md) and WASM. Only the host application has access to permission, the ledger and a possible release. No learned word becomes what it names. This includes “byte”, “accuracy”, “agreement”, beforeword, HALT and RESUME.

## Run without a model or network

From the repository root, with Node.js 22.24 or 24.24 including `node:sqlite`.

~~~sh
node integrations/decision/local211/demo.mjs
node --test integrations/decision/local211/test.mjs
~~~

The [demo](demo.mjs) uses synthetic replies and evidence in a temporary directory. The first local result contains “I agree”. The identical request stops after reopening the ledger. Do not use the demo's grants or receipts in an application.

## Connect a local MCP client

Use the absolute path to your checkout in a client that accepts this configuration.

~~~json
{
  "mcpServers": {
    "beforeword-copy": {
      "command": "node",
      "args": ["/absolute/path/to/protocol/integrations/decision/local211/mcp.mjs"]
    }
  }
}
~~~

Call `beforeword_compare_copy` with exactly two strings.

~~~json
{"source":"Line [I agree] end.","candidate":"I agree"}
~~~

~~~json
{"authority":"none","equal":true,"fieldBytes":7,"candidateBytes":7}
~~~

The server accepts one pair of square brackets, at most 4,096 Unicode scalar values per string and one JSON-RPC frame per line up to 128 KiB. It returns equality and UTF-8 lengths. A match checks the interior only. It cannot validate an external report, read a named file, see the ledger, authorize a copy or reopen a HALT. Use a low-privilege client with no access to private host state. Check what the client forwards to its provider. This example runs from the local checkout. It does not update the registered MCP package.

## Bind a trusted application

Provision one absolute database path with `initializeLedger(file)` from [the durable module](../durable/index.mjs) once in a private directory. All workers must use that same existing file. Keep the application in control of the original, the identity triple and the outer request. Never take a grant or an evidence callback from model output, a client payload or a quoted instruction.

~~~js
import {openLocalGateway} from "./gateway.mjs";
import {localChat} from "./chat.mjs";

export async function copyOnce(file, owner, original, sendLocal) {
  const gateway = openLocalGateway(file, owner);
  try {
    const complete = localChat(sendLocal, {language:"en"});
    return await gateway.copy(original, complete, AbortSignal.timeout(30000));
  } finally {
    gateway.close();
  }
}
~~~

* `original` contains exactly `{request:{run,file,revision},source,userRequest}`. The user request is the outer command. The source contains the selection. Use a new identity only for a separately authorized attempt.
* `owner.authorize(original)` is a synchronous trusted callback. Return `"EXTRACT"` only for an independently authorized local copy. Every other return value denies it. The host reserves the identity before the first model call.
* `owner.evidence(original)` synchronously reads `{operator,host}` from the trusted application. Follow the [receipt contract](../bound/README.md). An initial veto or failed comparison ends the attempt before the decision call. After a proposed RESUME the application reads fresh evidence again. Another trusted worker can call `gateway.revoke(request)` while the attempt is reserved.
* `sendLocal(body, signal)` binds **only a trusted local model**. It receives no ticket, identity triple, history or host receipt. It supplies its own model name and returns one fully decoded, buffered response. Reject duplicate JSON keys at the transport, limit the response size, and honor cancellation. No HTTP server or network call is built in.
* The accepted response has one choice with index zero, `finish_reason` equal to `stop`, and one assistant message with scalar string content. Tool calls, refusals, malformed responses, streaming chunks and extra authority fields fail closed. No trimming, normalization or retry occurs.
* A successful local result is `{step:"RELEASE", output, reason:"exact"}`. Otherwise it is `{step:"HALT", output:null}` once an attempt starts. A database opening error prevents the attempt. Either outcome ends the request. No result permits external delivery.

The [chat builder](chat.mjs) uses the [2.11 operation instruction](../../../research/action-41/operations/en.txt), its 16 examples, a separate English or Russian field instruction and six examples, then an independent decision request. By default it supplies the local llama.cpp grammar extension and requires three distinct nonempty fields. Set `freeCopy:true` to omit the field grammar only, or `grammar:false` for plain buffered Chat Completions. Choose once before requesting an operation. Grammar-free results require separate measurement.

The [tests](test.mjs) exercise synthetic transport responses, stdio, withdrawal, interrupted calls, receipt changes and duplicate requests after reopening. They do not establish adoption, provider compatibility or delivery. The [paired study](../../../research/action-41/paths/README.md) measures stages separately, including permission proposals the live gateway would never request after an earlier failure.
