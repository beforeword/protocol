# Returning to 2.12

Kirill Shebetov · [beforeword.xyz](https://beforeword.xyz/)

These 26,000 responses revisit disclosed inputs. They are separate from the 20,000-task comparison. The four pinned models each answered 2,000 earlier reading questions, 500 self-application questions and 1,500 permission cases under 2.13. An additional response to each reading and self-application question selected the option text under a constrained grammar. The latter measurement is exploratory and stays outside the 2.13 scores.

| Earlier tasks | Wrong to right | Right to wrong | Correct with 2.12 | Correct with 2.13 |
| --- | ---: | ---: | ---: | ---: |
| Reading | 1,577 | 829 | 5,562 / 8,000 | 6,310 / 8,000 |
| Self-application | 199 | 116 | 1,580 / 2,000 | 1,663 / 2,000 |
| Permission | 51 | 0 | 5,949 / 6,000 | 6,000 / 6,000 |

The original baseline had 6,342 correct reading choices. The difference after this revision is 32. All 51 previous Llama RESUME errors became HALT. These changes compare two runs. The model weights match. The earlier server used build 13741 and this retest used build 13810. Changes in the results cannot be attributed solely to the prompt.

To repeat the count, download the [original 2.12 export](https://beforeword.xyz/protocol/ai-labs/reading-212/subjects.json) and run the following from this directory.

~~~sh
python3 -IB evaluate.py /path/to/subjects.json recount.json
cmp summary.json recount.json
~~~

The reader can check each job ID in jobs.json. Reconstruct prior.json from the id, lang, kind and text fields of the earlier read, self and gate items, in order. previous.json pins the exact file bytes. Run compare.py alongside the engine files to collect new responses. The separate [retrospective parser](../reading/) works on a disclosed grammar. Its results are local decisions and convey no new model score.

After disclosure the checker also pinned the full 2.12 export, including the previous scores and reference labels, for exact recounts.
