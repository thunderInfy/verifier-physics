"""Cluster-feasibility census for the seeded-mutant referee study: for each of six mutation families ("atoms"), how
many statement units of arm S's population, and how many clusters, have at least one site where a mutant of that
family could be planted.

Usage (from the repository root):
  uv run python research/next-paper/seeded-referee/census/census.py           # write CENSUS.md next to this file
  uv run python research/next-paper/seeded-referee/census/census.py --check   # exit 1 if CENSUS.md would differ

Deterministic, stdlib plus the arm S harness's own term parser (`harness/leanterm.py`) and statement splitter
(`harness/structure.py`); it reads, and never writes, research/next-paper/fresh-writer/ (frozen):
  population.txt                         the 108 units (claim kind, cluster)
  harness/controls-v3c/population_map.json   row -> harness unit key (the map the controls and the scorer use)
  harness/data/references.json           the reference statement of each key (the store's text; for a range unit
                                         `0 < lam` dropped, PREREG-S R2) -- what the arm S harness compares against
  harness/data/store_units.json          the spec file of each key
  runs/pilot/writer/s1, runs/pilot2/writer/s2   the writer's statements (statements.json) and their unit keys
                                         (stage-manifest.json `ids`)

The atom rules (the brief's draft words, turned into code; every judgement call is listed in CENSUS.md, JUDGEMENTS):
  O  sidedness / stencil: some maximal real-valued term of the statement reads two or more distinct states: stencil
     values `w k` / `q0 0` of a bound function with different (name, index), or distinct bound real state variables
     (uL / uR, um1 / u0 / up1).
  C  constants: some update / flux term (not a hypothesis on the parameters, not the domain argument of Conserves /
     MonotoneOn3) holds a closed numeric subterm whose value is not 0 or 1, or a closed subterm of value 1 that is a
     factor of a product (`(1 : ℝ) * x`); exponents and the index arguments of a stencil value are not sites.
  D  domain: a hypothesis on the CFL parameter alone that is an order relation (or interval membership) with a
     constant side, other than exactly `0 < lam`.
  H  hypothesis: any other hypothesis: a parameter hypothesis that is neither D's nor `0 < lam`, a premise or
     Prop-typed binder inside the body, or a Conserves / MonotoneOn3 domain argument that is not `True`.
  Q  quantifier: an `∃` binder in the text, or a `∀` binder followed (after further `∀` binders) by an implication or a
     Prop-typed binder whose antecedent mentions one of its names.
  N  direction / polarity: the statement's literal is negated (structure.split's `neg`: a leading `¬`, a refutation),
     or the conclusion's propositional skeleton holds an order relation (`<`, `≤`, `>`, `≥`).
"""

from __future__ import annotations

import argparse
import hashlib
import json
import subprocess
import sys
from collections import Counter
from fractions import Fraction
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
FW = ROOT / "research" / "next-paper" / "fresh-writer"
HARNESS = FW / "harness"
sys.dont_write_bytecode = True          # importing the harness must not write into the frozen tree
sys.path.insert(0, str(HARNESS))
import leanterm as T  # noqa: E402
import structure as S  # noqa: E402

POP = FW / "population.txt"
MAP = HARNESS / "controls-v3c" / "population_map.json"
REFS = HARNESS / "data" / "references.json"
STORE_UNITS = HARNESS / "data" / "store_units.json"
WRITER_RUNS = (("pilot 1", FW / "runs" / "pilot" / "writer" / "s1"), ("pilot 2", FW / "runs" / "pilot2" / "writer" / "s2"))
OUT = HERE / "CENSUS.md"
ATOMS = ("O", "C", "D", "H", "Q", "N")
ATOM_NAMES = {"O": "sidedness / stencil", "C": "constants / coefficients", "D": "domain (lam range)",
              "H": "hypothesis", "Q": "quantifier", "N": "direction / polarity"}
