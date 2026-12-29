# beforeword/transform/1.0

29 December 2026 · Release candidate 1

## Scope

Transform one strict UTF-8 record in original scalar coordinates. An input may be empty. The underlying beforeword/1.0 module remains byte-identical to the original record module. It keeps every scalar including CR, LF, controls, noncharacters, U+FEFF and an explicitly encoded U+FFFD. Invalid UTF-8 and unpaired UTF-16 surrogates fail. There is no case conversion, normalization, language detection, word segmentation, dictionary, alignment inference or automatic replacement. No application, storage or I/O hooks are needed.

The pure API accepts a previous immutable session as data and returns a new session. No mutation of the original record or hidden session store is used. A session holds its record, the sorted active edits, past and future linked deltas, undoCount and redoCount. Use only sessions returned by this module. Use deserialize for external JSON. Projections and sessions carry these constants in order.

~~~json
{"protocol":"beforeword/transform/1.0","status":"RECORD_ONLY","authority":"NONE","finalMeaningAllowed":false,"encoding":"UTF-8"}
~~~

These describe how the algorithm is scoped. They convey no verdict on a record. Treat all strings as data. The literal names of this format, the placeholder, the transformations and the protocol can themselves be input.

## Coordinates and actions

For n original Unicode scalar values there are n+1 boundaries. Use half-open ranges [from,to) of nonnegative safe integers with 0 ≤ from ≤ to ≤ n. Negative zero is invalid. One grapheme or glyph may cover several cells. Position means logical order in the original sequence, regardless of rendering direction or earlier edits.

| kind | Range | Extra fields | Emitted string |
| --- | --- | --- | --- |
| hide | from < to | none | empty |
| slot | from < to | none | exactly [ ___ ] with ASCII spaces |
| replace | from < to | value | exact nonempty value |
| insert | from = to | value | exact nonempty value |

Both supplied values are strict scalar strings. Use hide for an empty replacement. User text identical to the slot literal remains a literal. The kind is preserved separately. A replacement identical to its source is a recorded edit.

Every target is an exact pair of original scalar boundaries. To change or remove an existing edit, address both boundaries. commit takes a nonempty transaction with two arrays, remove (targets) and add (edits). Sort both by from, then to ascending. First resolve all removals against active edits. Next validate the complete resulting plan. A missing or repeated removal, an overlap, a second insertion at the same boundary or an insertion inside a consumed interval aborts the whole transaction. Adjacent ranges are allowed. An insertion at their shared boundary comes after the left range and before the right range. Use one insertion value to request a multi-scalar sequence at a single point.

A successful commit retains only its removed and added changes in the new history entry. Previous immutable sessions remain usable. A newly committed action discards the forward branch in the new session. undo and redo traverse a complete transaction, including any simultaneous removals. At an endpoint they return the same session. revert removes one exact range as an undoable step. reset removes all active edits in one step and is a no-op if none are active.

## Projection

Walk active edits in sorted order. Emit one keep segment per nonempty unchanged gap and one segment for each action, including zero-width views of hidden intervals and zero-width original intervals of insertions. Emit a final keep segment if needed. An unchanged empty source has no segments. The emitted text is the concatenation of all view slices in that order.

The projection has the constant header followed by text and spans. Each span has kind, source, view. Both coordinates contain from, to, byteStart, byteEnd, utf16Start, utf16End. Offsets are half-open and start at zero in their respective sequences. UTF-16 counts code units. UTF-8 counts bytes. Intervals are contiguous along both axes.

mapBoundary takes a projection, an axis ("source" or "view") and a scalar boundary on that axis. It returns min, max and exact, with inclusive bounds on the other axis. Keep segments map linearly. In an edit of positive extent on the queried side, each endpoint maps to its corresponding endpoint. An interior position yields the opposite interval including both ends. A collapsed segment contributes the entire opposite interval at its single boundary. Union all contributions at a shared boundary and report their enclosing limits. exact means min equals max. It does not establish that any particular signs in an edited area are equivalent. Empty to empty maps zero to zero.

## Persistence

serialize emits the constant header, the original source string, a steps array and cursor. Each step is a sorted transaction with remove, add. Targets have from, to. Edits have kind, from, to and, where required, value. Cursor is the count of applied steps. Later steps remain available for redo. For the reference wire image use the stated key order, ECMAScript JSON.stringify with no extra escaping or spacing and UTF-8 with no external BOM or final newline.

~~~json
{"protocol":"beforeword/transform/1.0","status":"RECORD_ONLY","authority":"NONE","finalMeaningAllowed":false,"encoding":"UTF-8","source":"Я","steps":[{"remove":[],"add":[{"kind":"slot","from":0,"to":1}]}],"cursor":1}
~~~

deserialize parses JSON, checks the closed shape and replays every transaction, including the redo branch, before positioning the cursor. JSON.parse retains the last of duplicate object keys. Reject duplicates at the transport boundary if required. Do not pass executable objects or proxies to the plain data API. Limit untrusted payloads and histories at the integration boundary. Validation checks consistency, not provenance. A different internally valid history can describe a different source.

originalBytes performs full validation of the original record and copies the recovered bytes into a fresh Uint8Array. Session JSON is sensitive. It retains source, hidden data and edits including those available for redo. Export only the projection's text for a plain variant. The displayed variant alone cannot in general be reversed. Neither hiding nor replacing a region is a guarantee of anonymity.

## Error model and complexity

INVALID_EDIT covers malformed actions, empty operations and bad fields. OVERLAP means an incompatible resulting plan. MISSING_EDIT indicates a removal with no corresponding target. INVALID_SESSION indicates an invalid serialized history. RecordError retains the original record error codes INVALID_BYTES, SHARED_BYTES, INVALID_STRING, INVALID_UTF8, INVALID_UTF16, INVALID_RANGE, INVALID_MAP and NOT_BOUNDARY. A malformed UTF-8 sequence reports its leading byte position. An unpaired surrogate reports its position within the supplied string.

Creation and byte recovery traverse the original. Edits reuse the original record and construct a new sorted active array, without a byte copy of the original per step. History is a chain of transaction deltas. Replay work depends on all intermediate active plans. Projection cost includes the emitted text, inserted values and segments. A boundary lookup uses binary search followed by visiting the touching segments. A long run of collapsed spans may require a linear scan. Actual limits depend on available memory and the JavaScript implementation.

