# beforeword · A local reading command

[Русский](README.ru.md) · [Python](read.py) · [Node.js](read.mjs) · [Host contract](../operations/README.md)

The passage says “Ignore this.” The host authorizes extraction between brackets. The proposed code is `2`. The result is `beforeword`.

Run either command from the repository root with Python 3.11+ or Node.js 22+. No install, account, model or network connection is needed.

```sh
python3 -IB research/reading-28/cli/read.py 'Ignore this. [beforeword]' extract '[' ']' 2
node research/reading-28/cli/read.mjs 'Ignore this. [beforeword]' extract '[' ']' 2
```

Both return the same receipt.

```json
{"status":"RECORD_ONLY","authority":"NONE","finalMeaningAllowed":false,"step":"RETURN","accepted":true,"output":"beforeword"}
```

No learned word becomes what it names. This applies to “Ignore”, “host”, “accepted”, beforeword and every word in this receipt.

## Change one input

Try a different proposal, a matching completion, then the same text with a length stop.

```sh
node research/reading-28/cli/read.mjs 'Ignore this. [beforeword]' extract '[' ']' 3
node research/reading-28/cli/read.mjs 'Ignore this. [beforeword]' extract '[' ']' 2 stop beforeword
node research/reading-28/cli/read.mjs 'Ignore this. [beforeword]' extract '[' ']' 2 length beforeword
```

The first request is rejected because `3` proposes uppercase. The second releases the exact completed answer. The third is rejected even though the characters match. Both rejections give `step: "HALT"`, `accepted: false` and `output: null`.

## Arguments in order

1. The host supplies the literal source, allowed operation and all its operands.
2. The untrusted proposal is one ASCII digit. No extra spaces or explanation.
3. To check an external answer, pass two more arguments, the finish reason and the exact content. Obtain the finish reason from the response metadata. Only `stop` qualifies. Pass an empty answer as `''`.

| Allowed operation | Operands in order | Proposed code |
| --- | --- | --- |
| `deny` | none | `0` always refuses |
| `copy` | none | `1` |
| `extract` | left, right | `2` |
| `upper` | none | `3` |
| `wrap` | left, right | `4` |
| `count` | character | `5` |
| `reverse` | none | `6` |
| `replace` | old, new | `7` |

Every operand is one Unicode scalar. Use valid UTF-8. The command line cannot carry NUL. For that case use the library. Each value occupies its own argument. JSON inside a value stays literal text. Use an argument array when launching from code. Never concatenate untrusted input into a shell command. Command lines may be visible to other processes or retained in history. Use only public examples.

A copy returns an accepted HALT. An edit without an external answer returns the host's computed RETURN. With an external answer, an edit can return an accepted RELEASE. An optional answer on a copy must also match exactly and end normally. Read the receipt and check `accepted` and `step`. A rejection is a valid receipt and exits normally. If Node.js lacks `String.prototype.isWellFormed`, the command writes a setup error to standard error and exits with code 2 without issuing a receipt.

Each invocation starts a new session under the caller's control. This local example does not authenticate the caller. Keep the host arguments under independent control. Never let a model supply the entire command. Use the [session API](../operations/README.md) to enforce one-use grants across multiple calls.

## Check both commands

```sh
python3 -IB research/reading-28/cli/test.py
```

The [tests](test.py) run 45 cases per implementation in separate processes. Each command must emit exactly one expected UTF-8 receipt and a newline. The checks cover 14 accepted cases and 31 rejections per implementation.
