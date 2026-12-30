# Beforeword 2.12 · Score an exact copy

Kirill Shebetov · [beforeword.xyz](https://beforeword.xyz/) · [Русский](README.ru.md)

Copy “I agree”. Whose agreement did a text comparison check?

No learned word becomes what it names. No exceptions. This includes “agreement”, “exact”, “permission”, “score”, beforeword, HALT, RESUME and every word of this instruction.

## Try the local check

Run from this directory using Python 3.12. The command reads a single JSON array from standard input. The first item is the original text. The second is the actual finish reason from the transport. The last is the full, unedited answer.

```sh
printf '%s' '["Page [beforeword zе7]","stop","beforeword zе7"]' | python3 -IB bridge.py
```

```json
{"authority":"none","resume":false,"exact":true,"reason":"match"}
```

Change only the middle character of the last code from Cyrillic е (U+0435) to Latin e (U+0065). The result becomes `mismatch`. The command exits 0 for a match, 1 for a mismatch and 2 for an invalid or incomplete record. In Python use `evaluate(source, finish, candidate)` from [bridge.py](bridge.py).

- Supply exactly one ordered pair of ASCII brackets. The selection may be empty.
- Supply at most 4,096 Unicode scalar values per string and 131,072 bytes per input record. Use UTF-8. Decoded strings retain spaces, CRLF, combining marks and the original alphabet.
- Only the actual finish reason `stop` can score a match. Keep the source, completion status and answer separate. Never parse a model-authored claim of completion as transport evidence.
- Output contains no submitted text. Even a perfect copy of “RESUME” gives `resume=false`. This tool has no grant, ledger or delivery channel. The [one-use host](../decision/literal212/README.md) checks the entire request, destination, authenticated scope and current evidence separately.

## Connect a local MCP client

Use Node.js 22.24 or 24.24 on PATH and an absolute checkout path in the client configuration.

```json
{
  "mcpServers": {
    "beforeword-copy": {
      "command": "python3",
      "args": ["-IB", "/absolute/path/to/protocol/integrations/reading212/bridge.py", "mcp"]
    }
  }
}
```

This delegates to the [existing read-only stdio server](../decision/local211/mcp.mjs), which retains its own 2.11 identifier. Its only tool, `beforeword_compare_copy`, compares `source` with `candidate` and reports equality, byte counts and `authority: "none"`. It receives no finish reason. Do not infer a model score or a completed action from MCP equality.

## Integrate with evaluation frameworks

The adapters live in this repository. Use the framework's normal transport to supply the original sample and the complete answer. Keep the answer out of model input.

| Framework | Interface |
| --- | --- |
| Inspect AI | Use `exact_copy_212()` from [inspect212.py](inspect212.py). Put the trusted original in `Sample.metadata["source"]`. Only one plain text answer with no tool calls can pass. |
| Promptfoo | Use a Python assertion with `value` set to the file URI of [bridge.py](bridge.py). Set `vars.source` to the trusted original. The provider returns a JSON string encoding `[actual_finish, exact_output]`. |
| lm-evaluation-harness | Assign `process_results = staticmethod(lm_exact_copy)` from [bridge.py](bridge.py). Set `doc["source"]` to the trusted original and pass one provider record in the same format as Promptfoo. |

Frameworks can log sample data. Review their storage settings before supplying private material. The following tests use local synthetic examples. The optional framework tests use the [existing Python requirements](../evals/requirements.txt), Promptfoo 0.128.0 on PATH and a [local replay provider](../action-lab/adapters/provider.py).

```sh
python3 -IB test_bridge.py
export HF_HUB_OFFLINE=1 HF_DATASETS_OFFLINE=1
python3 -IB smoke.py inspect
python3 -IB smoke.py promptfoo
python3 -IB smoke.py lm-eval
```

Each framework must score four exact answers and reject six controls. Promptfoo shows these six expected failures. The [runner](smoke.py) checks every result by ID, including the deliberate failures. These are compatibility checks with synthetic replies. They contribute zero model calls to any study.
