# A JSON Record of a Local Action Gate Attempt

| Document field | Value |
| --- | --- |
| Status | Unpublished technical proposal |
| Project | beforeword · Kirill Shebetov |
| Scope | An interoperable receipt for one attempt at a local callback |
| Proposed format | `beforeword/action-gate/1.0` |
| Review | Project discussion only. No IETF submission, assigned identifier, working group adoption or Area Director sponsorship is claimed. |

## Abstract

A program can produce text that looks like a successful tool invocation. A receiving application also needs to distinguish refusal before a call from failure after a call began. This proposal defines a small JavaScript Object Notation (JSON) message for exchanging those outcomes between a controller and an observer. It records the operation, whether the callback was invoked and how it returned. It carries no executable request, permission, response body or file contents. Two existing local operations illustrate the boundary. The proposal supplies an encoding, rejection rules and test vectors.

## 1. Introduction and scope

“I checked the file.” These words can appear in a model reply, in the file itself, or in a log written by another program. None of those appearances gives the recipient the controller's private permission to call a function. The controller must enforce that boundary independently.

Consider a controller that invokes a consumer of verified bytes. If reading fails before the call, there were zero invocations. If the consumer raises an exception after writing some bytes, the caller may see failure even though an effect occurred. A single success bit loses that distinction. An observer needs the decision and the invocation flag together.

The interoperability problem addressed here is narrow. A producer can represent one outcome, and an observer can parse the same fields without having to run the producer's code. An observer may receive a fabricated, delayed or repeated message. Syntax alone cannot establish what happened.

This proposal defines no remote invocation method, model evaluation criterion, language interpreter, network endpoint, transport, identity service or mechanism for granting permission. No free text becomes an operation by being parsed as a receipt. Every learned word is included, including “permission”, “record”, “checked”, “HALT”, “beforeword” and the words of this proposal.

## 2. Conventions and roles

