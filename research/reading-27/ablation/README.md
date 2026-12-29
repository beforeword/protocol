# Llama 3.2 3B · Removing three worked operations

In the first pass with 2.7, this configuration returned the literal editing example `do/not/stop` 134 times. The Compact follow-up changed multiple rules. This additional check removes only the three worked copy and editing examples from the full instruction. The vocabulary examples and all other words stay fixed.

Run all 1,000 prompts on Llama 3.2 3B three times with the original settings. Report the exact count of that literal output, total matches and paired changes against 2.7. No answer replaces an earlier result. This is an exploratory comparison on the same tasks after inspecting model outputs. The earlier reserved split is descriptive here.

[Input](instruction.txt) · [Rebuild and compare](make.py) · [Original](../instruction-2.7.txt)
