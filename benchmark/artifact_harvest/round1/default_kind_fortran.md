# EXPLORATORY: default-kind Fortran real literals in the adjudicated T entries

Not pinned; no verdict changes. Command: `uv run python benchmark/artifact_harvest/round1/default_kind_fortran.py --loader <out>/loader_S6.jsonl`.

## intended table, not what the code computes

the code computes the single-precision value; the relative difference (~1e-8 for 0.1) is inside the S=6 box, may fall outside at S=10

| repository | entries |
|---|---|
| all | 0 |

| repository | chunk | artifact | pos | text | default-kind literals | file:line | computed | loader row (S=6) |
|---|---|---|---|---|---|---|---|---|
