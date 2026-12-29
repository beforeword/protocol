## One local extraction with persistent tickets

Use Python 3.11+, SQLite 3.37+ on local POSIX storage and a supported Wasmtime 51.0.0 platform. The `host` and `wasm` extras install the same runtime.

```sh
python -m pip install 'beforeword-reading[host]==1.0.0rc4'
```

Only a trusted application may select this operation before generation. Never switch to it on a model refusal, timeout, missing answer or operator stop. Enforce a veto in the application and cancel any outstanding ticket with `app.cancel(ticket)`. The receipt below is synthetic. Authenticate the reader separately and obtain its independent snapshot.

```python
from pathlib import Path
from tempfile import TemporaryDirectory
from beforeword_reading.host import LocalHost

with TemporaryDirectory() as folder:
    path = Path(folder) / "host.db"
    app = LocalHost(path, create=True)
    request = dict(run="8", file="notes", revision="a")
    ticket = app.issue(dict(source="A [beforeword]  Z", request=request), "local-extract-once")
    receipt = dict(request, source="A [beforeword]  Z", status="ok", coverage="full")
    evidence = dict(grant="active", used=False, receipts=[receipt])
    print(LocalHost(path).take(ticket, evidence))  # {'step': 'RETURN', 'output': 'beforeword'}
    print(app.take(ticket, evidence))  # {'step': 'HALT', 'output': None}
```

In use, retain a private database. Create it once and reopen it without `create=True`. Protect the unencrypted database, private 64-byte tickets and clock. Tickets expire after 300 seconds. The ledger holds up to 4,096 distinct request triples without reuse. Use only the fields shown. Each identifier must be nonblank and at most 512 UTF-8 bytes. The original must have one ordered pair of ASCII brackets and up to 4,096 Unicode scalars. An empty extraction returns `""`. One changed space outside the brackets in the receipt blocks both attempts. A crash after commitment can lose a reply. On storage failure stop without automatic retry. RETURN supplies local text only.

Локальное извлечение выбирает доверенное приложение до генерации. При запрете оператора отмените билет. Остановка модели или отсутствие ответа не дают разрешения сменить маршрут. В примере квитанция синтетическая. Её происхождение приложение проверяет отдельно. Храните базу в закрытом постоянном каталоге, создайте один раз и открывайте повторно без `create=True`. При сбое хранилища остановите операцию без автоматического повтора.
