"""Group the exact-Python-only verdicts (62) and the restricted Lean verdicts (13) by certificate type.

    uv run python research/next-paper/minimal_checker_groups.py

The verdicts come from the measured store through `tools/sign_cover.py`; the grouping rules are below.
Fails if a verdict matches no rule, if the totals are not 62 and 13, or if a unit put in a three-point
group is not a linear scheme on {-1, 0, 1}. `products` counts monomial products made by the Python
decider (it also computes witnesses and leading terms), a rough size of the kernel's work, not a time.
"""
from __future__ import annotations

import json
import sys
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT), str(ROOT / "tools")]

import sign_cover  # noqa: E402
from physverify import variational as V  # noqa: E402
from physverify.schemes import identity, linear, load, poly as P, systems  # noqa: E402

# claim kind -> (group, deciding function, theorem cited by the Python row, or "")
RULES = {
    "von_neumann_stable_under_cfl": ("L three-point linear", "linear.von_neumann", ""),
    "stable_for_small_cfl": ("L three-point linear", "linear.von_neumann_small_cfl", ""),
    "consistent": ("L three-point linear", "checks.consistency", ""),
    "stated_identity": ("I rational identity", "identity.stated_identity", ""),
    "hyperbolic": ("H 2x2 discriminant", "systems.hyperbolicity", ""),
    "entropy_stable_tadmor": ("S piecewise sign", "checks.entropy_stability", ""),
    "ssp_preserves": ("R Runge-Kutta form", "ssp.ssp / ssp.ssp_linear", ""),
    "tvd_limiter_class": ("C limiter class", "harten_class.limiter_class", ""),
    "reconstruction_order_p": ("W WENO series", "reconstruction.decide", ""),
    "converges_order_p": ("X cited theorem", "linear.truncation_order + von_neumann", "Lax-Richtmyer"),
    "correct_shock_speed": ("X cited theorem", "checks.monotonicity + shockspeed", "Crandall-Majda"),
    "selects_entropy_solution": ("X cited theorem", "checks.monotonicity + shockspeed", "Crandall-Majda"),
    "selects_entropy_solution_semidiscrete": ("X cited theorem", "checks.entropy_stability", "Tadmor"),
    "limit_is_weak_solution": ("X cited theorem", "checks.conservation", "Lax-Wendroff"),
}


def rule(unit_kind: str, claim: str) -> tuple[str, str, str]:
    if claim == "consistent_order_p":
        return (("V variational Taylor", "variational.judge_order", "") if unit_kind == "variational"
                else ("L three-point linear", "linear.truncation_order", ""))
    return RULES[claim]


def source(uid: str) -> tuple[Path, str]:
    """The spec file of a unit and its override (as text)."""
    if " [" not in uid:
        return ROOT / uid, "{}"
    base, item = uid.split(" ", 1)
    name, override = json.loads(item)
    if base == "benchmark/outside":
        base += "/specs"
    return (ROOT / base / name).resolve(), json.dumps(override, sort_keys=True)


def stencil(path: Path) -> list[int] | None:
    got, _ = linear.coefficients(load(path), "stencil", "stencil")
    return sorted(got[1]) if got else None


def closed_in_lean(claim: str, path: Path, restricted: bool) -> bool:
    """Proved for the whole claim by Closed.lean, Periodic.lean or Error.lean (research/, statement matched by hand)."""
    if restricted:
        return "superbee" not in path.name
    return claim in {"von_neumann_stable_under_cfl", "stable_for_small_cfl", "converges_order_p"}


def verdicts():
    _, store, rows = sign_cover.split_rows()
    seen = set()
    for r in rows:
        uid, unit_kind, claim, verdict, level, sub = r[:6]
        restricted = sub == "restricted"
        if not (restricted or level == "exact Python only"):
            continue
        assert verdict == "VERIFIED", r
        path, override = source(uid)
        key = (path, claim, override if claim != "converges_order_p" else "")
        # a variational file may state the same kind twice (two different targets): not duplicates
        dup = key in seen and unit_kind != "variational"
        seen.add(key)
        if restricted:
            ks = stencil(path)
            tvd = "harten.tvd (Harten's lemma, in Lean)" if claim == "tvd_under_cfl" else "checks.positivity"
            group = "L three-point linear" if ks and set(ks) <= {-1, 0, 1} else "N wider or non-linear update"
            yield restricted, group, claim, tvd, "", path, dup, closed_in_lean(claim, path, True)
        else:
            group, fn, cited = rule(unit_kind, claim)
            if group[0] == "L" or claim == "converges_order_p":
                assert set(stencil(path)) <= {-1, 0, 1}, path
            yield restricted, group, claim, fn, cited, path, dup, closed_in_lean(claim, path, False)


COUNT = {"products": 0, "largest": 0}


def counted(f):
    def g(a, b):
        COUNT["products"] += len(a) * len(b)
        out = f(a, b)
        COUNT["largest"] = max(COUNT["largest"], len(out))
        return out
    return g


def sizes(paths_by_group) -> None:
    P.mul, V.p_mul = counted(P.mul), counted(V.p_mul)
    run = {"I": lambda p: identity.stated_identity(load(p)), "H": lambda p: systems.hyperbolicity(load(p)),
           "L": lambda p: linear.truncation_order(load(p)),
           "V": lambda p: [V.judge_order(i, c) for i in [V.load(p)] for c in i.claims if c.kind == "consistent_order_p"]}
    print("\nmonomial products / largest polynomial / file bytes")
    for g, f in run.items():
        for p in sorted(paths_by_group[g]):
            COUNT.update(products=0, largest=0)
            f(p)
            print(f"  {g} {p.name}: {COUNT['products']} / {COUNT['largest']} / {p.stat().st_size}")


def main() -> None:
    rows = list(verdicts())
    for restricted, want in ((False, 62), (True, 13)):
        part = [r for r in rows if r[0] == restricted]
        assert len(part) == want, len(part)
        print(f"\n{'restricted Lean' if restricted else 'exact Python only'}: {len(part)}")
        groups = defaultdict(list)
        for r in part:
            groups[r[1]].append(r)
        for g, rs in sorted(groups.items()):
            print(f"  {g}: {len(rs)} verdicts, {sum(not r[6] for r in rs)} without duplicates, "
                  f"{sum(r[7] for r in rs)} proved in the later Lean files; cited: {sum(bool(r[4]) for r in rs)}")
            for (claim, fn, cited), n in sorted(Counter((r[2], r[3], r[4]) for r in rs).items()):
                files = ", ".join(sorted(r[5].stem + ("*" if r[6] else "") for r in rs if (r[2], r[3]) == (claim, fn)))
                print(f"    {n} {claim} [{fn}{'; cites ' + cited if cited else ''}]: {files}")
        print(f"  cites a theorem: {sum(bool(r[4]) for r in part)}; no cited theorem: {sum(not r[4] for r in part)}; "
              f"duplicates (*): {sum(r[6] for r in part)}; proved in later Lean files: {sum(r[7] for r in part)}")
    files = defaultdict(set)
    for r in rows:
        if r[2] in ("consistent_order_p", "stated_identity", "hyperbolic"):
            files[r[1][0]].add(r[5])
    sizes(files)


if __name__ == "__main__":
    main()
