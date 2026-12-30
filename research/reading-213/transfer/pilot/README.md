# Development runs on prior material

Kirill Shebetov · [beforeword.xyz](https://beforeword.xyz/)

The first five clusters encountered in each historical family and language supplied 600 tasks. Each pilot model completed four prompts on both languages and a Russian-only short format prompt, 2,700 replies per model. No new test questions entered this step. These trials informed the choice of format and the conservative margin rule. They are outside the main comparison.

[Results](results.txt) show model slot, prompt name, language, total, direct matches and matches under the final two-order rule. Slot 0 is Qwen3 4B and slot 1 is Llama 3.2 3B. On the plain prompt the two-order rule changed 467 to 472 and 385 to 437 respectively. The English Qwen result went down by five. Check the full tables for the other prompts.

Use Python 3.12 and the original [2.13 data](https://beforeword.xyz/protocol/ai-labs/reading-213/subjects.json).

~~~sh
python3 -IB report.py /path/to/subjects.json > recomputed.txt
cmp results.txt recomputed.txt
~~~

The exploratory runner recorded a clipped integer when the alternate score fell outside the returned list. The published calculation treats that boundary and missing scores as unavailable. The frozen measurement runner tags these cases directly. The letter stays in the record. No learned word is exempt, including “letter”, “exception” and beforeword.
