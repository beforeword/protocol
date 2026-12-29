package main

import (
	"bytes"
	"reflect"
	"strings"
	"testing"
)

func TestSeparatePaths(t *testing.T) {
	s := "λ🚀\n"
	record, structure, compact := describe(s)
	if compact["widths"] != "241" || !reflect.DeepEqual(structure, expand(geometry("241"))) {
		t.Fatal("widths or expansion")
	}
	if h, ok := validate("record", record); !ok || h != "cebbf09f9a800a" {
		t.Fatal("recovery")
	}
	for name, value := range map[string]object{"record": record, "structure": structure, "compact": compact} {
		if _, ok := validate(name, value); !ok {
			t.Fatalf("valid %s rejected", name)
		}
	}
	same := object{"op": "identity", "record": record, "hex": "cebbf09f9a800a"}
	r, err := solve(same)
	if err != nil || r["same"] != true {
		t.Fatal("matching bytes")
	}
	same["hex"] = "cebbf09f9a800d"
	r, err = solve(same)
	if err != nil || r["same"] != false {
		t.Fatal("changed byte")
	}
	record["cells"].([]any)[1].(object)["codePoint"] = "U+01F680"
	structure["cells"].([]any)[0].(object)["byteStart"] = 1
	compact["extra"] = false
	for name, value := range map[string]object{"record": record, "structure": structure, "compact": compact} {
		if _, ok := validate(name, value); ok {
			t.Fatalf("invalid %s accepted", name)
		}
	}
}

func TestLabReplies(t *testing.T) {
	cases := [][2]string{
		{`"op":"span","widths":"241","from":1,"to":2`, `{"byteEnd":6,"byteStart":2,"from":1,"to":2,"utf16End":3,"utf16Start":1}`},
		{`"op":"boundary","widths":"241","axis":"utf16","offset":2`, `{"error":"NOT_BOUNDARY","offset":2}`},
		{`"op":"boundary","widths":"241","axis":"byte","offset":60e-1`, `{"index":2}`},
		{`"op":"boundary","widths":"241","axis":"byte","offset":-0e3`, `{"error":"INVALID_RANGE"}`},
		{`"op":"span","widths":"241","from":1.00000000000000001,"to":2`, `{"error":"INVALID_RANGE"}`},
		{`"op":"utf16","units":[955,55357,56960,10]`, `{"hex":"cebbf09f9a800a"}`},
		{`"op":"utf16","units":[955,55357,56960,57000]`, `{"error":"INVALID_UTF16","offset":3}`},
		{`"op":"map","hex":"cebbf09f9a"`, `{"error":"INVALID_UTF8","offset":2}`},
		{`"op":"validate","form":"record","map":{"protocol":"beforeword/1.0","status":"RECORD_ONLY","authority":"NONE","finalMeaningAllowed":false,"encoding":"UTF-8","source":"\ud800","cells":[{"id":0,"value":"\ufffd","codePoint":"U+FFFD","byteStart":0,"byteEnd":3,"utf16Start":0,"utf16End":1}],"slots":[{"from":0,"to":1}]}`, `{"valid":false}`},
	}
	for _, c := range cases {
		b, e := reply([]byte(`{"id":"X",` + c[0] + "}\n"))
		if e != nil || string(b) != `{"id":"X","result":`+c[1]+"}\n" {
			t.Errorf("%s yielded %s, %v", c[0], b, e)
		}
	}
}

func TestTransport(t *testing.T) {
	for _, s := range []string{
		"\n", `{"id":"x","op":"map","hex":"41"}`,
		`{"id":"x","op":"map","hex":"41","\u0068ex":"42"}` + "\n",
		`{"id":"x","op":"map","hex":"41"}{}` + "\n",
		`{"id":"x","op":"map","hex":"41","other":{"a":0,"a":0}}` + "\n",
		`{"id":"x","op":"map","hex":"41","other":NaN}` + "\n",
		"\xef\xbb\xbf" + `{"id":"x","op":"map","hex":"41"}` + "\n",
	} {
		var out bytes.Buffer
		if run(strings.NewReader(s), &out) == nil || out.Len() != 0 {
			t.Errorf("accepted %q", s)
		}
	}
}
