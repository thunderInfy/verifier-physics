"""Lean replay of the reconstruction layer's order verdicts (claim kind `reconstruction_order_p`): the judge
(trusted) writes the statements from the spec's formulas; physverify/reconstruction_planner.py (untrusted)
writes only the proofs.

Usage: python -m physverify.reconstruction_lean [paths]   (prints the theorems; Lean is not run)

The objects. Let f be the polynomial of degree K with f^(n)(x_i) = f_n (f_1 .. f_ncp = 0 in a critical
regime), dx = t^L. The stencil values v_k, the exact target T and eps = c dx^m are then polynomials in t. A
statement writes each as the list of its first coefficients in t (the `List ℝ` of lean/PhysVerify/Recon.lean,
whose `add`, `sub`, `scale`, `mul` are the operations of truncated power series and `0 :: x` is t x), and then
builds reconstruction.py's cleared numerator N and denominator D from them by the spec's own formulas, as
reconstruction.py builds them (`_weights`, `_z_weights`, `_mapped`, `_numerator`, `decide`):
  q_k, beta_k  the spec's candidates and indicators;  B_k = eps + beta_k (beta_k if eps = 0);
  Bt_k         B_k with its first e_k coefficients dropped (`.tail` e_k times), e_k the order the check found,
               together with the conjunct B_k = 0 :: ... :: 0 :: Bt_k (so B_k = t^e_k Bt_k: Lean checks e_k);
  linear       a_k = d_k;
  js, m        a_k = t^(q (e_max - e_k)) d_k prod_{j != k} Bt_j^q;
  z            tau = sigma (beta_i - beta_j) in the sign branch sigma, tau~ = tau with its first e_max
               coefficients dropped (conjunct: they are 0), a_k = d_k (Bt_k^q + (t^(e_max - e_k) tau~)^q)
               prod_{j != k} Bt_j^q;
  m            S = sum_k a_k, F_k = d_k (1 + d_k) S^2 - 3 d_k a_k S + a_k^2, Q_k = d_k^2 (S - a_k) + (1 - d_k)^2 a_k,
               A_k = a_k F_k prod_{j != k} Q_j (the mapped weights, cleared), used for a_k below;
  D = sum_k a_k, N = sum_k a_k (q_k - T): R - T = N / D. For the conservative difference, with the second set
  from the stencil shifted one cell left: N = N+ D- - N- D+, and E = N / (dx D+ D-).
The leaves have e_max + n coefficients, n = (p + 1) L ((p + 2) L for the difference), as reconstruction.py
computes them.

  VERIFIED, one theorem per sign branch: for all real f_n, N = 0 :: ... :: 0 (pL zeros, (p + 1)L for the
           difference) :: rest, and D = D0 :: rest (each D) with D0 the polynomial the check showed positive
           by form (D(0) of reconstruction.py), with the conjuncts on B_k and tau.
  REFUTED  at the witness's jet (f_n as reported, 0 beyond): N = 0 :: ... :: 0 (j0 zeros) :: c :: rest and
           D = d :: rest (each D) with d > 0 and c = coefficient * (the d's), by norm_num, j0 = L (k + 1) for
           the difference, L k for a point.

What Lean checks: every polynomial identity, starting from the spec's q_k, d_k, beta_k and eps (the planner
supplies only intermediate values, each step closed by `ring`): that each eps + beta_k has order at least e_k
(and tau order at least e_max), that the coefficients of N below dx^p (dx^(p+1) for the difference) vanish
identically in the jet, that D's leading coefficient is the stated D0, and the refuting coefficient.
What stays in Python (reconstruction.py): the series model and the clearing (that R - T = N / D, the factors
t^(q e_j) and the mapping's denominators removed, and that a list is the expansion of the quantity it is
named after: no Lean theorem relates the lists to E as a function of dx); the truncation argument (f_n
enters only with t^(nL), so the jet of degree K decides the coefficients computed for every smooth f);
positivity by form of D0 and of each Bt_k(0); for WENO-Z the sign branches (|beta_i - beta_j| = sigma
(beta_i - beta_j) for small dx, and that the branches cover every f); for WENO-M A_k(0) >= 0 and
0 < d_k < 4/5; for a refutation, that the jet lies in its branch. A claim whose weight denominators exceed
MAX_TERMS monomials is not stated (one, see there). The guarantee is therefore LABEL, never
"proven (Lean)": the claim kind keeps no Lean meaning theorem (physverify/claimkinds.py).
"""

