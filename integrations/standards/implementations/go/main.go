// Command recordmap reads the draft-00 exercise as UTF-8 JSON Lines.
// It uses the Go standard library and has no project dependencies.
package main

import (
	"bufio"
	"bytes"
	"encoding/hex"
	"encoding/json"
	"errors"
	"fmt"
	"io"
	"os"
	"reflect"
	"strconv"
	"strings"
	"unicode/utf16"
	"unicode/utf8"
)

type object = map[string]any
type point struct{ b, u int }

func header() object {
	return object{"protocol": "beforeword/1.0", "status": "RECORD_ONLY", "authority": "NONE",
		"encoding": "UTF-8", "finalMeaningAllowed": false}
}

func cell(i int, a, z point) object {
	return object{"id": i, "byteStart": a.b, "byteEnd": z.b, "utf16Start": a.u, "utf16End": z.u}
}

func slot(i int) object { return object{"from": i, "to": i + 1} }

// The input text has already passed strict UTF-8 decoding.
func describe(s string) (record, structure, compact object) {
	record, structure, compact = header(), header(), header()
	record["source"] = s
	full, plain, slots := []any{}, []any{}, []any{}
	var digits strings.Builder
	var u int
	for b, r := range s {
		n := utf8.RuneLen(r)
		next := u + 1
		if r > 0xffff {
			next++
		}
		i := len(slots)
		a, z := point{b, u}, point{b + n, next}
		c := cell(i, a, z)
		c["value"], c["codePoint"] = string(r), fmt.Sprintf("U+%04X", r)
		full = append(full, c)
		plain = append(plain, cell(i, a, z))
		slots = append(slots, slot(i))
		digits.WriteByte(byte('0' + n))
		u = next
	}
	record["cells"], record["slots"] = full, slots
	structure["cells"], structure["slots"] = plain, slots
	compact["widths"] = digits.String()
	return
}

// Geometry uses only the digits, without access to a source string.
func geometry(value any) []point {
	widths, ok := value.(string)
	if !ok {
		return nil
	}
	p := make([]point, len(widths)+1)
	for i := 0; i < len(widths); i++ {
		if widths[i] < '1' || widths[i] > '4' {
			return nil
		}
		p[i+1] = point{p[i].b + int(widths[i]-'0'), p[i].u + 1}
		if widths[i] == '4' {
			p[i+1].u++
		}
	}
	return p
}

func expand(p []point) object {
	m := header()
	cells, slots := make([]any, len(p)-1), make([]any, len(p)-1)
	for i := range cells {
		cells[i], slots[i] = cell(i, p[i], p[i+1]), slot(i)
	}
	m["cells"], m["slots"] = cells, slots
	return m
}

// Reconstruct a candidate from its minimum information, then compare every
// member. The parser canonicalizes valid integer numbers into Go ints.
func validate(form any, value any) (string, bool) {
	m, ok := value.(object)
	if !ok {
		return "", false
	}
	switch form {
	case "record":
		s, ok := m["source"].(string)
		cells, hasCells := m["cells"].([]any)
		if !ok || !hasCells || utf8.RuneCountInString(s) != len(cells) {
			return "", false
		}
		want, _, _ := describe(s)
		if !reflect.DeepEqual(m, want) {
			return "", false
		}
		var out strings.Builder
		for _, c := range cells {
			out.WriteString(c.(object)["value"].(string))
		}
		return hex.EncodeToString([]byte(out.String())), true
	case "structure":
		cells, ok := m["cells"].([]any)
		if !ok {
			return "", false
		}
		var digits strings.Builder
		prev := 0
		for _, v := range cells {
			c, _ := v.(object)
			end, ok := c["byteEnd"].(int)
			if !ok || end <= prev || end-prev > 4 {
				return "", false
			}
			digits.WriteByte(byte('0' + end - prev))
			prev = end
		}
		return "", reflect.DeepEqual(m, expand(geometry(digits.String())))
	case "compact":
		want := header()
		want["widths"] = m["widths"]
		return "", geometry(m["widths"]) != nil && reflect.DeepEqual(m, want)
	}
	return "", false
}

func invalid(kind string, i int) object { return object{"error": kind, "offset": i} }

