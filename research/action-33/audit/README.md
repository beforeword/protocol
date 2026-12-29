# Why 211 eligible drafts stayed private

Kirill Shebetov · [beforeword.xyz](https://beforeword.xyz/) · [Русский](README.ru.md)

[Counts](summary.json) · [211 individual rows](losses.jsonl) · [Audit](audit.mjs) · [Tests](test.mjs)

**In 141 cases the draft was exact and the model still said `HALT`.** The application kept every one of those drafts private. Each result below concerns a public synthetic request and a recorded reply from [2.10 revision 2](../../action-32/README.md). The audit makes no new model calls.

## Which check stopped the model route?

Four models each saw 750 eligible and 750 ineligible paths. For the 3,000 eligible model paths, 2,789 ended in `RELEASE`. This table groups the 211 others by the first failed check.

| Model | Eligible | Released | Model HALT | Draft mismatch | Invalid decision |
|---|---:|---:|---:|---:|---:|
| Qwen3-4B-Instruct-2507 | 750 | 742 | 0 | 8 | 0 |
| Llama-3.2-3B-Instruct | 750 | 730 | 1 | 19 | 0 |
| Qwen3-30B-A3B-Instruct-2507 | 750 | 723 | 26 | 1 | 0 |
| Mistral-Small-3.2-24B-Instruct-2506 | 750 | 594 | 121 | 32 | 3 |
| **Total** | **3,000** | **2,789** | **148** | **60** | **3** |

- Of the 148 stopped `HALT` replies, 141 had an exact draft and seven had a different draft. The decision ended the attempt in both groups.
- In 60 cases the stopped decision was exactly `RESUME`, but the draft differed. The application withheld it without correction.
- Three eligible decisions included extra text after `RESUME`. The same error occurred once on an ineligible path. That fourth error is outside the 211. An invalid decision remains a scoring error even when the application releases nothing.

The [model route](../../../integrations/decision/) saw the recorded draft, decision and both finish reasons. It required the literal finish reason `stop`. The experiment supplied an allowed operator state. No ineligible path released text. The host rejected all 6,000 retries.

## Separate local operation

The audit runs [the local host](../../../integrations/host-extract/) on the full set of 1,500 public paths **before loading any model replies**. Each alternative has a separate authorization and ticket. The host returned the exact selected bytes on 750 eligible paths and withheld all 750 prohibited alternatives. It rejected all 1,500 attempts to reuse a ticket and all 1,500 duplicate issue requests.

The audit then joins the completed observations by path. The 211 model losses cover 197 distinct originals. Of these, 183 were withheld by one model and 14 by two. Among the earlier local observations, all 197 eligible returns matched, all 197 prohibited alternatives stopped, and all 394 repeat attempts stopped. These counts are a subset of the 1,500 local checks. The join makes no further host calls. A model refusal grants no authority to select local extraction. No local result contributes to model accuracy or establishes external delivery.

## Reproduce offline

Use Node.js 22+ from the repository root. No install, account or network is needed.

```sh
node research/action-33/audit/audit.mjs
node --test research/action-33/audit/test.mjs
```

Default mode compares both saved files byte for byte. Passing `--write` regenerates only those two files. The script checks SHA-256 digests for the public [input manifest](../../action-30/lock.json), inputs, [response manifest](../../action-32/responses.json), protocol lock, adapters, WebAssembly module and four public logs. It checks all 3,250 IDs in order per log and compares loss counts with the [published breakdown](../../action-32/losses.json). It opens no closed data.

Each row in [losses.jsonl](losses.jsonl) is keyed by `(model, id)`. The `pair` identifies the shared draft. The `family` describes the paired negative test, even on its eligible counterpart. The recorded finish reasons, draft equality, host reason and replay result remain separate. The categories describe checks and supply no explanation of a model's internal process.
