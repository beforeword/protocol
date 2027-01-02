# beforeword 2.14 · Three turns with a hosted model

[Русский](README.ru.md) · [Client](chain.py) · [Offline tests](test_chain.py) · [Original procedure](../follow/trial.py) · [40 starting strings](../follow/seeds.json)

This client reproduces only the three-turn procedure. **No hosted-model result is included.** The five adapters have been checked with synthetic replies. A dry run, an adapter and a mock test each account for zero observed provider replies.

## Offline first

Use the project checkout with Python 3.12 and its standard library. Work from this directory. Preserve the original bytes of the two files under `../follow`. The client verifies both SHA-256 digests before preparing a plan. Use `--follow PATH` for a relocated pair.

```sh
python3.12 -IB test_chain.py -v
python3.12 -IB chain.py --provider openai --model YOUR_MODEL_ID
```

The second command prints a plan and exits. It opens no connection, reads no API key and writes no run. Replace the placeholder with the exact provider model ID. Each invocation uses one provider and one required model ID. No model names are selected automatically.

| `--provider` | Environment variable | Official interface |
|---|---|---|
| `openai` | `OPENAI_API_KEY` | [GPT · Responses](https://developers.openai.com/api/docs/guides/migrate-to-responses) · [Output limits](https://developers.openai.com/api/docs/guides/reasoning) |
| `anthropic` | `ANTHROPIC_API_KEY` | [Claude · Messages](https://platform.claude.com/docs/en/api/messages/create), version `2026-10-21` |
| `google` | `GEMINI_API_KEY` | [Gemini · generateContent](https://ai.google.dev/api/generate-content), bare model ID without `models/` |
| `xai` | `XAI_API_KEY` | [Grok · Responses](https://docs.grok.com/developers/rest-api-reference/inference/responses), host `api.grok.com` |
| `deepseek` | `DEEPSEEK_API_KEY` | [DeepSeek · Chat Completions](https://api-docs.deepseek.com/api/create-chat-completion/) |

## Budget and a deliberate live run

A live run sends public prompts and later the extracted sequence to the chosen provider. Charges and retention depend on that account. Configure its key through a local secret manager. Never pass a key on the command line. Set an account-side spending limit where available.

Choose a maximum of 1–120 attempts, a positive USD allowance and a conservative positive USD reserve per attempt. Include possible input, output, internal-token and other charges in that reserve. The client permits the smaller of the attempt limit and the whole number of reserves fitting the allowance. It reserves before dispatch, including on failures. This is an operator-defined limit on attempts. **The client cannot enforce the actual invoice.** There is no automatic price lookup, credit check or retry. Budget settings apply separately to each invocation.

Set the five shell variables below deliberately. Use a new output directory with an existing parent. Review the printed plan first.

```sh
python3.12 -IB chain.py --provider "$PROVIDER" --model "$MODEL_ID" \
  --max-calls "$CALLS" --budget-usd "$BUDGET" --reserve-usd "$RESERVE"
```

Only the next command enables billable requests. All four explicit controls and `--run` are required.

```sh
python3.12 -IB chain.py --provider "$PROVIDER" --model "$MODEL_ID" \
  --max-calls "$CALLS" --budget-usd "$BUDGET" --reserve-usd "$RESERVE" \
  --out ./new-run --run
```

The client uses the fixed HTTPS destinations in [chain.py](chain.py). It disables redirects, requests no tools and uses `store=false` on both Responses endpoints. It reads only the selected provider's key on a live run. It does not print HTTP error bodies, headers or credentials. A transport failure, unsuccessful HTTP response or unparseable payload stops further attempts. A timeout can leave a charge unresolved. Inspect provider records before any new run.

## What gets compared

The order is 20 Russian inputs followed by 20 English inputs at each depth. The program processes all eligible first turns before second turns, and all eligible second turns before third turns. A short run is a prefix, potentially all Russian. Each call starts a fresh context with just the user prompt. No earlier conversation or system instruction is attached.

The prompt templates are copied exactly from the public procedure. After a completed nonempty reply, the next prompt uses the last match of Python's Unicode expression `[^\W\d_]+`. This is an exact algorithm, including its treatment of combining marks and numbers. It does not choose a word by interpretation. If the reply lacks a match or did not finish normally, no continuation is sent.

The local run used a 56-token limit, temperature zero and seed 42. The client requests 56 output tokens by default. Hosted endpoints differ in which tokens count, including hidden tokens. Use `--max-tokens N` (16–8192) to declare any change. Temperature follows provider defaults unless `--temperature-zero` is supplied for a compatible model. No seed or reasoning setting is sent. The socket timeout defaults to 120 seconds, configurable by `--timeout`. Availability, supported settings, effective sampling and model revisions require separate confirmation. The adapters preserve the questions and transition rule. They do not reproduce the local inference engine.

## Read the record

`run.json` is checkpointed before and after each attempt. The terminal receives a summary. No upload or publication step is included.

- `report` records source hashes, requested settings, runtime, UTC timestamps, reserve accounting, counts by language and depth, and the number of complete chains. `invoice_usd` stays null.
- `chains` holds 40 rows of three `[prompt,status,public_text]` triples. Only `stop` can advance. `length` may retain a partial public response. `excluded` covers blocked, unsupported or absent final text. `missing` indicates no eligible continuation. `not_run` indicates unattempted work. `pending` means dispatch was reserved and its outcome is unknown. `error` stops dispatch.
- `calls` records row index from zero, depth from one, elapsed milliseconds, available model identifier and selected numeric usage fields. Counts can have different meanings across providers. The client selects public assistant text, omits marked thought, commentary, tool and reasoning fields, and never writes the full HTTP response. Consecutive visible text parts are concatenated with no inserted separator.

Exit status 0 means a valid offline plan or 40 fully completed live chains. Check `mode` first. An incomplete live run exits 2. Setup failures also exit nonzero. An interrupted checkpoint may have no end time. Report only the actual coverage. Keep missing answers separate and disclose settings and revisions. The files provide a reproduction procedure without a ranking.

Six offline tests exercise five simulated transports, failure and budget controls, and both complete and broken chains against the pinned original algorithm. No learned word becomes what it names. This includes “answer”, “result”, beforeword and every word of this procedure.