from __future__ import annotations

import json
import sys
from fractions import Fraction
from pathlib import Path

from . import lean_backend
from . import reconstruction as R
from .schemes.lean_cert import rat

LABEL = "coefficient identities Lean-checked"
MODULE = "PhysVerify.Recon"
PREAMBLE = "set_option linter.all false\nset_option maxHeartbeats 40000000"
CLAIM = "reconstruction_order_p"
# Not stated above this many monomials in a branch's weight denominators (the check's own series): Lean's `ring`
# needs about 30 GB for the one claim beyond it (WENO-M, difference, n_cp = 1, eps = dx^4: 1168 monomials; the
# next largest has 196), more than the Lean machine has. Such a claim keeps its exact-Python label.
MAX_TERMS = 500


class Unsupported(Exception):
    """The verdict cannot be stated (e.g. a division by a non-constant)."""


# ---------------------------------------------------------------- polynomials in the jet as Lean text

def poly(p: dict) -> str:
    """A polynomial {exponent tuple: Fraction} (reconstruction.py's) in f0, f1, ... as a Lean real term."""
    terms = []
    for m, c in sorted(p.items()):
        fs = [f"f{i}" if k == 1 else f"f{i} ^ ({k} : ℕ)" for i, k in enumerate(m) if k]   # a typed exponent elaborates fast
        terms.append(" * ".join(([] if c == 1 and fs else [rat(c)]) + fs))
    return "(" + (" + ".join(terms) or "0") + ")"


def series(s: list) -> str:
    return "[" + ", ".join(poly(p) for p in s) + "]"


def cons(prefix: list, tail: str) -> str:
    """`a :: b :: tail`."""
    return " :: ".join([*prefix, tail])


# ---------------------------------------------------------------- the reconstruction as Recon terms
# An AST is ("leaf", name) | ("name", name) | ("add"|"sub"|"mul", a, b) | ("scale", q, a) | ("shift", k, a)
# (t^k a: k zeros in front) | ("tail", k, a) (the first k coefficients dropped).

def vname(k: int) -> str:
    return "v0" if k == 0 else f"vm{-k}" if k < 0 else f"vp{k}"


def _vars(e) -> set:
    return {e.name} if e.kind == "var" else set().union(*(_vars(a) for a in e.args)) if e.args else set()


def _ast(e, shift: int):
    """The formula over the stencil shifted by `shift`; a constant sub-formula is folded to c * one, and a
    product with a constant to a scaling."""
    k, a = e.kind, e.args
    if not _vars(e):
        c = Fraction(R._eval(e, {}))
        return ("leaf", "one") if c == 1 else ("scale", c, ("leaf", "one"))
    if k == "var":
        return ("leaf", vname(R.stencil_index(e.name) + shift))
    if k == "neg":
        return ("scale", Fraction(-1), _ast(a[0], shift))
    if k == "mul" and not (_vars(a[0]) and _vars(a[1])):
        c, x = (a[0], a[1]) if not _vars(a[0]) else (a[1], a[0])
        return ("scale", Fraction(R._eval(c, {})), _ast(x, shift))
    if k in ("add", "sub", "mul"):
        return (k, _ast(a[0], shift), _ast(a[1], shift))
    if k == "powi" and e.q >= 1:
        return _pow(_ast(a[0], shift), e.q)
    if k == "div" and not _vars(a[1]):
        return ("scale", 1 / Fraction(R._eval(a[1], {})), _ast(a[0], shift))
    raise Unsupported(f"{k} in a reconstruction formula (a division only by a constant, powers >= 1)")


def _pow(x, q: int):
    out = x
    for _ in range(q - 1):
        out = ("mul", out, x)
    return out


def _fold(op: str, xs: list):
    out = xs[0]
    for x in xs[1:]:
        out = (op, out, x)
    return out


