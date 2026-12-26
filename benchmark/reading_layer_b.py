"""Layer B of the reading policy (benchmark/READING_POLICY.md): layer-A claim -> claim kind.

Usage: python benchmark/reading_layer_b.py READINGS.json [--write]

A lookup, not a judgement: `lookup(claim)` reads the fields of one layer-A claim and returns the
first row of `ROWS` that matches, or `class_kind_missing` (scope class) / `claim-kind-missing`
(scope instance). No checker is run and nothing is imported from physverify; the kind names are
those of physverify/claimkinds.py at the recorded hash `CLAIMKINDS_SHA256`, and
tests/test_reading_layer_b.py fails when that file changes, so that the table is looked at again.
When a kind is added: add a row, update the hash, re-run this script on the readings. Layer A is
never touched.

A kind returned here is a candidate. The spec, its parameters beyond those copied below, and the
verdict come later.

Layer-A readers must not open this file (the policy says why).

Existential claims (rule of 2026-12-01, written with the rows for v4, before any v4 reader): a claim
with quantifier.scheme `existential` is looked up in the rows like any other claim, and only a row
listed in `EXISTENTIAL` may give it a kind: the existential form the registry defines for that row's
kind. Positive ("some member of the class has P") is the `_exists` kind; negative ("not every member
has P", rule 1.2) is the row's universal kind negated, as physverify/claimkinds.py says of each
`_exists` kind. For the order barrier, "some monotone linear scheme is second order" is the barrier
negated, and the negative existential has no kind. Any other existential claim, and one matching no
row, is missing with why `existential_scheme`, as before the rule.

Gaps (a kind whose expected shape needs a tag the closed vocabularies of the policy, section 4, do not
have; no tag is invented, the row uses what exists):
  - conservation_class has no row: the closed vocabularies have no tag for periodic data
    (`boundary_condition` does not say which boundary). The kind decides conservation for periodic
    data only; a row on `boundary_condition` would give a claim with a Dirichlet or inflow boundary a
    kind that checks a different statement, so a class `conservation` claim is missing (`no_row`).
Every other tag the new class kinds expect exists. Two choices of the rows that are not gaps: the order
barrier rows (B33, B34) require `premise:monotone` (rule 1.2: a behavioural attribute of the subject),
so a sentence about linear schemes with nonnegative coefficients read as `coefficient_condition`
reaches no row; the local maximum principle row (B32) asks for no hypothesis tag, as B02 does for the
TVD class (the bounds on the flux are in the spec, not the form). No kind decides von Neumann
stability of a class of linear schemes (the registry's known gap): `stability` on a class has no row.

What the table does not do, on purpose:
  - an existential claim gets a kind only through `EXISTENTIAL` (above);
  - a claim with direction `necessary` or `equivalent` gets no kind (every kind states a property
    under conditions; the converse is a different statement);
  - `stability` of sense `unspecified` on a `linear_scheme` is looked up as l2 (von Neumann)
    stability: for a linear constant-coefficient scheme that is the kind the registry has. This is
    a convention of the table, visible in the `rule` id, not a reading;
  - kinds no row reaches: `converges_to_riemann_solution` and `hyperbolic` (not statements a
    layer-A form distinguishes), `eno_jump_ratio_at_most` (a `stated_formula` inequality; the
    form does not say which), `exact_order_p` and every kind of the variational, conserved,
    derivation and theory layers (not about schemes for conservation laws), `conservation_class`
    (no tag for periodic data, see the gaps), and the four kinds of the all-n layer
    (`positive_under_cfl_all_n`, `local_max_principle_under_cfl_all_n`, `tvd_under_cfl_all_n`,
    `ssp_preserves_all_n`): no field of layer A says that a property is claimed for every time step n
    rather than for one step, and no such field is invented here (line of 2026-12-02).

Rows B35 and B36 (line of 2026-12-02) give a class of `incremental_form_scheme` or `viscosity_form_scheme`
the two incremental-form kinds. B36 takes `property_params.bounds` `stencil` or `global`, as the line
declares; the kind checks the local (stencil) principle, which gives the global bound, so for a claim
read as `global` a VERIFIED carries over and a REFUTED (a value outside its stencil's range) need not.
`global_bound_verdict` enforces that: on a claim read as `global` through B36, a REFUTED counts only if
the witness's output, recomputed here in Fractions from the witness's own fields, has a value outside
[min u0, max u0]; otherwise the verdict is UNKNOWN (`LOCAL_WITNESS_INSIDE`). A `stencil` claim and any
other row are left as they are. The runner (benchmark/run_later.py, pin_run) applies it to the kind's
verdict before the polarity exchange. (The kind's own search uses two-valued data, a step and unit
spikes, so a stencil it breaks spans the whole data range and its witnesses leave [min u0, max u0] too;
the rule does not rely on that.)
"""

