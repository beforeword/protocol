#!/bin/sh
set -eu
cd "$(dirname "$0")"
: "${ZIG:=zig}"
"$ZIG" cc -target wasm32-freestanding -std=c11 -Oz -Wall -Wextra -Werror \
  -ffreestanding -fno-builtin -nostdlib -Wl,--no-entry -Wl,--export-memory \
  -Wl,--initial-memory=196608 -Wl,--max-memory=196608 -Wl,-z,stack-size=16384 \
  -Wl,--strip-all beforeword.c -o "${1:-beforeword.wasm}"
chmod 644 "${1:-beforeword.wasm}"