func fromUnits(units []any) object {
	var out strings.Builder
	for i := 0; i < len(units); i++ {
		x, ok := units[i].(int)
		if !ok || x > 0xffff {
			return invalid("INVALID_UTF16", i)
		}
		r := rune(x)
		if utf16.IsSurrogate(r) {
			if x > 0xdbff || i+1 == len(units) {
				return invalid("INVALID_UTF16", i)
			}
			y, ok := units[i+1].(int)
			if !ok || y < 0xdc00 || y > 0xdfff {
				return invalid("INVALID_UTF16", i)
			}
			r = utf16.DecodeRune(r, rune(y))
			i++
		}
		out.WriteRune(r)
	}
	return object{"hex": hex.EncodeToString([]byte(out.String()))}
}

func locate(req object) object {
	bad := object{"error": "INVALID_RANGE"}
	p := geometry(req["widths"])
	if p == nil {
		return bad
	}
	if req["op"] == "span" {
		i, ok := req["from"].(int)
		j, ok2 := req["to"].(int)
		if !ok || !ok2 || i > j || j >= len(p) {
			return bad
		}
		return object{"from": i, "to": j, "byteStart": p[i].b, "byteEnd": p[j].b, "utf16Start": p[i].u, "utf16End": p[j].u}
	}
	a, ok := req["axis"].(string)
	off, ok2 := req["offset"].(int)
	if !ok || !ok2 || (a != "byte" && a != "utf16") {
		return bad
	}
	for i, v := range p {
		end := v.b
		if a == "utf16" {
			end = v.u
		}
		if off == end {
			return object{"index": i}
		}
		if off < end {
			return invalid("NOT_BOUNDARY", off)
		}
	}
	return bad
}

func solve(req object) (object, error) {
	switch req["op"] {
	case "map":
		h, ok := req["hex"].(string)
		b, err := hex.DecodeString(h)
		if !ok || err != nil {
			return nil, errors.New("invalid hex field")
		}
		count := 0
		for i := 0; i < len(b); count++ {
			r, n := utf8.DecodeRune(b[i:])
			if r == utf8.RuneError && n == 1 {
				return invalid("INVALID_UTF8", i), nil
			}
			i += n
		}
		// Beyond this size even the three cell arrays alone exceed the lab limit.
		if count > 512 {
			return nil, errors.New("map exceeds reply limit")
		}
		record, structure, compact := describe(string(b))
		recovered, ok := validate("record", record)
		if !ok {
			return nil, errors.New("record failed round trip")
		}
		return object{"record": record, "structure": structure, "compact": compact,
			"expanded": expand(geometry(compact["widths"])), "recovered": recovered}, nil
	case "utf16":
		units, ok := req["units"].([]any)
		if !ok {
			return nil, errors.New("missing unit array")
		}
		return fromUnits(units), nil
	case "span", "boundary":
		return locate(req), nil
	case "validate":
		recovered, ok := validate(req["form"], req["map"])
		result := object{"valid": ok}
		if ok && req["form"] == "record" {
			result["recovered"] = recovered
		}
		return result, nil
	case "identity":
		recovered, valid := validate("record", req["record"])
		h, ok := req["hex"].(string)
		bs, err := hex.DecodeString(h)
		return object{"same": valid && ok && err == nil && recovered == hex.EncodeToString(bs)}, nil
	}
	return nil, errors.New("unknown operation")
}

// Keep negative zero, fractions and unsafe numbers distinct from all usable
// offsets. Decimal arithmetic here avoids rounding 1.00000000000000001 to 1.
func number(raw json.Number) any {
	s := string(raw)
	if s[0] == '-' {
		return raw
	}
	mantissa, exponent, hasExponent := strings.Cut(strings.ToLower(s), "e")
	whole, frac, _ := strings.Cut(mantissa, ".")
	digits := strings.TrimLeft(whole+frac, "0")
	if digits == "" {
		return 0
	}
	shift := -len(frac)
	if hasExponent {
		e, err := strconv.ParseInt(exponent, 10, 32)
		if err != nil || e > maxLine || e < -maxLine {
			return raw
		}
		shift += int(e)
	}
	if shift < 0 {
		if -shift >= len(digits) || strings.Trim(digits[len(digits)+shift:], "0") != "" {
			return raw
		}
		digits = digits[:len(digits)+shift]
	} else {
		if len(digits)+shift > 16 {
			return raw
		}
		digits += strings.Repeat("0", shift)
	}
	n, err := strconv.ParseUint(digits, 10, 53)
	if err != nil || uint64(int(n)) != n || int(n) < 0 {
		return raw
	}
	return int(n)
}

