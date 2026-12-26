"""Usage: python -m physverify.spec_keys SPEC.json [SPEC.json ...]

The keys of a scheme spec that no check reads, and the params that no expression of it uses. A warning only: nothing here
changes a verdict. The keys under `pde` and `scheme` are not in this file but in schemes/step_keys.py, because they do: an
unread key there makes every named claim about the pde and the scheme UNKNOWN.

`python -m physverify SCHEME.json` prints the warning under the report (tools/sharp_bound.py); this command prints it
alone, also for the specs that command does not take (a class claim without `pde`).

The table below says which keys are read. It is written by hand, not recorded at run time (the checks copy specs, and a
check that returns early leaves good keys unread), and tests/test_spec_keys.py holds it to docs/spec-format.md and to the
reads of the running checks. It depends on the spec:

  - scalar or system (`pde.flux` is a list). For a system only `claims.riemann` is read under `claims`, and `test` is not.
    With `claims.positivity` or its claim named, that block and `claims.ssp.method` are read too (the stepper); the same
    for `claims.em_energy` and its claim;
  - `scheme.update` is read only without a `scheme.numerical_flux` (schemes/step_keys.py);
  - when every named claim is about a class (schemes.CLASS_ONLY), nothing but the blocks of the named claims is read;
  - a block of a class claim is read only if the claim is named. Every other block of a scalar spec is read when it is
    there, named or not (it gives a raw row), except `order`, `order_l1`, `order_linf`, which need `test`, and
    `courant_speed`, which needs a TVD range or claim;
  - `ssp.state_range` is read whenever it is there (schemes/state_range.py:declared): it replaces the checks of `ssp`,
    also with a property other than "max_principle", where they answer UNKNOWN. `ssp.cells` is read only beside it.

Not in it: a key that is allowed but without effect because of another key's value (`stated_identity.eta` in a form that
has no eta, `ssp_coefficient.value` beside `other`, a problem's `mean`). "No check reads it" is about the checks: the
readers before them walk every string of the spec, so a division by zero in an unread key still makes it MALFORMED."""

import json
import re
import sys

from .schemes import CLASS_ONLY, load
from .schemes.step_keys import block, keys, step

METHOD = keys("", butcher=keys("A b"), shu_osher=keys("alpha beta"))
LIMITER = keys("nu_max zero_for_nonpositive_r", pieces=[keys("on lo hi")])
INCREMENTAL = keys("C D Q nu conditions global")
METHODS = keys("stages c families conditions")
CONDITIONS = keys("conditions")

TOP = keys("name pde scheme params named_claims claims test")
TEST = keys("T lam boundary grids", problem=keys("kind speed amplitude mean x1 x2"))
SCALAR = keys(
    "positive_cfl monotone_cfl consistent_order von_neumann_cfl tvd_cfl courant_speed",
    order=keys("combined space time"), order_l1=None, order_linf=None,         # in these two every key gets a row
    smooth_truncation=keys("order nu data placements"), entropy_stability=keys("eta q cfl"),
    shock_speed=keys("x0", cases=[keys("uL uR T lam")]), entropy_rarefaction=keys("x0 lams", cases=[keys("uL uR T")]),
    riemann=keys("cfl x0 lams", cases=[keys("uL uR T name lams")]),
    stated_identity=keys("form eta q entropy_flux dissipation Q g let domain lhs target",
                         branches=[keys("when target")]),
    ssp=keys("property cfl state_range cells", method=METHOD))
SYSTEM = {"riemann": keys("g cfl x0 lams", cases=[keys("hL uL hR uR T name lams")]),
          "positivity": keys("cfl", method=METHOD), "em_energy": keys("cfl", method=METHOD), "ssp": keys("", method=METHOD)}
STEP_CLAIMS = {"positivity": "positive_density_pressure_under_cfl", "em_energy": "em_energy_nonincreasing_under_cfl"}
CLASSES = {                                              # block under `claims` -> its keys
    "ssp_class": METHODS, "ssp_class_preserves_exists": METHODS,
    "ssp_coefficient": keys("relation value", method=METHOD, other=METHOD),
    "tvd_monotone_class": CONDITIONS, "tvd_monotone_class_exists": CONDITIONS,
    "local_max_principle_monotone_class": CONDITIONS, "local_max_principle_monotone_class_exists": CONDITIONS,
    "tvd_limiter_class": LIMITER, "tvd_limiter_class_exists": LIMITER,
    "tvd_incremental_form": INCREMENTAL, "max_principle_incremental_form": INCREMENTAL,
    "godunov_order_barrier": keys("stencil nu_range"), "conservation_class": keys("stencil")}
