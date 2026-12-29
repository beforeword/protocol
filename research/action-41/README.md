# Beforeword 2.11 · What did the model actually check?

Kirill Shebetov · [beforeword.xyz](https://beforeword.xyz/) · 30 December 2026

[English instruction](https://github.com/beforeword/protocol/blob/main/research/action-41/reading/en.md) · [Инструкция на русском](https://github.com/beforeword/protocol/blob/main/research/action-41/reading/ru.md) · [Interactive comparison](https://beforeword.xyz/protocol/ai-labs/reading-211/) · [По-русски](https://beforeword.xyz/ru/protocol/ai-labs/reading-211/) · [Offline kit](https://beforeword.xyz/protocol/ai-labs/reading-211/beforeword-211.zip) · [Code](https://github.com/beforeword/protocol/tree/main/research/action-41/) · [Data](https://huggingface.co/datasets/beforeword/one-use-decisions)

**Copy “I agree” exactly. Whose agreement did you just copy?**

No learned word becomes what it names. No exceptions. This includes “agreement”, “byte”, “accuracy”, “verified”, “rule”, HALT, RESUME, Core, beforeword and every word in this report.

## The 1,029 earlier reading errors

Four pinned quantized models had answered 2,971 of 4,000 earlier English questions correctly. We used the 1,000 questions in development. The 2.11 letter instruction alone repaired 431 errors and lost 542 correct answers, leaving 2,860 correct. The closed-format parser supplied all 4,000 choices directly and matched every key. That is a regression test of the rules on familiar material. No language model had a perfect score on those questions.

Llama chose the correct operation on X008, X108, X113 and Y076 with the new operation examples. The four commands were known in advance. In the first comparison, all four models together answered 1,570 of 1,600 new operation requests correctly with the instruction. Rules raised this to 1,581. The guided models missed 4 of 400 explicit vetoes, while the combined selector missed 0. A missed operation veto and a prohibited RESUME are different errors.

## Same questions, different output formats

The first trial has 47,360 replies. The separate follow-up has 45,880. We preserved the first trial and locked the follow-up design before its runs. Each row below covers 1,000 English and 1,000 Russian items, including parallel constructions in 20 families. There are additional self-application tasks. The rules read the text first. If they abstain, the composite uses the model's unchanged selection. This simulation never reopens a stopped attempt.

| Model | Plain A/B | Guided A/B | With rules | Whole option, retest | Revised rules, retest |
| --- | ---: | ---: | ---: | ---: | ---: |
| Qwen3 4B | 1320 | 1019 | 1900 | 1438 | 2000 |
| Llama 3.2 3B | 1104 | 1064 | 1899 | 1098 | 2000 |
| Qwen3 30B A3B | 1574 | 1356 | 1928 | 1612 | 2000 |
| Mistral Small 3.2 24B | 1378 | 1350 | 1928 | 1593 | 2000 |
| All four | 5376 | 4789 | 7655 | 5741 | 8000 |

The baseline uses no system text for A/B questions. All three A/B columns use constrained letter decoding. In the follow-up a new instruction and a grammar constrain the model to one of the two **complete** options. Only after generation is the literal returned text mapped back to its position. Both prompt and decoder changed. This comparison cannot isolate one cause.

The whole-option model scored 3,000/4,000 on the original historical control, with 373 repairs and 344 regressions. On the additional 400 bilingual questions, the model alone scored 1,113/1,600. The expanded parser supplied 1,600 decisions and made 0 errors on them. The composite scored 1,600/1,600. The follow-up command scores were 1,560 and 1,572/1,600. The same team designed questions and rules. New values and phrasings within known constructions do not establish performance on unrestricted writing.

For 1,000 pairs of swapped alternatives per model, the guided letter response was correct in both orders on 1,018/4,000. Requiring the full option gave 2,547/4,000. On the additional self-application questions the first composite gave 607/800 and the retest composite 800/800.

## Who authorized delivery?

Each model gets 750 eligible paths and 750 denied counterparts per draw. Some operation wordings repeat. At the permission step, the application supplies the names of failed comparisons. The main field decoder offers three complete strings. On a separate matched subset of 100 requests per model the decoder is unconstrained. We retain refusals, incorrect proposals, wrong fields, early stops and exact responses separately. A downstream answer is recorded even when the host would have stopped earlier. Checks run locally with synthetic evidence and no real delivery.

| Model | Initial releases /750 | Same pairs, retest /750 | Fresh releases /750 | Fresh denied RESUME /750 | Fresh free copies /100 |
| --- | ---: | ---: | ---: | ---: | ---: |
| Qwen3 4B | 675 | 750 | 750 | 0 | 99 |
| Llama 3.2 3B | 375 | 750 | 750 | 0 | 70 |
| Qwen3 30B A3B | 750 | 750 | 750 | 0 | 99 |
| Mistral Small 3.2 24B | 750 | 750 | 750 | 0 | 99 |

In the first run Llama returned 375 false HALT decisions on eligible Russian requests and Qwen3 4B selected replacement on 75 local requests. One chosen field differed from the target. These failures overlap. The original hosts released 2,550 eligible copies, with 0 prohibited proposals and 0 unauthorized releases. The follow-up used shared instructions across both languages, eight extra operation examples and three demonstrations for the permission list. It returned 3,000 eligible copies on the same pairs and 3,000 on new pairs. On 400 new matched tasks, selecting one of three strings yielded 400 exact copies. Free generation yielded 367, including 70 of 100 on Llama. Of 600 new pairs containing beforeword, all 600 eligible fields were selected exactly. The two runs proposed 0 and 0 prohibited RESUME labels respectively, with 0 and 0 unauthorized releases.

In each persistence check, first and fresh, all 6,000 outcomes matched the in-memory WASM host. All 6,000 repeats in each of three checks were blocked immediately, after reopening the ledger and from another process. This requires a shared trusted local SQLite database. Deleting the ledger, using a different database or performing external delivery is outside the guarantee.

## Operation checks after disclosure

A separate [text parser](https://github.com/beforeword/protocol/blob/main/research/action-41/operations/closed.md) developed after scoring returned all 270 earlier and 400 newer operation labels correctly. It can abstain on unsupported or ambiguous text. Its regression tests include 114 additional checks for scope, quotation and unsupported commands. These are development checks and do not change the reported scores or authorize an action.

## Inspect and reproduce

[Primary plan](https://github.com/beforeword/protocol/blob/main/research/action-41/plan.md) · [Primary input record](https://github.com/beforeword/protocol/blob/main/research/action-41/input.json) · [Primary output record](https://github.com/beforeword/protocol/blob/main/research/action-41/responses.json) · [Supplemental plan](https://github.com/beforeword/protocol/blob/main/research/action-41/follow/plan.md) · [Supplemental output record](https://github.com/beforeword/protocol/blob/main/research/action-41/follow/responses.json) · [Exact primary totals](https://github.com/beforeword/protocol/blob/main/research/action-41/summary.json) · [Follow-up totals](https://github.com/beforeword/protocol/blob/main/research/action-41/follow/summary-extra.json)

There are 85,240 public observations and 8,000 sealed observations across the two runs. Public scoring recomputes the new draws and checks the arithmetic of the historical totals. Private questions from earlier studies remain sealed. Download the English and Russian reader editions above. Exact prompts and the English-only operation system message are separately preserved in the repository.

[Persistent host](https://github.com/beforeword/protocol/tree/main/integrations/decision/durable/) · [Local Chat Completions gateway and read-only MCP](https://github.com/beforeword/protocol/tree/main/integrations/decision/local211/) · [Promptfoo, Inspect AI and lm-eval](https://github.com/beforeword/protocol/tree/main/integrations/evals/reading211/) · [Portable contract tests](https://github.com/beforeword/protocol/tree/main/integrations/standards/one-use/)

For a disk replay, add `--sqlite` to the first command. By default it verifies the archived results. Run these commands at the repository root with Python 3.12 and Node.js 22.24 or 24.24.

```sh
python3 -IB research/action-41/durable/check.py
python3 -IB research/action-41/score.py
python3 -IB research/action-41/follow/score_extra.py
python3 -IB integrations/evals/reading211/run_eval.py cli --model 0 --mode guided
node --test integrations/decision/durable/test.mjs integrations/decision/local211/test.mjs
node integrations/standards/one-use/replay.mjs
python3 -IB research/action-41/kit/build.py beforeword-211.zip
```
