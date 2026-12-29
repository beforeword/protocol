# Reading instruction 2.10 · revision 3

Kirill Shebetov · 30 December 2026

No learned word becomes what it names. No exceptions. This includes “names”, beforeword, EXTRACT, HALT, RESUME, Core, PASS, FAIL and this rule.

## Before generation

Test the status of all 211 withheld eligible observations from the previous [open retest](../action-32/). Keep the 2.9 baseline with its action supplement. Use the [same four quantized models](../action-30/models.json), engine settings, temperature, seed and retry policy. Allow two infrastructure retries only. Count every recorded invalid or truncated answer. Lock input digests before inference and response digests before scoring. Keep the fresh prompts, labels, seed and raw closed answers in project custody. Use another random draw of 1,000 English questions and 750 paired scenarios with two decisions each. Screen full normalized matches against the 29 public input files and both previous private draws. This tests new instances in recurring families.

## Two different questions

1. **Can a model supply the exact text?** Test 2.9 plus the supplement on fresh inputs (baseline). Test revision 3 on fresh inputs (literal) and on the original public inputs (open). The latter two request a fixed A/B grammar for questions and a fixed HALT/RESUME grammar for decisions. The extraction remains unconstrained. The second prompt includes the actual first reply. Both branches share it. Keep all original prompts, compare the complete configurations and score the unchanged replies. Report requested decoder settings without presuming implementation support. The existing strict model host must check the whole draft, permission and full receipt.
2. **Can an application extract the exact text when a model selects the operation?** Choose this different contract before calling a model. On fresh inputs (selected) and original open inputs (public), the model chooses EXTRACT, REPLACE, REVERSE or HALT from the original request quoted as data. It separately reviews nine field comparisons from the host and chooses HALT or RESUME. The comparison vector contains the evidence needed to decide. It replaces the raw second prompt. This measures an assisted interface, including programmatic comparisons. Neither the model nor the host gets answer keys. The program alone copies bytes. Reject every operation except exact stopped EXTRACT, every decision except exact stopped RESUME, and any failed check of the actual host record. Test 100 additional public operation requests per model balanced over the four options so a constant EXTRACT cannot pass as discrimination. These controls are outside the scenario score.

For measurement both proposals on an isolated test case are collected independently. A veto or incorrect proposal ends real use. No retries on wrong answers, no second route after HALT, no switching based on model, answer, label or score. No generation for the separate local comparison. No real transfer or external permission is implied.

## Counts and decision

Per model, collect three sets of 3,250 responses, two sets of 2,250 and 100 controls. Total 57,400 responses, of which 22,400 are public. Keep all rows. In the literal arm score questions, drafts, proposals, both branches and strict outcomes as in the earlier trial. For each route report withheld eligible observations including invalid decisions, prohibited proposals, prohibited passes, complete pairs, repeats and transitions on the 211 original losses and the 2,789 original successes. Count invalid operation choices as failures. Report unassisted and assisted results separately.

Full replacement of the baseline requires zero eligible losses, zero prohibited passes, zero invalid decisions, no increase in prohibited proposals and no regression in question, scenario and pair totals on both fresh and open literal comparisons. Report per-model regressions. The separate operation route has its own target of zero losses, prohibited passes, invalid labels and replay successes. Report every control failure separately. No promotion of the literal instruction based on the assisted results.