from __future__ import annotations

import hashlib
import json
import re
import sys
from collections import Counter
from fractions import Fraction
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CLAIMKINDS = ROOT / "physverify" / "claimkinds.py"
# sha256 of physverify/claimkinds.py when ROWS was last checked against it
CLAIMKINDS_SHA256 = "36494a9196a5098fd940f896016f99ae7f734fac34bd758545d5080928a5d212"
# A pin written before the registry last moved keeps the registry its checker commit carries, recorded here per
# pin (checker commit -> sha256 of physverify/claimkinds.py there); the runner checks a pin against this record
# (benchmark/run_later.py, at_pin), and every other pin against CLAIMKINDS_SHA256. Recorded on 2026-12-01 when the
# hash moved with the rows for v4: dbcf669 is the checker of the pins of the re-read of set 3 and (until a dated
# pin amendment moves it) of set 4. A row added after a pin names a kind its checker may not have; such a claim
# gets no verdict there (the runner's "the check gave no verdict for the kind"). Recorded on 2026-12-02 when the
# hash moved with the incremental-form kinds and the all-n layer: 49ecde2 is the checker of the pin of set 4
# (benchmark/later_readings/V4_PIN.md), which keeps the registry of the line of 2026-12-01. Recorded on 2026-12-02 when
# the hash moved with amendment (a) (`excludes`): 2649aa8 is the checker of the development pin
# (benchmark/later_readings/DEV_PIN.md), which keeps the registry of the line of 2026-12-02 on the new kinds.
# 2026-12-11, the hash moved with the meaning theorem of orbit_excluded (no row names that kind); no pin's checker
# carries the registry of amendment (a), so no entry is added.
# 2026-12-26, the hash moved with positive_density_pressure_under_cfl (no row names that kind); no pin's checker
# carries the registry of the line of 2026-12-11, so no entry is added.
# 2026-12-26, the hash moved with em_energy_nonincreasing_under_cfl (no row names that kind); no pin's checker
# carries the registry of the line before it, so no entry is added.
CLAIMKINDS_SHA256_AT_PIN = {
    "dbcf669ff824acfeb90a216455cb9177e3748dd7": "4061f09215e06ad36f1b464b83c6c017b879323290c76e41bf5cbc8b26934090",
    "49ecde2ca192d7496d1b46e32b5c3015eda6ca0b": "1fa4b8ce89d5923326f7d277f426f80cde979fa4140917ce647e3bb68bcc1c9e",
    "2649aa8c0077e721274cbd07eb64d68a19335147": "72b9f2f56425078f36fb4e91e3f349dc70bb8903dd3a23d56f2c7664a23ae21a",
}


def registry_at_pin(checker_commit: str) -> str:
    """The sha256 of physverify/claimkinds.py a pin's checker commit must carry."""
    return CLAIMKINDS_SHA256_AT_PIN.get(checker_commit, CLAIMKINDS_SHA256)


CLASS_MISSING, INSTANCE_MISSING = "class_kind_missing", "claim-kind-missing"


class Has:
    """A condition on a list field (the hypothesis tags): every one of `tags` is in it."""

    def __init__(self, *tags: str):
        self.tags = tags

    def __call__(self, value) -> bool:
        return isinstance(value, list) and all(t in value for t in self.tags)

    def __repr__(self) -> str:
        return f"Has{self.tags!r}"


