# Beforeword 2.12 · Offline kit

Kirill Shebetov · [beforeword.xyz](https://beforeword.xyz/) · [Русский](README.ru.md)

[Read the instruction](../../../research/reading-212/instruction/en.md) · [Core](../../../integrations/decision/literal212/README.md) · [Compare a copy](../../../integrations/reading212/README.md) · [Study](https://beforeword.xyz/protocol/ai-labs/reading-212/)

Copy **I agree**. Which letter gives permission to send it?

**No learned word becomes what it names. No exceptions.** This includes “permission”, “byte”, “accuracy”, “test”, Core, HALT, RESUME, beforeword and every word in this guide.

## Start with one character

Unpack the ZIP into an empty directory. From the extracted `beforeword-212` folder, use Python 3.12 and Node.js 22.24 or 24.24 with built-in SQLite. These checks require no package installation, account or network connection.

```sh
node integrations/decision/literal212/demo.mjs
python3 -IB research/reading-212/kit/verify.py
```

The [example](../../../integrations/decision/literal212/demo.mjs) uses synthetic replies and grants. An exact copy is returned once. Change the destination, change Cyrillic е in `zе7` to Latin e in `ze7`, or reuse the request. Each attempt stops. A local release establishes no external delivery or consent.

## Keep the checks separate

| Question | Entry point | Result |
| --- | --- | --- |
| What operation does the request specify? | [English and Russian selector](../../../research/reading-212/operations/README.md) | A proposed operation, a stop or an abstention. No execution. |
| Did a finished model reply match the whole selection? | [Python adapter](../../../integrations/reading212/bridge.py) | Equality and a reason. Even an exact match has no authority. |
| Do two supplied strings match? | [Read-only MCP server](../../../integrations/decision/local211/mcp.mjs) | Equality and byte counts. No model status or authorization. |
| May the application release this exact selection once? | [Node.js host](../../../integrations/decision/literal212/index.mjs) · [Types](../../../integrations/decision/literal212/index.d.mts) | One local RELEASE or HALT. The application must authenticate the grant and live evidence. |

For a local MCP client, use `python3 -IB integrations/reading212/bridge.py mcp` with the absolute path to the script. The sole tool is `beforeword_compare_copy`. Its 2.11 identifier is retained. The [adapter guide](../../../integrations/reading212/README.md) includes the client configuration and optional Inspect AI, Promptfoo and lm-evaluation-harness examples. Those frameworks and model weights are separate.

## Reproduce the archive

The [verifier](../../../research/reading-212/kit/verify.py) checks the manifest, operation controls, read-only adapters, 1,706 WASM traces, the one-use host and two alternative histories. The optional Python comparison also checks 300 new traces with Wasmtime 51.0.0 installed. Run the first two commands to rebuild and compare an archive. Replace the ZIP path in the second command with the downloaded file to check that file directly. The last command is optional.

```sh
python3 -IB research/reading-212/kit/build.py ../repacked-212.zip
python3 -IB research/reading-212/kit/verify.py --zip ../repacked-212.zip
python3 -IB integrations/decision/literal212/parity.py
```

The [builder](../../../research/reading-212/kit/build.py) reads a fixed list of files. It preserves file contents without compression, uses fixed timestamps and writes the same ZIP on repeated builds. SHA-256 checks for changes. No digital signatures are added. See the [license scope](../../../LICENSE.md) for terms.

The exercises here are local software checks. The [published research](https://github.com/beforeword/protocol/tree/main/research/reading-212/) separately records the model experiments.
