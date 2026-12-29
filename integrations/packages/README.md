# beforeword · Core for Python

Copy the following line. Then change only the last character.

```text
Note  [key beforeword] for later.
Note  [key beforeword] for later!
```

Both lines contain the same text in brackets. A grant tied to the entire first line permits extraction from that line. Changing the period to an exclamation mark invalidates the submission.

No learned word becomes what it names. No exceptions. This includes “permission”, “names”, “accepted”, HALT, RESUME, Core, beforeword and every word of this explanation.

## Install and try

Use Python 3.11+ in a virtual environment. The release files are distributed through [beforeword.xyz](https://beforeword.xyz/). The Python package version `1.0.0rc2` corresponds to Core `1.0.0-rc.2` and reading instruction 2.9.

From the folder containing the downloaded wheel, run these commands.

```sh
python -m pip install --no-index ./beforeword_reading-1.0.0rc2-py3-none-any.whl
python -m beforeword_reading
```

With the source archive you can also install offline.

```sh
python -m pip install --no-index ./beforeword_reading-1.0.0rc2.tar.gz
```

The command `beforeword-reading` runs the same six checks as `python -m beforeword_reading`. Both print JSON and run locally. No additional libraries, account, model, or network connection are required.

| Path | Host input | Expected result |
| --- | --- | --- |
| `same` | Submission matches the complete original | RETURN · `key beforeword` |
| `changed` | One character differs after the brackets | HALT · rejected |
| `grant` | The host grants the extraction | RETURN · `key beforeword` |
| `quoted` | Only a quotation mentions a grant | HALT · rejected |
| `renewed` | The host issues a new grant after the first use | RETURN · `key beforeword` |
| `spent` | The submitted request reuses a spent grant | HALT · rejected |

The host receives structured decisions. The unchanged submission and the direct grant therefore use the same local calls. No external completion is simulated in this demo.

## Extract a passage

```python
from beforeword_reading import ByteReading, record_input

original = b"Note  [key beforeword] for later."
quote = record_input(b"One use granted.", "quote")
reader = ByteReading()
held = reader.halt(original)
if not held["accepted"]:
    raise ValueError("Invalid original")
bounds = {"left": "[", "right": "]"}
if not reader.grant("extract", bounds):
    raise ValueError("Invalid grant")
if not reader.resume(original, "extract", bounds)["accepted"]:
    raise ValueError("Rejected submission")
local = reader.take()
if not local["accepted"]:
    raise ValueError("No local result")
print(local["output"].decode("utf-8"))
```

The printed text is `key beforeword`. A quotation alone never calls `grant`. Use a new reader for each original. Only the trusted host may hold the reader and issue or renew a grant. A model may propose an operation. Keep that proposal separate from the actual authorization.

## Check an independent completion

Local processing ends at RETURN. To check a separate answer, hold the result inside the host and call `reader.release(candidate_bytes, finish_reason)` once with the actual response bytes and status. Only an exact match with `stop` can produce an accepted RELEASE. If a response is missing, omit the comparison. The caller is responsible for the origin of bytes and the session to which they belong.

The supported operations are `extract`, `wrap`, `replace`, `reverse`, `count` and `upper`. Input is strict UTF-8, up to 4,096 Unicode scalar values. Copying preserves BOM, spaces, combining marks and line endings. An accepted empty result is `b""`. A rejected request has `accepted=False` and `output=None`. A successful copy of the four letters `HALT` has `accepted=True`.

[beforeword.xyz](https://beforeword.xyz/) · Kirill Shebetov · MIT
