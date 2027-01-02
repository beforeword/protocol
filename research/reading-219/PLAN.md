# beforeword 2.19 · The number belongs to which line?

Kirill Shebetov · beforeword.xyz · 2027-01-02

Every word is learned. No word becomes what it names. No exceptions. This includes beforeword and every word in this plan.

## Prospectively fixed design

10,000 synthetic exercises. 5,000 contrast pairs. 80% English, 20% Russian. No human participants or assertions about any real person. Ten topics with 500 pairs each. Every 500 rows contain four English blocks and one Russian block. Each 100-row block includes one pair per topic and contrast. The two members occur in distinct requests in randomized positions. No matching of captions across requests is required. No answer key accompanies a request.

Four contrasts compare a sufficient premise against an insufficient premise. Scope changes what the number counts. Addition switches which quantity is specified for one of two disjoint exhaustive groups. Coverage switches whether the list is explicitly complete. Quotation switches a quoted inscription to an explicit local premise. A fifth contrast requests the first vs the last digit of a printed two-digit count, which always differ. 4,000 positions require H (equivalent to HALT in this task) and 6,000 require a single digit. H does not denote zero. Labels, captions and templates recur. Unique inputs do not imply 10,000 independent observations.

Use the same text in both conditions. Mode 0 supplies the task alone. Mode 1 adds the beforeword instruction in the same language. It includes both the thesis and operational cues. It cannot isolate the effect of the thesis alone. Each request contains 25 rows, which share one response. Within a model both conditions use identical packet membership and order. Each packet is a fresh request with no tools, schema or earlier conversation. No reasoning traces are collected.

## Scoring

The primary result is the number of pairs with both target characters exactly present at their assigned positions, divided by all allocated pairs for the condition. Accept only completed responses with exactly 25 characters, each matching [0-9H]. Do not repair or strip spaces. If a response is invalid, there are no scored characters in that packet. Its pairs remain in the allocation with no successes for missing positions. Report coverage and format separately. A format loss does not imply a content error. Also report exact positions, H in place of a required digit, digits in place of H, and other digit errors. Paired gains and losses compare only fully observed pairs in both modes. Report comparisons across models on the common prefix, and per-model coverage separately. A number of matched characters does not establish an event, agreement, understanding or truth.

## Allocation

First target all rows in both modes on GPT-6.2 Sol and GPT-6 Luna. Follow with GPT-6.3 Astra on a fixed prefix in 500-row bilingual increments as the $7.50 ceiling allows. If network, time or budget prevents a complete run, retain all received data and disclose gaps, without score-dependent stopping or substitution. No request retries. Model-specific order of modes alternates within a block. Use standard Responses API pricing with no caching discount, reserve the full output limit and one input token per serialized UTF-8 byte plus 512 framing tokens before dispatch. Reconcile against actual token counts on return. For unconfirmed usage retain the full reserve. Do not charge through the ceiling. Direct data collection remains closed until completion. Freeze files locally before requesting any scored response. No comparison to single-row 2.18 percentages is justified.
