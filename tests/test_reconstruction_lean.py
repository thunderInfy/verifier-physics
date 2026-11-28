"""The Lean replay of the order verdicts (physverify/reconstruction_lean.py, judge; reconstruction_planner.py,
planner), without Lean: every decided order claim of benchmark/reconstruction/ is stated (one theorem per sign
branch for VERIFIED, one for REFUTED), the statement does not depend on the planner, and the planner's values
satisfy what the statement asserts (so a rejection would be Lean's, not a mismatch). The label never reads as
"proven (Lean)"."""

import json
from fractions import Fraction

import pytest

from physverify import reconstruction as R
from physverify import reconstruction_lean as RL
from physverify import reconstruction_planner as RP

SPECS = {p.stem: json.loads(p.read_text()) for p in sorted(R.BENCH.glob("*.json"))}
CASES = [(n, j) for n, s in SPECS.items() for j, c in enumerate(s["claims"]) if c["claim"] == RL.CLAIM]


class Spy:
    plans: list = []

    @classmethod
    def proof(cls, plan):
        cls.plans.append(("v", plan))
        return "skip"

    @classmethod
    def refutation_proof(cls, plan):
        cls.plans.append(("r", plan))
        return "skip"


def _obligations(name, j, planner):
    s = SPECS[name]
    r = {k: v for k, v in R.check_claim(s["reconstruction"], s["claims"][j]).items()}
    return r, RL.obligations(s["reconstruction"], s["claims"][j], r, "t", planner)


TOO_LARGE = {("weno5-m-fd", 4)}       # weight denominators above RL.MAX_TERMS monomials: not stated


@pytest.mark.parametrize("name,j", CASES)
def test_order_verdict_is_stated_and_the_planner_meets_it(name, j):
    Spy.plans = []
    if (name, j) in TOO_LARGE:
        with pytest.raises(RL.Unsupported, match="monomials"):
            _obligations(name, j, Spy)
        return
    r, obs = _obligations(name, j, Spy)
    if r["verdict"] not in (R.VERIFIED, R.REFUTED):
        assert obs == []
        return
    assert obs and len(obs) == len(Spy.plans)
    if r["verdict"] == R.REFUTED:
        assert len(obs) == 1
    for (kind, plan), (_, stmt, _) in zip(Spy.plans, obs):
        env = RP.values(plan)[0]
        N = env["N"][0]
        for _, t in plan["defs"]:            # each `.tail` drops coefficients the statement says are 0
            if t[0] == "tail":
                assert not any(env[t[2][1]][0][:t[1]])
        if kind == "v":
            z = plan["cuts"]["N"]
            assert len(N) >= z and not any(N[:z])
            for D in [k for k in plan["cuts"] if k != "N"]:
                assert f"{D} = {RL.poly(env[D][0][0])} :: r{D}" in stmt
        else:
            ref = plan["refuted"]
            c = next(iter(N[ref["N"]].values()), 0)
            ds = [next(iter(env[D][0][0].values()), 0) for D in ref["D"]]
            prod = Fraction(1)
            for d in ds:
                prod *= d
            assert not any(N[:ref["N"]]) and all(d > 0 for d in ds) and c == Fraction(r["coefficient"]) * prod


def test_statements_do_not_depend_on_the_planner():
    for name, j in CASES[:12]:
        _, a = _obligations(name, j, Spy)
        _, b = _obligations(name, j, None)
        assert [(n, s) for n, s, _ in a] == [(n, s) for n, s, _ in b]


def test_label_is_not_a_proof_label():
    assert not RL.LABEL.startswith("proven")
