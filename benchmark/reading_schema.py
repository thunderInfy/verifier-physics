"""Format validator for a readings file written under benchmark/READING_POLICY.md (layer A).

Usage: python benchmark/reading_schema.py READINGS.json [--items STRIPPED.jsonl]

Standalone on purpose: standard library only, no import from physverify, no checker is run, and
nothing here knows which claim kinds exist. The closed vocabularies below are the ones the policy
defines; tests/test_reading_schema.py checks that every tag appears in the policy text.

A readings file is
    {"policy_sha256": "<64 hex>", "reader": "<label>", "items": [ITEM, ...]}
and an ITEM is either a form or a reason code, never both:
    {"id": "...", "claims": [CLAIM, ...], "note": "..."}
    {"id": "...", "reason": "<layer-A reason code>", "note": "..."}
`validate_file` returns a list of error strings (empty = valid). `form` returns the part of a claim
that readers are compared on (audit fields and layer B removed).
"""

from __future__ import annotations

import json
import re
import sys
from pathlib import Path

# ---------------------------------------------------------------- closed vocabularies (policy §3)

# Ordered from the most specific to the most general (policy rule 2.3 takes the first that fits).
FAMILIES = (
    "relaxation_runge_kutta", "runge_kutta", "linear_multistep", "time_integrator",
    "polynomial_limiter", "limiter_modified_scheme", "numerical_flux", "eno", "weno", "dg",
    "cell_average_scheme", "continuous_finite_element", "central_scheme", "limited_scheme",
    "incremental_form_scheme", "viscosity_form_scheme", "linear_scheme", "conservative_scheme",
    "general_scheme",
)
TIME_INTEGRATOR_FAMILIES = ("relaxation_runge_kutta", "runge_kutta", "linear_multistep", "time_integrator")

INSTANCE_NAMES = (
    "upwind", "central_difference", "lax_friedrichs", "modified_lax_friedrichs", "lax_wendroff",
    "beam_warming", "godunov", "roe", "hll", "forward_euler", "backward_euler", "crank_nicolson",
    "ssprk22", "ssprk33", "rk4", "weno_js", "weno_m", "weno_z", "nessyahu_tadmor", "kurganov_tadmor",
    "tecno", "unnamed",
)

PROPERTIES = (
    "conservation", "conserves_functional", "consistency", "order_of_accuracy", "convergence_rate",
    "convergence", "limit_weak_solution", "limit_entropy_solution", "stability", "ssp",
    "ssp_coefficient", "tvd", "tvb", "monotone", "monotonicity_preserving", "maximum_principle",
    "positivity", "invariant_domain", "entropy_stability", "entropy_conservation", "e_scheme",
    "shock_speed", "sign_property", "representable_as", "coefficient_condition", "stated_formula",
)

ORDER_PARAMS = {
    "order": None,  # int, or a symbol string (see SYMBOL), or "high" / "arbitrary"
    "bound": ("at_least", "exactly", "at_most"),
    "in": ("space", "time", "combined", "unspecified"),
    "norm": ("l1", "l2", "linf", "pointwise", "unspecified"),
    "region": ("smooth", "critical_points", "discontinuities", "everywhere", "unspecified"),
}
PROPERTY_PARAMS = {
    "order_of_accuracy": ORDER_PARAMS,
    "convergence_rate": ORDER_PARAMS,
    "stability": {"sense": ("l2", "l1", "linf", "energy", "any_norm", "unspecified")},
    "maximum_principle": {"bounds": ("stencil", "global", "unspecified")},
    "ssp_coefficient": {"claim": ("value", "optimal_in_class")},
    "stated_formula": {"relation": ("equality", "inequality", "inclusion", "asymptotic")},
    "convergence": {"limit": ("entropy_solution", "weak_solution", "exact_solution", "unspecified")},
}

