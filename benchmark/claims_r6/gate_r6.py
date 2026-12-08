"""The round 6 reach gate (item 3 of the 2026-12-08 probe-ran entry of PREREG_R6_SAMPLE.md).

No claim is drawn from the round 6 sample until gate(m3, m3p) is True, where, on the 23 claims of
benchmark/claims_r6/REACH_BASELINE.json after the round 6 pipeline:
* m3  = claims reached as run_r5.outcome_of gives it (the preregistered M3);
* m3p = claims probe-ran reached (benchmark/claims_r6/m3p_r5.py's cause table).

Bars: m3 >= 10 (REACH_BASELINE's would-be-reached count) and m3p >= 7 (the number of claims round 5 REPORTED reached,
so at least that many must now be actually probed). Round 5's own m3p, 3 of 23, is a reference figure only.
"""
from __future__ import annotations

N = 23            # the claims of REACH_BASELINE.json
M3_BAR = 10       # REACH_BASELINE's would-be-reached count
M3P_BAR = 7       # round 5's reported reach (outcome_of), 7 of 23
R5_M3P = 3        # round 5's probe-ran reach (M3P_R5.json): reference only, not a bar


def gate(m3: int, m3p: int) -> tuple[bool, str]:
    """(passes, reason) for a round 6 run with M3 = m3 and M3p = m3p, both out of N."""
    if not (0 <= m3p <= m3 <= N):
        raise ValueError(f"need 0 <= M3p <= M3 <= {N}, got M3 {m3}, M3p {m3p}")
    fails = []
    if m3 < M3_BAR:
        fails.append(f"M3 {m3} of {N} < {M3_BAR}")
    if m3p < M3P_BAR:
        fails.append(f"M3p {m3p} of {N} < {M3P_BAR}")
    if fails:
        return False, "gate FAILS: " + "; ".join(fails)
    return True, f"gate passes: M3 {m3} of {N} >= {M3_BAR} and M3p {m3p} of {N} >= {M3P_BAR}"
