"""A negative control for the proofs that a path of the estimator is empty (`wiring._no_state`, `empties.no_state`).

In check (ii-a) the prover is asked only about paths that no state hit, so nothing there can show that it is wrong. Here it is
asked about every path that a state hits, and it must never say "empty". If it does, `explain` evaluates the conditions of the
path at that state in exact fractions, with roots to 60 digits. There are three cases: rounding turned a condition, so the
exact state takes another path; a formula is undefined there; or the prover is WRONG.

That nothing is found is the result of a test on finitely many states. It is no proof that the prover is right.
"""
from collections import Counter
from fractions import Fraction as Q

import branches as b
import empties
import proofs
import speeds
import wiring as w

PROVERS = {"_no_state": lambda S, e, k, s, kind: w._no_state(S, e, k, s, kind, set()),
           "empties.no_state": lambda S, e, k, s, kind: empties.no_state(S, e, k, kind, set())}
SURE = Q(1, 10**45)                                 # two different numbers closer than this are not told apart by 60 digits


def kind_of(g, WL, WR):
    """"novac" or "vac", as the facts of `proofs.finish` have it: no vacuum if 2 (aL + aR)/(g - 1) > uR - uL. Decided on
    the squares, without a root. None for a state that the proofs do not speak of: rho or p is not positive."""
    if not all(W[k] > 0 for W in (WL, WR) for k in (0, 3)):
        return None
    x, y = (g * W[3] / W[0] for W in (WL, WR))
    d = (g - 1) * (WR[1] - WL[1]) / 2               # sqrt(x) + sqrt(y) > d ?
    rest = d * d - x - y
    return "novac" if d < 0 or rest < 0 or 4 * x * y > rest * rest else "vac"


def hits(J, given):
    """({(path, kind): [env]}, counts): the paths of the estimator that these inputs hit in the sense of (ii-a). A hit is past
    the conditions of the entry function, into the estimator for this direction, equal to both builds bit for bit, and not an
    input where our reading meets inf or NaN (rule 5)."""
    here, found, count = tuple(w._at(J, "estimator", J["axis"])["fixed"].items()), {}, Counter()
    for env, WL, WR in given:
        try:
            r = w.joined(J, env)
        except b.NotFinite:
            count["skipped"] += 1
            continue
        if not all(w.same(J, w.call(J, build, env), r["out"]) for build in ("reading", "audited")):
            count["differs from a build"] += 1
            continue
        count["equal in both builds"] += 1
        for k in {k for piece, fixed, k in r["hits"] if piece == "estimator" and fixed == here}:
            kind = kind_of(J["m"]["g"], WL, WR)
            if kind is None:
                count["rho or p not positive"] += 1
            else:
                found.setdefault((k, kind), []).append(env)
    return found, count


def explain(S, e, k, env):
    """What the conditions of path k, and those for the call, are at this input in exact arithmetic: [(what, text of the
    condition, left, right)] for those that do not hold. If all hold it is empty: the exact state takes the path."""
    env, memo, out = {n: Q(x) for n, x in env.items()}, {}, []
    for op, left, right, text in e["pre"] + e["paths"][k]["conds"]:
        try:
            x, y = speeds.value(S["table"], [left, right], env, memo)
        except ZeroDivisionError as error:          # a root of a negative number too
            out.append(("undefined", text, str(error), None))
            continue
        if x != y and abs(x - y) <= SURE * (abs(x) + abs(y)):
            out.append(("not decided with 60 digits", text, x, y))
        elif not speeds.TRUE[op](x - y):
            out.append(("rounding", text, x, y))
    return out


def ask(J, S, e, k, kind, seconds=w.PROOF):
    """{prover: (answer, more)}. S is what `wiring._empty` gives to the prover. Answers: "empty"; "gave up" after the full
    search; "limit" of time, which says nothing about the prover; "exception"."""
    s, out = proofs.setting(S), {}
    for name, prove in PROVERS.items():
        empty, why = speeds.timed(J, f"control {name}", lambda prove=prove: prove(S, e, k, s, kind), seconds)
        out[name] = (("empty", None) if empty else ("gave up", None) if why is None else
                     ("limit", why) if why.startswith(("time limit", "clock limit")) else ("exception", why))
    return out


def control(J, S, found, note=lambda row: None, seconds=w.PROOF):
    """One row for every path, kind and reading of the estimator that these hits reach: {"path", "kind", "call", "states",
    "exact": how many of them take the path in exact arithmetic too, "answers", "wrong": inputs, "explained": [...]}."""
    S, rows = w._anywhere(S), []
    for (k, kind), envs in sorted(found.items()):
        for n, e in enumerate(S["est"]):
            if e["paths"] is None:
                continue
            why = [explain(S, e, k, env) for env in envs]
            own = {x[3] for x in e["pre"]}
            mine = [i for i, x in enumerate(why) if not any(c[1] in own for c in x)]
            if len(S["est"]) > 1 and not mine:      # these states come from another call of the estimator
                continue
            answers = ask(J, S, e, k, kind, seconds)
            said = any(a == "empty" for a, _ in answers.values())
            rows.append({"path": k, "kind": kind, "call": n, "states": len(envs), "exact": sum(not x for x in why), "answers": answers,
                         "wrong": [env for env, x in zip(envs, why) if said and not x],
                         "explained": [(env, x) for env, x in zip(envs, why) if said and x]})
            note(rows[-1])
    return rows