def _side(Rc: dict, shift: int, eps, sigma: int, es: list, defs: list, conj: list, x: str) -> tuple[str, str]:
    """Append the definitions of one reconstruction (stencil shifted by `shift`) to `defs` and its order
    conjuncts to `conj`, every name with the suffix `x`; returns the names of its cleared numerator and
    denominator."""
    name = lambda n: ("name", n + x)
    r, d = len(Rc["q"]), Rc["d"]
    for k, qk in enumerate(Rc["q"]):
        defs.append((f"q{k}{x}", _ast(qk, shift)))
    if Rc["kind"] == "linear":
        a = [("scale", dk, ("leaf", "one")) for dk in d]
    else:
        q, em = Rc["power"], max(es)
        for k, b in enumerate(Rc["beta"]):
            defs.append((f"b{k}{x}", _ast(b, shift)))
            B = f"b{k}{x}"
            if eps:
                B = f"B{k}{x}"
                defs.append((B, ("add", ("leaf", "eps"), name(f"b{k}"))))
            defs.append((f"Bt{k}{x}", ("tail", es[k], ("name", B))))
            conj.append(f"{B} = {cons(['0'] * es[k], f'Bt{k}{x}')}")
        Bq = [_pow(name(f"Bt{j}"), q) for j in range(r)]
        others = lambda k: [Bq[j] for j in range(r) if j != k]
        if Rc["kind"] == "z":
            i, j = Rc["tau"]
            defs.append(("tau" + x, ("scale", Fraction(sigma), ("sub", name(f"b{i}"), name(f"b{j}")))))
            defs.append(("taut" + x, ("tail", em, name("tau"))))
            conj.append(f"tau{x} = {cons(['0'] * em, 'taut' + x)}")
            a = [("scale", dk, _fold("mul", [("add", Bq[k], _pow(("shift", em - es[k], name("taut")), q))] + others(k)))
                 for k, dk in enumerate(d)]
        else:
            a = [("shift", q * (em - es[k]), ("scale", dk, _fold("mul", others(k)))) for k, dk in enumerate(d)]
    for k, ak in enumerate(a):
        defs.append((f"a{k}{x}", ak))
    a = [name(f"a{k}") for k in range(r)]
    if Rc["kind"] == "m":
        defs.append(("S" + x, _fold("add", a)))
        S = name("S")
        for k, dk in enumerate(d):
            F = ("add", ("sub", ("scale", dk * (1 + dk), ("mul", S, S)), ("scale", 3 * dk, ("mul", a[k], S))),
                 ("mul", a[k], a[k]))
            defs.append((f"F{k}{x}", F))
            defs.append((f"Q{k}{x}", ("add", ("scale", dk * dk, ("sub", S, a[k])), ("scale", (1 - dk) ** 2, a[k]))))
        for k in range(r):
            defs.append((f"A{k}{x}", _fold("mul", [("mul", a[k], name(f"F{k}"))] + [name(f"Q{j}") for j in range(r) if j != k])))
        a = [name(f"A{k}") for k in range(r)]
    defs.append(("D" + x, _fold("add", a)))
    defs.append(("N" + x, _fold("add", [("mul", ak, ("sub", name(f"q{k}"), ("leaf", "T" if shift == 0 else "Tm"))) for k, ak in enumerate(a)])))
    return "N" + x, "D" + x


def render(t) -> str:
    k = t[0]
    if k in ("leaf", "name"):
        return t[1]
    if k == "scale":
        return f"(Recon.scale {rat(t[1])} {render(t[2])})"
    if k == "shift":
        return f"({'0 :: ' * t[1]}{render(t[2])})" if t[1] else render(t[2])
    if k == "tail":
        x = render(t[2])
        return x + ".tail" * t[1] if t[2][0] in ("leaf", "name") else f"({x})" + ".tail" * t[1]
    return f"(Recon.{k} {render(t[1])} {render(t[2])})"


# ---------------------------------------------------------------- the statements