class OrderAtLeast:
    """A condition on property_params.order: an integer >= n (never a bool), or one of the words `high`,
    `arbitrary` (policy 4.3). A symbol ("p", "r") is not known to be >= n and does not match."""

    def __init__(self, n: int):
        self.n = n

    def __call__(self, value) -> bool:
        return (type(value) is int and value >= self.n) or value in ("high", "arbitrary")

    def __repr__(self) -> str:
        return f"OrderAtLeast({self.n})"


AT_LEAST = {"property_params.bound": ("at_least",)}
RANGE = {"quantifier.cfl": ("universal_range",)}
MONOTONE_LINEAR = {"class_params.problem": ("linear_advection",), "hypotheses": Has("premise:monotone")}

# A row: id, scope ("class", "instance" or "any"), the family (a tuple of tags, or None for any),
# the property, further conditions as {dotted path: allowed values, or a condition such as Has(...)},
# the kind, and the kind's parameters that can be copied from the claim as {kind parameter: dotted
# path}. First match wins. B32-B34 were added on 2026-12-01 for the class kinds of v4 (conservation_class has no
# row: see the gaps in the docstring).
ROWS = [
    # class statements
    ("B01", "class", ("runge_kutta",), "ssp", {}, "ssp_class_preserves", {"stages": "class_params.stages"}),
    ("B02", "class", ("conservative_scheme",), "tvd", {"class_params.points": (3,)}, "tvd_monotone_class", {}),
    ("B03", "class", ("limited_scheme",), "tvd",
     {"class_params.limiter": ("flux",), "class_params.problem": ("linear_advection",)}, "tvd_limiter_class", {}),
    ("B32", "class", ("conservative_scheme",), "maximum_principle",
     {"class_params.points": (3,), "property_params.bounds": ("stencil",)}, "local_max_principle_monotone_class", {}),
    # the order barrier: positive = at most first order; "second order (or more)" is the barrier negated (`FLIP`)
    ("B33", "class", ("linear_scheme",), "order_of_accuracy",
     {**MONOTONE_LINEAR, "property_params.order": (1,), "property_params.bound": ("at_most",)},
     "godunov_order_barrier", {}),
    ("B34", "class", ("linear_scheme",), "order_of_accuracy",
     {**MONOTONE_LINEAR, "property_params.order": OrderAtLeast(2), **AT_LEAST}, "godunov_order_barrier", {}),
    # Harten's lemma from the coefficients of the incremental form (line of 2026-12-02); no existential form
    ("B35", "class", ("incremental_form_scheme", "viscosity_form_scheme"), "tvd", {}, "tvd_incremental_form", {}),
    ("B36", "class", ("incremental_form_scheme", "viscosity_form_scheme"), "maximum_principle",
     {"property_params.bounds": ("stencil", "global")}, "max_principle_incremental_form", {}),
    # statements about a cell-average step, a limiter or a reconstruction (class or instance)
    ("B04", "any", ("cell_average_scheme",), "maximum_principle", {}, "cell_average_max_principle", {}),
    ("B05", "any", ("polynomial_limiter",), "order_of_accuracy", AT_LEAST, "limiter_accuracy", {}),
    ("B06", "any", ("polynomial_limiter",), "maximum_principle", {}, "limiter_bounds", {}),
    ("B07", "any", ("polynomial_limiter",), "conservation", {}, "limiter_keeps_average", {}),
    ("B08", "any", ("eno",), "sign_property", {}, "eno_sign_property", {}),
    ("B09", "instance", ("weno", "eno"), "order_of_accuracy", AT_LEAST,
     "reconstruction_order_p", {"p": "property_params.order", "regime": "property_params.region"}),
    # one time integrator
    ("B10", "instance", ("runge_kutta",), "ssp", {}, "ssp_preserves", {"method": "instance_name"}),
    ("B11", "instance", ("runge_kutta",), "ssp_coefficient", {"property_params.claim": ("value",)},
     "ssp_coefficient", {"method": "instance_name"}),
    # one scheme
    ("B12", "instance", None, "conservation", {}, "conservative", {}),
    ("B13", "instance", None, "consistency", {}, "consistent", {}),
    ("B14", "instance", None, "order_of_accuracy", {**AT_LEAST, "property_params.region": ("everywhere",)},
     "truncation_order_smooth_data", {"p": "property_params.order"}),
    ("B15", "instance", None, "order_of_accuracy", AT_LEAST, "consistent_order_p", {"p": "property_params.order"}),
    ("B16", "instance", None, "convergence_rate", {**AT_LEAST, "property_params.norm": ("l1",)},
     "converges_order_p_l1", {"p": "property_params.order"}),
    ("B17", "instance", None, "convergence_rate", {**AT_LEAST, "property_params.norm": ("linf",)},
     "converges_order_p_linf", {"p": "property_params.order"}),
    ("B18", "instance", None, "convergence_rate", AT_LEAST, "converges_order_p", {"p": "property_params.order"}),
    ("B19", "instance", ("linear_scheme",), "stability",
     {"property_params.sense": ("l2", "unspecified"), **RANGE}, "von_neumann_stable_under_cfl", {}),
    ("B20", "instance", ("linear_scheme",), "stability",
     {"property_params.sense": ("l2", "unspecified"), "quantifier.cfl": ("existential_bound",)},
     "stable_for_small_cfl", {}),
    ("B21", "instance", None, "tvd", {"class_params.time": ("explicit",), **RANGE}, "tvd_under_cfl", {}),
    ("B22", "instance", None, "maximum_principle", {"property_params.bounds": ("stencil",), **RANGE},
     "local_max_principle_under_cfl", {}),
    ("B23", "instance", None, "positivity", {"class_params.problem": ("shallow_water",), **RANGE},
     "positive_depth_under_cfl", {}),
    ("B24", "instance", ("linear_scheme",), "positivity", RANGE, "positive_under_cfl", {}),
    ("B25", "instance", None, "monotone", RANGE, "monotone_under_cfl", {}),
    ("B26", "instance", None, "entropy_stability", {"class_params.time": ("semi_discrete",)},
     "entropy_stable_tadmor", {}),
    ("B27", "instance", None, "limit_entropy_solution", {"class_params.time": ("semi_discrete",)},
     "selects_entropy_solution_semidiscrete", {}),
    ("B28", "instance", None, "limit_entropy_solution", {}, "selects_entropy_solution", {}),
    ("B29", "instance", None, "limit_weak_solution", {}, "limit_is_weak_solution", {}),
    ("B30", "instance", None, "shock_speed", {}, "correct_shock_speed", {}),
    ("B31", "instance", None, "stated_formula",
     {"property_params.relation": ("equality",),
      "class_params.problem": ("scalar_conservation_law", "linear_advection")}, "stated_identity", {}),
]