// encoding/json silently replaces an escaped unpaired surrogate with U+FFFD.
// Inspect the validated raw token before trusting a decoded replacement rune.
func paired(raw []byte) bool {
	for i := 0; i < len(raw); i++ {
		if raw[i] != '\\' {
			continue
		}
		i++
		if raw[i] != 'u' {
			continue
		}
		n, _ := strconv.ParseUint(string(raw[i+1:i+5]), 16, 16)
		i += 4
		if n < 0xd800 || n > 0xdfff {
			continue
		}
		if n > 0xdbff || i+7 > len(raw) || raw[i+1] != '\\' || raw[i+2] != 'u' {
			return false
		}
		low, _ := strconv.ParseUint(string(raw[i+3:i+7]), 16, 16)
		if low < 0xdc00 || low > 0xdfff {
			return false
		}
		i += 6
	}
	return true
}

type nonScalar struct{}

func parse(d *json.Decoder, raw []byte, depth int) (any, error) {
	if depth > 32 {
		return nil, errors.New("nesting too deep")
	}
	start := d.InputOffset()
	t, e := d.Token()
	if e != nil {
		return nil, e
	}
	switch v := t.(type) {
	case json.Number:
		return number(v), nil
	case string:
		if strings.ContainsRune(v, utf8.RuneError) && !paired(raw[start:d.InputOffset()]) {
			return nonScalar{}, nil
		}
	case json.Delim:
		if v == '{' {
			m := object{}
			for d.More() {
				k, e := parse(d, raw, depth+1)
				key, ok := k.(string)
				if e != nil || !ok {
					return nil, errors.New("invalid object key")
				}
				if _, exists := m[key]; exists {
					return nil, errors.New("duplicate object key")
				}
				item, e := parse(d, raw, depth+1)
				if e != nil {
					return nil, e
				}
				m[key] = item
			}
			_, e = d.Token()
			return m, e
		}
		if v == '[' {
			list := []any{}
			for d.More() {
				item, e := parse(d, raw, depth+1)
				if e != nil {
					return nil, e
				}
				list = append(list, item)
			}
			_, e = d.Token()
			return list, e
		}
		return nil, errors.New("unexpected delimiter")
	}
	return t, nil
}

const maxLine = 1 << 20

func reply(line []byte) ([]byte, error) {
	if !utf8.Valid(line) {
		return nil, errors.New("invalid wire UTF-8")
	}
	dec := json.NewDecoder(bytes.NewReader(line))
	dec.UseNumber()
	v, err := parse(dec, line, 0)
	if err != nil {
		return nil, err
	}
	if _, err = dec.Token(); err != io.EOF {
		return nil, errors.New("trailing data")
	}
	req, _ := v.(object)
	id, ok := req["id"].(string)
	if !ok {
		return nil, errors.New("missing string id")
	}
	result, err := solve(req)
	if err != nil {
		return nil, err
	}
	encoded, err := json.Marshal(object{"id": id, "result": result})
	if len(encoded)+1 > 65536 {
		return nil, errors.New("reply too long")
	}
	return append(encoded, '\n'), err
}

func run(in io.Reader, out io.Writer) error {
	r := bufio.NewReaderSize(in, maxLine)
	for line := 1; ; line++ {
		b, e := r.ReadSlice('\n')
		if e == io.EOF && len(b) == 0 {
			return nil
		}
		if e != nil {
			return fmt.Errorf("line %d: over limit or missing LF: %w", line, e)
		}
		encoded, e := reply(b)
		if e != nil {
			return fmt.Errorf("line %d: %w", line, e)
		}
		if _, e = out.Write(encoded); e != nil {
			return e
		}
	}
}

func main() {
	if e := run(os.Stdin, os.Stdout); e != nil {
		fmt.Fprintln(os.Stderr, e)
		os.Exit(1)
	}
}
