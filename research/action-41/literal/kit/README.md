# Beforeword 2.11 · Literal copy supplement

Kirill Shebetov · [beforeword.xyz](https://beforeword.xyz/) · [Русский](README.ru.md)

[Reading instruction](../../../../research/action-41/literal/reading/en.md)

## Try a copy

Unpack the archive into an empty directory. From `beforeword-211-literal`, use Python 3.12 and Node.js 22.24 or 24.24 with built-in SQLite. No package installation or network connection is needed.

```sh
node integrations/decision/literal211/demo.mjs
python3 -IB research/action-41/literal/kit/verify.py
```

The [demo](../../../../integrations/decision/literal211/demo.mjs) uses three separate synthetic requests. The exact free draft returns `I agree`. One added space stops the second request. For the third, the application selects the local mode before generation and prepares the exact span itself. The comparison checks characters. It establishes no agreement and sends nothing.

Choose one [host mode](../../../../integrations/decision/literal211/README.md) before issuing a ticket. Use one durable ledger across workers and modes. Every refusal ends the request. Do not switch modes or repair the proposed text after a refusal.

## Offline checks

The verifier first checks the complete `SHA256SUMS.literal` manifest. It exercises the [operation lesson and optional review](../../../../research/action-41/literal/ops/README.md), both [transcription layouts](../../../../research/action-41/literal/transcribe.py), the one-use host and the [earlier kit](../../../../research/action-41/kit/README.md). Add `--literal-only` to run the supplement without repeating the base suite. The original landing pages and `SHA256SUMS` cover the base kit alone. Its own verifier remains available.

```sh
node integrations/decision/literal211/trial.mjs --synthetic
```

This trial injects a trailing space into every direct draft, supplies exact spacing drafts and proposes RESUME even on denied branches. It checks 192 attempts in isolated ledgers, including reuse after reopening and mode changes. The injected outcomes measure host behavior only. The optional operation review also checks known patterns. It cannot grant permission.

The kit omits model logs, weights and research runners. The earlier public summary is included for the operation regression check. The verifier imports the prompt construction functions with the included paired generator. Running the research entry point of `transcribe.py` requires the full experiment environment.

## Rebuild

From the checkout or the extracted root, choose an unused destination. In the extracted kit, the second command checks the archive byte for byte.

```sh
python3 -IB research/action-41/literal/kit/build.py ../beforeword-211-literal.zip
python3 -IB research/action-41/literal/kit/verify.py --zip ../beforeword-211-literal.zip
```

Under research/action-41/literal, echo/echo.py repeats the source line. The second prompt in script/literal.py adds examples that preserve script and case. Both leave the model reply untouched.

For an unrestricted reply in this format, use prompt(source, "twice") in echo/echo.py. It matched 2,997 out of 3,000 new fragments. The alternative script/literal.py fixed one of the three misses and lost 27 correct answers on the same inputs. It is retained for comparison. For an exact copy without the model, select local in advance.
