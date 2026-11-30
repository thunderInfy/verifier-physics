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

What the table does not do, on purpose:
  - a claim with quantifier.scheme `existential` gets no kind (no kind states that a scheme exists);
  - a claim with direction `necessary` or `equivalent` gets no kind (every kind states a property
    under conditions; the converse is a different statement);
  - `stability` of sense `unspecified` on a `linear_scheme` is looked up as l2 (von Neumann)
    stability: for a linear constant-coefficient scheme that is the kind the registry has. This is
    a convention of the table, visible in the `rule` id, not a reading;
  - kinds no row reaches: `converges_to_riemann_solution` and `hyperbolic` (not statements a
    layer-A form distinguishes), `eno_jump_ratio_at_most` (a `stated_formula` inequality; the
    form does not say which), `exact_order_p` and every kind of the variational, conserved,
    derivation and theory layers (not about schemes for conservation laws).
"""

from __future__ import annotations

import hashlib
import json
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CLAIMKINDS = ROOT / "physverify" / "claimkinds.py"
# sha256 of physverify/claimkinds.py when ROWS was last checked against it
CLAIMKINDS_SHA256 = "4061f09215e06ad36f1b464b83c6c017b879323290c76e41bf5cbc8b26934090"

CLASS_MISSING, INSTANCE_MISSING = "class_kind_missing", "claim-kind-missing"
AT_LEAST = {"property_params.bound": ("at_least",)}
RANGE = {"quantifier.cfl": ("universal_range",)}

# A row: id, scope ("class", "instance" or "any"), the family (a tuple of tags, or None for any),
# the property, further conditions as {dotted path: allowed values}, the kind, and the kind's
# parameters that can be copied from the claim as {kind parameter: dotted path}. First match wins.
ROWS = [
    # class statements
    ("B01", "class", ("runge_kutta",), "ssp", {}, "ssp_class_preserves", {"stages": "class_params.stages"}),
    ("B02", "class", ("conservative_scheme",), "tvd", {"class_params.points": (3,)}, "tvd_monotone_class", {}),
    ("B03", "class", ("limited_scheme",), "tvd",
     {"class_params.limiter": ("flux",), "class_params.problem": ("linear_advection",)}, "tvd_limiter_class", {}),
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

_MISSING = object()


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
    # 1 == True in Python; a parameter value matches only a value of its own type
    return any(value == a and type(value) is type(a) for a in allowed)


def _missing(claim: dict, why: str) -> dict:
    kind = CLASS_MISSING if claim["scope"] == "class" else INSTANCE_MISSING
    return {"kind": kind, "why": why, "claimkinds_sha256": CLAIMKINDS_SHA256}


def lookup(claim: dict) -> dict:
    """The layer-B entry of one layer-A claim (a valid one: run benchmark/reading_schema.py first)."""
    if claim["quantifier"]["scheme"] == "existential":
        return _missing(claim, "existential_scheme")
    if claim["direction"] in ("necessary", "equivalent"):
        return _missing(claim, "direction")
    for rid, scope, families, prop, where, kind, params in ROWS:
        if scope != "any" and scope != claim["scope"]:
            continue
        if families is not None and claim["class_family"] not in families:
            continue
        if prop != claim["property"]:
            continue
        if not all(_in(_get(claim, path), allowed) for path, allowed in where.items()):
            continue
        filled = {name: _get(claim, path) for name, path in params.items()}
        return {"kind": kind, "negated": claim["polarity"] == "negative",
                "params": {k: v for k, v in filled.items() if v is not _MISSING and v is not None},
                "claimkinds_sha256": CLAIMKINDS_SHA256, "rule": rid}
    return _missing(claim, "no_row")


def apply(readings: dict) -> dict:
    """A copy of a readings file with `layer_b` set on every claim. Layer A is left as it is."""
    out = json.loads(json.dumps(readings))
    for item in out["items"]:
        for claim in item.get("claims", []):
            claim["layer_b"] = lookup(claim)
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