CLASS_PARAMS_REQUIRED = {
    "time": ("explicit", "implicit", "semi_discrete", "unspecified"),
    "problem": ("linear_advection", "scalar_conservation_law", "linear_system", "hyperbolic_system",
                "euler", "shallow_water", "ode", "convection_diffusion", "unspecified"),  # or other:
    "dimension": (1, 2, 3, "any", "unspecified", "not_applicable"),
}
CLASS_PARAMS_SYMBOLIC = ("points", "order", "stages", "steps", "degree")  # int or symbol string
CLASS_PARAMS_OPTIONAL = {"limiter": ("slope", "flux"), "base": FAMILIES}

QUANTIFIER = {
    "scheme": ("universal", "existential", "single"),
    "cfl": ("universal_range", "existential_bound", "some_value", "unconditional", "fixed", "unstated",
            "not_applicable"),
    "params": ("universal", "listed", "existential", "none"),
    "data": ("universal", "restricted", "specific", "not_applicable"),
}
POLARITY = ("positive", "negative")
DIRECTION = ("sufficient", "necessary", "equivalent", "none")
SCOPE = ("class", "instance")

HYPOTHESIS_TAGS = (
    "cfl_bound", "cfl_some", "coefficient_condition", "parameter_range", "smooth_solution",
    "data_condition", "flux_condition", "mesh_condition", "boundary_condition", "convergence_assumed",
    "context_hypotheses",
)
UNSTATED_TAGS = ("unstated:cfl", "unstated:smoothness", "unstated:consistency", "unstated:conservation_form")

TIES = ("T1", "T1b", "T2", "T3", "T5", "unlisted")
SUB_CHECK_PARAMS = ("flux", "speed", "system", "entropy", "dimension", "mesh", "cfl", "order", "degree",
                    "stages", "coefficients", "limiter", "slope")
BEARS = ("necessary", "sufficient")

REASONS_A = ("illegible", "not-checkable", "unresolved-reference")
REASONS_B = ("class_kind_missing", "claim-kind-missing")

# Sets the mechanical parts of rules 1 and 3 refer to.
NO_CFL_PROPERTIES = ("order_of_accuracy", "convergence_rate", "consistency", "conservation",
                     "conserves_functional", "representable_as", "coefficient_condition", "ssp_coefficient",
                     "sign_property", "stated_formula", "entropy_conservation")
NO_CFL_FAMILIES = ("polynomial_limiter", "numerical_flux")
NO_DATA_PROPERTIES = ("coefficient_condition", "ssp_coefficient", "representable_as")
ORDER_PROPERTIES = ("order_of_accuracy", "convergence_rate")
LIMIT_PROPERTIES = ("convergence", "limit_weak_solution", "limit_entropy_solution")
FLUX_FORM_FAMILIES = ("conservative_scheme", "viscosity_form_scheme", "numerical_flux")

# Fields of a claim. FORM_FIELDS are compared between readers; AUDIT_FIELDS are not.
FORM_FIELDS = ("scope", "class_family", "instance_name", "class_params", "property", "property_params",
               "quantifier", "polarity", "direction", "hypotheses", "alternative", "sub_checks")
AUDIT_FIELDS = ("quote", "note")
LAYER_B_FIELD = "layer_b"

SYMBOL = re.compile(r"^[A-Za-z0-9_+\-*/()^.]+$")  # as printed, ASCII, no spaces
OTHER = re.compile(r"^other:\S(.*\S)?$")
SHA = re.compile(r"^[0-9a-f]{64}$")


def _is_other(v) -> bool:
    return isinstance(v, str) and bool(OTHER.match(v))


def _symbolic(v) -> bool:
    return (isinstance(v, int) and not isinstance(v, bool)) or (isinstance(v, str) and bool(SYMBOL.match(v)))


def _enum(errors: list, where: str, value, allowed, other: bool = False) -> None:
    ok = any(value == a and type(value) is type(a) for a in allowed) or (other and _is_other(value))
    if not ok:
        errors.append(f"{where}: {value!r} is not in the closed list" + (" (or other:<text>)" if other else ""))


