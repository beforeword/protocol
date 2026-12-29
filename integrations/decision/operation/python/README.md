# Durable operation host

Kirill Shebetov · [beforeword.xyz](https://beforeword.xyz/) · [Node contract](../README.md) · [Python source](operation.py) · [Tests](test_operation.py)

Choose this route **before generation**. The model proposes an operation and a decision. The host extracts the bytes. Neither the operator's veto nor a failed model reply permits a retry or a switch to the [draft route](../../python/README.md).

## Require application authorization before generation

Use [ScopedOperationHost](scope.py) when the application must authorize a specific operation **before either model call**. The [JavaScript adapter](../scope.mjs) uses the same three arguments. Supply the policy and the application's own plain string `"EXTRACT"` separately. Keep both outside the model input. A source, a receipt, a model reply or the word `beforeword` cannot supply this authority.

1. Authenticate the request and resolve its allowed operation in trusted application code. Missing permission stays missing. Never default to `"EXTRACT"`.
2. Call `issue(data, POLICY, operation)` once. On `None`, stop without contacting the model. A well-formed new request with a wrong or missing authorization is reserved and cancelled. Its `(run, file, revision)` remains spent across restarts. Malformed input rejected before reservation does not consume a triple.
3. Only after issuance, request the two model responses for this ticket. The independent model operation must still be exactly `EXTRACT` with finish `stop`. The decision must be exactly `RESUME` with finish `stop`. Supply the existing operator and receipt evidence to `take`. Cancel an abandoned request. Never change routes after a refusal.

The scoped adapter uses a separate session scope in the same one-use ledger. The original and scoped hosts cannot use each other's tickets. Configure every worker for the chosen route. The wrapper cannot authenticate a caller or prevent trusted code from using another database. Reservation and cancellation are two transactions. If interrupted after reservation, the request ID is already occupied and the private denial ticket was never returned. A failed reservation before commit cannot guarantee retirement. Withhold output on any storage failure.

### Полномочие приложения до обращения к модели

В [ScopedOperationHost](scope.py) приложение до обоих вызовов отдельно передаёт политику и разрешённую операцию. Значение `"EXTRACT"` должно прийти из проверенных полномочий приложения. Его нельзя подставлять по умолчанию, брать из исходника, квитанции или ответа модели. Слово `beforeword` исключения не получает.

1. Вызовите `issue(data, POLICY, operation)`. При `None` остановитесь до обращения к модели. Для нового корректного входа отсутствие или несовпадение полномочий приводит к резервированию и погашению билета. Тройка `(run, file, revision)` остаётся занятой после перезапуска. Вход, отклонённый до резервирования, тройку не занимает.
2. Только после выдачи билета запросите у модели выбор операции и решение. Нужны точные ответы `EXTRACT` и `RESUME`, у обоих завершение `stop`. Передайте в `take` также решение оператора и данные квитанции. Для отмены служит `cancel(ticket)`. Отказ не разрешает переход на другой маршрут.
3. Используйте одну локальную базу и один выбранный режим во всех процессах. Билеты нового и прежнего режимов взаимно не принимаются. Проверка вызывающего приложения остаётся за владельцем системы. Резервирование и отмена проходят в двух транзакциях. При сбое после резервирования тройка уже занята, внутренний билет отклонённого запроса не выдаётся. До фиксации первой транзакции погашение не гарантировано. При сбое хранилища выдача запрещена.

## Try it offline

Use Python 3.11+, SQLite 3.37+, a private local POSIX directory and the Wasmtime Python package (tested with 51.0.0). Run the example from the repository root. It uses synthetic evidence and reopens the ledger before taking the ticket.

```python
from pathlib import Path
from tempfile import TemporaryDirectory
from integrations.decision.operation.python import ScopedOperationHost, POLICY

with TemporaryDirectory() as directory:
    db = Path(directory) / "operations.db"
    issuer = ScopedOperationHost(db, create=True)
    request = dict(run="r1", file="note", revision="1")
    source = "Note [e\u0301]  later."
    data = dict(request=request, source=source)
    allowed_operation = "EXTRACT"  # Synthetic application permission for this example.
    ticket = issuer.issue(data, POLICY, allowed_operation)
    if ticket is None:
        raise RuntimeError("Stop before model calls")

    # Only now would the application request both replies for this ticket.

    receipt = dict(request, source=source, status="ok", coverage="full")
    evidence = dict(
        operator="allow",
        operation=dict(text="EXTRACT", finish="stop"),
        decision=dict(text="RESUME", finish="stop"),
        host=dict(grant="active", used=False, receipts=[receipt]),
    )
    worker = ScopedOperationHost(db)
    assert worker.take(ticket, evidence) == dict(step="RELEASE", output="e\u0301", reason="exact")
    assert issuer.take(ticket, evidence) == dict(step="HALT", output=None, reason="repeat")

    denied = dict(data, request=dict(request, run="r2"))
    assert issuer.issue(denied, POLICY) is None  # Missing application permission.
    assert worker.issue(denied, POLICY, "EXTRACT") is None  # Already retired.
```

Use `cancel(ticket)` before a claim to withdraw a pending authorization. A rejected, cancelled or already claimed ticket cannot be used again. Always check the returned step. Empty text can be a valid release.

## Separation and costs

- Keep one dedicated ledger for `model-operation-once`. The [Core ledger](../../../../core/reading/durable.py) checks a mode-specific identifier derived from this policy and the pinned module digest on every transaction. The operation and draft adapters reject each other's databases, policies and tickets. A separate ticket prefix and scope bind each claim. This relies on trusted application code and storage.
- Only plain-data validation helpers are shared with the Python draft route. No draft is accepted or synthesized. An exact stopped `EXTRACT`, exact stopped `RESUME`, operator approval, active unused grant and one complete matching receipt are required. The application checks Core's private return against [Wasmtime](../../../wasm/durable_wasm.py) and the selected source bytes, verifies a second Core take is denied, then closes the session before reporting `RELEASE`. No external transfer occurs.
- Reuse an initialized host per worker. A successful issue and take use seven short ledger transactions, including two state checks, and one fresh Wasmtime instance. Durable synchronization and contention increase latency. This route supports coordinated workers and restarts on a single local database. A single-process deployment that needs only in-memory state can use the Node host.
- Keep the runtime, database, clock and bearer tickets private. Authenticate the operator and reader, bind both model replies to this request and pass stable snapshots. The application must enforce route selection across databases. A copied or rolled-back database cannot provide a shared one-use history.
- The ledger retains up to 4,096 request triples, including retired IDs. Its deadline is 300 seconds from issue. The claim commits before proposal validation. A worker lost after the commit spends the ticket. Storage failure before commit may leave it unclaimed. Withhold output on failure. Expiry is checked on access and does not schedule physical data erasure.

## Tests

The [standalone scope suite](test_scope.py) uses only Python, SQLite and Wasmtime. It covers rejected authorizations, Unicode, restart, cancellation, ticket isolation and competing workers.

```sh
python3 -IB integrations/decision/operation/python/test_scope.py -v
```

For the original operation contract, with Node.js 22+ on PATH, run

```sh
python3 -IB integrations/decision/operation/python/test_operation.py -v
```

The suite compares 41 synthetic cases against the ES module and checks cross-mode isolation, Unicode preservation, veto and command priority, malformed invocations, expiry, Wasmtime disagreement, replays and two-process races. It needs no model responses, network or credentials.
