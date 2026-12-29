// Replay the trusted interoperability JSONL corpus with wazero. No WASI.
package main

import (
	"bufio"
	"context"
	"encoding/hex"
	"encoding/json"
	"fmt"
	"os"
	"strconv"
	"unicode/utf8"

	"github.com/tetratelabs/wazero"
	"github.com/tetratelabs/wazero/api"
)

type object = map[string]any
type request struct {
	ID    *string `json:"id"`
	Steps [][]any `json:"steps"`
}

const capacity = 16392
const maxLine = 262144

var arity = [][2]int{{}, {2, 2}, {2, 3}, {3, 4}, {1, 1}, {1, 3}, {2, 3}, {3, 3}}

// encoding/json would otherwise replace isolated surrogate escapes with U+FFFD.
func validScalars(raw []byte) bool {
	for i := 0; i < len(raw); i++ {
		if raw[i] != '\\' {
			continue
		}
		i++
		if i >= len(raw) {
			return false
		}
		if raw[i] != 'u' {
			continue
		}
		if i+4 >= len(raw) {
			return false
		}
		cp, err := strconv.ParseUint(string(raw[i+1:i+5]), 16, 16)
		if err != nil {
			return false
		}
		i += 4
		if cp < 0xd800 || cp > 0xdfff {
			continue
		}
		if cp > 0xdbff || i+6 >= len(raw) || string(raw[i+1:i+3]) != "\\u" {
			return false
		}
		second, err := strconv.ParseUint(string(raw[i+3:i+7]), 16, 16)
		if err != nil || second < 0xdc00 || second > 0xdfff {
			return false
		}
		i += 6
	}
	return true
}

var methods = map[string]int{"halt": 1, "grant": 2, "resume": 3, "take": 4, "release": 5, "renew": 6, "record": 7}
var ops = map[string]int{"upper": 1, "reverse": 2, "replace": 3, "count": 4, "wrap": 5, "extract": 6}
var keys = [][]string{nil, nil, nil, {"old", "new"}, {"char"}, {"left", "right"}, {"left", "right"}}
var roles = map[string]int{"source": 1, "quote": 2, "request": 3, "metadata": 4}

func check(err error) {
	if err != nil {
		panic(err)
	}
}

func call(ctx context.Context, m api.Module, name string, args ...int) int {
	parameters := make([]uint64, len(args))
	for i, v := range args {
		parameters[i] = uint64(uint32(v))
	}
	result, err := m.ExportedFunction(name).Call(ctx, parameters...)
	check(err)
	return int(int32(result[0]))
}

func command(args []any) (int, int, int) {
	if len(args) < 1 || len(args) > 2 {
		return 0, -1, -1
	}
	name, _ := args[0].(string)
	op := ops[name]
	values := object{}
	if len(args) == 2 {
		var ok bool
		if values, ok = args[1].(object); !ok {
			return 0, -1, -1
		}
	}
	if op == 0 || len(values) != len(keys[op]) {
		return 0, -1, -1
	}
	ab := [2]int{-1, -1}
	for i, key := range keys[op] {
		value, ok := values[key].(string)
		if !ok || utf8.RuneCountInString(value) != 1 {
			return 0, -1, -1
		}
		cp, _ := utf8.DecodeRuneInString(value)
		ab[i] = int(cp)
	}
	return op, ab[0], ab[1]
}

func mapped(ctx context.Context, m api.Module, role string, body []byte) object {
	cells, slots := []object{}, []object{}
	n := call(ctx, m, "cells")
	for i := 0; i < n; i++ {
		field := func(k int) int { return call(ctx, m, "cell", i, k) }
		cp := field(0)
		cells = append(cells, object{"id": i, "value": string(rune(cp)), "codePoint": fmt.Sprintf("U+%04X", cp),
			"byteStart": field(1), "byteEnd": field(2), "utf16Start": field(3), "utf16End": field(4)})
		slots = append(slots, object{"from": i, "to": i + 1})
	}
	record := object{"protocol": "beforeword/1.0", "authority": "NONE", "encoding": "UTF-8", "status": "RECORD_ONLY",
		"finalMeaningAllowed": false, "source": string(body), "cells": cells, "slots": slots}
	return object{"step": "RECORD", "role": role, "record": record, "authority": "NONE", "encoding": "UTF-8",
		"status": "RECORD_ONLY", "finalMeaningAllowed": false}
}