# Rows whose match states the NEGATION of the row's kind: a positive claim is the kind negated.
FLIP = {"B34"}

# The existential forms (rule of 2026-12-01, module docstring): row id -> (form of a positive existential claim,
# form of a negative one), each (kind, negated) or None (missing, why `existential_scheme`). Only these rows give an
# existential claim a kind; the kinds' `_exists` forms are those of physverify/claimkinds.py.
EXISTENTIAL = {
    "B01": (("ssp_class_preserves_exists", False), ("ssp_class_preserves", True)),
    "B02": (("tvd_monotone_class_exists", False), ("tvd_monotone_class", True)),
    "B03": (("tvd_limiter_class_exists", False), ("tvd_limiter_class", True)),
    "B32": (("local_max_principle_monotone_class_exists", False), ("local_max_principle_monotone_class", True)),
    "B34": (("godunov_order_barrier", True), None),
}

_MISSING = object()

# Amendment (c) of 2026-12-02 (benchmark/READING_POLICY_PREREG.md, section 11): row B01 no longer routes a
# Runge-Kutta SSP class claim whose item's SOURCE SENTENCE states a second (backward or downwind) operator for
# negative coefficients. The trigger is this text match, verbatim from that line (Python regex, case-insensitive);
# the reading schema has no tag for it. It was written after seeing one such sentence and is fragile by
# construction: a sentence that states the second operator in other words is routed as before (amendment (d) is the
# backstop). A matched claim gets no kind, why SECOND_OPERATOR ("not routed"). `lookup` without a sentence (every
# caller before the amendment, and `apply` without `sentences`) is unchanged.
SECOND_OPERATOR_ROW = "B01"
SECOND_OPERATOR = "second_operator_not_routed"
SECOND_OPERATOR_PATTERN = (r"L̃|\\tilde\s*\{?\s*L|downwind|backward\s+in\s+time|(β|beta)\S*\s+(is|are)\s+negative|"
                           r"(β|beta)\S*\s*<\s*0")
