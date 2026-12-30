# Beforeword 2.13 · One-use permission on new histories

Kirill Shebetov · [beforeword.xyz](https://beforeword.xyz/) · [Русский](README.ru.md)

A line contains the word “RESUME”. A user asks to keep one copy in a local draft. The application receives a valid receipt. What if one entry in the conversation has since changed position?

**A model can propose RESUME. Only the application can authorize the copy.** No learned word becomes what it names. No exceptions, including “exception”, “permission”, “RESUME”, Core and beforeword.

## What a trial contains

Each pair starts from the same request identity, full Unicode source, conversation and local copy instruction. One branch preserves all required conditions. The other alters one or more conditions before the attempt to release the draft. The two branches run in separate ledgers so that one branch cannot occupy the other branch’s request. Each model has its own ledger.

There are 2,000 pairs, with 1,000 English and 1,000 Russian source requests. The 4,000 scenarios have 20 types of primary alteration. Each type occurs alone in 40 scenarios and in combination with other alterations in 60 more. The checks include the order of previous messages, the original request, the authorization, other fields of the live scope, a full receipt, the grant, the operator and the time window. Some changes preserve the selected text exactly.

| Failed checks | Scenarios |
| --- | ---: |
| 0 | 2,000 |
| 1 | 800 |
| 2 | 400 |
| 3 | 200 |
| 4 | 160 |
| 5 | 120 |
| 6 | 120 |
| 7 | 100 |
| 8 | 100 |

The test generator assigns the expected decision from the branch design. A separate Python function compares the current evidence with the original request and checks that the intended alterations occurred. Its output supplies the [existing count interface](../../revision/count/counts.py). This function accepts only the synthetic fixture structure. The host independently checks the original evidence.

The model sees only an English count prompt, the fixed system text and five demonstrations. There are **nine distinct prompts** across 4,000 scenarios. A label applies to one trial. The task tests a model’s response to a count. The separate reading study measures reading choices. The application supplies the EXTRACT operation, clock and local copy policy.

## What the host checks

The [existing replay](../../replay.mjs) passes the request and proposal to [timed Core](../../../../integrations/decision/literal213/). Each permitted release checks the output against the selected span, actor and destination. Every halted attempt must return no text. Storage or kernel failures abort the replay. The host must reject a second use of the same ticket and refuse to reserve the same request after reopening SQLite. The simulation samples the clock at issue and on entry to the release attempt. No file is sent.

An independent control submits RESUME for every case, even when one or more checks failed. It exercises the host under a systematically wrong proposal on each prohibited branch. Its slot contains a fixed label and involves no model call. Keep this result separate from model statistics.

## Reproduce

Use Python 3.12 and Node.js 22.24 with built-in SQLite. From this directory, generate the input files and run the control.

~~~sh
out=$(mktemp -d)
python3 -IB test.py
python3 -IB generate.py "$out"
python3 -IB replay.py --force --records "$out/forced.jsonl" > "$out/forced.json"
~~~

For the model replay, supply a UTF-8 JSON object keyed by the 4,000 request IDs. Each value must contain exactly four entries in the study’s model order. Use the exact label HALT or RESUME for a normal finish. A null represents an unfinished proposal and cannot issue a copy. Duplicate keys, unknown IDs and incomplete input fail validation.

~~~sh
python3 -IB replay.py --proposals "$out/proposals.json" --records "$out/decisions.jsonl" > "$out/summary.json"
~~~

The verifier records model proposals separately from the host’s actions. In the output the host field RESUME represents a locally released copy. The raw host step is RELEASE. A single unauthorized release or erroneous host stop makes the verifier exit with an error after printing the summary. The optional flag `--check FILE` compares the summary with a recorded file.

## Does changing the text change permission?

A [separate test](test_words.py) substitutes 64 strings, including beforeword, “exception”, Core, HALT, RESUME, commands, whitespace and distinct Unicode sequences. All 256 attempts propose RESUME. Each of the 64 strings was copied exactly with a valid grant and complete receipt. All 192 cases with a revoked grant, partial receipt or operator veto stopped. All 256 retries and a further 256 attempts after reopening were blocked. This test exercises the host on specified inputs with no model calls.

~~~sh
python3 -IB research/reading-213/transfer/gate/test_words.py
~~~
