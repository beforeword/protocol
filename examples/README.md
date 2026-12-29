# Two offline examples

[Русский](README.ru.md)

Run these commands from the repository root with Node.js 18 or later. Both examples use built-in modules and the included core.

```sh
node examples/host.mjs
node examples/roundtrip.mjs
node --test guard/host.test.mjs transform/edit.test.mjs
```

[host.mjs](host.mjs) checks a refused operation, a revoked ticket and a fresh grant. Only `Я` reaches standard output, exactly `d0 af` without a trailing newline. The next shell prompt can appear on the same line. See [how the host stops output](../guard/README.md).

[roundtrip.mjs](roundtrip.mjs) replaces one emoji with `字` and hides a combining mark. It prints three hexadecimal strings. Compare the first and last to check recovery, including the leading BOM and final CRLF. See [how the copy retains the original](../transform/README.md).

Every word is learned. No word becomes what it names. No exceptions, including beforeword, the names of both examples and every word of this explanation.
