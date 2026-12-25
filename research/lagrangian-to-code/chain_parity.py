"""MEASURED: once the iteration has settled, the compiled C of the chain depends on J only through J being even or odd.

    uv run python research/lagrangian-to-code/chain_parity.py [--write]          about a minute

Same program, starts and energy as `chain_drift.py`. For one start of each kind and each J in ROUNDS we compare the doubles of the
state at up to 270 steps of a run with those for J = 20 (J even) or J = 21 (J odd). `same_state`: for how many of the 5 starts all
these doubles are the same, for each J. `same_energy`: for how many H is exactly the same at the end.
`other_state` names the starts for which some double differs, with the size of the largest number that differs.
`kinds` has H_end - H_0 in u for J = 20 and 21.
`differ` is the number of single steps, out of `singles` taken from states of the run with J = 20, that J = 20 and J = 21 do not
round to the same doubles.
"""
import argparse
import json
import tempfile
from pathlib import Path

import chain_drift as cd

RECORD = cd.HERE / "chain_parity.json"
ROUNDS = (20, 21, 35, 36, 50, 51)
STEPS = {1: 2 ** 15, 2: 2 ** 15, 3: 2 ** 15, 32: 2 ** 14, 1024: 2 ** 9}
SINGLES = 256


def compare(n: int, level: int) -> dict:
    T = STEPS[n]
    states = [cd.starts(kind, n, level, 1)[0] for kind in cd.KINDS]
    at = sorted({2 ** k for k in range(T.bit_length())} | {k * (T // SINGLES) for k in range(1, SINGLES + 1)})
    ends, one = {}, {}
    for J in ROUNDS:
        with tempfile.TemporaryDirectory() as tmp:
            exe = cd.build(cd.chain_c.chain(n, J, cd.SLOPE), n, Path(tmp))
            ends[J] = cd.run(exe, n, states, at)
            if J <= 21:
                here = [z for run in ends[20] for z in run[-SINGLES:]]
                one[J] = [z[0] for z in cd.run(exe, n, here, [1])]
    pairs = {J: list(zip(ends[J], ends[20 + J % 2])) for J in ROUNDS[2:]}
    return {"case": (n, level), "steps": T, "same_state": {str(J): sum(a == b for a, b in x) for J, x in pairs.items()},
            "same_energy": {str(J): sum(cd.H(a[-1]) == cd.H(b[-1]) for a, b in x) for J, x in pairs.items()},
            "other_state": {cd.KINDS[k]: max(max(abs(u), abs(v)) for x in pairs.values() for a, b in [x[k]] for s, t in zip(a, b)
                                             for u, v in zip(s[0] + s[1], t[0] + t[1]) if u != v)
                            for k in range(len(states)) if any(x[k][0] != x[k][1] for x in pairs.values())},
            "kinds": {kind: {str(J): float((cd.H(ends[J][k][-1]) - cd.H(states[k])) / cd.U) for J in (20, 21)}
                      for k, kind in enumerate(cd.KINDS)},
            "differ": sum(a != b for a, b in zip(one[20], one[21])), "singles": len(one[20])}


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--write", action="store_true", help="record in chain_parity.json")
    a = ap.parse_args()
    rows = []
    for n in STEPS:
        for level in cd.LEVELS:
            rows.append(cd.rounded(compare(n, level)))
            print(json.dumps(rows[-1]), flush=True)
    if a.write:
        RECORD.write_text(cd.compact({"what": "MEASURED, energies in u = 2^-53; see chain_parity.py", "rows": rows}, 3) + "\n")


if __name__ == "__main__":
    main()
