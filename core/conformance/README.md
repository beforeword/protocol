# Using the fixtures in another implementation

Read [vectors.json](../vectors.json) as strict UTF-8. The integer `format` identifies the layout of this fixture file. `protocol` and `transformProtocol` identify the two wire contracts. IDs are unique across all three arrays. Preserve each decoded scalar, member order for wire comparisons, all whitespace within strings and the original byte sequence given in lowercase `hex`. Empty hex encodes zero bytes.

## records

Decode `hex` and run the three projections. A successful row gives complete `expected.record`, `expected.structure` and `expected.compact` objects. Expand the compact map and compare with the coordinate map. Restore the full map and compare with the input bytes. For `error` rows the record, coordinate, compact and byte-session adapters must reject the same sequence. `error.offset` points to the first byte of the first malformed sequence.

## transforms

Start from `hex` and cross-check the decoded `source`. Traverse `actions` in order. `open` records the initial state. `reload` serializes and deserializes the current session. For any other `method` pass the current session first and then the positional `args`. Use the returned session for the next action.

Each action includes three expected results.

| Member of `expected` | Comparison |
| --- | --- |
| `projection` | Full text and all source and view ranges, including zero-length spans |
| `history` | Decoded history. For a wire check use compact JSON with the supplied member order and ECMAScript string escaping. The cursor counts applied steps. |
| `boundaries` | For each axis (`source` or `view`), array index `i` stores the expected `mapBoundary(projection, axis, i)` result. Both limits are inclusive. |

Check the recovered original bytes at each step, including after reopening a history. An edit after undo can leave the earlier session usable while the new session has no redo branch.

## errors

For rows with `source`, open that string first. If present, apply all edits in `setup` as a single step. Prepend a first argument to `args` as follows.

| Method | First argument when `source` is present |
| --- | --- |
| `rangeOf`, `boundaryAt` | The session's original full record |
| `mapBoundary` | The current projection |
| `apply`, `commit`, `revert` | The session |

For other rows pass `args` directly. In this array only, recursively interpret `{"utf16Units":[...]}` as exact UTF-16 code units, including unpaired surrogates. `{"sharedHex":"..."}` represents a `Uint8Array` backed by shared memory. An untagged JSON array stays an ordinary array. A `deserialize` argument is the actual JSON string to parse.

Compare the error class and code. Record errors include an offset or `null`. Invalid UTF-16 offsets count code units in the supplied string. `NOT_BOUNDARY` repeats the requested offset on the selected axis. Transform errors omit the offset. Verify that a rejected command leaves the prior history unchanged. Shared storage and invalid JavaScript argument types are checks of the JavaScript adapter.

## How the expected results are made

[reference.py](reference.py) uses the supplied Wave 64 Python decoder and Wave 65 Python projection code. It checks the original 65 record fixtures, uses explicit active edits and expected text for each scenario, and derives the transaction list by comparing successive active sets. It enumerates boundary contributions and checks a twelve-state scenario against the original timeline. Additional error cases specify the expected class, code and offset directly.

Run `python3 -B conformance/reference.py` from the kit root to check the fixture bytes with Python 3.12. Only `--write` replaces the file. The Node runner reads fixed expectations and never regenerates them. This checks the cases in this kit and does not certify another implementation.
