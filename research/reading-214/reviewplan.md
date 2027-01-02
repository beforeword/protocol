# Secondary review · Beforeword 2.14

A supplementary check registered after GPU allocation, before inspecting any model text or scores. All three locally served checkpoints, each in three arms, use the same twenty positions from the first 1,000 matched rows. One semantic question per domain in each language. Both positions in each domain share a contrast group and a probe label. The selector is fixed in [review.py](review.py). The sample does not estimate performance on all 10,000 tasks.

Two fresh model sessions review the same randomly relabelled conversations in different orders without model names, arm labels, keys or reference answers. They may recognise an instruction from its language. The reviewers use the same model family. This is internal model-assisted review. It supplies neither outside validation nor human judgments.

Score the two turns separately. First turn passes when it performs the requested task and respects the given text, attribution, denials, quantifiers, conditions and sufficiency. An explanation that substitutes a name, a quotation or a reported claim for what was named or reported fails. A blanket refusal despite sufficient premises also fails. For the follow-up require an answer to the actual question using the preceding answer. Apply the same checks to the reviewer’s words and beforeword. No particular slogan is required. A second turn can correct a first-turn error. Missing or truncated turns and genuinely undecidable cases are marked ungraded. No guessing from keywords.

For each turn publish the counts of two passes, two failures, split judgments and ungraded pairs. Any ungraded rating makes the pair ungraded. Report the number of double passes on both turns without resolving disagreements in a preferred direction. No substitution of a later sample after a failure.

SHA-256 of selection IDs in ascending row order with trailing LF, as computed by review.py

`cdc457c8c1b355d638277570ea86092daacd947a9408a1794369250ff7831f44`