def _leaves(Rc: dict, C: dict, L: int, n: int, shifts: tuple) -> dict:
    """name -> series (list of n polynomials in the jet of degree K = (n - 1) // L)."""
    K, ncp = (n - 1) // L, C["ncp"]
    nv = K + 1

    def jet(weight) -> list:
        out = [{} for _ in range(n)]
        for m in range(K + 1):
            if not 1 <= m <= ncp and (w := weight(m)):
                out[m * L] = {tuple(int(i == m) for i in range(nv)): w}
        return out

    out = {"one": [{(0,) * nv: Fraction(1)}] + [{} for _ in range(n - 1)]}
    if C["eps"]:
        c, m = C["eps"]
        out["eps"] = [{(0,) * nv: c} if j == m * L else {} for j in range(n)]
    for sh in shifts:
        out["T" + ("" if sh == 0 else "m")] = jet(lambda m, sh=sh: R.target_weight(Rc["target"], Rc["s"] + sh, m))
    idx = set()
    for sh in shifts:
        for e in Rc["q"] + Rc.get("beta", []):
            idx |= {R.stencil_index(v) + sh for v in _vars(e)}
    for k in sorted(idx):
        out[vname(k)] = jet(lambda m, k=k: R.data_weight(Rc["data"], k, m))
    return out


def _at(s: list, x: dict) -> list:
    """The series at the jet x (index -> value, 0 elsewhere), as constant polynomials."""
    out = []
    for p in s:
        v = Fraction(0)
        for m, c in p.items():
            for i, k in enumerate(m):
                c *= Fraction(x.get(i, 0)) ** k
            v += c
        out.append({(): v} if v else {})
    return out


def _statement(fs: list, leaves: dict, defs: list, goal: str) -> str:
    head = f"∀ {' '.join(fs)} : ℝ, " if fs else ""
    head += f"∀ {' '.join(leaves)} : List ℝ, " + "".join(f"{k} = {series(v)} → " for k, v in leaves.items())
    head += f"∀ {' '.join(n for n, _ in defs)} : List ℝ, " + "".join(f"{n} = {render(t)} → " for n, t in defs)
    return head + goal