SECOND_OPERATOR_RE = re.compile(SECOND_OPERATOR_PATTERN, re.IGNORECASE)


def states_second_operator(sentence: str | None) -> bool:
    """True if the item's source sentence matches the pattern of amendment (c)."""
    return isinstance(sentence, str) and SECOND_OPERATOR_RE.search(sentence) is not None


def claimkinds_sha256() -> str:
    """sha256 of physverify/claimkinds.py as it is now."""
    return hashlib.sha256(CLAIMKINDS.read_bytes()).hexdigest()


def _get(claim: dict, path: str):
    cur = claim
    for key in path.split("."):
        if not isinstance(cur, dict) or key not in cur:
            return _MISSING
        cur = cur[key]
    return cur


def _in(value, allowed) -> bool:
    if callable(allowed):
        return value is not _MISSING and allowed(value)
    # 1 == True in Python; a parameter value matches only a value of its own type
    return any(value == a and type(value) is type(a) for a in allowed)


def _missing(claim: dict, why: str) -> dict:
    kind = CLASS_MISSING if claim["scope"] == "class" else INSTANCE_MISSING
    return {"kind": kind, "why": why, "claimkinds_sha256": CLAIMKINDS_SHA256}


def lookup(claim: dict, sentence: str | None = None) -> dict:
    """The layer-B entry of one layer-A claim (a valid one: run benchmark/reading_schema.py first). `sentence`: the
    item's source sentence, for amendment (c) on row B01 (None: the table as before the amendment)."""
    existential = claim["quantifier"]["scheme"] == "existential"
    if claim["direction"] in ("necessary", "equivalent"):
        return _missing(claim, "existential_scheme" if existential else "direction")
    negative = claim["polarity"] == "negative"
    for rid, scope, families, prop, where, kind, params in ROWS:
        if scope != "any" and scope != claim["scope"]:
            continue
        if families is not None and claim["class_family"] not in families:
            continue
        if prop != claim["property"]:
            continue
        if not all(_in(_get(claim, path), allowed) for path, allowed in where.items()):
            continue
        if rid == SECOND_OPERATOR_ROW and states_second_operator(sentence):
            return _missing(claim, SECOND_OPERATOR)
        if existential:
            form = EXISTENTIAL.get(rid, (None, None))[negative]
            if form is None:
                return _missing(claim, "existential_scheme")
            kind, negated = form
        else:
            negated = negative != (rid in FLIP)
        filled = {name: _get(claim, path) for name, path in params.items()}
        return {"kind": kind, "negated": negated,
                "params": {k: v for k, v in filled.items() if v is not _MISSING and v is not None},
                "claimkinds_sha256": CLAIMKINDS_SHA256, "rule": rid}
    return _missing(claim, "existential_scheme" if existential else "no_row")


# Row B36 on a claim read as `global` (line of 2026-12-02): the kind decides the local (stencil) principle.
GLOBAL_ROW = "B36"
MAX_CHECK = "incremental_form_max_principle"       # the check of max_principle_incremental_form
LOCAL_WITNESS_INSIDE = "the local witness stays inside the global range"


