# beforeword · Core for Python

Copy the following line. Then change only the last character.

```text
Note  [key beforeword] for later.
Note  [key beforeword] for later!
```

Both lines contain the same text in brackets. A grant tied to the entire first line permits extraction from that line. Changing the period to an exclamation mark invalidates the submission.

No learned word becomes what it names. No exceptions. This includes “permission”, “names”, “accepted”, HALT, RESUME, Core, beforeword and every word of this explanation.

## Install and try

Use Python 3.11+ in a virtual environment. Version `1.0.0rc3` adds a WebAssembly adapter alongside the native Python API. The native API uses only the standard library.

Install the pinned release from PyPI.

```sh
python -m pip install beforeword-reading==1.0.0rc3
python -m beforeword_reading
```

For an offline installation, choose one local archive.

```sh
python -m pip install --no-index ./beforeword_reading-1.0.0rc3-py3-none-any.whl
# or
python -m pip install --no-index ./beforeword_reading-1.0.0rc3.tar.gz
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

## Optional WebAssembly adapter

On platforms with a Wasmtime 51.0.0 wheel, install the extra in the same virtual environment.

```sh
python -m pip install 'beforeword-reading[wasm]==1.0.0rc3'
```

Each call starts a fresh instance of the included module. The example extracts `x` from `[x]`. Byte strings use lowercase hexadecimal.

```python
from beforeword_reading.wasm import run

bounds = {"left": "[", "right": "]"}
row = run({"id": "local", "steps": [
    ["halt", "5b785d"],
    ["grant", "extract", bounds],
    ["resume", "5b785d", "extract", bounds],
    ["take"]
]})
print(row["results"][-1])  # ['RETURN', True, '78']
```

`python -m beforeword_reading.wasm` reads one trusted UTF-8 JSON object per line from standard input and writes one reply per line. Use a string ID, 1 to 64 steps per request and at most 262,144 bytes per line excluding LF. The host constructs the steps. Never accept a list of steps from a model or an untrusted client. A new call starts over, so this adapter cannot prevent replay across calls. No input is sent over the network.

[JSON Lines contract and test inputs](https://github.com/beforeword/protocol/tree/main/integrations/interop) · [WebAssembly source](https://github.com/beforeword/protocol/tree/main/integrations/wasm)

## По-русски

Для обычной работы достаточно Python 3.11 или новее и пакета `beforeword-reading==1.0.0rc3`. Команда `python -m beforeword_reading` показывает шесть примеров. Для WebAssembly установите вариант `[wasm]` по команде выше. `python -m beforeword_reading.wasm` читает по одному объекту JSON в строке. В примере `78` обозначает байт буквы `x`. Каждый вызов начинает новый сеанс. Разрешение задаёт код, управляющий сеансом. Цитата разрешения его не подменяет.

Ни одно выученное слово не становится тем, что оно называет. Без исключений, включая «разрешение», RETURN, beforeword и все слова этого пояснения.

[beforeword.xyz](https://beforeword.xyz/) · Kirill Shebetov · MIT
