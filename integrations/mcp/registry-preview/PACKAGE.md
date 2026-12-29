# beforeword-mcp

Run the installed `beforeword-mcp` executable with Node.js 22+ as a local stdio server. Use the absolute executable path in your MCP client. No arguments, model, API key or runtime dependencies are needed.

| Tool | Input | Result |
| --- | --- | --- |
| `beforeword_record` | `source` | The exact copy and lengths in scalars, UTF-8 bytes and UTF-16 units |
| `beforeword_quote` | `source`, `quote`, optional zero-based `occurrence` | The selected occurrence and its half-open coordinates, or `found: false` |
| `beforeword_compare` | `source`, `candidate` | Exact equality or the first difference |

Each input string may contain up to 4,096 Unicode scalar values. The server treats input as data, retains no session history and makes no network requests. A client may forward arguments or replies elsewhere. No learned word becomes what it names. No exceptions. This includes beforeword and every word of this guide.

[Source and examples](https://github.com/beforeword/protocol/tree/main/integrations/mcp) · [Русский](https://beforeword.xyz/ru/protocol/)
