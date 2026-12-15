EXPLORATORY: pilot 1 was used to design N1/N2/MINMAX_TAC; NOT PRIMARY, never pooled with the primary analysis.

# Pilot 1 rescored through the revision 9 harness

A regression check that the revision 9 harness (N1/N2 in `harness/normalize.py`, MINMAX_TAC, the LC split)
reproduces the pilot diagnostic (`runs/pilot/diagnostic/DIAGNOSTIC.md`). It is not evidence that the redesign works:
N1, N2 and MINMAX_TAC were designed on these 10 units. `EXPECTED.md` was written and committed before the run.

Inputs: the frozen writer outputs in `runs/pilot/writer/s1/` (`statements.json`, `stage-manifest.json`,
`statements.clean.json`), copied byte for byte into `writer/s1/` here so that `harness/score.py` reads the usual run
layout; nothing under `runs/pilot/writer/` is changed. The staged specs are not needed: N2 takes `a` from the unit's
spec through the harness (`sign_cover.unit_specs`).

Commands (from the repository root; `rescore.sh` runs them):

```
uv run python research/next-paper/fresh-writer/harness/equiv.py --statements <here>/writer/s1/statements.json \
    --ids <here>/writer/s1/stage-manifest.json --out <here>/writer/s1/equiv.json --errors <here>/writer/s1/equiv-errors.json
uv run python research/next-paper/fresh-writer/harness/equiv.py ... --heartbeats 8000000 --out <here>/writer/s1/equiv_2N.json \
    --errors <here>/writer/s1/equiv-errors_2N.json
uv run python research/next-paper/fresh-writer/harness/score.py --run <here> --phase pilot
```

Results: `writer/s1/equiv.json`, `equiv_2N.json`, `score.json`, `score.md`, and the comparison with `EXPECTED.md`
in `../../../signing-rev9/RESULT.md`.