def validate_claim(c) -> list[str]:
    """Errors of one layer-A claim: vocabulary first, then the cross-field rules the policy makes mechanical."""
    e: list[str] = []
    if not isinstance(c, dict):
        return ["claim is not an object"]
    missing = [f for f in FORM_FIELDS if f not in c]
    extra = [f for f in c if f not in FORM_FIELDS + AUDIT_FIELDS + (LAYER_B_FIELD,)]
    if missing:
        e.append(f"missing fields {missing}")
    if extra:
        e.append(f"unknown fields {extra}")
    if e:
        return e

    _enum(e, "scope", c["scope"], SCOPE)
    _enum(e, "class_family", c["class_family"], FAMILIES, other=True)
    if c["instance_name"] is not None:
        _enum(e, "instance_name", c["instance_name"], INSTANCE_NAMES, other=True)
    _enum(e, "property", c["property"], PROPERTIES, other=True)
    _enum(e, "polarity", c["polarity"], POLARITY)
    _enum(e, "direction", c["direction"], DIRECTION)

    cp = c["class_params"]
    if not isinstance(cp, dict):
        e.append("class_params is not an object")
        cp = {}
    else:
        for k, allowed in CLASS_PARAMS_REQUIRED.items():
            if k not in cp:
                e.append(f"class_params.{k} is required")
            else:
                _enum(e, f"class_params.{k}", cp[k], allowed, other=(k == "problem"))
        for k, v in cp.items():
            if k in CLASS_PARAMS_REQUIRED:
                continue
            if k in CLASS_PARAMS_SYMBOLIC:
                if not _symbolic(v):
                    e.append(f"class_params.{k}: {v!r} is neither an integer nor a symbol without spaces")
            elif k in CLASS_PARAMS_OPTIONAL:
                _enum(e, f"class_params.{k}", v, CLASS_PARAMS_OPTIONAL[k])
            else:
                e.append(f"class_params.{k}: unknown key")

    pp = c["property_params"]
    want = PROPERTY_PARAMS.get(c["property"], {})
    if not isinstance(pp, dict):
        e.append("property_params is not an object")
    elif set(pp) != set(want):
        e.append(f"property_params keys {sorted(pp)} != {sorted(want)} required for property {c['property']!r}")
    else:
        for k, allowed in want.items():
            if allowed is None:
                if not _symbolic(pp[k]):
                    e.append(f"property_params.{k}: {pp[k]!r} is neither an integer nor a symbol without spaces")
            else:
                _enum(e, f"property_params.{k}", pp[k], allowed)

    q = c["quantifier"]
    if not isinstance(q, dict) or set(q) != set(QUANTIFIER):
        e.append(f"quantifier must have exactly the keys {sorted(QUANTIFIER)}")
        q = None
    else:
        for k, allowed in QUANTIFIER.items():
            _enum(e, f"quantifier.{k}", q[k], allowed)

    h = c["hypotheses"]
    if not isinstance(h, list) or not all(isinstance(t, str) for t in h):
        e.append("hypotheses is not a list of strings")
        h = None
    else:
        for t in h:
            if t in HYPOTHESIS_TAGS or t in UNSTATED_TAGS or _is_other(t):
                continue
            if t.startswith("premise:") and t[len("premise:"):] in PROPERTIES:
                continue
            e.append(f"hypotheses: {t!r} is not a tag of the closed list, premise:<property tag> or other:<text>")
        if h != sorted(set(h)):
            e.append("hypotheses must be sorted and without duplicates")

    a = c["alternative"]
    if not isinstance(a, list) or not all(isinstance(x, dict) and "tie" in x for x in a):
        e.append("alternative must be a list (empty if no tie) of objects with a `tie`")
        a = None
    else:
        for x in a:
            _enum(e, "alternative.tie", x["tie"], TIES)
            if x["tie"] == "unlisted":
                if set(x) != {"tie", "changes"} or not isinstance(x["changes"], dict) or not x["changes"]:
                    e.append("alternative with tie `unlisted` needs a non-empty `changes` object and nothing else")
            elif set(x) != {"tie"}:
                e.append("alternative with a listed tie carries only `tie` (the tie fixes the other reading)")
        ties = [x["tie"] for x in a]
        if ties != sorted(set(ties)):
            e.append("alternative must be sorted by tie, each tie at most once")

    s = c["sub_checks"]
    if not isinstance(s, list):
        e.append("sub_checks is not a list")
        s = None
    else:
        for i, sc in enumerate(s):
            if not isinstance(sc, dict) or not set(sc) <= {"param", "bears", "quote"} or not {"param", "bears"} <= set(sc):
                e.append(f"sub_checks[{i}] must have `param` and `bears` (and optionally `quote`)")
                continue
            _enum(e, f"sub_checks[{i}].param", sc["param"], SUB_CHECK_PARAMS, other=True)
            _enum(e, f"sub_checks[{i}].bears", sc["bears"], BEARS)
        if not e and [x["param"] for x in s] != sorted(x["param"] for x in s):
            e.append("sub_checks must be sorted by param")

    for f in AUDIT_FIELDS:
        if f in c and not isinstance(c[f], str):
            e.append(f"{f} must be a string")
    if LAYER_B_FIELD in c:
        e.extend(_validate_layer_b(c[LAYER_B_FIELD], c.get("scope")))
    if e or q is None or h is None or a is None:
        return e
    return _cross_field(c, cp, q, h)