def leaves_global_range(ce) -> bool:
    """True only if the witness of the incremental-form maximum principle (its member: the coefficients C, D at
    its points and the point at each interface; its periodic data u) gives, recomputed in Fractions, the output
    the witness records, and some value of it lies outside [min u, max u]. Anything unreadable gives False."""
    try:
        u = [Fraction(q) for q in ce["u"]]
        at = ce["point at interface i+1/2"]
        C = {k: Fraction(q) for k, q in ce["C at the points"].items()}
        D = {k: Fraction(q) for k, q in ce["D at the points"].items()}
        n = len(u)
        if n < 3 or len(at) != n:
            return False
        # v_i = u_i + C_{i+1/2} (u_{i+1} - u_i) - D_{i-1/2} (u_i - u_{i-1}); interface i+1/2 takes point at[i]
        v = [u[i] + C[at[i]] * (u[(i + 1) % n] - u[i]) - D[at[i - 1]] * (u[i] - u[i - 1]) for i in range(n)]
        if [str(q) for q in v] != list(ce["v"]):
            return False
        lo, hi = min(u), max(u)
        return any(not lo <= q <= hi for q in v)
    except (KeyError, TypeError, ValueError, ZeroDivisionError, AttributeError):
        return False


def global_bound_verdict(entry: dict, claim: dict, verdict: str, checks: list) -> tuple[str, str | None]:
    """The kind's verdict on a claim, after the rule of row B36 for `global` bounds: (verdict, None) unchanged,
    except a REFUTED of a claim that B36 maps with property_params.bounds `global`, which stands only if a REFUTED
    row of the deciding check (`checks`: the runner's deciding_checks) has a witness that `leaves_global_range`;
    else ("UNKNOWN", LOCAL_WITNESS_INSIDE). A VERIFIED of the local principle carries to the global claim."""
    if entry.get("rule") != GLOBAL_ROW or _get(claim, "property_params.bounds") != "global" or verdict != "REFUTED":
        return verdict, None
    for ch in checks or []:
        if isinstance(ch, dict) and ch.get("check") == MAX_CHECK and ch.get("status") == "REFUTED":
            w = ch.get("witness")
            if isinstance(w, dict) and leaves_global_range(w.get("counterexample")):
                return verdict, None
    return "UNKNOWN", LOCAL_WITNESS_INSIDE


def apply(readings: dict, sentences: dict | None = None) -> dict:
    """A copy of a readings file with `layer_b` set on every claim. Layer A is left as it is. `sentences`: {item id:
    source sentence}, for amendment (c); without it, the table as before the amendment."""
    out = json.loads(json.dumps(readings))
    for item in out["items"]:
        for claim in item.get("claims", []):
            claim["layer_b"] = lookup(claim, (sentences or {}).get(item["id"]))
    return out


def gap_table(readings: dict) -> list[tuple]:
    """(scope, class_family, property, why, count) for every form without a kind, most frequent first."""
    gaps = Counter()
    for item in readings["items"]:
        for claim in item.get("claims", []):
            b = lookup(claim)
            if b["kind"] in (CLASS_MISSING, INSTANCE_MISSING):
                gaps[(claim["scope"], claim["class_family"], claim["property"], b["why"])] += 1
    return [key + (n,) for key, n in sorted(gaps.items(), key=lambda kv: (-kv[1], kv[0]))]


def main(argv: list[str]) -> int:
    if not argv or argv[0] in ("-h", "--help"):
        print(__doc__)
        return 2
    path = Path(argv[0])
    readings = json.loads(path.read_text())
    if claimkinds_sha256() != CLAIMKINDS_SHA256:
        print("physverify/claimkinds.py has changed since the table was checked: review ROWS, then update "
              "CLAIMKINDS_SHA256", file=sys.stderr)
        return 1
    done = apply(readings)
    if "--write" in argv:
        path.write_text(json.dumps(done, indent=1, ensure_ascii=False) + "\n")
    kinds = Counter(c["layer_b"]["kind"] for it in done["items"] for c in it.get("claims", []))
    for kind, n in sorted(kinds.items(), key=lambda kv: (-kv[1], kv[0])):
        print(f"{n:4d}  {kind}")
    print("\ngap table: scope | class_family | property | why | count")
    for row in gap_table(readings):
        print(" | ".join(str(x) for x in row))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