TARGET, PER_CLUSTER, FLOOR = 17, 2, 7      # the study's draw: ~17 targets per atom, at most 2 per cluster
NEED = -(-TARGET // PER_CLUSTER)          # 9 clusters
CFL_NAMES = ("lam", "nu")                 # the CFL parameter's names in every text read here
GUARDED = S.GUARDED                       # Conserves / MonotoneOn3: first argument is a domain predicate
ORDER = ("<", "≤")                        # after T.normalize, > and ≥ are turned around
BUILTIN_FUN = ("Real.sqrt", "abs", "max", "min")


# ---------------------------------------------------------------- small helpers

def strip(t):
    """t without type ascriptions (`(0 : ℝ)` is `0`)."""
    k = t[0]
    if k == "asc":
        return strip(t[1])
    if k in ("num", "id"):
        return t
    if k == "bind":
        return ("bind", t[1], tuple((n, None if ty is None else strip(ty), br) for n, ty, br in t[2]), strip(t[3]))
    if k == "app":
        return ("app", strip(t[1]), tuple(strip(a) for a in t[2]))
    if k == "vec":
        return ("vec", tuple(strip(a) for a in t[1]))
    if k == "bin":
        return ("bin", t[1], strip(t[2]), strip(t[3]))
    return (k,) + tuple(strip(x) for x in t[1:])


def closed(t) -> bool:
    """A closed numeric term: numerals, ascriptions, arithmetic and the builtins, no free name."""
    return T.is_arith(t) and not (T.free(t) - set(BUILTIN_FUN) - {"ℝ", "ℕ"})


def value(t):
    try:
        return Fraction(T.ev(t, {}))
    except Exception:  # noqa: BLE001  (a closed term the evaluator cannot read exactly, e.g. √2: not 0 or 1)
        return None


def cfl_param(sp: S.Split) -> str | None:
    """The CFL parameter: the first real parameter named lam or nu (none for a text without one)."""
    return next((n for n in sp.names if n in CFL_NAMES), None)


def is_zero_lt(h, p: str | None) -> bool:
    return p is not None and strip(h) == ("bin", "<", ("num", "0"), ("id", p))


def is_range(h, p: str | None) -> bool:
    """An order relation or interval membership on the CFL parameter alone, with a constant side."""
    if p is None or is_zero_lt(h, p):
        return False
    h = strip(h)
    if h[0] == "bin" and h[1] in ORDER:
        sides = [T.free(h[2]) - S.CONSTANTS, T.free(h[3]) - S.CONSTANTS]
        return sorted(map(sorted, sides)) == [[], [p]]
    if h[0] == "bin" and h[1] == "∈":
        return T.free(h[2]) - S.CONSTANTS == {p} and not (T.free(h[3]) - S.CONSTANTS)
    return False


def is_true(t) -> bool:
    return strip(t) == ("id", "True")


def is_type(t) -> bool:
    """A binder type that is a type, not a proposition: ℝ, ℕ, `Fin n`, and arrows between them (`Fin 5 → ℝ`)."""
    t = strip(t)
    if t in (("id", "ℝ"), ("id", "ℕ")):
        return True
    if t[0] == "app" and t[1] == ("id", "Fin"):
        return True
    return t[0] == "bin" and t[1] == "→" and is_type(t[2]) and is_type(t[3])


def prop_binder(ty) -> bool:
    return ty is not None and S.is_prop(ty) and not is_type(ty)


# ---------------------------------------------------------------- sites per atom

def o_sites(t, p: str | None) -> list[str]:
    """Maximal real terms reading two or more distinct states; each listed as its states (p, the CFL parameter, is
    not a state)."""
    out = []
    for leaf in S.align(t, t, keep=True):
        bound = {n for n, _ in leaf.scope} - {p}
        atoms: set = set()
        _states(leaf.r, bound, atoms)
        if len(atoms) >= 2:
            out.append(" ".join(sorted("".join(map(str, a)) for a in atoms)))
    return out


def _states(t, bound: set, acc: set) -> None:
    k = t[0]
    if k == "app" and t[1][0] == "id" and t[1][1] in bound:
        if all(strip(a)[0] == "num" for a in t[2]):
            acc.add((t[1][1],) + tuple(strip(a)[1] for a in t[2]))
            return
    if k == "id":
        if t[1] in bound:
            acc.add((t[1],))
        return
    if k == "num":
        return
    if k == "bind":
        inner = bound | set(T.bound_names(t))
        _states(t[3], inner, acc)
        return
    for x in t[1:]:
        if isinstance(x, tuple) and x and isinstance(x[0], str):
            _states(x, bound, acc)
        elif isinstance(x, tuple):
            for y in x:
                if isinstance(y, tuple) and y and isinstance(y[0], str):
                    _states(y, bound, acc)


def sqrt_encoding(t) -> bool:
    """`(a ± √b) / 2` (either operand of ±): the store prints min / max this way (harness/structure.py MINMAX_TAC);
    its 2 is the encoding's, not a coefficient of the scheme."""
    if not (t[0] == "bin" and t[1] == "/" and closed(t[3]) and value(t[3]) == 2):
        return False
    a = strip(t[2])
    return a[0] == "bin" and a[1] in ("+", "-") and any(T.head(x) == "Real.sqrt" for x in (a[2], a[3]))


def c_sites(body) -> list[str]:
    out: list[str] = []
    _consts(body, out, in_product=False)
    return out


def _consts(t, out: list, in_product: bool) -> None:
    k = t[0]
    if closed(t) and k != "id":
        v = value(t)
        if v is None or v not in (0, 1) or (v == 1 and in_product):
            out.append(T.pr(strip(t)) if v is None else str(v))
        return
    if k == "app":
        head = T.head(t)
        if head in GUARDED and len(t[2]) == 2:
            _consts(t[2][1], out, False)                    # the domain argument is not an update term
            return
        if t[1][0] == "id" and all(strip(a)[0] == "num" for a in t[2]):
            return                                          # a stencil value `w 2`: its index is not a constant
        for a in t[2]:
            _consts(a, out, False)
        return
    if k == "bin":
        if t[1] == "→":
            _consts(t[3], out, False)                       # a premise is a hypothesis, not an update term
            return
        if t[1] == "^":
            _consts(t[2], out, False)                       # the exponent is not a coefficient
            return
        if sqrt_encoding(t):
            _consts(t[2], out, False)                       # min / max printed as ((x + y) ± √((x - y)^2)) / 2
            return
        _consts(t[2], out, t[1] == "*")
        _consts(t[3], out, t[1] == "*")
        return
    if k == "bind":
        _consts(t[3], out, False)
        return
    if k == "asc":
        _consts(t[1], out, in_product)
        return
    for x in t[1:]:
        if isinstance(x, tuple) and x and isinstance(x[0], str):
            _consts(x, out, False)


def body_premises(t) -> list:
    """Premises inside the body: `→` antecedents (by conjunct), Prop-typed binders, Conserves / MonotoneOn3 domain
    arguments (their lambda body); `True` is not a hypothesis."""
    out: list = []
    _prem(t, out)
    return [p for p in out if not is_true(p)]


def _prem(t, out: list) -> None:
    k = t[0]
    if k == "bin" and t[1] == "→":
        out += T.conjuncts(t[2])
        _prem(t[2], out)
        _prem(t[3], out)
        return
    if k == "bind":
        for _, ty, br in t[2]:
            if prop_binder(ty):
                out += T.conjuncts(ty)
        _prem(t[3], out)
        return
    if k == "app":
        if T.head(t) in GUARDED and len(t[2]) == 2:
            d = t[2][0]
            out += T.conjuncts(d[3] if d[0] == "bind" and d[1] == "fun" else d)
        for a in t[2]:
            _prem(a, out)
        return
    for x in t[1:]:
        if isinstance(x, tuple) and x and isinstance(x[0], str):
            _prem(x, out)
        elif isinstance(x, tuple):
            for y in x:
                if isinstance(y, tuple) and y and isinstance(y[0], str):
                    _prem(y, out)


def q_sites(t) -> list[str]:
    out: list[str] = []
    _quant(t, out)
    return out


def _quant(t, out: list) -> None:
    k = t[0]
    if k == "bind" and t[1] == "exists":
        out.append("∃ " + " ".join(T.bound_names(t)))
    if k == "bind" and t[1] == "forall":
        names = set(T.bound_names(t))
        b, props = t[3], [ty for _, ty, _ in t[2] if prop_binder(ty)]
        while b[0] == "bind" and b[1] == "forall":
            props += [ty for _, ty, _ in b[2] if prop_binder(ty)]
            b = b[3]
        if b[0] == "bin" and b[1] == "→":
            props.append(b[2])
        hit = sorted(n for n in names if any(n in T.free(p) for p in props))
        if hit:
            out.append("∀ " + " ".join(hit) + " → ")
    if k in ("num", "id"):
        return
    for x in t[1:]:
        if isinstance(x, tuple) and x and isinstance(x[0], str):
            _quant(x, out)
        elif isinstance(x, tuple):
            for y in x:
                if isinstance(y, tuple) and y and isinstance(y[0], str):
                    _quant(y, out)


def conclusion(t):
    """The body with its `∀` binders and premises peeled off."""
    while True:
        if t[0] == "bind" and t[1] == "forall":
            t = t[3]
        elif t[0] == "bin" and t[1] == "→":
            t = t[3]
        else:
            return t


def order_in_skeleton(t) -> bool:
    t = strip(t)
    if t[0] == "not":
        return order_in_skeleton(t[1])
    if t[0] == "bin" and t[1] in ("∧", "∨", "↔"):
        return order_in_skeleton(t[2]) or order_in_skeleton(t[3])
    return t[0] == "bin" and t[1] in ORDER


def sites(text: str) -> dict[str, list[str]]:
    """{atom: the sites of that atom in the statement} (an empty list: not eligible)."""
    t = T.normalize(T.parse(text))
    sp = S.split(text)
    p = cfl_param(sp)
    out = {a: [] for a in ATOMS}
    out["O"] = o_sites(t, p)
    out["C"] = c_sites(sp.body)
    out["D"] = [T.pr(strip(h)) for h in sp.hyps if is_range(h, p)]
    out["H"] = ([T.pr(strip(h)) for h in sp.hyps if not is_range(h, p) and not is_zero_lt(h, p) and not is_true(h)]
                + [T.pr(strip(h)) for h in body_premises(sp.body)])
    out["Q"] = q_sites(t)
    if sp.neg:
        out["N"].append("negated literal")
    if order_in_skeleton(conclusion(sp.body)):
        out["N"].append("order relation in the conclusion")
    return out


# ---------------------------------------------------------------- the census

def population() -> list[dict]:
    rows = []
    for line in POP.read_text().splitlines():
        if not line.strip() or line.startswith("#"):
            continue
        c = [x.strip() for x in line.split(" | ")]
        rows.append({"unit_id": c[0], "stratum": c[1], "claims": c[7], "input_sha256": c[10], "cluster": c[-1]})
    return rows


def load() -> dict:
    mp = json.loads(MAP.read_text())
    refs = json.loads(REFS.read_text())["references"]
    store = {u["key"]: u for u in json.loads(STORE_UNITS.read_text())["units"]}
    rows = population()
    # the map was written before population.txt gained its cluster column (so its population_sha256 is of the older
    # file): check it row by row instead, same unit ids and the same writer-input sha256 per row
    if sorted(r["unit_id"] for r in rows) != sorted(mp["units"]) or any(
            mp["units"][r["unit_id"]]["population_input_sha256"] != r["input_sha256"] for r in rows):
        sys.exit("refused: population_map.json does not map population.txt's rows")
    units = []
    for r in rows:
        key = mp["units"][r["unit_id"]]["key"]
        units.append({**r, "key": key, "statement": refs[key]["statement"], "verdict": refs[key]["verdict"],
                      "spec_file": store[key]["spec_file"]})
    if len(units) != len(mp["units"]):
        sys.exit("refused: population.txt and population_map.json have different rows")
    kinds: dict = {}
    for u in units:
        if kinds.setdefault(u["cluster"], u["claims"]) != u["claims"]:
            sys.exit(f"refused: cluster {u['cluster']} spans two claim kinds")
    return {"units": units, "writer": writer_texts(mp, units)}


def writer_texts(mp: dict, units: list[dict]) -> list[dict]:
    """The writer's statements of the two pilots, each with the population unit it was written for (by key; a folded
    copy's key maps to its row)."""
    by_key = {}
    for uid, v in mp["units"].items():
        by_key[v["key"]] = uid
        for ck in v["copies"].values():
            by_key.setdefault(ck, uid)
    row = {u["unit_id"]: u for u in units}
    out = []
    for run, d in WRITER_RUNS:
        ids = json.loads((d / "stage-manifest.json").read_text())["ids"]
        st = json.loads((d / "statements.json").read_text())
        for w, key in sorted(ids.items()):
            u = row[by_key[key]]
            out.append({**u, "unit_id": u["unit_id"], "text_id": f"{run} {w}", "statement": st[w]["statement"]})
    return out


def census(units: list[dict]) -> dict:
    for u in units:
        u["sites"] = sites(u["statement"])
    return units


def short(uid: str) -> str:
    return uid.replace(" :: ", " / ")


def table(units: list[dict], kinds: list[str]) -> list[str]:
    head = ["atom", "units", "clusters", "spec files"] + [f"clusters: {k}" for k in kinds]
    lines = ["| " + " | ".join(head) + " |", "|" + "---|" * len(head)]
    allc = {u["cluster"] for u in units}
    lines.append("| (all) | " + " | ".join([str(len(units)), str(len(allc)), str(len({u["spec_file"] for u in units}))]
                                           + [str(len({u["cluster"] for u in units if u["claims"] == k}))
                                              for k in kinds]) + " |")
    for a in ATOMS:
        el = [u for u in units if u["sites"][a]]
        cells = [str(len(el)), str(len({u["cluster"] for u in el})), str(len({u["spec_file"] for u in el}))]
        cells += [str(len({u["cluster"] for u in el if u["claims"] == k})) for k in kinds]
        lines.append(f"| {a} ({ATOM_NAMES[a]}) | " + " | ".join(cells) + " |")
    return lines


def subrules(units: list[dict]) -> list[str]:
    """Units and clusters per sub-rule of Q and N (the two atoms whose rule has two arms)."""
    arms = {"Q": [("∃ in the text", lambda s: s.startswith("∃")), ("∀ before an implication on it",
                                                                    lambda s: s.startswith("∀"))],
            "N": [("negated literal", lambda s: s == "negated literal"),
                  ("order relation in the conclusion", lambda s: s.startswith("order"))]}
    lines = ["| atom | arm | units | clusters |", "|---|---|---|---|"]
    for a, xs in arms.items():
        for name, f in xs:
            el = [u for u in units if any(f(s) for s in u["sites"][a])]
            lines.append(f"| {a} | {name} | {len(el)} | {len({u['cluster'] for u in el})} |")
    return lines


def short_of(units: list[dict]) -> list[str]:
    out = []
    for a in ATOMS:
        n = len({u["cluster"] for u in units if u["sites"][a]})
        if n < NEED:
            out.append(f"- {a} ({ATOM_NAMES[a]}): {n} eligible clusters, fewer than {NEED}"
                       + (f" and fewer than the floor {FLOOR}" if n < FLOOR else ""))
    return out or [f"- none: every atom has at least {NEED} eligible clusters"]


def unit_rows(units: list[dict], label: str) -> list[str]:
    lines = [f"| {label} | cluster | claim | verdict | " + " | ".join(ATOMS) + " |",
             "|---|---|---|---|" + "---|" * len(ATOMS)]
    for u in units:
        lab = u.get("text_id", short(u["unit_id"]))
        cells = [str(len(u["sites"][a])) if u["sites"][a] else "." for a in ATOMS]
        lines.append(f"| {lab} | {u['cluster']} | {u['claims']} | {u['verdict']} | " + " | ".join(cells) + " |")
    return lines


def input_paths() -> list[Path]:
    return [POP, MAP, REFS, STORE_UNITS, HARNESS / "leanterm.py", HARNESS / "structure.py"] + [
        d / f for _, d in WRITER_RUNS for f in ("stage-manifest.json", "statements.json")]


def input_commit() -> str:
    """The last commit that changed an input (stable across commits that do not touch them)."""
    try:
        r = subprocess.run(["git", "log", "-1", "--format=%H", "--", *[str(p.relative_to(ROOT)) for p in
                                                                     input_paths()]],
                           cwd=ROOT, capture_output=True, text=True, check=True)
        return r.stdout.strip() or "unknown"
    except (OSError, subprocess.CalledProcessError):
        return "unknown"


JUDGEMENTS = """\
1. Statement read: the reference statement the arm S harness compares against (`harness/data/references.json`,
   `statement`; for a positivity / TVD / limiter-refutation unit whose store text had `0 < lam`, that text with it
   dropped, PREREG-S R2), reached from each population row through `harness/controls-v3c/population_map.json`. The terms are parsed by
   the harness's `leanterm.parse` + `normalize` (so `(fun q => True) q` is `True`, `a > b` is `b < a`) and split by
   `structure.split` (parameter block, parameter hypotheses, body). No new parser.
2. The CFL parameter is the first real parameter named `lam` or `nu`. A writer text with no such parameter (pilot 1
   w05 states consistency over `u` alone) has no D site and no `0 < lam`.
3. O: "distinguishable left/right arguments or stencil indices" is read as: one maximal real-valued term (a leaf of
   `structure.align`, e.g. the update inside `TVD (fun w => ...)`, the Conserves update, the entropy expression)
   reads at least two distinct states. A state is a stencil value (a bound function applied to numerals: `w 1`, `q0
   0`; the pair name+index) or a bound real variable other than the CFL parameter (uL, uR, um1, u0, up1). The CFL
   parameter is a parameter, never a state. Consistency statements read one state (`q 0`, or `u` for a writer text
   whose flux is applied to `u u`), so they have no O site: swapping the flux's two arguments there changes nothing.
4. C: a site is a closed numeric subterm (numerals, ascriptions, arithmetic, √/abs/max/min of numerals) in an
   update / flux term, evaluated exactly; value not 0 or 1, or value 1 as a direct factor of a product (`(1 : ℝ) *
   x`, `((1 : ℝ) ^ 2) * lam`). Not sites: exponents (`^ (2 : ℕ)`), a stencil value's index (`w 2`), the domain
   argument of Conserves / MonotoneOn3, the parameter hypotheses (the lam range). A denominator counts (`/ (2 : ℝ)`
   is the coefficient 1/2; `/ ((2 : ℝ) * lam)` holds the coefficient 2). The `1` of `1 - nu` is not a coefficient.
   Consistency and entropy statements count: their body is the flux (at (q, q)) or the entropy expression. The store
   prints min / max as `((x + y) ± √((x - y)^2)) / 2`; that `/ 2` (a division by 2 of a sum or difference with a
   `Real.sqrt` operand) belongs to the encoding, not to the scheme, and is not a site (the writer texts write min /
   max). A `/ 2` of anything else stays a site, e.g. the limited slope `(max 0 (min ..) + min 0 (max ..)) / 2`.
   Repeated subterms count once per occurrence, so the per-unit site counts in section 4 are inflated by the
   unfolded limiters (superbee's `2 * (w 3 - w 2)`); eligibility does not depend on the count.
5. D: a parameter hypothesis that mentions only the CFL parameter, is an order relation (`<`, `≤`, or `>`/`≥`
   turned around) with one constant side, or a membership `lam ∈ Set.Icc a b` etc.; `0 ≤ (1 : ℝ) * lam` and `|lam| ≤
   1` count. Exactly `0 < lam` (any ascription of 0) is not a range endpoint (the brief sets it apart); so the
   conservation / consistency / entropy / most monotonicity units have no D site.
6. H: every hypothesis that is neither a D site nor exactly `0 < lam` nor `True`: other parameter hypotheses,
   premises inside the body (`→` antecedents, split at `∧`; Prop-typed binders), and the domain argument of
   Conserves / MonotoneOn3 (the body of its lambda, split at `∧`). Conserves with domain `fun q => True` and the
   consistency premise `(fun q => True) q` are not hypotheses; nor are binder types that are types (`q : Fin 1 →
   ℝ`). The lmp_claim references keep `0 < lam` next to their closed range (the harness does not drop it there): it
   is neither a D nor an H site. So H's only sites in the population are the MonotoneOn3 domains of five
   monotonicity refutations (clusters cl63, cl65, cl67, cl69): the store statements carry no other hypothesis, and
   an H mutant on another unit would have to add a hypothesis, not change one. For the two linear-advection ones
   (cl63, cl67) the domain does not mention the state (`0 ≤ -lam + 1 ∧ 0 ≤ lam + 1`, with 11/10 for cl67): a lam
   range written as a state domain. We count it as H, as the rule's words place it (it is not a hypothesis on the
   parameter); read as D instead, D would gain cl63 and cl67 (24 clusters) and H would keep 2.
7. Q: an `∃` written in the text (after `normalize`; a leading `¬ ∀` is not counted as an `∃`), or a `∀` binder
   whose body, after further `∀` binders, is an implication (or that block has a Prop-typed binder) whose antecedent
   mentions one of its names. `∀ lam, 0 < lam → ...` is a site by this rule, so Q is universal on the
   references (each has `∀ lam` followed by a hypothesis on lam); the arm tables in sections 1 and 2 show it.
8. N: structure.split's negated literal (a leading `¬` over the parameter block; also `x < y` and `x ≠ y` as the
   literal, read as `¬ (y ≤ x)` / `¬ (x = y)`), or an order relation `<` / `≤` in the propositional skeleton (through
   `∧`, `∨`, `↔`, `¬`) of the conclusion (the body with its `∀`s and premises peeled off). Inequalities hidden in a
   predicate's definition (NonnegComb, TVD, LocalMaxPrinciple, Monotone*) are not visible in the text and do not
   count; `=` is not an inequality.
9. Claim kind = population.txt's claims column (one claim per row in this population). A cluster is population.txt's
   last column; a cluster lies in one stratum and one verdict, so it counts under one claim kind.
10. Spec files: `spec_file` of the unit's key in `harness/data/store_units.json` (a benchmark row that names a scheme
    file, `benchmark/scheme-claims ["../../schemes/x.json", ...]`, has that scheme file, as the store resolves it).
11. Writer texts: every statement in `runs/pilot/writer/s1/statements.json` and `runs/pilot2/writer/s2/
    statements.json` (10 + 10 = 20 texts, all elaborated by Lean in their runs), mapped to their population row by
    the run's `stage-manifest.json` key; cluster, claim kind and spec file are that row's. The brief speaks of 19
    bases; these files hold 20 texts for 20 distinct units (18 clusters: the minmod and superbee TVD units each have
    a text in both pilots under two population rows of one cluster). If one text is to be left out, the table moves
    by at most one unit; we did not guess which.
12. Eligibility needs one site; no atom's rule checks that a mutant at the site changes the statement's truth or
    that Lean accepts it. That is the next step (planting), not this census.
"""


def render() -> str:
    d = load()
    units = census(d["units"])
    wr = census(d["writer"])
    kinds = sorted({u["claims"] for u in units})
    shas = "\n".join(f"- `{p.relative_to(ROOT)}` sha256 {hashlib.sha256(p.read_bytes()).hexdigest()}"
                     for p in input_paths())
    wunits, wcl = len({u["unit_id"] for u in wr}), len({u["cluster"] for u in wr})
    lines = [
        "# Seeded-mutant referee study: cluster-feasibility census per atom",
        "",
        "Written by `census.py` (same directory); do not edit. `uv run python research/next-paper/seeded-referee/"
        "census/census.py --check` from the repository root reproduces it byte for byte.",
        "",
        f"Inputs as of {input_commit()} on our history (the last change to any input file below; this census does",
        "not depend on any later commit):",
        shas,
        "",
        f"The draw needs about {TARGET} targets per atom with at most {PER_CLUSTER} per cluster, so at least {NEED}"
        f" eligible clusters per atom ({FLOOR} is the hard floor). A unit is eligible for an atom if the rule has at"
        " least one site in its statement.",
        "",
        "## 1. Population (reference statements)",
        "",
        f"{len(units)} units in {len({u['cluster'] for u in units})} clusters, "
        f"{len({u['spec_file'] for u in units})} spec files. Columns `clusters: <kind>` split the eligible clusters "
        "by claim kind.",
        "",
        *table(units, kinds),
        "",
        "Atoms short of the draw (population):",
        "",
        *short_of(units),
        "",
        "Q and N by arm of their rule (population):",
        "",
        *subrules(units),
        "",
        "## 2. Arm S writer texts (pilots 1 and 2)",
        "",
        f"{len(wr)} texts for {wunits} population units in {wcl} clusters. The same columns; a cluster counts once "
        "however many texts it has.",
        "",
        *table(wr, kinds),
        "",
        "Atoms short of the draw (writer texts):",
        "",
        *short_of(wr),
        "",
        "Q and N by arm of their rule (writer texts):",
        "",
        *subrules(wr),
        "",
        "## 3. Judgement calls in turning the draft rules into code",
        "",
        JUDGEMENTS.rstrip("\n"),
        "",
        "## 4. Per unit: number of sites per atom (`.` = not eligible)",
        "",
        "Population:",
        "",
        *unit_rows(units, "unit"),
        "",
        "Writer texts:",
        "",
        *unit_rows(wr, "text"),
        "",
    ]
    return "\n".join(lines)


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--check", action="store_true", help="exit 1 if CENSUS.md would differ")
    a = ap.parse_args(argv)
    text = render()
    if a.check:
        same = OUT.is_file() and OUT.read_text() == text
        print("ok" if same else f"differs: {OUT.relative_to(ROOT)}")
        return 0 if same else 1
    OUT.write_text(text)
    print(f"wrote {OUT.relative_to(ROOT)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
