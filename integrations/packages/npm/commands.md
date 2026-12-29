## Command line

```sh
npx beforeword demo
printf 'beforeword\r\n' | npx beforeword record
npx beforeword compare beforeword beforeword
printf '%s\n' '{"id":"one","steps":[["halt","78"]]}' | npx beforeword wasm
```

The last command prints `{"id":"one","results":[["HALT",true,"78"]]}`. The `wasm` command accepts one trusted UTF-8 JSON object per line, up to 262,144 bytes excluding LF. `beforeword mcp` starts the local stdio reader with record, quote and compare tools.
