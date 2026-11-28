"""Proofs for the Lean statements of physverify/reconstruction_lean.py (untrusted: it writes only tactic text,
and Lean checks every step).

VERIFIED: the statement defines every quantity by the spec's formula over lists of coefficients. For every
operation of those formulas the proof states its result as the list of coefficients computed here (truncated
series arithmetic with reconstruction.py's polynomial routines; a list is as long as its shortest operand, as
in Recon.lean) and proves it by unfolding that one operation and `ring` per coefficient. Then, definition by
definition in the statement's order, it proves `X = [its value]` by rewriting X's formula with the values of
the leaves and of the definitions before it and with the step lemmas (`simp only`, bottom-up). No goal holds
more than one formula, and no `ring` call more than one product of two known lists.
REFUTED: every value is a rational at the witness's jet; the same definition-by-definition order, each closed
by `norm_num`.
"""

from __future__ import annotations

from fractions import Fraction

from . import reconstruction as R
from .reconstruction_lean import rat, series

STEP = ("simp only [Recon.add, Recon.sub, Recon.scale, Recon.mul, List.cons.injEq, and_true, true_and]; "
        "(try constructorm* _ ∧ _) <;> ring")
OPS = "Recon.add, Recon.sub, Recon.scale, Recon.mul, List.tail_cons"
CLOSE = "all_goals ((try simp only [List.cons.injEq, and_true, true_and]) <;> (try constructorm* _ ∧ _) <;> ring)"


def values(plan: dict) -> tuple[dict, list]:
    """(name -> series of every leaf and definition, the step lemmas as (lhs, rhs) texts in dependency order)."""
    env = {k: (v, series(v)) for k, v in plan["leaves"].items()}
    steps: dict = {}

    def ev(t):
        k = t[0]
        if k in ("leaf", "name"):
            return env[t[1]]
        if k in ("shift", "tail"):          # no lemma: t^k x is the literal list, `.tail` is List.tail_cons
            s, _ = ev(t[2])
            out = [{} for _ in range(t[1])] + s if k == "shift" else s[t[1]:]
            return out, series(out)
        if k == "scale":
            s, txt = ev(t[2])
            out, lhs = [R.pscale(x, t[1]) for x in s], f"Recon.scale {rat(t[1])} {txt}"
        else:
            (a, ta), (b, tb) = ev(t[1]), ev(t[2])
            out = R.smul(a, b, min(len(a), len(b))) if k == "mul" else R.sadd(a, b, 1 if k == "add" else -1)
            lhs = f"Recon.{k} {ta} {tb}"
        rhs = series(out)
        steps.setdefault(lhs, rhs)
        return out, rhs

    for name, t in plan["defs"]:
        env[name] = ev(t)
    return env, list(steps.items())


def _intro(plan: dict) -> list[str]:
    """Name every binder and hypothesis: the jet f.., the leaves and `hl_x : x = [...]`, the definitions and
    `h_X : X = formula`."""
    leaves, defs = list(plan["leaves"]), [n for n, _ in plan["defs"]]
    names = plan.get("fs", []) + leaves + [f"hl_{x}" for x in leaves] + defs + [f"h_{x}" for x in defs]
    return [f"intro {' '.join(names)}"]


def proof(plan: dict) -> str:
    env, steps = values(plan)
    witnesses = [series(env[name][0][cut:]) for name, cut in plan["cuts"].items()]     # rN, rD, rDm
    lines = _intro(plan) + [f"have s{i} : {lhs} = {rhs} := by {STEP}" for i, (lhs, rhs) in enumerate(steps)]
    known = [f"hl_{x}" for x in plan["leaves"]] + [f"s{i}" for i in range(len(steps))]
    for name, _ in plan["defs"]:
        lines.append(f"have e_{name} : {name} = {env[name][1]} := by\n  rw [h_{name}]\n  simp only [{', '.join(known)}, "
                     "List.tail_cons]\n  " + CLOSE)
        known.insert(0, f"e_{name}")
    lines += [f"refine ⟨{', '.join(witnesses)}, ?_⟩",
              f"simp only [{', '.join(f'e_{n}' for n, _ in plan['defs'])}, List.cons.injEq, and_self, and_true, true_and]",
              CLOSE]
    return "\n".join(lines)


def refutation_proof(plan: dict) -> str:
    env, _ = values(plan)
    ref = plan["refuted"]
    at = lambda name, j: next(iter(env[name][0][j].values()), Fraction(0))
    c, ds = at("N", ref["N"]), [at(D, 0) for D in ref["D"]]
    wit = [rat(c), *map(rat, ds), series(env["N"][0][ref["N"] + 1:]), *(series(env[D][0][1:]) for D in ref["D"])]
    lines, known = _intro(plan), [f"hl_{x}" for x in plan["leaves"]]
    for name, _ in plan["defs"]:
        lines.append(f"have e_{name} : {name} = {env[name][1]} := by\n  rw [h_{name}]\n  norm_num [{', '.join(known)}, {OPS}]")
        known.insert(0, f"e_{name}")
    lines += [f"refine ⟨{', '.join(wit)}, ?_⟩", f"norm_num [{', '.join(f'e_{n}' for n, _ in plan['defs'])}]"]
    return "\n".join(lines)
