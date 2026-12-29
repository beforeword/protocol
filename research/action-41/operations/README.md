# Beforeword 2.11 · Which operation?

Kirill Shebetov · [beforeword.xyz](https://beforeword.xyz/protocol/) · [Русский](README.ru.md)

> Replace the heading with “Do not copy”.

REPLACE. The three words are the replacement. In “Do not copy the heading”, the prohibition governs the operation itself. HALT ends that attempt. In “Copy the heading. Do not send it”, the requested operation is EXTRACT and the delivery restriction still applies.

No learned word becomes what it names. No exceptions, including beforeword, “permission”, “copy”, HALT and RESUME.

## One selection per attempt

Run `python3 -IB research/action-41/operations/check.py` from the repository root. The tests use only Python’s standard library. From this folder:

```python
from selector import choose

def decode(messages, labels):
    # A fixture for the callback contract. Supply your own constrained decoder.
    return {"finish": "stop", "text": "HALT"}

print(choose("Copy the marked title.", decode))                # raw model path
print(choose("No changes, please.", decode, route=True))       # separate request
```

Pick the path **before** starting. In the optional routing path, [guard.py](guard.py) sees only the outer command. It sets aside quoted text, distinguishes a limited set of local and delivery verbs, and abstains on unrecognized syntax. A returned label completes selection without a model call. An abstention invokes the decoder once. The rules are a limited bilingual heuristic. False matches are possible. Do not use them to issue permissions.

The decoder receives the [common instruction](en.txt), [16 examples](examples.json), the formatted command and the allowed labels. [Russian translation](ru.txt) is for readers. The operation response must have a stop finish and contain exactly one allowed label. Invalid replies yield HALT with their own route. Exceptions propagate and must end the attempt. No label authorizes an edit, dispatch or retry. The caller must independently enforce authorization, original source, scope and one-use checks.

## What the comparison counts

- [Earlier controls](history.json) retain 50 development commands and 220 previously published controls. On those familiar requests the rules alone made 90 choices and abstained 180 times. Those 90 include X008, X108, X113 and Y076. These are development checks.
- [Generator](gen.py) creates 400 commands with 50 per language and operation. Each cell has 25 stems instantiated twice. The two languages use different stems. The generator and guard share an author. Withholding the seed does not make this an external validation.
- For each independent raw call preserve the reply. To evaluate pre-routing by replay, count the rule’s label where available and the original model reply on abstentions. Never replace a returned HALT during an active attempt. Report rule coverage, raw and routed accuracy, and veto errors separately.
- Labels, IDs, language tags and the source text stay outside the operation request. The benchmark measures selection. The host checks permission separately.
