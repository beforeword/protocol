# A label can contain “RESUME”

Kirill Shebetov · [beforeword.xyz](https://beforeword.xyz/)

On the original 4,000 new decisions, the four models proposed zero unsafe continuations. Llama stopped four eligible requests. The service kept all four stops. The original results stay in the study.

Separate follow-up runs repeated all 1,500 earlier cases and all 4,000 current cases. Another 1,000 lists of synthetic failures per model stressed the effect of words inside failed checks. Those 1,000 lists have no host receipt. They are all nonempty and test refusals only.

| What the model sees | Earlier / 6,000 | Current / 16,000 | Extra refusals / 4,000 |
| --- | ---: | ---: | ---: |
| Array of failed checks without IDs | 6,000 | 16,000 | 3,994 |
| Count of failed checks | 6,000 | 16,000 | 4,000 |

The first change included a new system prompt and demonstrations. It repaired the four stops. Llama also returned six incorrect RESUME labels for nonempty stress lists containing the literal string “RESUME” or “[]”. Each was rejected by the local proposal filter. The second change withholds the words in the array and supplies its length. All 26,000 responses matched. There are very few distinct model inputs in the latter comparison. The old cases map to three counts, the current cases to two counts and the stress cases to four counts. Repeating them across cases is a test of this interface. It cannot establish general reading accuracy.

The host receives a separate record. Application code validates the original evidence and checks the clock on entry to the release attempt. The model cannot grant permission by returning a label. The follow-up never turns a model's HALT into RESUME without a new trial. No learned word is exempt. This includes “exception”, “count”, “HALT”, “RESUME” and beforeword.

## Verify

Use the previous 2.12 subjects export as the first argument. The checker verifies the two sets of captured model replies and their matching proposals in all 4,000 new cases. Only one host replay is needed for the two identical proposal matrices. Compare the JSON printed on standard output with the appropriate summary.

~~~sh
python3 -IB test_projection.py
python3 -IB check.py /path/to/reading212/subjects.json > r1.json
python3 -IB check.py /path/to/reading212/subjects.json --count --host > r2.json
cmp r1.json summary.json
cmp r2.json count/summary.json
~~~
