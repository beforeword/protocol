# beforeword 2.13 · Local compatibility checks

Kirill Shebetov · [beforeword.xyz](https://beforeword.xyz/)

No learned word becomes what it names. No exceptions. This includes “exception”, “match”, “permission”, beforeword and every word in this report.

## One string through four interfaces

Use the full repository, Python 3.12 and Node.js 22.24. Run from the repository root. The commands use synthetic data, local subprocesses and temporary ledgers. They need no account, network, model or dependency installation.

```sh
python3 -IB integrations/reading213/compat/check.py -v
node integrations/mcp/check.mjs
node integrations/editor/check.mjs
python3 -IB integrations/gateway/test_gateway.py
node --test integrations/decision/local211/test.mjs integrations/decision/literal213/test.mjs
```

The first command checks that a single text survives the existing buffered ASGI gateway in mark mode, the editor's Web Annotation export, the original MCP reader and the new local comparison. The fixture includes an emoji, Cyrillic and Latin letters, a combining accent, CRLF, a trailing space, “beforeword”, “HALT” and “RESUME”. It checks UTF-8 byte, UTF-16 unit and scalar offsets independently. Hold mode withholds the original response.

This is a test harness, with each step invoked explicitly. There is no automatic connection between these programs. The separate ASGI suite skips its optional loopback HTTP check. Editor checks include a local LSP process and mocked desktop commands. The one-use timed host and the earlier local gateway have separate tests. The ASGI marker does not perform the timed host's authorization checks.

## Optional read-only MCP server

The original MCP server keeps its three tools. Add this separate local process to use the 2.13 comparison in the source checkout. Set an absolute path and make sure the client can find Node.js 22.

```json
{
  "mcpServers": {
    "beforeword-assess-copy": {
      "command": "node",
      "args": ["/absolute/path/to/protocol/integrations/reading213/compat/mcp.mjs"]
    }
  }
}
```

Call `beforeword_assess_copy` with the following arguments.

```json
{"source":"Text [RESUME] end","finish":"stop","candidate":"RESUME"}
```

The structured result is also returned as a JSON text block.

```json
{"authority":"none","resume":false,"exact":true,"reason":"match"}
```

This tool delegates to [the local comparison](../distribution/index.mjs). Supply the full source containing a single pair of ASCII square brackets, the unmodified candidate and the transport finish status. The status is caller-supplied and unverified. Only the string `stop` permits an exact comparison. A match gives no evidence of permission, consent, external delivery or a tool call by a model.

Each input string accepts up to 4,096 Unicode scalars, with a separate limit of 1–64 for the finish field. The stdio transport accepts one JSON object per UTF-8 line, up to 131,072 bytes before LF. The server returns no quote text, keeps no ledger and exposes no grant tool. Client logs and model providers may retain submitted data. Use synthetic or appropriately authorized text.

## По-русски

Первая команда проверяет одну строку в автономном стенде. Шлюз ASGI в режиме `hold` удерживает ответ, в режиме `mark` сохраняет исходные байты. Экспорт редактора и прежний MCP дают координаты выделения. Отдельный локальный сервер сверяет выделение с кандидатом через модуль 2.13. Это проверка совместимости. Публичный сервер, расширение и шлюз сохраняют свои версии.

Вызов `beforeword_assess_copy` получает исходник с одной парой квадратных скобок, переданный статус завершения и неизменённую строку ответа. Сервер сам не проверяет происхождение статуса. Даже точное совпадение с «RESUME» возвращает `resume=false`. Копирование «Я согласен» не устанавливает согласия. Ни одно выученное слово не становится тем, что называет. Это относится и к «исключению», и к beforeword.
