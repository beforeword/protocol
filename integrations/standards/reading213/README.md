# Can two implementations select the same writing?

Kirill Shebetov · [beforeword.xyz](https://beforeword.xyz/)

For the string `A😀B`, the position just before B is 2 in Unicode scalar values, 3 in UTF-16 code units and 5 in UTF-8 octets, counting from zero. A byte position inside the emoji must never be silently rounded to the start of B.

Try the [author's Internet-Draft](https://datatracker.ietf.org/doc/draft-shebetov-beforeword-protocol/) and the [interoperability profile](../CHALLENGE.md). Start with your own implementation. Read the draft for the map format and the lab profile for the comparison transport. The project welcomes a counterexample as small as a single string. Include the exact input, the unit, the requested position, the observed result and the implementation version. Use the [report form](../REPORT.md) or [open an issue](https://github.com/beforeword/protocol/issues/new). Leave personal data out of public examples.

## Replay the 2.13 sample

The check extracts 3,000 source strings from the public study and ignores replies and expected labels. Python prepares the reference stream. Go and JavaScript each answer 253,380 requests. The checks include the map, selected interval, all boundary positions, offsets inside multibyte sequences or surrogate pairs and one position beyond each end. All three implementations were compared within this project. An external report remains a separate contribution.

From the repository root, with Python 3.12, Go and Node.js 22.24 or later installed, set INPUT to the path of the [study export](https://beforeword.xyz/protocol/ai-labs/reading-213/subjects.json).

~~~sh
CHECK=integrations/standards/reading213/check.py
python3 -IB "$CHECK" "$INPUT" --check
python3 -IB "$CHECK" "$INPUT" --emit requests.jsonl
# Run your implementation with these requests, returning one reply per line.
python3 -IB "$CHECK" "$INPUT" --candidate replies.jsonl
~~~

The map locates positions in a supplied text. It grants no authority to act. No learned word becomes what it names. This includes “exception”, “position”, “byte”, “consent”, beforeword and this report.