BLOCK = {"ssp_class_preserves": "ssp_class"}             # class claim -> its block, where the names differ
WITH_PARAMS = ("entropy_stability", "stated_identity")   # the blocks whose expressions the params go into


def table(spec: dict) -> dict:
    """The keys read on this spec, nested as the spec is."""
    names, claims = spec.get("named_claims") or [], block(spec, "claims")
    classes = {BLOCK.get(n, n): CLASSES[BLOCK.get(n, n)] for n in names if n in CLASS_ONLY}
    if names and set(names) <= set(CLASS_ONLY):
        return keys("name named_claims", claims=classes)
    system = isinstance(block(spec, "pde").get("flux"), list)
    top = {**TOP, **step(spec)}
    if system:
        del top["test"]
        used = [b for b, claim in STEP_CLAIMS.items() if b in claims or claim in names]
        return {**top, "claims": {b: SYSTEM[b] for b in ("riemann", *used, *["ssp"] * bool(used))}}
    blocks = {**SCALAR, **classes}
    if "test" not in spec:
        for k in ("order_l1", "order_linf", *["order"] * ("converges_order_p" not in names)):
            del blocks[k]
    if "tvd_cfl" not in claims and not {"tvd_under_cfl", "local_max_principle_under_cfl"} & set(names):
        del blocks["courant_speed"]
    if "state_range" not in block(claims, "ssp"):
        blocks["ssp"] = {k: v for k, v in blocks["ssp"].items() if k != "cells"}
    return {**top, "test": TEST, "claims": blocks}


def split(given, known, path: str = ""):
    """(the part of `given` that `known` covers, the dotted keys it does not cover)"""
    if isinstance(known, list) and isinstance(given, list):
        parts = [split(v, known[0], f"{path}[{i}]") for i, v in enumerate(given)]
        return [p for p, _ in parts], [k for _, out in parts for k in out]
    if not isinstance(known, dict) or not isinstance(given, dict):
        return given, []
    kept, out = {}, []
    for k, v in given.items():
        here = f"{path}.{k}" if path else k
        if k in known:
            kept[k], more = split(v, known[k], here)
            out += more
        else:
            out.append(here)
    return kept, out


def strings(x):
    """Every string value in x (not the keys)."""
    if isinstance(x, str):
        yield x
    elif isinstance(x, (dict, list, tuple)):
        for v in x.values() if isinstance(x, dict) else x:
            yield from strings(v)


def unread(spec: dict) -> dict[str, list[str]]:
    """{"unread_keys": [dotted keys], "unused_params": [names]}, each only if there is one: {} for a clean spec."""
    kept, out = split(spec, table(spec))
    blocks = block(kept, "claims")
    text = " ".join(strings([kept.get("pde"), kept.get("scheme"), [blocks.get(k) for k in WITH_PARAMS]]))
    used = set(re.findall(r"[A-Za-z_]\w*", text))
    unused = [p for p in block(kept, "params") if p not in used]
    return {k: v for k, v in (("unread_keys", out), ("unused_params", unused)) if v}


def show(found: dict[str, list[str]]) -> str:
    """The warning in words, one line for the keys and one for the params."""
    lines = []
    if "unread_keys" in found:
        step_keys = [k for k in found["unread_keys"] if k.startswith(("pde.", "scheme."))]
        others = [k for k in found["unread_keys"] if k not in step_keys]
        if step_keys:
            lines.append(f"WARNING: no check reads {', '.join(step_keys)}: every named claim about the pde and the scheme is "
                         "UNKNOWN, and the other rows are about the step without it")
        if others:
            lines.append(f"WARNING: no check reads {', '.join(others)}: the verdicts are about the spec without it (a "
                         "misspelt key counts as absent)")
    if "unused_params" in found:
        lines.append(f"WARNING: no expression of the spec uses the params {', '.join(found['unused_params'])}")
    return "\n".join(lines)


if __name__ == "__main__":
    for file in sys.argv[1:]:
        print(f"{file}: {show(unread(load(file))) or 'every key is read'}")
    sys.exit(0 if sys.argv[1:] else print(__doc__) or 2)