def obligations(rec: dict, claim: dict, result: dict, tag: str, planner=None) -> list[tuple[str, str, str]]:
    """(name, statement, proof) for one order verdict (VERIFIED: one per sign branch; REFUTED: one; else
    none). `result` is the check's (reconstruction.decide). Raises Unsupported if it cannot be stated."""
    if planner is None:
        from . import reconstruction_planner as planner
    if result["verdict"] not in (R.VERIFIED, R.REFUTED):
        return []
    Rc, C = R.parse_reconstruction(rec), R.parse_claim(claim)
    if Rc["kind"] == "linear":
        C["eps"] = None
    record: dict = {}
    if R.decide(Rc, C, record) != result:
        raise Unsupported("the decision does not replay")      # not expected: decide is deterministic
    if record["terms"] > MAX_TERMS:
        raise Unsupported(f"the weight denominators have {record['terms']} monomials, more than the {MAX_TERMS} "
                          "we state (beyond the Lean machine's memory for `ring`)")
    L, p, diff = record["L"], C["p"], C["form"] == "flux_difference"
    shifts = (0, -1) if diff else (0,)
    es = {sh: record["es"].get(sh, []) for sh in shifts}
    n = (p + 1 + diff) * L
    length = n + max((max(e) for e in es.values() if e), default=0)

    def build(sig):
        defs, conj = [], []
        names = [_side(Rc, sh, C["eps"], g, es[sh], defs, conj, x) for sh, g, x in zip(shifts, sig, ("p", "m") if diff else ("",))]
        if diff:
            (Np, Dp), (Nm, Dm) = names
            defs.append(("N", ("sub", ("mul", ("name", Np), ("name", Dm)), ("mul", ("name", Nm), ("name", Dp)))))
        return defs, conj, [D for _, D in names]

    if result["verdict"] == R.VERIFIED:
        out = []
        leaves = _leaves(Rc, C, L, length, shifts)
        fs = [f"f{m}" for m in range((length - 1) // L + 1) if not 1 <= m <= C["ncp"]]
        zeros = p * L + diff * L
        for b, (sig, D0s) in enumerate(record["branches"]):
            defs, conj, Ds = build(sig)
            tails = ["rN"] + [f"r{D}" for D in Ds]
            goal = (f"∃ {' '.join(tails)} : List ℝ, N = {cons(['0'] * zeros, 'rN')}"
                    + "".join(f" ∧ {D} = {cons([poly(D0)], 'r' + D)}" for D, D0 in zip(Ds, D0s))
                    + "".join(f" ∧ {c}" for c in conj))
            plan = {"leaves": leaves, "defs": defs, "fs": fs, "cuts": {"N": zeros, **{D: 1 for D in Ds}}}
            out.append((f"{tag}_order_{b}", _statement(fs, leaves, defs, goal), planner.proof(plan)))
        return out
    j0 = int((Fraction(result["k"]) + diff) * L)
    sig = next(s for s, _ in record["branches"] if not R._split(Rc) or R._branch_label(Rc, s) == result["branch"])
    defs, conj, Ds = build(sig)
    x = {int(k[3:-1]): Fraction(v) for k, v in result["jet"].items()}      # "f^(i)" -> value
    leaves = {k: _at(v, x) for k, v in _leaves(Rc, C, L, length, shifts).items()}
    ds = [f"d{D}" for D in Ds]
    tails = ["rN"] + [f"r{D}" for D in Ds]
    goal = (f"∃ c {' '.join(ds)} : ℝ, ∃ {' '.join(tails)} : List ℝ, N = {cons(['0'] * j0 + ['c'], 'rN')}"
            + "".join(f" ∧ {D} = {cons([d], 'r' + D)}" for D, d in zip(Ds, ds))
            + "".join(f" ∧ 0 < {d}" for d in ds)
            + f" ∧ c = {rat(Fraction(result['coefficient']))} * {' * '.join(ds)}"
            + "".join(f" ∧ {c}" for c in conj))
    plan = {"leaves": leaves, "defs": defs, "refuted": {"N": j0, "D": Ds}}
    return [(f"{tag}_order_ref", _statement([], leaves, defs, goal), planner.refutation_proof(plan))]


# ---------------------------------------------------------------- one run

def certify(pairs: list[tuple[dict, list]], timeout: int | None = None, planner=None) -> dict:
    """pairs: (spec, results), results = reconstruction.check(spec)["claims"]. Kernel-check the order
    verdicts' statements with one Lean run: a result whose theorems are all accepted gets "guarantee": LABEL,
    the other order results "exact (Python)", and each stated one a "lean" note. Returns {theorem: LeanResult}."""
    items, owner = [], []
    for i, (spec, results) in enumerate(pairs):
        for j, (c, r) in enumerate(zip(spec["claims"], results)):
            if c["claim"] != CLAIM:
                continue
            r["guarantee"] = "exact (Python)"
            try:
                obs = obligations(spec["reconstruction"], c, {k: v for k, v in r.items() if k not in ("claim", "guarantee")},
                                  f"r{i}_{j}", planner)
            except (Unsupported, KeyError, ValueError) as ex:
                r["lean"] = f"not stated: {ex}"
                continue
            if obs:
                items += obs
                owner.append((r, [n for n, _, _ in obs]))
    timeout = timeout or 600 + 60 * len(items)
    results = lean_backend.check_batch(items, preamble=PREAMBLE, timeout=timeout, module=MODULE,
                                       opens="PhysVerify") if items else {}
    for r, names in owner:
        ok = all(results[n].ok for n in names)
        r["lean"] = f"{len(names)} theorems accepted" if ok else "not proven: " + ", ".join(n for n in names if not results[n].ok)
        if ok:
            r["guarantee"] = LABEL
    return results


def main(argv=None) -> int:
    paths = []
    for a in (argv if argv is not None else sys.argv[1:]) or [str(R.BENCH)]:
        p = Path(a)
        paths += sorted(p.glob("*.json")) if p.is_dir() else [p]
    for path in paths:
        spec = json.loads(path.read_text())
        for j, (c, r) in enumerate(zip(spec["claims"], R.check(spec)["claims"])):
            if c["claim"] == CLAIM:
                r = {k: v for k, v in r.items() if k != "claim"}
                for name, stmt, proof in obligations(spec["reconstruction"], c, r, f"{path.stem.replace('-', '_')}_{j}"):
                    print(f"theorem {name} : {stmt} := by\n{proof}\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())
