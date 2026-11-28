"""Proofs for the Lean statements of physverify/reconstruction_lean.py (untrusted: it writes only tactic text,
and Lean checks every step).

VERIFIED: the statement defines every quantity by the spec's formula over lists of coefficients. The planner
computes every intermediate list (truncated series arithmetic with reconstruction.py's polynomial routines; a
list is as long as its shortest operand, as in Recon.lean) and writes each distinct one once, as a name
`L_i` with `hL_i : L_i = [...]`. For every operation of the formulas it proves `op L_a L_b = L_c` by
substituting the three lists, unfolding that one operation and `ring` per coefficient. Then, definition by
definition in the statement's order, `X = L_x`: X's formula rewritten bottom-up with those step lemmas and the
definitions before it (`simp only`). No `ring` call sees more than one product of two known lists, and no
literal list is elaborated twice.
REFUTED: every value is a rational at the witness's jet; definition by definition, each closed by `norm_num`.
"""

from __future__ import annotations

from fractions import Fraction

from . import reconstruction as R
from .reconstruction_lean import rat, series

STEP = ("simp only [Recon.add, Recon.sub, Recon.scale, Recon.mul, List.cons.injEq, and_true, true_and]; "
        "(try constructorm* _ ∧ _) <;> ring")
OPS = "Recon.add, Recon.sub, Recon.scale, Recon.mul, List.tail_cons"
CLOSE = "all_goals ((try simp only [List.cons.injEq, and_true, true_and]) <;> (try constructorm* _ ∧ _) <;> ring)"


def values(plan: dict) -> tuple[dict, list, list]:
    """(name -> (series, the Lean name of its list) for every leaf and definition, the distinct intermediate
    lists as (name, literal text), the step lemmas as (statement, rewrites, tactic)). A leaf is its own name,
    with `hl_x`; every other list value is `L_i`, with `hL_i`."""
    env = {k: (v, k) for k, v in plan["leaves"].items()}
    lits = {series(v): k for k, v in plan["leaves"].items()}
    hyp = {k: f"hl_{k}" for k in plan["leaves"]}
    named: list = []
    steps: dict = {}

    def ref(out: list) -> str:
        txt = series(out)
        if txt not in lits:
            lits[txt] = f"L{len(named)}"
            hyp[lits[txt]] = f"hL{len(named)}"
            named.append((lits[txt], txt))
        return lits[txt]

    def ev(t):
        k = t[0]
        if k in ("leaf", "name"):
            return env[t[1]]
        if k == "shift":
            s, a = ev(t[2])
            out, lhs, args, tac = [{} for _ in range(t[1])] + s, f"({'0 :: ' * t[1]}{a})", [a], ""
        elif k == "tail":
            s, a = ev(t[2])
            out, lhs, args, tac = s[t[1]:], a + ".tail" * t[1], [a], "simp only [List.tail_cons]"
        elif k == "scale":
            s, a = ev(t[2])
            out, lhs, args, tac = [R.pscale(x, t[1]) for x in s], f"Recon.scale {rat(t[1])} {a}", [a], STEP
        else:
            (x, a), (y, b) = ev(t[1]), ev(t[2])
            out = R.smul(x, y, min(len(x), len(y))) if k == "mul" else R.sadd(x, y, 1 if k == "add" else -1)
            lhs, args, tac = f"Recon.{k} {a} {b}", [a, b], STEP
        c = ref(out)
        if lhs not in steps:
            steps[lhs] = (f"{lhs} = {c}", [hyp[n] for n in dict.fromkeys(args + [c])], tac)
        return out, c

    for name, t in plan["defs"]:
        env[name] = ev(t)
    return env, named, list(steps.values())


def _intro(plan: dict) -> list[str]:
    """Name every binder and hypothesis: the jet f.., the leaves and `hl_x : x = [...]`, the definitions and
    `h_X : X = formula`."""
    leaves, defs = list(plan["leaves"]), [n for n, _ in plan["defs"]]
    names = plan.get("fs", []) + leaves + [f"hl_{x}" for x in leaves] + defs + [f"h_{x}" for x in defs]
    return [f"intro {' '.join(names)}"]


def proof(plan: dict) -> str:
    env, named, steps = values(plan)
    witnesses = [series(env[name][0][cut:]) for name, cut in plan["cuts"].items()]     # rN, rD, rDm
    lines = _intro(plan)
    lines += [f"obtain ⟨{n}, h{n}⟩ : ∃ L : List ℝ, L = {txt} := ⟨_, rfl⟩" for n, txt in named]
    for i, (stmt, used, tac) in enumerate(steps):
        lines.append(f"have s{i} : {stmt} := by\n  rw [{', '.join(used)}]" + (f"\n  all_goals ({tac})" if tac else ""))
    known = [f"s{i}" for i in range(len(steps))]
    for name, _ in plan["defs"]:
        lines.append(f"have e_{name} : {name} = {env[name][1]} := by\n  rw [h_{name}]\n  simp only [{', '.join(known)}]")
        known.append(f"e_{name}")
    hs = "".join(f"h{n}, " for n, _ in named) + "".join(f"hl_{x}, " for x in plan["leaves"])   # a value may be a leaf's
    lines += [f"refine ⟨{', '.join(witnesses)}, ?_⟩",
              f"simp only [{''.join(f'e_{n}, ' for n, _ in plan['defs'])}{hs}List.cons.injEq, and_self, and_true, true_and]",
              CLOSE]
    return "\n".join(lines)


def refutation_proof(plan: dict) -> str:
    env, _, _ = values(plan)
    ref = plan["refuted"]
    at = lambda name, j: next(iter(env[name][0][j].values()), Fraction(0))
    c, ds = at("N", ref["N"]), [at(D, 0) for D in ref["D"]]
    wit = [rat(c), *map(rat, ds), series(env["N"][0][ref["N"] + 1:]), *(series(env[D][0][1:]) for D in ref["D"])]
    lines, known = _intro(plan), [f"hl_{x}" for x in plan["leaves"]]
    for name, _ in plan["defs"]:
        lines.append(f"have e_{name} : {name} = {series(env[name][0])} := by\n  rw [h_{name}]\n  norm_num [{', '.join(known)}, {OPS}]")
        known.insert(0, f"e_{name}")
    lines += [f"refine ⟨{', '.join(wit)}, ?_⟩", f"norm_num [{', '.join(f'e_{n}' for n, _ in plan['defs'])}]"]
    return "\n".join(lines)
