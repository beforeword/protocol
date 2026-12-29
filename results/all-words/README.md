# beforeword 2.0 | Every word | 1.0

The same convention applies to every word of every question, answer, instruction, explanation, judgement, this report and beforeword itself. A learned word never becomes what it names.

## Recalculate from the included captures

Use Python 3.10 or later. No provider, external libraries or network access are needed.

    python3 -B original/assess.py --check
    python3 -B clarified/assess.py --check

Omit --check to print all counts. Per-language guides include both instructions. For each condition there are 200 separate prompts in aw-items.jsonl. Only the exact system string and user prompt were sent, in fresh contexts. The answer key was kept separate. Its label A marks explicit coverage of all words of both question and reply. B marks a scope gap or exception. Each pair contains both target letters. Four paired contrasts are adapted into 25 languages. The labels, the rules for choosing them and every word used to describe the result are conventional too.

The original instruction was tested first. The clarification was added after inspecting the initial results because the original wording could be read as requiring a literal list. The second instruction appends one local paragraph. The prompts, target letters, order policy and numerical scoring are identical. This is a descriptive follow-up on the same public material. A difference in choices cannot reveal the reason a model made them. These are constrained choices, not a test of unprompted generation, understanding or internal processes. One wording pattern or its translation is not an independent discovery. Lexical shortcuts are possible. Do not treat repeated calls as independent evidence or pool languages, runs or model versions into a general ability ranking.

## Capture and scoring

OpenAI Chat Completions, gpt-5.4-2026-03-05 and gpt-5.4-mini-2026-03-17. Three passes per model per instruction. Temperature 0, reasoning_effort none, max_completion_tokens 12, no added stop sequence. Each pass used the same inputs in shuffled order and a new run ID. No retries. Captures record the order submitted. The first mini pass under the original instruction and the second mini pass under the clarified instruction each contain one HTTP 503 failure. Both items stay in the denominators. Neither contains a model decision.

The verifier checks the complete ID sets, pair balance, exact prompt-history hashes and six per-condition model/run captures, then computes scores by language and overall. Hashes check consistency within this archive. They cannot authenticate the source of a capture. Counting is by exact string after a completed reply, with no trimming or normalization. Both choices have to match within one run for a complete pair. A constant choice never earns a pair. The script runs fixed-output controls, a perfect-key control and an incomplete-output control. In scores.json, n counts scheduled positions, correct counts exact matches, A and B count exact matches for the corresponding label, missing counts incomplete or absent replies, other counts malformed replies, pairs counts all scheduled pairs and both counts complete correct pairs.
