# Probe v4: plants the current rules exclude from the as-ran draw

The v4 rerun's outputs stand as they ran at commit dd96a2e1: `PROBE.md`, `results.json`, `truth.json`,
`supply.json`, `d_shrink.json` and `lean/*.json` are unchanged and `SHA256SUMS` still matches them. Two code lines of
`SHA256SUMS` name the files as they were at dd96a2e1, not the files on disk now: `plant4.py` (changed since by the
rule commits: rule a dropped, rule g and check h added) and `probe.py` (a header and a guard in `main` added since, see
below). `tests/test_seeded_probe.py` checks the output lines against the files and the two code lines against
dd96a2e1.

We did not regenerate the draw. Instead the current rules were applied as a filter to the 46 plants the rerun drew
(`results.json`). For each plant the filter asks whether `plant4.candidates` still gives the same rule and text on
the same base, and whether `plant4.alpha_equivalent` holds between the plant and its base (check h). It rejects
exactly two plants:

| plant | base | cluster | as-ran label | rejected by |
|---|---|---|---|---|
| O08 (O-swap `uL ↔ uR`) | pilot 1 w07 | cl60 | BINDER-ORDER (EQUIVALENT) | rule g: `uL` and `uR` are bound by one `∀` group (`plant4.bound_rename_swap`), so the swap is a bound-variable rename. Check h also rejects it, because the plant is alpha-equivalent to its base. |
| D01 (D-shrink, `nu ≤ 2` -> `nu ≤ 1`) | pilot 1 w02 | cl59 | OS-UNDECIDED (UNDECIDED) | rule a is dropped. D-shrink was rule a's plant. The current `plant4.candidates` gives no D plant on a base whose reference is a refutation (the branch that replaces rule a), and this base is one. Rule g does not apply to D01, and check h does not reject it (not alpha-equivalent). |

No other plant is rejected. The C, D-mono, N, Q-a and Q-b arms, drawn again with the current rules, are byte for byte
the rerun's (ids, rules, texts). O08 and D01 stay in the as-ran files. Any reading of the probe under the current rules
leaves them out.

Each of the two was the only candidate of its cluster in its arm, so a regenerated draw would move the O and D draws
(`SITES.md` section 5) and leave the plants it newly draws unlabelled. The team decided against that. The
confirmatory draw after signing runs the current `plant4.py` from scratch. It does not start from this probe's draw.

Rules the filter used: `RULES.SHA256SUMS` (plant.py, plant4.py, key.py), RULES_SHA =
`cfb4710721b82600cd635f28e0d6bdcdb86fdbccb05ea111c91cc0d40661cf63` (sha256 of that file).

`probe.py` is the script as ran. It calls rule a's removed code and keys its Lean caches on the git tree of
`seeded-referee/harness/`, which has changed since. `main` refuses to run unless `plant4.py` has the as-ran sha256
and the harness tree is the as-ran one (`AS_RAN`, the values in `results.json`'s meta). To reproduce the run, use
`git worktree add <dir> dd96a2e1` and run `probe.py` (or `run_all.sh`) from `<dir>`.
