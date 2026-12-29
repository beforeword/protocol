## One local extraction

Only the trusted application may choose this route before generation. Never switch to it after a model refusal, missing answer or operator stop. An application must enforce a veto itself and cancel any outstanding ticket with `host.cancel(ticket)`. The example supplies a synthetic receipt. In production authenticate the reader separately and obtain its exact, independent snapshot.

```js
import {createHost} from "beforeword-transform/host";

const host = createHost();
const request = {run: "8", file: "notes", revision: "a"};
const ticket = host.issue({source: "A [beforeword]  Z", request}, "local-extract-once");
const receipt = {...request, status: "ok", coverage: "full", source: "A [beforeword]  Z"};
const evidence = {grant: "active", used: false, receipts: [receipt]};
console.log(JSON.stringify(host.take(ticket, evidence))); // {"step":"RETURN","output":"beforeword"}
console.log(JSON.stringify(host.take(ticket, evidence))); // {"step":"HALT","output":null}
```

A single changed space outside the brackets in the receipt blocks both attempts. Keep the opaque ticket private. One host retains up to 4,096 distinct request triples in a single isolate. Creating a new host discards that history. Use only the fields shown. The original must have a single ordered pair of ASCII brackets and up to 4,096 Unicode scalars. Each request field must be nonblank and at most 512 UTF-8 bytes. A successful empty extraction returns `""`. No file is opened from a request label. RETURN supplies local text only.

Локальное извлечение выбирает доверенное приложение до генерации. При запрете оператора отмените билет. Остановка модели или отсутствие ответа не дают разрешения сменить маршрут. В примере квитанция синтетическая. Приложение проверяет её происхождение отдельно и хранит экземпляр между попытками. Замена пробела даже за скобками отклоняет попытку. Новый экземпляр не хранит прежнюю историю.
