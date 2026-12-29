# beforeword · A JSON record of a local action gate attempt

**Unpublished technical proposal** · [Technical text](proposal.md) · [JSON Schema](schema.json) · [Vectors](vectors.json) · [Runtime](../gate/README.md)

A report of failure can mean the callback never ran, or the callback raised an exception after it began. An observer needs the distinction before considering the risks of another attempt. A message by itself can never authorize that attempt.

| Receipt | What the sender reports |
| --- | --- |
| `HALT` with `invoked: false` | Zero invocations |
| `HALT` with `invoked: true` | A callback raised an exception. Earlier effects can remain. |
| `RETURNED` with `invoked: true` | The callback returned normally. Subsequent events are outside this record. |

A sender can fabricate any of these six-field objects. A receiver checks representation only. The local controller enforces the permission boundary separately. Every learned word is included, including “sender”, “checked”, “HALT”, “beforeword” and the words of the receipt itself.

## What exists today

[Action Gate 1.0](../gate/README.md) returns the inner receipt in JavaScript and Python. [wire.py](wire.py) is a separate experimental codec. It wraps that object in an envelope with `protocol` equal to `beforeword/action-gate/1.0`. Neither package automatically sends, accepts or acts on this envelope. The existing [guard](../../../core/guard/schema.json) has its own request and response formats.

```python
from wire import decode, encode

local = dict(status="RECORD_ONLY", authority="NONE", finalMeaningAllowed=False,
             operation="RELEASE_EXACT", decision="HALT", invoked=False)
frame = encode(local)
assert decode(frame) == local
```

A rejected or missing frame supplies no invocation count. The decoder raises `ValueError` on rejection. It never substitutes a receipt. It performs no model calls, file inspection or callback execution.

## Reproduce locally

Run from this directory with Python 3.11+ and its standard library.

```sh
python3 -I -B test.py
```

Each of the 47 vectors contains a case name, a boolean validity label and exactly one input, either `text` to encode as UTF-8 or `hex` to decode to bytes. Seven frames are valid, including one alternative spelling of a decoded object. Forty are invalid. The independent 128-case matrix exercises operation, decision and invocation types. Only six combinations are valid. Further checks cover the 1,024-byte limit and extra members.

The tests check the assertions used in this schema with a narrow standard-library evaluator. This does not validate arbitrary JSON Schemas. A general schema validator operates on decoded values and cannot recover duplicate names discarded during parsing.

The optional integration test also needs Node.js 22+, POSIX and the sibling source packages in `../gate`. It creates its own temporary file and exercises all six outcomes in each implementation. Twelve local runtime receipts are encoded and decoded. No network or account is needed.

```sh
python3 -I -B check-runtime.py
```

## Engineering review and IETF status

The proposed point of interoperability is the six-field outcome exchanged between a controller and an observer. Authorization stays inside the controller. The unresolved deployment issue is whether independent producers and observers need a common envelope across a real protocol boundary. Two implementations in the same project establish a local comparison. They do not demonstrate independent adoption.

No Area Director (AD) is named or asked to sponsor the work. No Internet-Draft has been submitted through this work. No publication stream, RFC number, registry allocation or standards status is claimed. This project note omits submission boilerplate, rights declarations and author contact commitments. Any later submission would require the author's own decisions on those subjects. The [IETF author guidance](https://authors.ietf.org/en/required-content) and [IESG guidance on AD sponsorship](https://datatracker.ietf.org/doc/statement-iesg-guidance-on-area-director-sponsoring-of-documents/) describe the separate processes.

## По-русски

[Техническое предложение](proposal.md) описывает обмен одной квитанцией между контроллером и получателем. Оба пакета уже возвращают шесть полей. Внешняя JSON-оболочка с версией формата предложена отдельно. Пакеты сами её не отправляют и не исполняют. Разрешение на действие остаётся внутри хоста.

При `HALT` с `invoked: false` отправитель сообщает о нуле вызовов. При `HALT` с `invoked: true` функция уже запущена и завершилась исключением. Её действия могут сохраниться. При `RETURNED` с `invoked: true` функция штатно вернула управление. Сама квитанция не подтверждает последующее событие. Отсутствующая или испорченная квитанция не устанавливает число вызовов.

Обе проверки выше запускаются без сети. Первая проверяет 47 примеров и 128 комбинаций полей. Вторая получает шесть исходов от каждой реализации и проверяет все 12 квитанций. Ни одно выученное слово не имеет исключений, включая «разрешение», «проверка», «квитанция» и beforeword.

Это предварительное техническое предложение. Отправки в IETF не было.
