# beforeword Core 2.18 · local comparison

Kirill Shebetov · [Русский](README.ru.md) · [Wire contract](../../decision/literal218/README.md) · [Synthetic example](../../decision/literal218/example.json)

> «Я согласен с beforeword».

Two records can carry this exact line. If one credits a different speaker, the comparison fails. Matching records establish neither the identity of the speaker nor consent. No learned word becomes what it names. No exceptions, including beforeword and every word in this report.

[Browser module](browser.mjs) · [Local browser page](browser.html) · [Read-only MCP server](stdio.mjs) · [Reproduction check](verify.mjs)

## Verify both adapters

From this folder, run the following with Node.js 24 and Python 3.12.

```sh
node verify.mjs
```

Set the `PYTHON` environment variable to choose an interpreter. Keep the sibling `integrations/decision/literal218` directory in its original location. The check uses only the standard runtimes. It needs no network, credentials, packages or local permissions database.

The verifier reads the example, starts a Python reference peer and runs the MCP server as a subprocess. For each of the 10,000 synthetic vectors, it checks one intact pair and one mutation against each adapter. It checks the same transcript digest and 40 mutation categories as the [reference run](../../decision/literal218/summary.json). It fails on the first mismatch. Oversized frames, malformed UTF-8, tool discovery, failed initialization order and unexpected arguments are exercised separately.

The Web API module runs under Node's Web Crypto and structured clone implementation in this check. A minimal test harness exercises the file-reading and boolean-display paths. These are developer-run compatibility checks on synthetic data. They imply no browser certification, external replication, extension-store update or adoption by a standards body.

## Use the browser adapter

Serve this folder from a trusted origin, for example with the following command.

```sh
python3 -m http.server 8128 --bind 127.0.0.1
```

Open [browser.html on localhost](http://127.0.0.1:8128/browser.html) in a current Chrome release. Select [example.json](../../decision/literal218/example.json) in the first field only. Press **Compare locally**. The result is `true`. In a separate copy of the example change only the local attribution. The result is `false`.

For a host-to-host comparison, choose two files. The first is the ten-field local JSON object. The second is the incoming UTF-8 wire itself, with no extra line ending, enclosing quotes or byte-order mark. There is a 512 KiB limit per file. The page uses only the chosen files, clears the controls after comparison and displays a boolean. Its Content Security Policy blocks network connections from scripts.

A browser application can import the asynchronous function directly.

```js
import {matches} from './browser.mjs';

export async function compareAtHost(local, incoming) {
  return await matches(local, incoming);
}
```

Supply a plain local data object from the host and a literal string from the sender. Never evaluate incoming data as code. Do not parse and reserialize the wire. The function snapshots the object before it awaits Web Crypto. It requires a secure context, `TextEncoder`, `structuredClone`, `String.prototype.isWellFormed` and `crypto.subtle`. Malformed data and missing capabilities yield `false`. A bundled example tests internal consistency only. A host must obtain its reference record independently.

## Use the read-only MCP adapter

Run `node stdio.mjs` from this directory or point a local client at the absolute path to the file. The example below is a template for clients that use an `mcpServers` configuration. No account or client settings are changed by these files.

```json
{
  "mcpServers": {
    "beforeword-reading-218": {
      "command": "node",
      "args": ["/absolute/path/to/integrations/standards/reading218/stdio.mjs"]
    }
  }
}
```

The server implements a narrow [MCP lifecycle](https://modelcontextprotocol.io/specification/2025-11-25/basic/lifecycle) over [standard input and output](https://modelcontextprotocol.io/specification/2025-11-25/basic/transports), using revisions 2025-11-25 and 2025-06-18. Send a UTF-8 JSON-RPC message per line, up to 512 KiB. Complete initialization before listing or calling tools. The server supports ping and exposes one tool, `beforeword_literal_218_matches`.

- Pass the host object as `local` and the exact wire string as `incoming`. No file paths are opened.
- The MCP wrapper calls the [reference JavaScript comparison](../../decision/literal218/exchange.mjs). The result is `{"matches":true}` or `{"matches":false}` in structured content and in the equivalent text content.
- A malformed RPC request or wrong tool arguments return a generic error. The server neither records requests nor echoes their arguments. Use opaque request IDs, since JSON-RPC returns the ID.

## Scope and privacy

Both inputs contain data. The wire includes the selected bytes in hexadecimal and the local object contains the full source. Only supply data permitted in the chosen client. A host or client may retain requests independently. Use the browser module directly when no client should receive either input.

Neither adapter takes grants, makes a release decision, returns a copy, writes a ledger, calls a language model or accesses an external service. A successful comparison cannot issue authorization. The separate [release gate](../../decision/literal218/index.mjs) is outside the adapter interface.

