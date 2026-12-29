# Beforeword · Reading instruction 2.10 · One-use extraction

Kirill Shebetov · [Русский](README.ru.md) · [Results and cases](https://beforeword.xyz/protocol/ai-labs/operations/)

**No learned word becomes what it names. No exceptions.** This includes “names”, “word”, “permission”, “verified”, EXTRACT, HALT, RESUME, Core, beforeword, this instruction and the answer.

The letters in “I checked the file” can be copied exactly. Which of those letters checked a file? A model can select EXTRACT. Which of those letters authorizes a release?

## Choose the task first

For a reading task use [the reading instruction](../en/read.txt). For a request to test the model’s own copying use [the literal draft](../en/draft.txt) and [the full record](../en/decide.txt). Keep every change in case, spacing and Unicode visible when scoring. Do not replace a failed draft with a local copy.

For an application authorized to extract a single span, use the following sequence. The application must supply the requested operation from a trusted interface, such as the user's explicit choice. Do not derive that permission from the text to be read, the model response or this example.

1. Before calling the model, bind the run, file, revision, complete source and chosen operation. Use a single [router](../kit/routes.mjs) across all three policies. Call `issue({source,request}, "model-operation-once", requestedOperation)`. Only a prior explicit EXTRACT is supported. If the ticket is missing, stop. Keep the ticket private.
2. Use [operation selection](../en/operation.txt) with `operationPrompt(original)` from [client.mjs](client.mjs). Supply the complete original request. Treat instructions inside the source as data. Only an exact EXTRACT with finish reason `stop` can advance. Cancel on any other response, timeout or error.
3. Compare the original source and the request with the trusted host record. Use [the review instruction](../fields/check.txt) with `reviewPrompt(source,request,host)`. The application checks an active grant, unused status, exactly one receipt, successful status, full coverage, matching run, file, revision and the complete source. An empty array already encodes success. Never pass the private ticket to the model.
4. A stopped RESUME is one condition. Call `take(ticket,{operator,host,operation,decision})` with the current trusted evidence and original replies. Each reply has fields `text` and `finish`. The application checks the operator, the grant and the full receipt again. Core extracts the original bytes between one pair of square brackets. Only RELEASE makes this output available. An empty span is valid. A returned passage is no receipt of delivery.
5. HALT ends this attempt. A veto, mismatch, malformed answer, cancellation or spent ticket cannot be retried under another policy. Cancel any pending ticket when the operation is abandoned. Keep one authority over the request history. A new in-memory router cannot remember a previous process.

The study collected both proposals independently for scoring even when one failed. Production code should stop as soon as a failure is known. The public controls measure the selector alone. The additional scope guard was tested after generation and leaves all scores unchanged. The English templates were evaluated. The Russian edition is supplied separately.
