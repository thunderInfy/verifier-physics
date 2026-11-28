"""Usage: uv run python benchmark/outside_v3/validate_specs.py

Parse-only validation of the translated v3 specs (rule 3b of phase B), as benchmark/outside_v2/validate_specs.py:
each spec under specs/ is loaded as JSON and every named claim must exist. A class spec (no pde or scheme block)
has each tvd_monotone_class condition parsed by harten_class.parse_condition and its variables checked against the
class's bounds (lam, a_lo, a_hi, b_lo, b_hi); a scheme spec has its expressions parsed and their variables checked
against the stencil names. The dev spec A2 reuses, deep-merged with A2's overrides, is parsed the same way. No
check, judge or scorer runs here, and only stripped.jsonl and the readings files are read."""

from __future__ import annotations

import copy
import json
import sys
from pathlib import Path

from physverify import expr
from physverify.schemes import claims as C, harten_class

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent.parent
SPECS = HERE / "specs"
FLUX_VARS = {"uLL", "uL", "uR", "uRR", "lam"}
UPDATE_VARS = {"um2", "um1", "u0", "up1", "up2", "lam"}


def spec_files() -> list[Path]:
    return sorted(SPECS.rglob("*.json"))


def deep_merge(base, override):
    if isinstance(base, dict) and isinstance(override, dict):
        out = copy.deepcopy(base)
        for k, v in override.items():
            out[k] = deep_merge(base[k], v) if k in base else copy.deepcopy(v)
        return out
    return copy.deepcopy(override)


def errors(s: dict, where: str) -> list[str]:
    errs = [f"{where}: unknown named claim {n}" for n in s.get("named_claims", []) if n not in C.CLAIMS]
    if "pde" not in s and "scheme" not in s:
        for t in s.get("claims", {}).get("tvd_monotone_class", {}).get("conditions", []):
            try:
                poly, _ = harten_class.parse_condition(t)
                extra = {a[1] for m in poly for a, _ in m} - set(harten_class.BOUNDS)
            except Exception as e:  # noqa: BLE001
                errs.append(f"{where}: condition {t!r}: {type(e).__name__}: {e}")
                continue
            if extra:
                errs.append(f"{where}: condition {t!r} uses {sorted(extra)}")
        return errs
    params = set(s.get("params", {}))
    exprs = [("pde.flux", s["pde"]["flux"], {"u"} | params)]
    for k, allowed in (("numerical_flux", FLUX_VARS), ("update", UPDATE_VARS)):
        if k in s["scheme"]:
            exprs.append((f"scheme.{k}", s["scheme"][k], allowed | params))
    for v in s.get("params", {}).values():
        exprs.append(("params", v, set()))
    for name, text, allowed in exprs:
        try:
            extra = expr.variables(expr.parse(text)) - allowed
        except Exception as e:  # noqa: BLE001
            errs.append(f"{where}: {name}: {type(e).__name__}: {e}")
            continue
        if extra:
            errs.append(f"{where}: {name} uses {sorted(extra)}")
    return errs


def a2_components() -> list[tuple[str, dict]]:
    a2 = json.loads((HERE / "readings_a2.json").read_text())
    return [(f"{e['id']} {c['claim']}", c) for e in a2["items"] for r in e["readings"] for c in r["formalization"]
            if "claim" in c]


def main() -> int:
    errs = []
    for p in spec_files():
        e = errors(json.loads(p.read_text()), str(p.relative_to(HERE)))
        errs += e
        print(p.relative_to(HERE), "ERROR" if e else "parses")
    for where, c in a2_components():
        s = deep_merge(json.loads((ROOT / c["spec"]).read_text()), c.get("override", {}))
        e = errors(s, f"A2 {where} ({c['spec']} + override)")
        if c["claim"] not in C.CLAIMS:
            e.append(f"A2 {where}: unknown claim {c['claim']}")
        errs += e
        print(f"A2 {where}:", "ERROR" if e else "parses")
    print("\n".join(errs) or "all specs parse")
    return 1 if errs else 0


if __name__ == "__main__":
    sys.exit(main())
