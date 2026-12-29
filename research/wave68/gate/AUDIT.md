# Action Gate 1.0 · verification notes

## Scope

A source review and local regression run against the [earlier file example](../../comparison-48/v251/action/) and [reply check](../../comparison-48/v251/gate/). This is an implementation test by the project. It supplies no independent security certification.

The earlier file example used a private ticket. The earlier reply check obtained expected bytes from its explicit operation plan. In 1.0 both paths consume a private ticket before validation or callback. The new reply API accepts an independently generated reference directly. Applications that already use the [operation host](../../comparison-48/v25/host/) can give its output to the reply binding. Never derive the reference from the answer being checked.

## Changes and regression checks

| Case | Expected outcome |
| --- | --- |
| Model text, credentials imitated in JSON, a hash, another binding's ticket, copied ticket or extra input | No callback. The attempt expires. |
| Final symlink, hard-linked file, directory, missing file, changed stamp, replacement containing the same bytes, wrong digest or oversize input | No callback. |
| Changed path after delivery begins | The callback keeps the verified snapshot. It must consume those bytes directly. |
| Empty, binary and 1 MiB replies | Exact complete bytes passed. An empty answer remains distinct from a missing one. |
| Different normalization, added newline, omitted byte, status mismatch, length stop, extra field or partial | No delivery. No substitutions. |
| JS accessor, proxy, shared, resizable or detached buffer | Rejected. The expected bytes and delivered bytes are separate snapshots. |
| Python mutable byte input or custom completion mapping | Rejected. Only immutable built-in bytes and a plain dict are accepted. |
| Reentrant call, expired ticket or 32 competing Python calls | At most one callback for the binding. Python additionally checks the creating process ID. |
| Callback raises an ordinary exception | HALT with invoked true. A retry on the binding stops. Already performed effects can persist. |

## Trust boundary

- All constructors, approvals, file paths, pinned digests, references, status fields, callbacks and output paths belong to a trusted local controller. The model contributes only reply bytes. File access requires a trusted directory tree, regular file and POSIX support for no-follow and nonblocking opens. An adversarial filesystem, hostile process code or a compromised adapter is outside scope.
- A ticket is private object identity. Creating a new binding creates a new opportunity for approval. No durable cross-process replay ledger is provided. Revocation applies before an attempt is consumed. The controller handles cancellation of work that already started.
- Callbacks must be ordinary synchronous functions. An adapter that schedules other work assumes responsibility for it. A normal return does not confirm dispatch, delivery, reading, consent or the accuracy of the reply. There is no interpretation of the text.
- No streaming path is provided. Buffer and bound the full reply before constructing the completion. Reject tool calls, transport errors, unresolved stream fragments and refusals in the adapter. Preserve the original elsewhere if a record is required. The module emits no response text in the receipt.
- The 1 MiB limit applies to the bytes of each input. File identity and timestamps are checked before and after reading. The guarantee concerns the bytes supplied to the callback. Paths remain mutable.

## Reproduction

Run `sh check.sh ../dist` from this directory. The script copies the two source packages to temporary directories, tests the sources, builds the archives offline, installs into a clean npm directory and a new Python environment, reruns the tests outside the source tree, compares all demo receipts and checks both archive inventories. A separate run of `python3 -I -B replay.py` uses the adjacent comparison archive. For this replay only, an optional argument can specify the comparison-48 directory. The replay checks the reference file digest, transcript checksums, IDs, 96 rows per run and byte-level decisions against independently compared references.

Both source and installed suites passed on macOS arm64 with Node.js 24.24.0, npm 9.5.1 and Python 3.12.16. Builds used pip 26.3, setuptools 84.2.1 and wheel 0.48.0. Two builds under that toolchain produced byte-identical release files. The oldest declared Node.js and Python versions were not available for this run. Other toolchains can change packaging metadata. Verify the distributed files in their containing directory with `shasum -a 256 -c ../gate/RELEASE.sha256`, substituting the path to the included checksum list.

The 768 replay rows are historical observations. Each runtime returned 201 of 384 on 2.5 and 218 of 384 on 2.5.1. The other 349 had no release. All 768 second attempts stopped. Counts describe the gate under provided targets. A passing target cannot make a statement true or an operation safe. Every word of these notes, including “true”, “safe”, “passing” and “beforeword”, is included.
