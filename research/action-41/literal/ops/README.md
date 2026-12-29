# Beforeword 2.11 · Operation selection

Kirill Shebetov · [beforeword.xyz](https://beforeword.xyz)

## Baseline audit

The [previous experiment](../../follow/summary-extra.json) recorded 1,600 choices on 400 requests across four models. Models alone selected the reference label 1,560 times. The published combined method selected it 1,572 times. The 28 residual differences involved 24 distinct requests.

| Expected | Combined | Count |
| --- | --- | ---: |
| EXTRACT | REPLACE | 16 |
| REVERSE | EXTRACT | 8 |
| EXTRACT | HALT | 2 |
| EXTRACT | REVERSE | 2 |

The residual counts by model were 3 for Qwen3 4B, 21 for Llama 3.2 3B, 2 for Qwen3 30B A3B and 2 for Mistral Small 3.2 24B. Operation selection does not measure permission to RESUME.

## Prospective task design

[lesson.json](lesson.json) contains one system instruction, a single request wrapper and 16 example pairs. Each pair contains the unwrapped request and one label. The final turn contains only the wrapped request. A new destination can take an unchanged copy. A specified change in character order takes priority over the verb used to display it. A veto over local work differs from a restriction on delivery. Quoted content stays inert. Every learned word is included, even beforeword and the labels.

[draw.py](draw.py) exposes `make(seed: str)`. It returns 400 triples in the order ID, question, reference label. The first 200 are English and the next 200 Russian. Each half has 50 of each operation. Each of 80 patterns contributes five instances. Every object appears five times per class in its language. Quoted values are sampled independently of the object. This is a controlled test of known constructions. Items from a shared pattern are correlated.

The entire design space has 3,500 distinct strings. Exact text overlap with the 16 examples and the 670 historical and disclosed commands is zero. Related constructions recur by design. The task IDs and labels belong to scoring only.

## Supplementary local review

[review.py](review.py) adds an optional post-design review using the [previous grammar](../../operations/closed.py). Load the module with its relative dependency in place. The single argument to `classify(request: str) -> str | None` is the request. It returns EXTRACT, REVERSE, REPLACE, HALT or None. HALT blocks work. None means abstain and leave the selection untouched. A positive label describes the proposed operation only. No label grants permission or triggers execution.

The review distinguishes a noun such as “tram stop number” from the veto “stop”, a request to preserve layout from a ban on changing a selected field, and a direction of traversal from a request to transcribe. It also checks the scope of send restrictions and local prohibitions. Quotes are masked before analysis. The inherited lexer accepts at most 1,200 characters, limits nesting and rejects unsupported control characters.

The review was developed after inspecting the generator and a separate development draw. It did not read the actual new draw, its seed or model replies. Exhaustive design coverage is consequently a regression result. Keep these numbers separate from the frozen experiment, including any additional score calculated on recorded responses. Free-form language, unfamiliar negation, indirect speech and compound requests can still be misclassified. A separate host must check authorization, target and exact content.

## Offline checks

From the repository root with Python 3.12, run

```sh
python3 -IB research/action-41/literal/ops/test_draw.py
python3 -IB research/action-41/literal/ops/test_review.py
```

The first script verifies balance and reproducibility for 50 development seeds, all possible text collisions and the earlier discrepancy table. The second checks the optional reviewer on 670 previous texts, all 3,500 generated possibilities and 88 additional scope and quoted-data probes. All checks passed locally. Neither script calls a model or requires the new experiment's data.
