# __PACKAGE__

Preserve exact UTF-8 bytes, locate a range or permit a single edit. The native JavaScript API and the bundled WebAssembly adapter run locally. Use Node.js 22+ and ES modules. No runtime npm dependencies are required.

```sh
npm install --save-exact __PACKAGE__@1.0.0-rc.3
```

__CLI__

## Native JavaScript

```js
import {fromString, restore} from "__PACKAGE__";
import {ByteReading} from "__PACKAGE__/reading";

const source = "beforeword\r\n";
const bytes = restore(fromString(source));
const reader = new ByteReading();
console.log(reader.halt(bytes).record.source === source); // true
```

`__PACKAGE__/record` exposes the record API alone. The package root also exports reversible edits. A successful HALT preserves the original. The host must issue a separate grant for a particular operation before resuming.

## WebAssembly

The example below extracts `x` from `[x]`. Each `run` call starts a new instance. Byte strings use lowercase hexadecimal. The module is included, so running this example makes no network requests.

```js
import {run} from "__PACKAGE__/wasm";

const bounds = {left: "[", right: "]"};
const row = run({id: "local", steps: [
  ["halt", "5b785d"],
  ["grant", "extract", bounds],
  ["resume", "5b785d", "extract", bounds],
  ["take"]
]});
console.log(JSON.stringify(row.results.at(-1))); // ["RETURN",true,"78"]
```

A change to any byte of the submitted original invalidates the grant. Use a string ID and 1 to 64 steps per request. The host constructs the steps. Never run steps supplied by a model or an untrusted client. Only a trusted host may issue a grant or renew it. Replaying a whole request starts a separate session. For a separate completion, supply its actual bytes and finish reason in one `release` step after RETURN. RELEASE requires the exact local output and `stop`. No transmission follows from a match.

No learned word becomes what it names. No exceptions. This includes “permission”, HALT, beforeword and all the words on this page.

## По-русски

Установите пакет по команде выше. Первый пример проверяет точное сохранение строки, включая перенос. Второй запускает встроенный модуль WebAssembly и извлекает `x` из `[x]`. В ответе `78` обозначает байт буквы `x`. Каждый вызов `run` начинает новый сеанс. Шаги задаёт программа, управляющая сеансом. Цитата разрешения сама по себе не даёт разрешения.

Ни одно выученное слово не становится тем, что оно называет. Без исключений, включая «разрешение», HALT, beforeword и все слова этой страницы.

[Native API](https://github.com/beforeword/protocol/tree/main/core) · [JSON Lines](https://github.com/beforeword/protocol/tree/main/integrations/interop) · [WebAssembly source](https://github.com/beforeword/protocol/tree/main/integrations/wasm) · [Русский](https://beforeword.xyz/ru/protocol/)