func run(ctx context.Context, runtime wazero.Runtime, code wazero.CompiledModule, row request) object {
	if row.ID == nil || len(row.Steps) < 1 || len(row.Steps) > 64 {
		panic("Expected a string ID and 1 to 64 steps")
	}
	m, err := runtime.InstantiateModule(ctx, code, wazero.NewModuleConfig())
	check(err)
	defer m.Close(ctx)
	ptr := uint32(call(ctx, m, "io"))
	results := make([]any, 0, len(row.Steps))
	for _, step := range row.Steps {
		if len(step) == 0 {
			panic("empty step")
		}
		name := step[0].(string)
		kind := methods[name]
		args := step[1:]
		n, op, a, b := 0, 0, -1, -1
		if kind == 0 || len(step) < arity[kind][0] || len(step) > arity[kind][1] {
			panic("unknown step or malformed arguments")
		}
		if kind == 1 || kind == 3 || kind == 5 || kind == 7 {
			n = -1
			if len(args) > 0 {
				text, ok := args[0].(string)
				args = args[1:]
				if ok && len(text) <= 2*capacity {
					data, err := hex.DecodeString(text)
					if err == nil && hex.EncodeToString(data) == text && m.Memory().Write(ptr, data) {
						n = len(data)
					}
				}
			}
		}
		role := ""
		switch kind {
		case 2, 3, 6:
			op, a, b = command(args)
		case 5:
			if len(args) == 1 && args[0] == "stop" {
				op = 1
			}
		case 7:
			if len(args) > 0 {
				role = args[0].(string)
			}
			op = roles[role]
		}
		status := call(ctx, m, "step", kind, n, op, a, b)
		if status != 0 && status != kind {
			panic("invalid return code")
		}
		length := call(ctx, m, "size")
		if length < -1 || length > capacity {
			panic("invalid output length")
		}
		var raw []byte
		var output any
		if length >= 0 {
			var ok bool
			raw, ok = m.Memory().Read(ptr, uint32(length))
			if !ok {
				panic("invalid memory range")
			}
			output = hex.EncodeToString(raw)
		}
		switch kind {
		case 2, 6:
			results = append(results, status != 0)
		case 7:
			if status == 0 {
				panic("invalid record")
			}
			results = append(results, mapped(ctx, m, role, raw))
		default:
			label := [...]string{"HALT", "HALT", "", "RESUME", "RETURN", "RELEASE"}[status]
			results = append(results, []any{label, status != 0, output})
		}
	}
	return object{"id": row.ID, "results": results}
}

func main() {
	ctx := context.Background()
	runtime := wazero.NewRuntime(ctx)
	defer runtime.Close(ctx)
	data, err := os.ReadFile("../beforeword.wasm")
	check(err)
	code, err := runtime.CompileModule(ctx, data)
	check(err)
	defer code.Close(ctx)
	if len(code.ImportedFunctions()) != 0 || len(code.ImportedMemories()) != 0 {
		panic("unexpected import")
	}
	scanner := bufio.NewScanner(os.Stdin)
	scanner.Buffer(make([]byte, 65536), maxLine+1)
	out := json.NewEncoder(os.Stdout)
	for scanner.Scan() {
		var row request
		if len(scanner.Bytes()) > maxLine || !utf8.Valid(scanner.Bytes()) || !validScalars(scanner.Bytes()) {
			panic("invalid UTF-8 in JSON")
		}
		check(json.Unmarshal(scanner.Bytes(), &row))
		check(out.Encode(run(ctx, runtime, code, row)))
	}
	check(scanner.Err())
}
