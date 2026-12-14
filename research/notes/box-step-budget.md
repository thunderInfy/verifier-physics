# Step budget of rk_box / imex_box (2026-12-14)

`physverify/rk_box.py` and `physverify/imex_box.py` used to stop a verdict with UNKNOWN('limit: ...') once
`time.monotonic()` passed a deadline (MAX_SECONDS = 120 s, IMEX_MAX_SECONDS = 60 s). So the same input could be
decided on an idle machine and UNKNOWN on a loaded one. The deadline is now a count: every call of `_Search.tick`
(the place the deadline was checked) counts one step, and past MAX_STEPS (rk_box) or IMEX_MAX_STEPS (imex_box) the
verdict is UNKNOWN('limit: more than N steps (<phase>; physverify/rk_box.py MAX_STEPS)'). One counter per verdict
(one `_Search` per verdict). The keyword `seconds=` of `order`, `stable`, `imex_order_box` and `imex_order_box_lit`
is now `steps=`. Callers that build a `_Search` themselves with `float("inf")` as the second argument
(physverify/rk_round2.py, benchmark/crosscheck_rk/run.py, tools/ssp54_source_check.py) meant "no deadline" and
now mean "no step limit": unchanged. "seconds" stays in the returned record as measured time and decides nothing. There is no outer
wall-clock guard.

## What a step is

One tick per: condition enclosed by the refutation, LP start (rk_box only), Gauss-Newton step, alternative free
set, Krawczyk Jacobian row, exact-witness point. Per verdict the loops bound the count by
C + 512 + 1 + 12 (n - r + 1) + min(r, 19) + 20 r (rk_box: C conditions, r of them involving a box entry, n box
entries, 512 = MAX_WITNESS_POINTS, 12 = NEWTON_STEPS, 20 = MAX_FREE_SETS; imex_box tries 4 free sets, not 20, and
has no LP tick). A caller's own `free_sets` list adds r ticks per set. For inputs rk_box accepts (order <= 5, so
C <= 18; n <= 72, an 8-stage Shu-Osher form) the bound is about 1,570, below MAX_STEPS. So on rk_box's accepted
inputs the budget is a backstop for later changes to the search, not a rule that decides today. imex_box can pass
it only with about 150 or more box variables (e.g. literal input with that many literals).

## Calibration

Every rk_box / imex_box search was instrumented (steps at the end of each search, by outcome) over:
the full suite `pytest tests/ --ignore=tests/test_lean.py` (4 shards, all test files, including test_rk_box*,
test_imex_box*, test_irk*, test_paper_numbers and the artifact-harvest runners' tests); every item of
benchmark/crosscheck_rk at S = 4, 6, 10 (typed and raw input, 3,349 verdicts, compared with results_S*.jsonl: 0
differences); the ikraw ladder rerun (benchmark/ikraw, 111 claims, compared with out/run_1.json: 0 differences);
the IMEX stage 2 runner rerun (benchmark/imex_s2, compared with out/run_1.json: every verdict and reason equal;
the only differences are module sha256s and the failing_all field added on 2026-12-10).

| search | outcome | searches | distinct inputs | max steps | input at the max |
|---|---|---|---|---|---|
| rk_box | VERIFIED | 878 | 209 | 551 | 14 box entries, 12 conditions (test_rk_box_implicit) |
| rk_box | REFUTED | 3,464 | 1,100 | 22 | exact table, 58 conditions (stepmap tests through rk_round2, which calls `_Search.refute` directly with no budget) |
| rk_box | UNKNOWN (search exhausted) | 34 | 16 | 541 | crosscheck_rk item, n = 8 |
| rk_box | UNKNOWN (limit) | 1 | 1 | 1 | the forced `steps=0` test only |
| imex_box | VERIFIED | 67 | 33 | 533 | ARS222 literal input, n = 10, m = 6 |
| imex_box | REFUTED | 25 | 16 | 7 | |
| imex_box | UNKNOWN (search exhausted) | 36 | 18 | 660 | degenerate 6-stage order-3 pair, n = 42, m = 20 |
| imex_box | UNKNOWN (limit) | 1 | 1 | 1 | the forced `steps=0` test only |

No pinned or recorded output holds a time-limit verdict (no "limit: more than N s" anywhere in the repository), so
no current limit verdict had to be reproduced. Most of a decided search's steps are the 512 exact-witness points.

Chosen: MAX_STEPS = 2500 (4.5 x 551) and IMEX_MAX_STEPS = 2500 (4.7 x 533). Both are above every exhausted search
seen too (541, 660), so no UNKNOWN changes reason.
