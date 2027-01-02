# Supplemental Mistral controls

The original 512-token slots produced service errors on the user-only Mistral requests. A separate run on both sets used 64 slots of 1,024 tokens. The frozen pairs and the original errors remain in each series. The supplemental comparisons cross two slot configurations. They are descriptive, not a clean estimate of an instruction effect.

Run from the root with the scoring environment. Use a separate scratch directory for the wider engine. Copy trial/engine.py to trial/wider.py, changing only slots=128 to slots=64, slots*512 to slots*1024 and the HTTP thread count from 128 to 64. Use window/run.py with index 1, inputs.json bytes, a local writer that refuses replacement, and the seed in follow/seed.txt. The prompt, user-only message, templates, weights, 48-token answer limit, decoding and exclusion rules are unchanged. Files named 1_o0_* refer to 2.17 and 1_o1_* to 2.17.1.

For archive verification, run python3 -B window/score_control.py after both main scoring passes. No model is needed for rescoring.
