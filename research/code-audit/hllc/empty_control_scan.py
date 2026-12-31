"""The control of `empty_control.py` over the states of the scan, for the files that are named.

    PYTHONPATH=research/code-audit uv run --with pycparser --with sympy==1.13.3 python
        research/code-audit/hllc/empty_control_scan.py map.json [map.json ...] [--direction D] [--out rows.json]

In check (ii-a) the scan hits a path first, and then the prover is not asked about it. Here it is asked, alone, with the limits
of the judge: about every path of the estimator that the scan hits and the other states do not. Where it says "empty",
`empty_control.explain` evaluates the conditions of the path in exact fractions at EVERY state that the scan kept for it. The
exact state must not take the path. Each state is one of two:

  explained by rounding   a condition does not hold in exact fractions; the relative difference of its two sides is given,
                          0 if they are equal and only rounding parts them
  UNEXPLAINED             the exact state takes the path, so the prover is wrong; or nothing but an undefined formula, or two
                          numbers that 60 digits do not tell apart, keeps it from the path, which somebody has to look at

The scan keeps at most `scan.EACH` states for a path from the random states and as many from those at the constants, so this
says nothing about other states, nor about paths that the scan misses. The exit code is 1 if a state is unexplained.
"""
import argparse
import json
import sys
import tempfile

import branches as b
import clock
import empty_control as ec
import judge_join as jj
import mapping
import reading
import scan
import wiring as w


def apart(x, y):
    """The difference of the two sides of a condition, relative to their size: 1 if one of them is 0."""
    return float(abs(x - y) / (abs(x) + abs(y) or 1))


def why_not(S, k, env):
    """(explained, [text], relative difference or None): why the exact state does not take path k, in any call of the
    estimator whose own conditions it meets. The largest difference among the conditions that rounding turned."""
    rows = [(ec.explain(S, e, k, env), {c[3] for c in e["pre"]}) for e in S["est"] if e["paths"] is not None]
    mine = [x for x, own in rows if not any(c[1] in own for c in x)] or [x for x, _ in rows]
    turned = [[c for c in x if c[0] == "rounding"] for x in mine]
    texts = [f"{what}: {text}" + (f": {float(x):.17g} and {float(y):.17g}" if y is not None else f": {x}") for r in mine for what, text, x, y in r]
    if not mine or not all(mine):
        return False, ["the exact state takes the path: THE PROVER IS WRONG" if mine else "no call of the estimator is read"], None
    return all(turned), texts, max((apart(x, y) for r in turned for _, _, x, y in r), default=None)


def control(J, S, given):
    """{"asked": [path that only the scan hits], "empty": [those that the prover alone calls empty], "not shown": {path: cause},
    "rows": [a kept state of an empty path], "scans", "counts"}. J["shared"]["states"]: of the direction judged first."""
    r, hit = w._at(J, "estimator", J["axis"]), {}
    fixed = tuple(r["fixed"].items())
    for env, _, _ in given:
        try:
            for piece, at, k in w.joined(J, env)["hits"]:
                hit.setdefault((piece, at), set()).add(k)
        except b.NotFinite:
            continue
    before, note, scans, kept, counts = set(hit.get(("estimator", fixed), ())), {}, [], {}, {}
    for env, WL, WR in w._scanned(J, hit, note, scans):
        found, count = ec.hits(J, [(env, WL, WR)])
        for n, x in count.items():
            counts[n] = counts.get(n, 0) + x
        for k, _ in found:
            if k not in before:
                kept.setdefault(k, {}).setdefault((WL, WR), []).append(env)
    J["shared"].pop("proofs", None)                 # the prover alone, also in the second direction
    said = {k: w._empty(J, S, "estimator", fixed, k, r["paths"][k], True) for k in sorted(kept)}
    rows, A = [], w._anywhere(S)
    for k in (k for k, x in said.items() if x is True):
        for state, envs in kept[k].items():
            got = [why_not(A, k, env) for env in envs]          # the same state at other positions
            bad = [x for x in got if not x[0]]
            _, texts, much = (bad or got)[0]
            rows.append({"path": k, "state": [[str(x) for x in W] for W in state], "explained by rounding": not bad,
                         "relative difference": much, "conditions": texts})
    return {"asked": sorted(kept), "empty": [k for k, x in said.items() if x is True],
            "not shown": {k: getattr(x, "cause", w.NO_PROOF) for k, x in said.items() if x is not True},
            "states kept": {k: len(x) for k, x in kept.items()}, "rows": rows, "scans": scans, "counts": counts}


def lines(name, d, x):
    out, n = [], len(x["empty"])
    head = f"{name} direction {d}"
    out.append(f"{head}: {len(x['asked'])} paths hit by the scan only, {n} of them called empty by the prover alone; states: {x['counts']}")
    out += [f"{head}: scan from {s['scan']} {'stopped at its time limit' if s['stopped at time limit'] else 'ended by itself' if s['ran'] else 'did not run'}"
            for s in x["scans"]]
    late = [k for k, c in x["not shown"].items() if c != w.NO_PROOF]
    out += [f"{head}: the prover did not finish on paths {late}, so they say nothing about it"] if late else []
    for r in x["rows"]:
        much = f", relative difference {r['relative difference']:.2e}" if r["relative difference"] is not None else ""
        out.append(f"{head} path {r['path']}: {'explained by rounding' if r['explained by rounding'] else 'UNEXPLAINED'}{much}: {'; '.join(r['conditions'])[:400]}")
    one = [k for k in x["empty"] if x["states kept"][k] == 1]
    out += [f"{head}: the scan kept only one state for paths {one}"] if one else []
    return out


def main(args):
    p = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    p.add_argument("files", nargs="+")
    p.add_argument("--direction", type=int, help="only this one; without it the second starts from the states of the first, as in the judge")
    p.add_argument("--out")
    a = p.parse_args(args)
    out, bad, states = [], 0, 0
    print(f"The scan keeps at most {scan.EACH} states for a path from each of its two parts. Other states are not looked at.")
    for name in a.files:
        m, first = mapping.load(name), []
        for d in m["directions"] if a.direction is None else [a.direction]:
            with tempfile.TemporaryDirectory() as folder:
                J, S = w.reading_of(m, d, folder), reading.read(m, d)
                J["shared"] = {"states": first}
                x = control(J, S, jj.states_for(J))
            first = J["shared"]["states"]
            print("\n".join(lines(name, d, x)), flush=True)
            out.append({"file": name, "direction": d, **x})
            states, bad = states + len(x["rows"]), bad + sum(not r["explained by rounding"] for r in x["rows"])
    much = [r["relative difference"] for x in out for r in x["rows"] if r["explained by rounding"]]
    print(f"{sum(len(x['empty']) for x in out)} paths, {states} states: {states - bad} explained by rounding"
          + (f" (relative differences up to {max(much):.2e})" if much else "") + f", {bad} unexplained")
    if a.out:
        with open(a.out, "w") as f:
            json.dump(jj.plain(out), f, indent=1)
    return 1 if bad else 0


def limited(args):
    clock.cap()
    with clock.watched():
        return main(args)


if __name__ == "__main__":
    sys.exit(limited(sys.argv[1:]))
