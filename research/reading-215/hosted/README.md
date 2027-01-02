# beforeword 2.15 · A hosted comparison

[Русский](README.ru.md) · [Client](evaluate.py) · [Offline tests](test_evaluate.py) · [Study](../trial/study.py) · [Locked inputs](../trial/lock.json)

Run the four copy conditions with one provider and one explicit model ID per invocation. The hosted client is separate from the local checkpoint study. The five adapters were checked with synthetic responses only. No hosted result is included here.

## Offline first

Use Python 3.12 and the standard library from this directory. Keep the sibling trial files intact. Planning verifies the locked procedure, opens no connection, reads no API key and writes no results. Tests use synthetic lines and a simulated HTTPS connection. They require no dataset.

~~~sh
python3 -IB test_evaluate.py -v
python3 -IB evaluate.py --provider openai --model YOUR_MODEL_ID
~~~

| Provider | Key variable | Interface |
| --- | --- | --- |
| openai | OPENAI_API_KEY | Responses |
| anthropic | ANTHROPIC_API_KEY | Messages |
| google | GEMINI_API_KEY | generateContent, bare model ID |
| xai | XAI_API_KEY | Responses |
| deepseek | DEEPSEEK_API_KEY | Chat Completions |

## A deliberate external run

Review the fixed destinations in [evaluate.py](evaluate.py) and the provider's account terms, key authentication, request format, charges and data retention. Use a local secret manager and configure a provider-side spending limit. No secret belongs on the command line. The live command sends the public lines, instructions and examples to the selected provider.

Place the original UTF-8 file at `../data/lines.json` or set `--lines PATH`. A live run checks its digest. Set a maximum of 1–40,000 calls, a positive USD budget and a positive conservative reserve per call covering all possible input, output, reasoning and other charges. The limit is the smaller of maximum calls and the number of whole reserves that fit the budget. A pending audit record is flushed to disk before each attempt. **This limits attempts. The actual invoice is controlled by the provider.** Every invocation has a separate budget.

Set the shell variables explicitly and use a new output directory. Only the second command permits billable requests.

~~~sh
python3 -IB evaluate.py --provider "$PROVIDER" --model "$MODEL_ID" \
  --max-calls "$CALLS" --budget-usd "$BUDGET" --reserve-usd "$RESERVE"

python3 -IB evaluate.py --provider "$PROVIDER" --model "$MODEL_ID" \
  --max-calls "$CALLS" --budget-usd "$BUDGET" --reserve-usd "$RESERVE" \
  --out ./new-run --run
~~~

## What is reproduced

The client calls the frozen `study.request` and uses its system instruction, three user/assistant examples and final line without rewriting. The four conditions are `base`, `instruction`, `examples` and `both`. Each spans 10,000 positions. The order rotates by 1,000-row block. English comes first inside each block. A short run covers a prefix and can omit entire conditions.

Each attempt uses a fresh conversation, a 56-token output cap and temperature zero. The optional `--provider-temperature` leaves temperature to the provider. No seed is forced. Provider templates, token accounting, defaults and model revisions can differ from the local engine. The client runs sequentially and stops at the first request failure. There are no automatic retries. These commands omit the separate 100-turn chains.

A normal exit writes `base.json`, `instruction.json`, `examples.json`, `both.json`, `report.json` and `audit.jsonl`. A reply row is `["stop", text]` after final-text extraction and the shared disclosure filter. Length stops, errors, withheld and missing rows carry null. Every array retains original order. Inspect the private audit before sharing anything. A pending record alone cannot establish whether the provider billed a request. A forced interruption may leave only the audit file. A limited or failed run exits with code 2. Check the account before starting another run.