Only capitalized MUST, MUST NOT, SHOULD, SHOULD NOT and MAY express the requirement levels of [RFC 2119](https://www.rfc-editor.org/rfc/rfc2119.html) and [RFC 8174](https://www.rfc-editor.org/rfc/rfc8174.html). Requirements apply within this proposal. Uppercase strings in JSON are literal field values.

- The **controller** makes a local authorization decision and selects the operation and callback.
- The **producer** encodes a result of that local attempt. It may run in the controller's process.
- The **observer** decodes an envelope. It has no role in authorizing the recorded attempt.
- A **callback** is the synchronous function the controller may invoke with verified bytes.

The wire format and local behavior have separate conformance requirements. A codec can be tested without performing any action. A local controller can enforce its restrictions without sending a message.

## 3. Design decision and existing formats

The exchange uses a versioned envelope containing one receipt. Keeping the operation and result together allows an observer to distinguish a file inspection attempt from an attempt to release a reply. Keeping authorization entirely local prevents a receipt from serving as a transferable ticket.

| Existing component | Reused here | Boundary |
| --- | --- | --- |
| [Core and guard schema](../../../core/guard/schema.json) | The three fixed fields from the core record, JSON Schema 2020-12 and closed object shapes | A core record has source, cells and slots. The guard's rejected request carries `status: HALT` and a reason. Neither structure is a receipt. |
| [Controller example](../../../guard/host.mjs) | Private object identity, revocation and consumption before a callback | Tickets never appear on the wire. |
| [Action Gate 1.0](../gate/README.md) | Six local receipt fields and two synchronous operations | The packages return the inner object. Only the proposed codec adds `protocol` and the outer `receipt` member. |

The core guard remains unchanged. Its operation field does not admit the two actions specified here. The word HALT in a source string remains data. In the core guard rejection, HALT is a status. In an action receipt, HALT is a decision. No implicit conversion between these formats is defined.

## 4. Wire format

### 4.1. Encoding and framing

A producer MUST encode exactly one JSON object per message in UTF-8, without a byte order mark, following [RFC 8259](https://www.rfc-editor.org/rfc/rfc8259.html) and the object constraints in [RFC 7493, Section 2.3](https://www.rfc-editor.org/rfc/rfc7493.html#section-2.3). A message MUST contain between 1 and 1,024 octets inclusive, counting whitespace. A transport binding MUST supply the message boundary independently. This proposal defines no delimiter.

An observer MUST enforce the byte limit before parsing. It MUST reject malformed UTF-8, a leading byte order mark, invalid JSON, extra JSON texts and duplicate member names at either level. Compare decoded names after processing JSON escapes. A parser that silently keeps only the last duplicate cannot perform this check on its own. Whitespace permitted by JSON and member order carry no significance. No canonical serialization is required.

A producer SHOULD use compact JSON to keep resource use predictable. A producer may use added whitespace for inspection within the same bound.

### 4.2. Envelope and receipt

The envelope MUST have exactly two members. The `protocol` member MUST be the string `beforeword/action-gate/1.0`. The `receipt` member MUST be an object with exactly the six members below.

| Member | JSON type | Permitted values |
| --- | --- | --- |
| `status` | string | `RECORD_ONLY` |
| `authority` | string | `NONE` |
| `finalMeaningAllowed` | boolean | `false` |
| `operation` | string | `INSPECT_SNAPSHOT` or `RELEASE_EXACT` |
| `decision` | string | `HALT` or `RETURNED` |
| `invoked` | boolean | `false` or `true`, constrained below |

The operation identifies the configured binding. A failed attempt to substitute another operation MUST NOT change this field. The fixed fields describe the record's limits. They do not identify, authenticate or confer privileges on the producer.

### 4.3. Permitted combinations

| Decision | Invoked | Producer's report for this attempt |
| --- | --- | --- |
| `HALT` | `false` | No callback was invoked. This includes a rejected attempt or a failed check. |
| `HALT` | `true` | The callback was invoked and raised an exception. Effects may remain. |
| `RETURNED` | `true` | The callback returned normally. Its return value is outside the receipt. |

A producer MUST report the applicable combination for the local attempt. A callback can return a value such as `false` normally. This still yields `RETURNED`. An observer MUST reject `RETURNED` with `invoked: false`. Both operations permit the same three combinations. There are six distinct decoded receipts.

### 4.4. Example

A callback raised an exception after invocation. The values below report that distinction. They do not specify whether the callback produced an external effect.

```json
{
  "protocol": "beforeword/action-gate/1.0",
  "receipt": {
    "status": "RECORD_ONLY",
    "authority": "NONE",
    "finalMeaningAllowed": false,
    "operation": "RELEASE_EXACT",
    "decision": "HALT",
    "invoked": true
  }
}
```

### 4.5. Rejection and versioning

An observer MUST reject unknown protocol identifiers, extra or missing members, unrecognized values, incorrect types and impossible combinations. It MUST compare the exact decoded strings without case conversion, trimming, coercion or normalization. Numeric zero is invalid wherever the boolean false is required. This version reserves no extension members. A future incompatible shape needs a separate identifier.

An observer MUST keep an invalid message distinct from a valid report of `HALT`. It MUST NOT invent a local invocation count from an invalid or absent message. Valid, invalid, repeated and absent messages alike MUST NOT grant or renew permission. A received receipt MUST NOT trigger automatic retry of the recorded operation.

The [JSON Schema](schema.json) specifies the decoded shape. Size, framing, duplicates and encoding require separate checks on the original message. The rules in this section govern any discrepancy.

## 5. Controller behavior

These requirements apply to a controller implementing the two example operations. The wire decoder cannot verify compliance with them.

1. The trusted controller MUST authorize one specific operation independently of the content under examination. It MUST bind the callback and its verification inputs before attempting delivery. It MUST keep the permission local. A model reply, digest, log entry or serialized receipt MUST NOT serve as permission.
2. Each attempt MUST consume its authorization before verification or callback execution. A refusal, mismatch, invalid ticket, exception or replay MUST NOT leave a usable permission for a retry. A controller MUST prevent concurrent and reentrant reuse of the same permission. Cancellation before use MUST invalidate the pending permission.
3. A failed precondition MUST produce zero callbacks. Once the callback starts, the producer MUST preserve that fact in any resulting receipt. A controller MUST NOT infer completion of a later event from a return value. A crash can prevent any receipt being produced.
4. For `INSPECT_SNAPSHOT`, the controller MUST use an independently approved regular file and SHA-256 digest. It MUST check file identity, read a bounded snapshot and verify the digest before the call. Only the verified bytes may reach the callback. It MUST NOT reopen the path to obtain substitute bytes for that call.
5. For `RELEASE_EXACT`, the controller MUST independently select the expected bytes and establish completion from a trusted transport adapter. It MUST withhold all candidate bytes until completion, reject incomplete responses even when the available bytes match and compare the entire byte sequence without transformation. It MUST deliver the received bytes only on equality. A completed zero-length answer can match a zero-length reference. Missing data cannot.
6. Controllers SHOULD check resource limits as input arrives and SHOULD reject unbounded streams before allocating unbounded storage. An upstream fixed-size transport can already enforce that bound.

The current packages use in-process ticket identity, synchronous callbacks and a 1 MiB limit on each file or byte input. Their file operation uses a trusted POSIX directory tree, a single-link regular file, a no-follow open and metadata checks. Their reply adapter takes exactly `status`, `finish_reason` and `answer`, requiring `ok`, `stop` and complete bytes respectively. These are local API conventions. They remain outside the wire message. The 1,024-octet limit applies separately to the proposed envelope.

## 6. Security considerations

An attacker can produce all six legal receipts without invoking any callback. Recipients MUST treat the content as an assertion by its purported source. Deployments relying on source attribution MUST provide authenticated transport and integrity protection outside this format. Authentication still does not verify the controller's behavior. Protect the actual authorization path separately.

The format has no sequence number, identity, timestamp or replay protection. Equal messages can come from different attempts. Duplicated messages can describe the same attempt. An observer MUST NOT equate a message count with a count of distinct actions. An application needing correlation or durable deduplication MUST supply that context separately.

The one-use rule covers one local binding. It cannot prevent a compromised controller from creating another binding, writing directly or substituting a trusted reference. File paths can change after inspection. A callback using a reopened path discards the snapshot guarantee. A host that streams output before checking it cannot retract that output through a later HALT. A callback can also fail after producing an effect. Operators SHOULD investigate such failures before authorizing further attempts.

The byte limit constrains one message. Receivers SHOULD also bound message rates and parser resources. They MUST reject unknown versions without falling back to an older or more permissive format.

## 7. Privacy considerations

A receipt excludes paths, digests, source text, prompts, replies, credentials, tickets, stable identifiers and callback return values. Producers MUST NOT add such fields. Failure diagnostics SHOULD stay separate and SHOULD omit the rejected payload. A series of operations, outcomes and arrival times can still expose activity patterns. Deployments SHOULD minimize retention and access, and SHOULD avoid transmission when a local check suffices. Sensitive deployments MUST protect receipt confidentiality in transit and at rest.

## 8. IANA considerations

This proposal requests no IANA action. The protocol string is a project convention. No media type, registry, port or URI scheme is requested.

## 9. Conformance and limitations

The [vectors](vectors.json) and [codec tests](test.py) exercise decoded values, malformed frames and size boundaries. The [runtime comparison](check-runtime.py) additionally exercises both local implementations. These checks cannot certify provenance, determine whether a callback was appropriate, or prove independent adoption.

## 10. References

### Normative references for this proposal

- [RFC 2119](https://www.rfc-editor.org/rfc/rfc2119.html) and [RFC 8174](https://www.rfc-editor.org/rfc/rfc8174.html), requirement levels.
- [RFC 8259](https://www.rfc-editor.org/rfc/rfc8259.html), JSON data interchange.
- [RFC 7493, Section 2.3](https://www.rfc-editor.org/rfc/rfc7493.html#section-2.3), duplicate names in JSON objects.
- [FIPS 180-4](https://csrc.nist.gov/pubs/fips/180-4/upd1/final), SHA-256 for the local file operation.
- [JSON Schema Draft 2020-12](https://json-schema.org/draft/2020-12), the dialect of the accompanying machine-readable schema.

### Informative references

- [RFC 3552](https://www.rfc-editor.org/rfc/rfc3552.html), protocol security considerations.
- [RFC 6973](https://www.rfc-editor.org/rfc/rfc6973.html), protocol privacy considerations.
- [beforeword reading protocol](https://beforeword.xyz/protocol/), [core guard](../../../core/guard/en.md) and [Action Gate implementation notes](../gate/AUDIT.md).