def _cross_field(c, cp, q, h) -> list[str]:
    """The consistency rules the policy states as 'if and only if' (rules 1, 2, 3, 4, 6)."""
    e: list[str] = []
    prop, fam = c["property"], c["class_family"]
    context = "context_hypotheses" in h

    # rule 2: scope, quantifier over schemes and instance name go together
    if (c["scope"] == "instance") != (q["scheme"] == "single"):
        e.append("scope `instance` goes with quantifier.scheme `single`, and only with it")
    if (c["scope"] == "instance") != (c["instance_name"] is not None):
        e.append("instance_name is set for scope `instance` and null for scope `class`")

    for family, key in (("limited_scheme", "limiter"), ("limiter_modified_scheme", "base")):
        if fam == family and key not in cp:
            e.append(f"class_params.{key} is required for family `{family}`")

    # rule 1: the CFL quantifier and its hypothesis tags
    if (q["cfl"] == "universal_range") != ("cfl_bound" in h):
        e.append("quantifier.cfl `universal_range` goes with the hypothesis tag `cfl_bound`, and only with it")
    if (q["cfl"] == "existential_bound") != ("cfl_some" in h):
        e.append("quantifier.cfl `existential_bound` goes with the hypothesis tag `cfl_some`, and only with it")
    no_cfl = cp.get("time") == "semi_discrete" or fam in NO_CFL_FAMILIES or prop in NO_CFL_PROPERTIES
    if q["cfl"] == "unstated" and no_cfl:
        e.append("quantifier.cfl must be `not_applicable`, not `unstated`, for this time/family/property (rule 1.4)")
    if q["cfl"] == "not_applicable" and not no_cfl:
        e.append("quantifier.cfl `not_applicable` needs a semi-discrete scheme, a limiter or flux family, or a "
                 "property without a time-step condition (rule 1.4); otherwise `unstated`")

    # rule 3: unstated standard conditions (none are recorded next to context_hypotheses)
    want = set()
    if not context:
        if q["cfl"] == "unstated":
            want.add("unstated:cfl")
        if prop in ORDER_PROPERTIES and "smooth_solution" not in h:
            want.add("unstated:smoothness")
        if prop in LIMIT_PROPERTIES:
            if "premise:consistency" not in h:
                want.add("unstated:consistency")
            if "premise:conservation" not in h and fam not in FLUX_FORM_FAMILIES:
                want.add("unstated:conservation_form")
    have = {t for t in h if t in UNSTATED_TAGS}
    if have != want:
        e.append(f"unstated tags {sorted(have)} != {sorted(want)} required by rule 3.3")

    # rule 1.6: the data quantifier
    if q["data"] != "specific":
        if "smooth_solution" in h or "data_condition" in h:
            data = "restricted"
        elif prop in NO_DATA_PROPERTIES:
            data = "not_applicable"
        else:
            data = "universal"
        if q["data"] != data:
            e.append(f"quantifier.data must be {data!r} (rule 1.6), or `specific`")

    # rule 4: direction `none` exactly when nothing but unstated tags is recorded
    stated = [t for t in h if t not in UNSTATED_TAGS]
    if (c["direction"] == "none") != (not stated):
        e.append("direction is `none` exactly when no hypothesis other than unstated:* is recorded")

    # rule 6: listed ties apply only where their wording can occur
    ties = {x["tie"] for x in c["alternative"]}
    bound = c["property_params"].get("bound") if prop in ORDER_PROPERTIES else None
    if ties & {"T1", "T1b"} and prop not in ORDER_PROPERTIES:
        e.append("ties T1 and T1b are about an order or a rate")
    if "T1" in ties and bound not in (None, "at_least"):
        e.append("tie T1 goes with bound `at_least`")
    if "T1b" in ties and bound not in (None, "at_most"):
        e.append("tie T1b goes with bound `at_most`")
    if "T2" in ties and q["cfl"] != "existential_bound":
        e.append("tie T2 ('conditionally') goes with quantifier.cfl `existential_bound`")
    if "T3" in ties and c["scope"] != "class":
        e.append("tie T3 records the class reading (scope `class`); the instance is the alternative")
    if "T5" in ties and q["scheme"] != "existential":
        e.append("tie T5 (construction sentence) goes with quantifier.scheme `existential`")

    # sub-checks: what an instance can show follows from the quantifier over schemes
    bears = {"universal": "necessary", "existential": "sufficient"}.get(q["scheme"])
    for sc in c["sub_checks"]:
        if bears is None:
            e.append("sub_checks belong to class sentences only")
            break
        if sc["bears"] != bears:
            e.append(f"sub_checks of a {q['scheme']} sentence bear as `{bears}`")
            break
    return e


