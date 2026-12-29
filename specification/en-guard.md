## Stopping a requested operation

In the source, `TRUTH` consists of five letters. In the operation field, the same five letters denote an operation disallowed by `beforeword/guard/1.0`. This optional module checks that field without searching the text for words. In the source, `HALT` consists of four letters. In a response, it tells the caller to stop the requested operation. Writing “stop” and stopping the operation are different acts. “Stop”, “caller”, “instruction” and every other word here are learned.

```js
import { fromString } from './dist/record.js'
import { gate } from './guard/gate.js'

const record = fromString('TRUTH')
gate({ operation: 'RECORD_ONLY', record })
gate({ operation: 'TRUTH', record })
```

The first call returns a new, deeply frozen record. The field values remain `status: "RECORD_ONLY"`, `authority: "NONE"` and `finalMeaningAllowed: false`. The second returns exactly `{"status":"HALT","reason":"DISALLOWED_OPERATION"}`. The module returns the same response for `OBJECT`, `FINAL_CONCLUSION` and `AUTHORITY`. When the module signals a stop, it returns no part of the input. The caller must stop the requested operation.

The request must have exactly two own enumerable data properties, `operation` and `record`. A missing field, an extra field or an unknown operation yields `HALT` with `INVALID_REQUEST`. If the request has the required structure, the module rejects a disallowed operation before validating the record. Only `RECORD_ONLY` triggers the core check `isRecordMap`. `null` in place of the record, a structure map without the source, a changed header value or an inconsistent coordinate yields `HALT` with `INVALID_RECORD`. The empty string is a valid source.

Use decoded JSON data or records from the core. Reject duplicate field names during JSON parsing. Executable objects and proxies are outside the contract. A fabricated record can be internally consistent. The check cannot establish where a record came from or what the caller does elsewhere. The protocol applies to every word of this specification and to every operation name.

Run `node guard/test.mjs` from the extracted kernel directory. The file `guard/schema.json` specifies the request and response shapes. The core checks the relationships among fields.

The module rejects the requested operation. In the benchmark, a reply consisting of HALT contains four letters. If the task requires an empty reply, even the H is already one letter too many. Every word in this explanation was learned, including the name beforeword.
