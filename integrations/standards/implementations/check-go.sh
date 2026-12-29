#!/bin/sh
# Run from any directory. Build and run offline, keeping the saved evidence intact.
set -eu
cd "$(dirname "$0")"
export GOTOOLCHAIN=local GOWORK=off GOPROXY=off GOENV=off
work=$(mktemp -d "$PWD/.check-go.XXXXXXXX")
trap 'rm -rf "$work"' EXIT
trap 'exit 1' HUP INT TERM

(
    cd go
    go test -v main.go main_test.go
    go vet main.go main_test.go
    go build -buildvcs=false -o "$work/candidate" main.go
)
for run in a b
do
    mkdir "$work/$run"
    (cd "$work/$run" && ../candidate) < ../lab/inputs.jsonl > "$work/$run.jsonl"
done
cmp "$work/a.jsonl" "$work/b.jsonl"
python3 -IB ../lab/verify.py --self-test
for run in a b
do
    printf 'Fresh run %s\n' "$run"
    python3 -IB ../lab/verify.py "$work/$run.jsonl"
    printf 'Saved run %s\n' "$run"
    python3 -IB ../lab/verify.py "evidence/run-$run.jsonl"
done
cmp evidence/run-a.jsonl evidence/run-b.jsonl