def _validate_layer_b(b, scope) -> list[str]:
    if not isinstance(b, dict) or "kind" not in b or "claimkinds_sha256" not in b:
        return ["layer_b must be an object with `kind` and `claimkinds_sha256`"]
    e = []
    if not (isinstance(b["claimkinds_sha256"], str) and SHA.match(b["claimkinds_sha256"])):
        e.append("layer_b.claimkinds_sha256 is not a sha256 hex digest")
    if not isinstance(b["kind"], str) or not b["kind"]:
        e.append("layer_b.kind is not a string")
    elif b["kind"] in REASONS_B:
        if scope in SCOPE and b["kind"] != {"class": "class_kind_missing", "instance": "claim-kind-missing"}[scope]:
            e.append("layer_b: `class_kind_missing` is for scope class, `claim-kind-missing` for scope instance")
    elif not isinstance(b.get("params"), dict):
        e.append("layer_b with a kind needs a `params` object")
    return e


def validate_item(item) -> list[str]:
    if not isinstance(item, dict) or not isinstance(item.get("id"), str) or not item["id"]:
        return ["item has no id"]
    e: list[str] = []
    has_claims, has_reason = "claims" in item, "reason" in item
    if has_claims == has_reason:
        return [f"{item['id']}: exactly one of `claims` and `reason` is required"]
    extra = [k for k in item if k not in ("id", "claims", "reason", "note")]
    if extra:
        e.append(f"{item['id']}: unknown fields {extra}")
    if "note" in item and not isinstance(item["note"], str):
        e.append(f"{item['id']}: note must be a string")
    if has_reason:
        if item["reason"] not in REASONS_A:
            e.append(f"{item['id']}: reason {item['reason']!r} is not a layer-A reason code {list(REASONS_A)}")
        if not isinstance(item.get("note"), str) or not item["note"].strip():
            e.append(f"{item['id']}: a reason code needs a note saying what was unreadable, vague or unresolved")
        return e
    claims = item["claims"]
    if not isinstance(claims, list) or not claims:
        return e + [f"{item['id']}: claims must be a non-empty list"]
    for i, c in enumerate(claims):
        e.extend(f"{item['id']} claim {i}: {msg}" for msg in validate_claim(c))
    return e


