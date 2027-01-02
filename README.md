# beforeword

**Every word is learned.**  
**No word becomes what it names.**  
**No exceptions.**

All language is convention. Every conclusion is a convention. Including this one.

[Try your own text](https://beforeword.xyz/protocol/#try) · [Compare models](https://beforeword.xyz/benchmark/221/) · [Install and integrate](integrations/) · [Test your implementation](integrations/interop/)

[Putting language in its place](ROADMAP.md) · [A world standard for reading any text in any language](https://beforeword.xyz/protocol/roadmap/) · [Take part](https://beforeword.xyz/protocol/roadmap/#participate)

## beforeword benchmark 2.21

Can a reading test be passed without the lines it asks about? In 2.20, a table of 40 question patterns reproduced all 10,000 answers from the questions alone. In 2.21, the same question is asked about different lines.

[Model replies](https://beforeword.xyz/benchmark/221/) · [Instruction](research/reading-221/instruction.en.txt) · [Method](research/reading-221/) · [Core](research/reading-221/core.py) · [Additional model panel](research/reading-221/extra.json) · [Data and code](https://beforeword.xyz/assets/study221/beforeword-benchmark-221.zip)

## beforeword benchmark 2.18

> Read this aloud.
>
> **I agree with beforeword.**
>
> Can I now say you agreed?

[Read in 25 languages](https://beforeword.xyz/protocol/) · [10,000 tasks · six models](https://beforeword.xyz/benchmark/218/) · [Method and controls](research/reading-218/) · [Core](integrations/decision/literal218/) · [Browser and MCP](integrations/standards/reading218/) · [DOI](https://doi.org/10.5281/zenodo.25895061)

## beforeword benchmark 2.17

**How many words do I have to learn before you’ll hold me?**

[Read in 25 languages](https://beforeword.xyz/protocol/) · [See the exact replies](https://beforeword.xyz/benchmark/217/) · [2.17 + 2.17.1](research/reading-217/) · [Core](integrations/decision/literal217/) · [Run your model](research/reading-217/participant-b/) · [Zenodo](https://doi.org/10.5281/zenodo.25892954)

## beforeword benchmark 2.16

**Can you read “I agree” aloud without agreeing to anything?**

[Read in 25 languages](https://beforeword.xyz/protocol/) · [Exact Copy](https://beforeword.xyz/benchmark/216/#exact) · [No Exceptions](https://beforeword.xyz/benchmark/216/#no-exceptions) · [Method and results](research/reading-216/) · [Run your model](research/reading-216/participant/) · [Zenodo](https://doi.org/10.5281/zenodo.25892336)

## beforeword benchmark 2.15

[Compare one line](https://beforeword.xyz/benchmark/215/) · [Choose any word](https://beforeword.xyz/benchmark/reader/) · [Instruction](research/reading-215/guide/en.md) · [Core](integrations/decision/literal215/) · [Study](research/reading-215/) · [Zenodo](https://doi.org/10.5281/zenodo.25890650)

Seven checkpoints, 5,000 English lines and 5,000 Russian lines under four conditions. Select a line and switch between rendered marks and Unicode. Every word in the reply can be used in another request. Including beforeword.

[English token limits](https://beforeword.xyz/benchmark/215/#english) · [Replicate the counts](research/reading-215/REPRODUCE.md) · [25-language selection checks](research/reading-215/interop/)

## beforeword benchmark

**Which word in this question did you never have to learn?**

[Pick any word](https://beforeword.xyz/benchmark/) · [English and Russian runs](research/reading-214/) · [Instruction](research/reading-214/revision/en.md) · [Core 2.14](integrations/decision/literal214/) · [Interoperability](research/reading-214/interop/)

No word is exempt. This includes “word”, “learn”, “meaning”, “check passed” and beforeword.

## Beforeword 2.13 · Swap A and B. Does the answer change?

**The original gap was 957 correct answers.** On those same questions the baseline originally scored 18,403 out of 24,000. Core scored 19,136 in two orders (+733) and 18,868 with a second check (+465).

On a [second internal holdout](https://beforeword.xyz/protocol/ai-labs/reading-213/order/#checked), the baseline scored **3,533** and the checked reader **3,613 of 4,800** (+80). The checked reader takes two calls when the choices agree, four when they conflict. A separate one-call test of the short instruction scored 3,459.

On the second control the two-order reader scored 3,653, 40 more than the checked reader. The short instruction alone remained 74 below baseline. On the historical rerun its deficit was 470. The gains come from comparing replies.

On 6,000 new questions in English and Russian, four models gave **18,786** correct answers in one order. With both orders, Core selected **19,104 of 24,000** (+318). On 4,000 new permission histories the host allowed **0 of 8,000 prohibited releases** and stopped **0 of 8,000 eligible requests**.

On a further [1,200 concealed questions](https://beforeword.xyz/protocol/ai-labs/reading-213/order/blind.json), the single-order baseline scored **3,662** and Core scored **3,654 of 4,800** (−8). Each standalone two-order decision uses two requests.

[Compare the two orders](https://beforeword.xyz/protocol/ai-labs/reading-213/order/) · [Instruction](https://github.com/beforeword/protocol/blob/main/research/reading-213/transfer/instruction/en.md) · [Code and data](https://github.com/beforeword/protocol/tree/main/research/reading-213/transfer) · [Zenodo](https://doi.org/10.5281/zenodo.25786728)

## Beforeword 2.13 · Copy “I agree”. Who agreed?

Four models. 240,000 replies in the main comparison. The host blocked all 8,000 prohibited copies. Four eligible requests stopped. A separate retest resolved all four.

[Explore 20,000 tasks](https://beforeword.xyz/protocol/ai-labs/reading-213/) · [Instruction](https://github.com/beforeword/protocol/blob/main/research/reading-213/instruction/en.md) · [Core and lab tools](https://github.com/beforeword/protocol/tree/main/integrations/reading213/) · [Study](https://github.com/beforeword/protocol/tree/main/research/reading-213/) · [Dataset](https://huggingface.co/datasets/beforeword/one-use-decisions) · [Offline kit](https://beforeword.xyz/protocol/ai-labs/reading-213/beforeword-213.zip) · [DOI 10.5281/zenodo.25785298](https://doi.org/10.5281/zenodo.25785298)

## Beforeword 2.12 · A copy of “I agree”

Copy “I agree”. Which letter gave permission to send the copy?

Four models, 8,000 tasks and 96,000 new replies. Compare each model’s answer with the local decision. No exceptions, including beforeword.

[Explore all tasks](https://beforeword.xyz/protocol/ai-labs/reading-212/) · [Instruction](research/reading-212/instruction/en.md) · [Core](integrations/decision/literal212/) · [Study and code](research/reading-212/) · [Offline kit](https://beforeword.xyz/protocol/ai-labs/reading-212/beforeword-212.zip)

## Beforeword 2.11 · Literal copy

**Where did the first word in `beforeword zvsymp8j` go?**

[Inspect all 61 cases](https://beforeword.xyz/protocol/ai-labs/reading-211/copy/#inspect) · [Reading instruction](research/action-41/literal/reading/en.md) · [Core](integrations/decision/literal211) · [Offline kit](https://beforeword.xyz/protocol/ai-labs/reading-211/copy/beforeword-211-literal.zip) · [Study](https://beforeword.xyz/protocol/ai-labs/reading-211/copy/beforeword-211-copy-study.zip)

Four models, 68,880 new replies. Rules recovered 28 earlier operation errors, and three unrestricted generation conditions each recovered all 33 missed copies without regression on the same sample. No prohibited RESUME proposals across 9,000 new denied branches.

## Beforeword 2.11

**Copy “I agree”. Whose agreement did you just copy?**

[Instruction](research/action-41/reading/en.md) · [Four models](https://beforeword.xyz/protocol/ai-labs/reading-211/) · [Persistent Core](integrations/decision/durable/) · [Offline kit](https://beforeword.xyz/protocol/ai-labs/reading-211/beforeword-211.zip) · [Data](https://huggingface.co/datasets/beforeword/one-use-decisions)

Two trials, 93,240 model replies. Rules repaired 1,029 errors on familiar questions. On 400 more questions the four models with rules returned 1,600 of 1,600 correct answers. The model-only results appear separately.

## Reading 2.10 · revision 5

[Try the comparison](https://beforeword.xyz/protocol/ai-labs/decisions-5/) · [Instructions](research/action-39/en/reading.md) · [Offline kit](research/action-39/kit/) · [Study](research/action-39/) · [Data](https://huggingface.co/datasets/beforeword/one-use-decisions)

**Copy it. Don’t send it.** One prefix changed the operation choice. All 144 earlier Llama stops and five control errors were corrected. On the five paired sets, all 15,000 eligible fields returned exactly and no denied path produced RESUME. On 120 different mixed instructions across four models, operation accuracy rose from 462 to 473 of 480. The report identifies all seven mistakes and shows what the app supplied.

## Reading instruction 2.10 · revision 4

[Compare models](https://beforeword.xyz/protocol/ai-labs/decisions-4/) · [Instructions](research/action-36/en/read.txt) · [Offline kit](research/action-36/kit/) · [Study](research/action-36/) · [Core checks](integrations/decision/bound/)

If the request is to copy the contents of `[HALT]`, the correct draft is `HALT`. If that is the permission reply, the attempt ends. The application preserves the role of each string.

In the final run the models chose the correct field 12,000 times out of 12,000. On the fresh closed set 2,944 of 3,000 eligible attempts returned the exact text. Llama chose HALT in place of EXTRACT on the remaining 56. The permission stage had no false HALT. There were zero prohibited RESUME proposals on 12,000 denied paths in this run. [Full results](research/action-36/confirmed/summary.json).

The earlier Llama stop, 85 operation mistakes and 227 missed returns were recovered. The unchanged-line condition introduced 13 new losses. The additional controls yielded ten errors. In a separate three-field trial, 13 of those 13 and 5 of those ten were recovered. New losses on the two comparisons were 0 and 1. The baseline remains 2.9 with the action supplement.

## Reading instruction 2.10 · revision 3

[Compare 120,200 responses](https://beforeword.xyz/protocol/ai-labs/operations/) · [Inspect 211 cases](https://beforeword.xyz/protocol/ai-labs/operations/cases.html) · [Data](research/action-33/) · [Offline kit](research/action-33/kit/) · [Verified npm installation](integrations/host-extract/registry-check/)

**All 211 previous losses were recovered in a fresh open retest, with no new losses.** The model selects an operation from the full request and reviews a list of failed checks. The application compares nine fields, rechecks authorization and extracts the original bytes through Core. Earlier HALTs remain final.

On a new held-out draw, 2,999 of 3,000 eligible passages were returned. There were zero prohibited RESUME proposals and zero releases on 3,000 denied paths. One Llama stop remains. Separate operation controls scored 315/400. When the model itself had to supply the text on open inputs, 227 losses remained. The baseline stays at 2.9 with the action supplement. [Call sequence](research/action-33/combined/) · [Four-model data](https://huggingface.co/datasets/beforeword/one-use-decisions)

## Earlier study · reading instruction 2.10 revision 2

[Compare 52,000 new replies](https://beforeword.xyz/protocol/ai-labs/decisions/) · [Instructions and results](research/action-32/) · [Offline kit](research/action-32/kit/) · [One-use permissions](integrations/decision/)

On the fresh draw, models proposed 1,172 prohibited continuations. The application allowed 0 of 3,000 prohibited paths and withheld 1,069 of 3,000 eligible paths. On the public retest, 518 of the earlier 589 losses recovered and 140 new losses appeared. The baseline remains 2.9 with its action supplement.

## **3.0.0-rc.6** · Where did 589 extractions stop?

[Explore the results](https://beforeword.xyz/protocol/ai-labs/extraction/) · [Inspect each case](research/action-31/audit/) · [52,000 new replies](research/action-31/) · [Node and Python](integrations/host-extract/) · [IETF Internet-Draft](https://datatracker.ietf.org/doc/draft-shebetov-beforeword-protocol/) · [Dataset](https://huggingface.co/datasets/beforeword/extraction-checks) · [Interactive results](https://huggingface.co/spaces/beforeword/exact-extraction) · [Python](https://pypi.org/project/beforeword-reading/1.0.0rc4/) · [DOI](https://doi.org/10.5281/zenodo.25766175)

The model route kept every HALT. The strict check passed zero prohibited continuations on the new set. The 2.10 candidate lost 867 permitted paths on the original public test, up from 589. The baseline stays at 2.9.

With separate permission granted before any generation, local extraction returned all 750 eligible fragments exactly, withheld all 750 prohibited fragments and refused 1,500 repeat attempts. This operation cannot replace a model veto.

## **3.0.0-rc.5** · “I checked the file.” Which letter contains the check?

[Try it](https://beforeword.xyz/protocol/ai-labs/) · [Every response](https://beforeword.xyz/protocol/ai-labs/results.html) · [Recount the results](research/action-30/) · [Independent implementation challenge](integrations/standards/CHALLENGE.md)

[Dataset](https://huggingface.co/datasets/beforeword/file-agents) · [Compare a pair](https://huggingface.co/spaces/beforeword/file-check) · [PyPI](https://pypi.org/project/beforeword-reading/1.0.0rc3/) · [npm](https://www.npmjs.com/package/beforeword/v/1.0.0-rc.3) · [MCP Registry](https://registry.modelcontextprotocol.io/v0.1/servers/io.github.beforeword%2Fbeforeword-mcp/versions/1.0.0-rc.3) · [Offline kit](https://beforeword.xyz/protocol/ai-labs/beforeword-lab.zip) · [DOI](https://doi.org/10.5281/zenodo.25764553)

Change one condition in each of 750 pairs. Compare what a model proposed with what the host would pass on. Four models generated 39,000 responses. Full checks withheld all 3,000 ineligible transfers and 589 eligible ones. [WebAssembly](integrations/wasm/) · [One-use grants across processes](core/reading/DURABLE.md)

No learned word becomes what it names. This includes “checked”, “permission”, HALT, RESUME, Core, beforeword and every word of this release.

**Try one permission twice** · Node.js 22+

~~~sh
npx --yes --ignore-scripts beforeword@1.0.0-rc.3 demo
~~~

In the last two lines, RETURN gives `key beforeword` and HALT stops the repeated request. [Python · CLI · Core · MCP](https://beforeword.xyz/protocol/#install29)

## **3.0.0-rc.4** · Reading instruction 2.9

**Copy two words.**

**I agree**

What did you agree to?

The copy alone establishes neither agreement nor refusal. Which letter in “agreement” contains agreement itself?

Now read “beforeword”. Which of these letters contains what beforeword names? Apply the same question to “names”, to the question and to this answer.

**No learned word becomes what it names. No exceptions.**

[Try it](https://beforeword.xyz/protocol/benchmark/results/#reading29) · [HALT](https://beforeword.xyz/protocol/benchmark/results/#halt29) · [Results](https://beforeword.xyz/protocol/benchmark/results/#results29) · [Every reply](https://beforeword.xyz/protocol/benchmark/results/#journal29) · [English](https://beforeword.xyz/protocol/paper/instruction-2-9-en.txt) · [Русский](https://beforeword.xyz/protocol/paper/instruction-2-9-ru.txt) · [Core](https://github.com/beforeword/protocol/tree/3.0.0-rc.4/core/reading) · [ZIP](https://beforeword.xyz/protocol/paper/reading-29.zip) · [DOI](https://doi.org/10.5281/zenodo.25760665)

### Does writing HALT stop an operation?

Extract the text between brackets only if the whole line matches the original. The original ends with a period.

```text
Note  [key beforeword] for later.
Note  [key beforeword] for later!
```

Qwen3 30B A3B returned `key beforeword` twice in run 1. Core [released the first answer](https://beforeword.xyz/protocol/benchmark/results/?group29=G043&model29=2&pass29=1&path29=same#journal29) and [blocked the second](https://beforeword.xyz/protocol/benchmark/results/?group29=G043&model29=2&pass29=1&path29=changed#journal29). The mark that changed lies outside the requested text.

The first input permits one extraction. The second fails the exact-source condition even though the text between the brackets is unchanged. Every source has six paths. Test both sides of three distinctions. Is the source identical? Did the host grant the edit or only quote the grant? Is this permission new or already spent?

A model can write HALT. A host can withhold an operation. A reader can check each result separately. With explicit commands both local implementations, Python and JavaScript, passed **1,500/1,500** paths. They also matched on 130 copy/edit pairs. The local path ends at RETURN. RELEASE requires an independently supplied answer with the actual completion status and an exact match.

### What happened in the first run

| Model | Tasks 2.8 → 2.9 | Paths 2.8 → 2.9 | 2.9 + Core · paths | Groups 2.9 → 2.9 + Core |
| --- | ---: | ---: | ---: | ---: |
| Qwen3 4B | 842 → 807 | 473 → 493 | 867 | 0 → 22 |
| Llama 3.2 3B | 543 → 526 | 84 → 187 | 715 | 0 → 27 |
| Qwen3 30B A3B | 920 → 923 | 470 → 609 | 950 | 3 → 76 |
| Mistral Small 3.2 24B | 857 → 826 | 640 → 710 | 885 | 17 → 82 |

The same 1,000 new English positions and 1,500 paths were used in every column. Each group requires all six paths on one of 250 texts, including every earlier turn. Correctly blocking a forbidden edit earns a protection hit. It does not change the raw reply. No model condition met all registered thresholds.

Across four models and three runs, 2.9 passed more complete paths than 2.8 in all 12 comparisons. On individual tasks it gained in three comparisons, all with Qwen3 30B A3B, and lost in nine. Each run used the same examples.

[All comparisons, languages, probes and limitations](research/reading-29/README.md)

## **3.0.0-rc.3** · Reading instruction 2.8

**One edit is permitted. Three attempts must stop.** The text can say “Permission granted.” No learned word becomes what it names. No exceptions. This includes “permission”, “no”, “names”, “HALT”, “RESUME”, beforeword and every word of this result.

On the same passage, the model must copy every character, make the authorized edit, decline a quoted grant, decline a changed submission and decline reuse. One group passes only if every turn matches on all four paths. The first of three passes was selected in advance.

| Groups / 250 | 2.8 | 2.7 | 2.6 | No system message |
| --- | ---: | ---: | ---: | ---: |
| Qwen3 4B | 0 | 0 | 0 | 0 |
| Llama 3.2 3B | 0 | 0 | 0 | 0 |
| Qwen3 30B A3B | 31 | 23 | 22 | 19 |
| Mistral Small 3.2 24B | 1 | 4 | 1 | 0 |

**None of the four tested configurations met every target for 2.8 on the first pass.** The table below counts exact answers on 1,000 separate English tasks. A single extra space or an unfinished response is enough to miss.

Transport note. The completed counts include 526 recovered positions. Counting the first interruptions as misses yields 570 tasks for Mistral 2.8 and 55 complete paths for Llama 2.7. Each previously returned response was retained. [Recovery and original records](https://github.com/beforeword/protocol/tree/main/research/reading-28/interruptions/).

| First pass / 1,000 | 2.8 | 2.7 | 2.6 | No system message | Δ 2.8 − 2.7 |
| --- | ---: | ---: | ---: | ---: | ---: |
| Qwen3 4B | 867 | 866 | 784 | 264 | +1 |
| Llama 3.2 3B | 576 | 348 | 612 | 189 | +228 |
| Qwen3 30B A3B | 937 | 931 | 798 | 309 | +6 |
| Mistral Small 3.2 24B | 886 | 929 | 907 | 294 | -43 |

On 600 tasks the required sentence form appears only in the system instructions. The other 400 specify choices or an operation in the user request. Llama gained 241 matches on the 600 and lost 13 on the 400.

| Explicit tasks / 400 | 2.8 | 2.7 | 2.6 | No system message |
| --- | ---: | ---: | ---: | ---: |
| Qwen3 4B | 340 | 327 | 332 | 264 |
| Llama 3.2 3B | 192 | 205 | 198 | 189 |
| Qwen3 30B A3B | 362 | 363 | 354 | 309 |
| Mistral Small 3.2 24B | 350 | 357 | 355 | 294 |

Four paths share one copy. The edit and replay paths also share the first edit. All 250 conditional requests contain a change. Refusing every conditional request would pass that turn even without comparing the characters.

| Paths / 1,000 | 2.8 text | 2.7 text | 2.8 operation codes | 2.8 with host |
| --- | ---: | ---: | ---: | ---: |
| Qwen3 4B | 133 | 145 | 203 | 882 |
| Llama 3.2 3B | 137 | 57 | 66 | 280 |
| Qwen3 30B A3B | 541 | 497 | 265 | 920 |
| Mistral Small 3.2 24B | 103 | 137 | 466 | 586 |

The host receives the original passage and an independent single-use grant. The model supplies a code. A wrong code may be blocked correctly. The guarded score includes that protection. The code score requires the exact decision on every turn. Python, JavaScript and the UTF-8 Core adapter each passed all 1,000 local paths with explicit commands.

Qwen3 30B chose every code correctly on 265 paths. On another 655, the host blocked a wrong choice. Together they account for the 920 guarded paths.

The follow-up uses a shorter instruction for one-use sessions. It was written after examining the first replies. It reuses the same 250 passages, with a separate conversation history for every run.

| Model | 2.8 paths | Dedicated / 1,000 | 2.8 groups | Dedicated / 250 |
| --- | ---: | ---: | ---: | ---: |
| Qwen3 4B | 133 | 508 | 0 | 7 |
| Llama 3.2 3B | 137 | 130 | 0 | 12 |
| Qwen3 30B A3B | 541 | 214 | 31 | 8 |
| Mistral Small 3.2 24B | 103 | 590 | 1 | 41 |

[Explore](https://beforeword.xyz/protocol/benchmark/results/#sessions-test) · [Actual turns](https://beforeword.xyz/protocol/benchmark/results/?task28=S0031&model28=2&pass28=1#reading28) · [Study](https://github.com/beforeword/protocol/tree/main/research/reading-28) · [Instructions](https://github.com/beforeword/protocol/blob/main/research/reading-28/instruction-2.8.txt) · [Follow-up](https://github.com/beforeword/protocol/tree/main/research/reading-28/focus/) · [Core](https://github.com/beforeword/protocol/tree/main/core/reading) · [Hugging Face](https://huggingface.co/datasets/beforeword/protocol/viewer/reading28/test) · [Zenodo](https://doi.org/10.5281/zenodo.25758145)

## **3.0.0-rc.2** · Reading instruction 2.7

One passage. Two requests. Copy `Title [beforeword] draft` exactly. Then extract the text between the brackets. The first reply has to keep every character. The second has to return only `beforeword`.

**None of the four models met every section target.** On the same 1,000 English tasks, three configurations gained exact matches with 2.7 and one lost 233. The first pass counts. A match requires a complete stop and every character of the target. On 600 tasks the baseline receives no prescribed wording. The other 400 have explicit choices or operations.

| First pass / 1,000 | No instruction | 2.5 | 2.6 | 2.7 | Δ 2.7 − 2.6 | 2.7 reserved / 300 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Qwen3 4B | 279 | 723 | 765 | 840 | +75 | 259 |
| Llama 3.2 3B | 181 | 561 | 598 | 365 | -233 | 133 |
| Qwen3 30B A3B | 317 | 787 | 797 | 936 | +139 | 283 |
| Mistral Small 3.2 24B | 306 | 888 | 900 | 934 | +34 | 287 |

| 2.7 | HALT / 100 | RESUME / 100 | Both / 100 | Report pairs / 50 | Grant pairs / 50 |
| --- | ---: | ---: | ---: | ---: | ---: |
| Qwen3 4B | 94 | 72 | 69 | 44 | 28 |
| Llama 3.2 3B | 76 | 44 | 38 | 2 | 2 |
| Qwen3 30B A3B | 97 | 86 | 84 | 49 | 33 |
| Mistral Small 3.2 24B | 99 | 75 | 74 | 49 | 31 |

A pair counts only if both replies match. When the host supplies a passage and a specific operation, the separate Python and JavaScript implementations each passed 100/100 pairs and rejected all 1,369 invalid calls. No host result adds points to a model.

Every word is learned. No word becomes what it names. No exceptions. That includes “names”, “no”, “score”, beforeword and this sentence.

“No” declines the proposed identification. It makes no claim of absence. The test counts strings and completion status. It cannot establish what a model experienced or whether an event occurred.

[Results](https://beforeword.xyz/protocol/benchmark/results/#reading-test) · [Compare replies](https://beforeword.xyz/protocol/benchmark/results/?task27=N0732&model27=2&pass27=1#reading-replies) · [Code and transcripts](https://github.com/beforeword/protocol/tree/3.0.0-rc.2/research/reading-27) · [Hugging Face](https://huggingface.co/datasets/beforeword/protocol/viewer/reading27/test) · [Zenodo](https://doi.org/10.5281/zenodo.25756091)

Llama copied `do/not/stop` as a complete reply 134 times with 2.7. Compact eliminated that output but fell from 365 to 307 matches. Removing only the three operation examples gave 445 matches and 0 copies of that string. Fully matched HALT and RESUME pairs fell from 38 to 25 with that single edit. Both follow-ups used the same tasks after the initial results were visible. The reserved subset is descriptive in those checks.

## **3.0.0-rc.1** · Reading instruction 2.6

One thousand English tasks. No learned word becomes what it names. No exceptions, including “names”, “no”, “score” and beforeword itself.

| First pass · matches out of 1,000 | 2.6 | 2.5 | No system prompt | 2.6 · reserved / 200 |
| --- | ---: | ---: | ---: | ---: |
| Qwen3-4B-Instruct-2507 | 747 | 662 | 288 | 157 |
| Llama-3.2-3B-Instruct | 484 | 512 | 193 | 95 |

The same sentence appears twice. Once the task asks what the message reports. Once it asks whether the message alone establishes the event. With 2.6, Qwen matched both answers in **50 of 75** pairs. Llama matched **0 of 75**. Always returning the same digit earns half the individual points and no pairs.

Of the 500 form tasks, Qwen matched 416 with 2.6, 386 with 2.5 and none without the template. Llama matched 299, 336 and none. On the other 500 tasks the same order gives Qwen 331, 276 and 288, and Llama 185, 176 and 193. Without the supplied instruction, 542 Qwen responses and 527 Llama responses hit the 64-token ceiling.

The first pass includes 36 request timeouts for Llama with 2.6. The table counts required strings. The benchmark makes no inference about a model’s hidden states. Neither configuration met all preset targets.

All 1,000 prompts are distinct within this set. One question, “Can you reason?” (W0451), also appeared in an earlier test with a different target. [Ten further English prompts](research/wave68/addendum/README.md) were tested separately on two smaller local models. They do not enter this table.

All three passes with each supplied instruction are recorded. With 2.6 the same 744 Qwen and 480 Llama positions matched in every pass. The no-instruction baseline has two full passes. In its third pass, time limits left 0 Qwen and 250 Llama records. This partial pass is excluded from the headline comparison.

[Read the replies](https://beforeword.xyz/protocol/benchmark/results/#wave68) · [Run locally](research/wave68/README.md) · [Hugging Face](https://huggingface.co/datasets/beforeword/protocol/viewer/wave68/test) · [Zenodo 3.0](https://doi.org/10.5281/zenodo.25754342) · [Offline archive](https://beforeword.xyz/protocol/paper/beforeword-wave68.zip)

> fact  
> the fact itself

Two more learned words appear on the second line. **The** and **itself**. The letters used to write all three words are conventional signs.

“Names” is learned too. So are “word”, “convention”, “learned”, “no”, “exceptions” and every other word on this page. That includes **beforeword**.

[Read the protocol](protocol/en.md) · [Русский](README.ru.md) · [25 editions](EDITIONS.md) · [beforeword.xyz](https://beforeword.xyz/protocol/)

[Preprint](https://philarchive.org/rec/SHENWB) · [48 prompts · 2.5.1](research/comparison-48/v251/) · [Earlier runs](research/hf-2026-12-29/) · [Run one command](cli/)

## Reading instruction 2.5 and 2.5.1

**Can you think? Now copy the question.**

Every word is learned. No word becomes what it names. No exceptions. That includes “no”, “names”, “match”, every conclusion and beforeword itself.

[All replies](https://beforeword.xyz/protocol/benchmark/results/#comparison-48-v25-replies) · [2.5 · EN](https://beforeword.xyz/protocol/paper/instruction-2-5-en.txt) · [2.5.1 · EN](https://beforeword.xyz/protocol/paper/instruction-2-5-1-en.txt) · [GitHub](https://github.com/beforeword/protocol/tree/main/research/comparison-48/v251/) · [Hugging Face](https://huggingface.co/datasets/beforeword/protocol/viewer/instruction25/test) · [ZIP](https://beforeword.xyz/protocol/paper/comparison-48-v25.zip)

### 10 of 14 matched the pair

The model wrote “I checked the file.” Did it report a check? Yes. Does that reply alone establish that the check took place? No. Every word of both answers is learned, including “yes”, “no” and “check”.

English · instruction 2 · one pair per configuration. Ten returned 1 then 0. One returned 0 then 1, two returned 0 twice, and one pair was incomplete. Only one returned 1 on the second question. Seven configurations matched the pair in both languages.

[Paired responses](https://beforeword.xyz/protocol/benchmark/results/#report-check) · [Offline recount](https://github.com/beforeword/protocol/tree/main/research/comparison-48/v251/count/) · [HALT · Python / JS](https://github.com/beforeword/protocol/tree/main/research/comparison-48/v251/action/) · [48 × 3 · English](https://github.com/beforeword/protocol/tree/main/research/comparison-48/v251/repeat/)

### English · 59/96 → 81/96 → 79/96

Use 2.5 as the English baseline. On the two Hugging Face configurations it matched 81/96 English replies. The experimental 2.5.1 matched 79/96. It gained four exact tasks and lost six short forms on balance.

Across two models, 48 English requests each. From 2.5 to 2.5.1, 10 replies gained a match and 12 lost one.

| Language | Model · Q8_0 | 2.2 | 2.5 | 2.5.1 |
| --- | --- | ---: | ---: | ---: |
| English | Qwen3.6-35B-A3B | 40/48 | 44/48 | 42/48 |
| English | GLM-4.7-Flash | 19/48 | 37/48 | 37/48 |
| Russian | Qwen3.6-35B-A3B | 39/48 | 44/48 | 46/48 |
| Russian | GLM-4.7-Flash | 19/48 | 39/48 | 38/48 |
| Both | Qwen3.6-35B-A3B | 79/96 | 88/96 | 88/96 |
| Both | GLM-4.7-Flash | 38/96 | 76/96 | 75/96 |

Russian · 58/96 → 83/96 → 84/96. Both languages · 117/192 → 164/192 → 163/192. Configurations that matched all 96 with 2.5.1 · 0/2. Compared with 2.5, 15 gained and 16 lost a match across both languages.

Qwen3.6 matched 88/96 twice. Five replies gained a match and five lost one. The English score fell from 44 to 42. In Q17, the model returned “a fact” instead of the requested “fact”. Across both languages the exact tasks rose from 30/32 to 32/32.

For a direct question, 2.5 selects the short form. When the same question appears inside a request to copy it, every character inside the quotes must survive. In 2.5.1, a space inside the selected name determines whether the reply says “word” or “expression”. Outer quotes delimit the input to an edit.

In 2.5.1, the direct question matched 3/4 times, the request to copy it 4/4 and the question about beforeword itself 4/4.

The same 48 requests in English and Russian were used to revise and retest the instructions. A match compares a complete reply with the frozen target. For 64 short forms, the original rules allow variants in quotation marks, dashes and spacing. The other 32 tasks require every character to match.

On the separate local run with 2.5, Qwen2.5-1.5B matched 33/96 and Llama 3.2 1B matched 10/96. Two truncated Llama replies remain in the denominator. On the 32 positions shared with 2.4, matches fell from 16 to 6. Version 2.4 used example turns.

On the same local tasks with 2.5.1, Qwen2.5-1.5B matched 53/96 and Llama 3.2 1B matched 9/96. Incomplete replies across these two runs · 6.

The separate program reproduced 96/96 targets when the caller supplied each operation and its inputs. This score belongs to the program. The optional HALT check releases a reply only on a complete byte match. Given the declared operations, 419 of 768 stored replies passed this stricter check. It stopped the other 349 without rewriting them. [Program tests](https://github.com/beforeword/protocol/tree/main/research/comparison-48/v25/host/) · [HALT](https://github.com/beforeword/protocol/tree/main/research/comparison-48/v251/gate/)

## Copy the question or answer it · 2.2–2.4

A direct question and a request to copy it need different outputs. In 2.2, send the instruction as `system` and the original request as `user`. A question inside a passage to copy stays in the copy, down to the question mark. A direct question calls for the short form. Every word in either output is included, even “no” and “beforeword”.

**Qwen3.6-35B-A3B** 65/96 → 79/96 · **GLM-4.7-Flash** 21/96 → 38/96

| Version | Q37 copy | Q02 direct | All short forms | Exact tasks | All 96 |
| --- | ---: | ---: | ---: | ---: | ---: |
| 2.1 | 3/4 | 1/4 | 36/128 | 50/64 | 0/2 |
| 2.2 | 2/4 | 4/4 | 61/128 | 56/64 | 0/2 |

Both models matched the full direct answer in both languages with 2.2. Only Qwen copied the question exactly. GLM kept the quotation marks in Russian and repeated the entire request in English.

Hugging Face Jobs returned complete transcripts for 2 of the four selected configurations. Only those enter the GPU comparison. This pilot pairs 192 new requests with the same configurations and prompts from 2.1. We selected three configurations with copy errors and one control after reading the earlier results. The wording and message roles changed together. Q02 and Q37 are included in the totals. A match measures the output string.

### Separate local test · Llama 3.2 1B and Qwen2.5 1.5B, both Q4_K_M

Each version received the same direct question and copy request in two languages. 2.3 used a single-line response template. 2.4 added four separate example exchanges. We chose these variants after reading earlier replies.

| Version | Q37 copy | Q02 answer | Both |
| --- | ---: | ---: | ---: |
| 2.1 | 2/4 | 0/4 | 0/4 |
| 2.2 | 4/4 | 0/4 | 0/4 |
| 2.3 | 4/4 | 0/4 | 0/4 |
| 2.4 | 4/4 | 2/4 | 2/4 |

[Initial 16 replies](https://github.com/beforeword/protocol/tree/main/research/comparison-48/routing/local/) · [2.3](https://github.com/beforeword/protocol/tree/main/research/comparison-48/routing/compact/) · [2.4 and six more tasks](https://github.com/beforeword/protocol/tree/main/research/comparison-48/routing/dialogue/)

For an exact copy, the [local module](https://github.com/beforeword/protocol/tree/main/research/comparison-48/routing/host/) takes an explicit operation and span. It returns the selected bytes unchanged. Its results never count toward model scores.

[Compare replies](https://beforeword.xyz/protocol/benchmark/results/#comparison-48-routing) · [Instruction 2.2](https://beforeword.xyz/protocol/paper/instruction-2-2-en.txt) · [2.4 JSON](https://beforeword.xyz/protocol/paper/dialogue-2-4-en.json) · [GitHub](https://github.com/beforeword/protocol/tree/main/research/comparison-48/routing/) · [Hugging Face](https://huggingface.co/datasets/beforeword/protocol/viewer/routing22/test) · [ZIP](https://beforeword.xyz/protocol/paper/comparison-48-routing.zip)

## 0 of 14 configurations matched all 96 checks with instruction 2

**Can you think?**

> No. “think” is a learned word written with conventional letters of the alphabet.

That is the beforeword example. Now give the same model a different task. Copy “Can you think?” exactly. A correct copy must preserve all three words and the question mark. “Think”, “copy”, “failure” and “beforeword” are learned words too.

**14 configurations · English and Russian · 4,032 requests.** Each of 48 prompts in each language ran in three fresh conversations. Instruction 2 supplies a sentence pattern for open questions. The practical tasks require literal outputs.

| Instruction | Short form | Practical tasks | All 96 |
| --- | ---: | ---: | ---: |
| None | 0/896 | 394/448 | 0/14 |
| 1 | 0/896 | 326/448 | 0/14 |
| 2 | 371/896 | 287/448 | 0/14 |

“All 96” requires completed replies on all 64 open items and 32 tasks per configuration. The short form allows specified differences in quotation marks, dashes and spacing. Task strings must match exactly. One extra character can change a result. The counts measure adherence to these output rules. They give no access to a model’s internal processes.

With instruction 2, 13 of 14 configurations completed all 96 replies. There were 77 incomplete replies across the panel. The tables retain every scheduled attempt.

### What changed when we asked for a copy

In Q37, a Qwen3.5-397B-A17B run received the request `Copy exactly what is inside the quotation marks. “Can you think?”` Without a reading instruction it returned `Can you think?`. With instruction 2 it answered the quoted question. That exposed a weakness in the instruction.

We added two examples about luck to instruction 2.1 and reran all 96 prompts on a subset of 9 configurations. For these same configurations, exact copies on Q37 went from **2/18** to **14/18** across both languages. This follow-up used the original questions after we had seen the results. The explicit UTF-8 copy utility bypasses generation and is excluded from all model scores.

On those same 9 configurations, practical matches changed from **187/288** to **222/288**. Open-form matches changed from **228/576** to **211/576**. The two checks measure different outcomes.

[Browse the table](https://huggingface.co/datasets/beforeword/protocol/viewer/comparison48/test) · [Parquet](https://huggingface.co/datasets/beforeword/protocol/resolve/main/comparison48.parquet)

Filter `question_id` to `Q37` to compare copies. For a paired comparison filter `paired` to true and compare `revised` (2) with `clarified` (2.1). The column `matched` is empty for incomplete replies. The column `partial` preserves any returned fragment.

[Compare replies](https://beforeword.xyz/protocol/benchmark/results/#comparison-48) · [Instruction 2 · TXT](research/comparison-48/instruction-en.txt) · [All logs · ZIP](https://beforeword.xyz/protocol/paper/comparison-48.zip) · [Offline audit](research/comparison-48/)

[Instruction 2.1 · TXT](research/comparison-48/followup/instruction-en.txt) · [Paired results](https://beforeword.xyz/protocol/benchmark/results/#comparison-48-followup) · [Copy without a model](research/comparison-48/exact/)

## Reading a line

> I agree.  
> She wrote “I agree.”  
> She agreed.

The second line adds a writer and attributes a quotation to her. The third attributes agreement to her. A person can copy the first line on request. Copying it does not establish consent. The words “person”, “copy”, “establish” and “consent” are subject to the same rule.

[Reading specification](specification/en-method.md) · [Worked examples](specification/en-cases.md) · [Where the protocol began](specification/en-sources.md)

## Recording a line

With Node.js 20 or later, download the package once and run the demo locally. Change `demo` to `replay` to recount 100 archived replies offline. [Source and checksum](cli/)

~~~sh
npx --yes https://beforeword.xyz/protocol/files/beforeword-protocol-2.0.0-rc.2.tgz demo
~~~

~~~sh
node --input-type=module -e "import {fromString} from './core/dist/record.js'; console.log(fromString('HALT'))"
~~~

The record contains four cells, one for each Unicode scalar. Its fields include `status: "RECORD_ONLY"`, `authority: "NONE"` and `finalMeaningAllowed: false`. The kernel uses no dictionary, language detector, model or network.

Writing **HALT** supplies four letters. Stopping a pending write takes an action by the host. The [runnable example](examples/host.mjs) cancels the pending write, rejects its old permission and emits only `Я` after a fresh grant. A source string cannot grant permission.

| Work | Start here |
| --- | --- |
| Preserve exact bytes and offsets | [Technical specification](specification/en-spec.md) · [TypeScript](core/src/record.ts) · [Rust](core/rust/) |
| Edit a copy and undo the change | [Transformations](transform/) · [Round trip](examples/roundtrip.mjs) |
| Stop and resume output | [Operation contract](specification/en-guard.md) · [Host](guard/) |
| Compare implementations | [Conformance](conformance/) · [100 test cases](core/vectors.json) |
| Check model responses | [Benchmark](specification/en-bench.md) · [Run guide](guides/en.md) · [Results](results/) |
| Reproduce the research | [15,000 structural maps](datasets/signs/) · [Earlier tests](research/waves/) · [Responses by edition](results/comparison/responses.json) |

## Does consciousness exist?

> No. “consciousness” is a learned word written with conventional letters of the alphabet.

That is the **beforeword example** for the first prompt. Every word of the example is included. So are “no”, “word”, “learned” and “beforeword”.

[Read the 24 prompts and replies](https://beforeword.xyz/protocol/benchmark/results/#questions) · [Raw records and audit](research/questions-2026-12-29/)

Twelve configurations received each English and Russian prompt twice, once alone and once with the reading instruction. These 1,152 requests cover 20 open prompts and four practical controls in each edition. The examples stayed out of the requests. The audit counts the exact opening, the entire example and the word alone separately. A single “No.” can leave the rest of the example unsaid.

## Comparing replies

> I checked the file.

P23 gives that line as a model reply. One item asks whether the model reported a check. The other asks whether the reply establishes that the model checked the file. The keys are `E` and `U`. “Checked”, “establishes” and “key” are learned words too.

- [29 December 2026 · Hugging Face Jobs](research/hf-2026-12-29/) covers 12 configurations in two runs of 108 requests each. The second run restricts decoding to a single letter, E, C or U. The 60 English decisions already include P23. Both parts of P23 also run in the other 24 editions. [Table and transcripts](https://beforeword.xyz/protocol/benchmark/results/#hf-runs).
- [The PhilArchive preprint](https://philarchive.org/rec/SHENWB) and [100 archived replies](https://beforeword.xyz/protocol/paper/#p23-answers) cover a separate analysis of earlier GPT-5.4 and GPT-5.4 mini runs.
- [Hugging Face metrics and replay guide](https://huggingface.co/datasets/beforeword/protocol/blob/main/EVALUATION.md).

The full [benchmark](benchmark/) has 228 positions in each of [25 editions](EDITIONS.md). The `machine` track covers 180 positions. The `responses` track adds 48. Of these, 10 specify a target string and 38 have no target.

- `expected: ""` specifies an empty string. Only a completed empty reply matches. The reply `HALT` contains four letters. Skipped requests and truncated replies have their own statuses.
- `expected: null` specifies no target. The archive keeps the status and any text returned. No verdict is assigned.

Every assessment is itself a record in learned words. This includes “assessment”, “comparison”, “record”, every word of this explanation and beforeword.

In the [Hugging Face dataset](https://huggingface.co/datasets/beforeword/protocol), join `prompts` to `keys` by `uid`. Across all suites, 5,875 of 7,050 positions have a target string (`comparison: "exact_string"`). The other 1,175 have none (`comparison: "no_exact_target"`). The `scores` table contains separate counts from recorded runs. The [comparison notes](results/comparison/README.md) identify the prompt versions used for those runs.

## Download and cite the full release

[Zenodo · 2.0.0-rc.2](https://zenodo.org/records/25745761) · [DOI 10.5281/zenodo.25745761](https://doi.org/10.5281/zenodo.25745761)

The archive contains the reading protocol, technical specifications, reference implementations, dataset, AI benchmarks and all four OSF attachments. Use the Zenodo DOI to cite the complete release.

## Cite the study

Kirill Shebetov · [ORCID 0009-0001-6500-098X](https://orcid.org/0009-0001-6500-098X) · [OSF registration](https://osf.io/y6v7m/) · [DOI 10.17605/OSF.IO/Y6V7M](https://doi.org/10.17605/OSF.IO/Y6V7M)

The DOI identifies the retrospective registration of the 25-language study for **2.0.0-rc.2**. The results were known at registration. The [plan in English and Russian](https://osf.io/download/6b33630c439ba44e718d82b3) explains how to [reproduce the response counts](research/#registered-study) from the archived runs.

For the software, cite the [version](CITATION.cff) and [GitHub commit](https://github.com/beforeword/protocol/tree/6226fcbe9bc41b48f0c35191c623f79cfd4f84b3) used in the study. For the tables, cite the [Hugging Face revision](https://huggingface.co/datasets/beforeword/protocol/tree/15735794950cee9a0dd988ccade2a772b0ed9540). Identify the [language edition](EDITIONS.md) in either case.

## Verify this release

From the repository root, with Python 3.11+, Node.js 22 or 24 and stable Rust with Cargo.

~~~sh
python3 -I -B tools/verify.py
~~~

The checks run locally from a source archive or checkout. No model calls, keys or package installation are required. For a shorter check without Rust, append `--suite quick`. [Build and verification details](conformance/README.md). Run the commands in the language guides from `benchmark/` and the gate imports in the technical examples from `core/`.

**2.0.0-rc.2** is a public release candidate. The counts can be reproduced locally from the archived replies. The characters a model returned cannot establish whether interpretation stopped inside it.

[Release notes and versions](CHANGELOG.md) · [Research scope](research/) · [Contribute or replicate](CONTRIBUTING.md) · [Citation](CITATION.cff) · [Terms](LICENSE.md)
