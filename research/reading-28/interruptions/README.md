# Transport log · First replies and missing positions

Two conditions in the first pass contain recovered positions. Below, the first-attempt column treats each initial transport error or unavailable follow-up as a miss and leaves all other scheduled positions unchanged. The completed column uses the **first returned answer with the requested history**. No reference answers, target matches or scores enter the recovery rule. Length stops are returned answers and remain in place.

| Condition | Initial errors | Missing history | First attempt, tasks / paths / groups | Completed, tasks / paths / groups |
| --- | ---: | ---: | --- | --- |
| Llama 3.2 3B · 2.7 | 89 | 108 | 348 / 55 / 0 | 348 / 57 / 0 |
| Mistral Small 3.2 24B · 2.8 | 329 | 0 | 570 / 103 / 1 | 886 / 103 / 1 |

The denominators are 1,000 single-turn tasks, 1,000 session paths and 250 complete four-path groups. The original [method](../method.md) requires reporting transport errors. Both counts are included because completing interrupted batches was an operational decision made during the run. Use the first column to include service interruptions in the score, and the completed column to compare returned strings.

## Exactly what was retained

The first Mistral transport failure affected every slot from Q0251 through Q0500. The next affected 79 of the next 250. The five affected Llama session blocks contained 89 broken connections and 108 dependent positions without history. The original seven JSON arrays contain 1,750 positions, of which 1,224 already had replies. The full failed Mistral block was replaced only where there was no output.

In the partial recovery a shared counter in [the script as run](repair-as-run.py) advanced for the complete prefix as well as the partial blocks. This caused six entire blocks to be issued again. The secondary arrays are preserved under the suffix `-retry.json`. They are transport records and confer no extra points or passes. For the 1,224 already returned positions the original rows, including their token counts, are retained. Five unavailable Llama quote turns had a different previous copy in the second attempt. [The five inputs](request.json) pair each group with its actual first reply. The [runner](../history.py) obtained [the five completions](response.json) with this original history. No other returned response is replaced.

The corrected [partial recovery](../repair.py) uses independent counters. The full-prefix transport uses [continue_run.py](../continue_run.py). [bounded.py](../bounded.py) limits parallelism to 64 and disables host cache spill. The per-slot limit remains 1,280 tokens. Blocks are committed in order at the transport boundary. A job stopped between blocks does not yield a partial block file. Comparisons therefore concern observable records, including any compute or scheduling changes documented in the job inventory in `jobs.json`.

## Check offline

Run from `research/reading-28` with assertions enabled.

```sh
python3 -IB restore.py
python3 -IB interruptions/test_recovery.py
```

The first command reconstructs all affected rows against the release logs. The second exercises the corrected counter using the original blocks, checks that only the 526 unavailable positions are requested and reproduces both score columns. Each word here, including “error”, “score”, “first” and beforeword, remains a learned word.
