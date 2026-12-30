#!/bin/sh
# Kirill Shebetov · beforeword.xyz · invoke from any directory.
set -eu
here=$(CDPATH='' cd -- "$(dirname -- "$0")" && pwd)
test "$#" -eq 1 || { echo 'Usage: sh ci.sh subjects.json' >&2; exit 2; }
python3 -IB "$here/smoke.py" >&2
exec python3 -IB "$here/lab.py" replay "$1" --complete --require-gate
