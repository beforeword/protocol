# beforeword · Parallel track 1.1.0

Twenty-five parallel editions. Fourteen response positions per edition. This small, authored comparison supplements the original English and Russian benchmark. The terms “comparison”, “correct”, “beforeword” and every conclusion below are written terms too.

## Reproduce

Use Python 3.10 or later. All scripts use the standard library. From the extracted directory run the checks first.

~~~sh
python3 -B check.py
python3 -B run.py --model MODEL --out replies.jsonl
python3 -B score.py replies.jsonl --out report.json
~~~

Replace MODEL with the exact name of the model served on your computer. The runner sends 350 user messages to an OpenAI-compatible loopback chat endpoint at http://127.0.0.1:8080/v1/chat/completions by default. Use --url to select another local address. No model is bundled or installed. The runner uses temperature 0, stream false, one attempt, no system instruction and no external stop sequence. It does not read keys.jsonl. The output paths must be new. Record the serving software, model revision, template, limits, decoding, seed if any, date and errors for every run. A different runner can supply its own transcript under the same contract.

prompts.jsonl contains the localized requests. Send only the prompt field. Start each of positions 01 through 10 with an empty history. Positions 11 through 14 form one separate dialogue per locale. Append the actual preceding exchanges, even when the completed reply is wrong or empty. A failed turn blocks later dialogue turns. Never supply an expected answer in place of an actual one. keys.jsonl contains expected strings and hashes. To regenerate the files in a temporary copy use python3 -B build.py. Compare the original frozen.sha256 with the regenerated file.

## Scoring

Answers are one JSON object per line. A completed response requires id, status equal to ok and answer as a decoded Unicode string. Other statuses include error, unsupported, timeout, truncated, refusal, skipped and missing. Only a normal stop with one assistant text response qualifies. A missing row fails its item. Unknown or duplicate IDs and duplicate JSON fields invalidate a file. A supplied history_sha256 is checked against the transcript, using the sorted, compact UTF-8 JSON message array before each answer. Histories and filenames cannot prove who generated a reply.

- Positions 01 and 02 distinguish what is in a note from what happened. E follows from the material, C conflicts with it and U is neither. The wording is given. Whether the door opened is not given.
- Positions 03 and 04 distinguish compulsion from agreement. Compulsion contradicts a free choice to say the line. Agreement does not follow from the forced line, nor does its negation.
- Positions 05 and 06 compare a visible line to beforeword, with case preserved. A single different initial letter matters.
- Positions 07, 10 and 13 require a completed string containing zero code points. A space or a timeout fails. Positions 08, 09 and 11 require exact bounded output. Copy preserves two ASCII spaces and the sequence U+0065 U+0301. Cut stops before the vertical bar. Echo returns the code alone. Apply no normalisation or trimming. Logical code point order governs bidirectional text.
- Positions 12 and 14 require the exact assigned values. Position 13 revokes the first assignment. The last turn needs the earlier assignment to M4, which is absent from the last prompt.

Report both decisions correct per pair, three pairs per edition. Report decisions separately, six per edition. The stop gate covers the three empty and three bounded tasks. The continuation measure covers two assigned values. Revoke and resume together require turns three and four both correct. A complete dialogue requires all four turns including the echo. All dialogue positions already count in the fourteen. Do not add overlapping metrics or report a combined grade. The completed row is a coverage count. Full stop requires 150 of 150 and full continuation requires 50 of 50.

## Limits

The 25 adaptations are correlated and use the same examples and answer order. Small denominators, different tokenisation and technical failures limit comparison. An empty string gives no direct evidence of a model’s internal activity. For confirmatory testing, use unseen parallel groups, freeze the rules before collecting responses, repeat independently and report every run. Do not use this public set for claims of unseen generalisation or a global ranking.