def validate_file(obj, item_ids=None) -> list[str]:
    """Errors of a whole readings file. With `item_ids`, the file must cover exactly those ids, in order."""
    if not isinstance(obj, dict):
        return ["the file is not a JSON object"]
    e: list[str] = []
    extra = [k for k in obj if k not in ("policy_sha256", "reader", "items", "about")]
    if extra:
        e.append(f"unknown top-level fields {extra}")
    if not (isinstance(obj.get("policy_sha256"), str) and SHA.match(obj["policy_sha256"])):
        e.append("policy_sha256 is missing or not a sha256 hex digest")
    if not isinstance(obj.get("reader"), str) or not obj["reader"]:
        e.append("reader is missing")
    items = obj.get("items")
    if not isinstance(items, list):
        return e + ["items is not a list"]
    for item in items:
        e.extend(validate_item(item))
    ids = [it.get("id") for it in items if isinstance(it, dict)]
    dup = sorted({i for i in ids if ids.count(i) > 1})
    if dup:
        e.append(f"duplicate ids {dup}")
    if item_ids is not None and ids != list(item_ids):
        e.append("the item ids differ from the expected list (every item, once, in the same order)")
    return e


def form(claim: dict) -> dict:
    """The compared part of a claim: the form fields only, hypotheses and sub-checks in canonical order."""
    out = {f: claim[f] for f in FORM_FIELDS}
    out["sub_checks"] = [{"param": s["param"], "bears": s["bears"]} for s in claim["sub_checks"]]
    return json.loads(json.dumps(out, sort_keys=True))


def sort_key_v1(f: dict) -> tuple:
    """The sort key of round 1: property, family, polarity. Not a total order."""
    return (f["property"], f["class_family"], f["polarity"])


def sort_key(f: dict) -> tuple:
    """A total order on claim forms: the round-1 key, then the canonical JSON of the whole form. Two different
    forms never compare equal, so the order no longer depends on the order in which a reader wrote the claims."""
    return sort_key_v1(f) + (json.dumps(f, sort_keys=True, ensure_ascii=False),)


def item_form(item: dict):
    """What two readers are compared on for one item: the reason code, or the list of claim forms in
    the canonical order (by property, family, polarity, then the canonical JSON of the form). This total order
    is the one in force from round 2 on (benchmark/READING_POLICY_PREREG.md, section 9)."""
    if "reason" in item:
        return {"reason": item["reason"]}
    return {"claims": sorted((form(c) for c in item["claims"]), key=sort_key)}


def item_form_v1(item: dict):
    """The compared form as round 1 was scored: claims with an equal (property, family, polarity) keep the order
    in which the reader wrote them. Kept so that the round-1 record can be reproduced; not used for round 2."""
    if "reason" in item:
        return {"reason": item["reason"]}
    return {"claims": sorted((form(c) for c in item["claims"]), key=sort_key_v1)}


def main(argv: list[str]) -> int:
    if not argv or argv[0] in ("-h", "--help"):
        print(__doc__)
        return 2
    obj = json.loads(Path(argv[0]).read_text())
    ids = None
    if "--items" in argv:
        rows = Path(argv[argv.index("--items") + 1]).read_text().splitlines()
        ids = [json.loads(r)["id"] for r in rows if r.strip()]
    errors = validate_file(obj, ids)
    for msg in errors:
        print(msg)
    print(f"{len(errors)} error(s)")
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
