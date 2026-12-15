"""Arm S (fresh blind writer, spec -> Lean statement): the population of statement units and the pilot draw.

Usage (from the repository root):
  uv run python research/next-paper/fresh-writer/select_pilot.py            # write population.txt, pilot-units.txt
  uv run python research/next-paper/fresh-writer/select_pilot.py --counts   # also print the counts PREREG-S.md quotes

Deterministic: the same inputs give byte-identical files. It reads, and never writes, MAIN_STORE at the pin, the spec
files (through `tools/sign_cover.py`'s `unit_specs`, as arm 10.ii's builder does), `benchmark/sign_cover/
lean_harten_results.json` (through `sign_cover.claim_theorems`) and arm 10.ii's `key.json`. It refuses to run if the
store's sha256 is not the pinned one, or (where git history is present) if any input path differs from the pin commit
(apart from the files PINNED_EXCLUDE names one by one, which it does not read).

A statement unit (PREREG-S.md section 3) is the Lean statement behind the claim verdicts of one scalar spec unit of
MAIN_STORE that carry the whole-statement label `proven (Lean)` (with or without a caveat) and are decided by one check
in STRATA (`lean_check`), with one verdict: claims decided by the same theorem share the unit. Or it is one accepted
`<tag>_local_max_principle` claim theorem of sign_cover (stratum `lmp_claim`). Units with the same WRITER INPUT are one
unit (draft revision 2): the first by unit id is kept and the others are listed as its copies. The writer input is
`input_sha256` below: the staged spec bytes (the spec as `sign_cover.unit_specs` returns it, top-level `name` dropped,
then `build_v2.redact_spec`, as arm 10.ii's `build_10ii.spec_file`) and the task line without its tag and spec-path
columns (claim kinds, verdict, statement kind, conclusion). Units with different inputs stay separate even when their
store statements are identical. The binding hash is the stager's; it must give the same partition as this one.
The last column of population.txt is the unit's cluster (draft revision 3, `assign_clusters`): units whose store
statement at the pin has the same sha; every headline rate is also reported per cluster (PREREG-S.md section 11).

Pilot rule (PREREG-S.md section 4): rank = sha256(SEED + "\\n" + unit id), ascending hex. (1) Take 10.ii scored targets
of the pilot strata in rank order, each only while its stratum has fewer than PER_STRATUM picks, until MIN_TARGETS are
taken. (2) Fill each pilot stratum up to PER_STRATUM with its other units in rank order (targets or not).
"""

from __future__ import annotations

import hashlib
import importlib.util
import json
import re
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(ROOT))

PIN = "0974ca76d78d04aad4b8f69672acf6ab921c3edf"
STORE = "papers/scheme-claims/lean_measured_key_60c39062c670.json"          # MAIN_STORE at the pin
STORE_SHA256 = "f3cd75b0ba10b2c173904da574d81d3e502c2c82c695d73d6974bdc83f12e6cf"
KEY_10II = "research/next-paper/g1enc-referee/arm-10ii/key.json"
KEY_10II_SHA256 = "e73806694dd00abbd58c326b6767eea7387a77358d3c53ead6659180774a1c37"
# input paths that must equal the pin (checked with git where history is present)
PINNED_PATHS = ("physverify", "tools/sign_cover.py", "schemes", "benchmark", "lean/PhysVerify/Scheme.lean", STORE,
                KEY_10II)
# files under PINNED_PATHS that may differ from the pin, named one by one (git pathspecs; the broad pins stay).
# 2026-12-15: aa12f986 regenerated the report of benchmark/differential/fix1/partial_domain.py (its spec count
# 189 -> 191). Nothing this script reads uses these two files (not select_pilot.py, harness/, tools/sign_cover.py or
# physverify/), so the pin 0974ca76 still means what it says.
PINNED_EXCLUDE = (":(exclude)benchmark/differential/fix1/PARTIAL_DOMAIN.md",
                  ":(exclude)benchmark/differential/fix1/partial_domain.json")
SEED = "P2 arm S pilot, 2026-12-14"
PER_STRATUM = 2
MIN_TARGETS = 3

# stratum -> the checks whose whole-statement verdicts it holds (rows of docs/lean-certificates.md)
STRATA = {
    "positivity": ("positivity",),
    "conservation": ("conservation",),
    "consistency": ("consistency",),
    "tvd_harten": ("tvd_harten",),
    "refutation": ("tv_increase", "max_principle_violation", "monotonicity", "entropy_stability"),
}
PILOT_STRATA = tuple(STRATA)
LMP = "lmp_claim"                       # sign_cover's local maximum principle claim theorems (not a docs row)
# whole-statement checks outside the population, with the reason (PREREG-S.md section 3)
EXCLUDED_CHECKS = {
    "monotone_class": "class spec; statement needs PhysVerify.Harten (not in the writer's input set)",
    "steady_nonentropy_step": "statement holds the check's witness point (uL, uR), not derivable from the spec",
    "steady_nonentropy_step_semidiscrete": "statement holds the check's witness point (uL, uR), not derivable from "
                                           "the spec",
}
DEEP_KINDS = ("variational", "kernels")   # store record kinds stated in the Expr deep embedding (G1-enc's layer)
LEAN = "proven (Lean)"
LEAN_CELLS = "proven (Lean, per cell"


def sha256_file(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()


def rank(unit_id: str) -> str:
    return hashlib.sha256(f"{SEED}\n{unit_id}".encode()).hexdigest()


def check_inputs() -> None:
    if sha256_file(ROOT / STORE) != STORE_SHA256:
        sys.exit(f"refused: {STORE} is not the pinned store (sha256)")
    if sha256_file(ROOT / KEY_10II) != KEY_10II_SHA256:
        sys.exit(f"refused: {KEY_10II} is not arm 10.ii's registered key (sha256)")
    has_pin = subprocess.run(["git", "-C", str(ROOT), "cat-file", "-e", f"{PIN}^{{commit}}"],
                             capture_output=True).returncode == 0
    if has_pin:
        diff = subprocess.run(["git", "-C", str(ROOT), "diff", "--quiet", PIN, "--", *PINNED_PATHS, *PINNED_EXCLUDE])
        if diff.returncode != 0:
            sys.exit(f"refused: an input path differs from the pin {PIN[:8]} ({' '.join(PINNED_PATHS)})")


def _load(name: str, path: Path):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


_BUILD_V2 = None


def staged_spec(spec: dict) -> bytes:
    """The spec file the writer gets (`common/specs/<tag>.json`): as `build_10ii.spec_file` writes it."""
    global _BUILD_V2
    if _BUILD_V2 is None:
        _BUILD_V2 = _load("build_v2_ro", ROOT / "research" / "next-paper" / "g1enc-referee" / "build_v2.py")
    spec = {k: v for k, v in spec.items() if k != "name"}
    return _BUILD_V2.redact_spec(json.dumps(spec, ensure_ascii=False).encode())


# statement kind -> the conclusion the task line names (PREREG-S.md section 3 table, section 5 `units.md`)
CONCLUSION = {"positivity": "Scheme.NonnegComb", "conservation": "Scheme.Conserves", "consistency": "an identity",
              "tvd_harten": "Scheme.TVD", LMP: "Scheme.LocalMaxPrinciple", "tv_increase": "Scheme.TVD",
              "max_principle_violation": "Scheme.LocalMaxPrinciple", "entropy_stability": "an inequality 0 ≤ Q"}


def conclusion(stratum: str, check: str, spec: dict) -> str:
    if stratum != "refutation":
        return CONCLUSION[stratum]
    if check != "monotonicity":
        return CONCLUSION[check]
    from physverify import schemes
    from physverify.expr import variables
    from physverify.schemes import checks
    e = checks.update(schemes.exact_numbers(spec))         # the test lean_cert.refutation_obligations uses
    return "Scheme.MonotoneVec" if checks.stencil_of(variables(e)) != checks.STENCIL else "Scheme.MonotoneOn3"


def input_sha256(u: dict, spec: dict) -> str:
    """sha256 of the writer's input for a unit: staged spec bytes, a newline, the task line without tag and path."""
    line = " | ".join([" ".join(sorted(u["claims"])), "holds" if u["status"] == "VERIFIED" else "fails",
                       u["stratum"], conclusion(u["stratum"], u["check"], spec)])
    return hashlib.sha256(staged_spec(spec) + b"\n" + line.encode()).hexdigest()


def theorem_names(rec: dict, check: str) -> list[str]:
    """The store's theorems behind one check result: the statement(s) and `_sqrt` side theorems (as build_10ii)."""
    if check in STRATA["refutation"]:
        pat = rf"s\d+_{check}_ref(_sqrt)?"
    elif check == "tvd_harten":
        pat = r"s\d+_tvd_harten(_sqrt)?"
    else:
        pat = rf"s\d+_{check}_\d+(_sqrt)?"
    return [n for n, _ in rec["theorems"] if re.fullmatch(pat, n)]


def lam_divides(spec: dict) -> bool:
    """True if the scalar update H divides by an expression in lam (as research/next-paper/grades.lam_divides)."""
    from physverify import schemes
    from physverify.expr import variables
    from physverify.schemes import checks
    todo = [checks.update(schemes.exact_numbers(spec))]
    while todo:
        e = todo.pop()
        if (e.kind == "div" and "lam" in variables(e.args[1])) or (e.kind == "powi" and e.q < 0
                                                                     and "lam" in variables(e.args[0])):
            return True
        todo.extend(e.args)
    return False


def targets_10ii() -> dict:
    """{(store uid, stratum): 10.ii tag} for the 9 scored targets; the 2 unscored nu0-pole units separately."""
    key = json.loads((ROOT / KEY_10II).read_text())
    scored, pole = {}, {}
    for tag, u in key["units"].items():
        if u["role"] not in ("standing", "paired"):
            continue
        stratum = LMP if u["role"] == "paired" else ("positivity" if u["claim"] == "positive_under_cfl"
                                                      else "tvd_harten")
        (scored if u["scored"] else pole)[(u["uid"], stratum)] = tag
    return {"scored": scored, "pole": pole}


def population() -> tuple[list[dict], dict]:
    from physverify.schemes import systems
    sc = _load("sign_cover_ro", ROOT / "tools" / "sign_cover.py")
    st = json.loads((ROOT / STORE).read_text())
    by_check = {c: s for s, cs in STRATA.items() for c in cs}
    raw, excluded = {}, {}
    for uid, rec in sorted(st["specs"].items()):
        for v in rec.get("claims", []):
            g, lc = v.get("guarantee", ""), v.get("lean_check")
            if not g.startswith("proven (Lean"):
                continue
            what = f"{uid} :: {v['claim']} :: {v['verdict']}"
            if rec.get("kind") in DEEP_KINDS:
                excluded.setdefault(f"{rec['kind']} spec (deep embedding, not the scheme statement layer)",
                                    []).append(what)
                continue
            if g.startswith(LEAN_CELLS):
                excluded.setdefault("per-cell label (statement is a cell fact of the check's decomposition)",
                                    []).append(what)
                continue
            if lc in EXCLUDED_CHECKS:
                excluded.setdefault(EXCLUDED_CHECKS[lc], []).append(what)
                continue
            if lc not in by_check:
                sys.exit(f"refused: whole-statement verdict of an unknown check: {what} ({lc})")
            # one unit per (spec unit, deciding check, verdict): claims decided by the same theorem share it
            u = raw.setdefault((uid, lc, v["verdict"]), {
                "uid": uid, "check": lc, "status": v["verdict"], "stratum": by_check[lc], "claims": [],
                "theorems": theorem_names(rec, lc)})
            u["claims"].append(v["claim"])
            u["shas"] = tuple(h for n, h in rec["theorems"] if n in u["theorems"])
            u["main_shas"] = tuple(h for n, h in rec["theorems"] if n in u["theorems"] and not n.endswith("_sqrt"))
    raw = list(raw.values())
    specs = sc.unit_specs({u["uid"] for u in raw})
    missing = sorted({u["uid"] for u in raw} - set(specs))
    if missing:
        sys.exit(f"refused: no spec for {missing}")
    units, seen = [], {}
    for u in raw:
        if systems.is_system(specs[u["uid"]]):
            excluded.setdefault("system spec (the writer's input set covers scalar specs only)", []).append(
                f"{u['uid']} :: {u['check']} :: {u['status']}")
            continue
        if not u["shas"]:
            sys.exit(f"refused: no theorems for {u['uid']} {u['check']}")
        key = input_sha256(u, specs[u["uid"]])
        if key in seen:                                 # same writer input: a copy (claims are part of the key)
            k = seen[key]
            if k["shas"] != u["shas"]:
                sys.exit(f"refused: same writer input, different store statements: {k['uid']} / {u['uid']}")
            k["copies"].append(u["uid"])
            continue
        u = {**u, "copies": [], "lam_pole": lam_divides(specs[u["uid"]]), "input": key,
             "cluster_key": ("store",) + u["shas"]}
        seen[key] = u
        units.append(u)
    # sign_cover's local maximum principle claim theorems: accepted for the current text
    ct = sc.claim_theorems(st)["local_max_principle_under_cfl"]
    for uid, e in sorted(ct.items()):
        if e["status"] != "accepted":
            excluded.setdefault(f"lmp claim theorem {e['status']}", []).append(uid)
            continue
        spec = specs.get(uid) or sc.unit_specs({uid})[uid]
        u = {"uid": uid, "check": "tvd_harten", "status": "VERIFIED", "stratum": LMP,
             "claims": ["local_max_principle_under_cfl"], "theorems": [e["name"]], "shas": (), "copies": [],
             "lam_pole": lam_divides(spec), "cluster_key": (LMP, uid)}   # an lmp_claim unit is its own cluster
        u["input"] = input_sha256(u, spec)
        if u["input"] in seen:
            sys.exit(f"refused: an lmp_claim unit has the writer input of another unit: {uid}")
        seen[u["input"]] = u
        units.append(u)
    t = targets_10ii()
    for u in units:
        ids = [u["uid"], *u["copies"]]
        u["id"] = f"{u['uid']} :: {u['stratum']} :: {u['check']} :: {u['status']}"
        u["rank"] = rank(u["id"])
        u["target"] = next((t["scored"][(i, u["stratum"])] for i in ids if (i, u["stratum"]) in t["scored"]
                            and u["status"] == "VERIFIED"), "")
        u["pole_10ii"] = next((t["pole"][(i, u["stratum"])] for i in ids if (i, u["stratum"]) in t["pole"]
                               and u["status"] == "VERIFIED"), "")
    found = {u["target"] for u in units if u["target"]}
    want = set(t["scored"].values())
    if found != want:
        sys.exit(f"refused: 10.ii targets not all in the population: missing {sorted(want - found)}")
    return units, excluded


def pilot(units: list[dict]) -> list[dict]:
    picks: dict[str, list[dict]] = {s: [] for s in PILOT_STRATA}
    order = sorted((u for u in units if u["stratum"] in PILOT_STRATA), key=lambda u: u["rank"])
    n = 0
    for u in order:                                     # (1) 10.ii targets first, in rank order
        if n >= MIN_TARGETS:
            break
        if u["target"] and len(picks[u["stratum"]]) < PER_STRATUM:
            picks[u["stratum"]].append(u)
            n += 1
    for s in PILOT_STRATA:                              # (2) fill each stratum in rank order
        for u in (u for u in order if u["stratum"] == s):
            if len(picks[s]) >= PER_STRATUM:
                break
            if u not in picks[s]:
                picks[s].append(u)
    if n < MIN_TARGETS or any(len(v) < PER_STRATUM for v in picks.values()):
        sys.exit("refused: the pilot rule cannot be met (see OPEN.md)")
    return [u for s in PILOT_STRATA for u in sorted(picks[s], key=lambda u: u["rank"])]


def assign_clusters(units: list[dict]) -> None:
    """Cluster ids (PREREG-S.md section 11, draft revision 3): units whose store statement at the pin has the same sha
    (revision 1's fold: the tuple of the unit's theorem shas) are one cluster; each lmp_claim unit is its own. Ids
    `cl01`, `cl02`, ... in order of first appearance in `units` (the order of population.txt). Refuses if the clusters
    would differ when only the main theorems (no `_sqrt` side theorem) are hashed, or if a cluster spans two strata or
    two verdicts."""
    ids: dict[tuple, str] = {}
    by_main: dict[tuple, str] = {}
    for u in units:
        cid = ids.setdefault(u["cluster_key"], f"cl{len(ids) + 1:02d}")
        u["cluster"] = cid
        if u["stratum"] != LMP:
            if by_main.setdefault(u["main_shas"], cid) != cid:
                sys.exit(f"refused: the cluster of {u['id']} depends on its _sqrt side theorem")
    for cid in ids.values():
        members = [u for u in units if u["cluster"] == cid]
        if len({(u["stratum"], u["status"]) for u in members}) != 1:
            sys.exit(f"refused: cluster {cid} spans two strata or verdicts")
    if len(set(by_main.values())) != len(by_main):
        sys.exit("refused: two clusters share their main theorem shas")


def stratum_rank(units: list[dict], u: dict) -> int:
    return sorted(x["rank"] for x in units if x["stratum"] == u["stratum"]).index(u["rank"]) + 1


def main() -> int:
    check_inputs()
    units, excluded = population()
    units.sort(key=lambda u: (list(STRATA).index(u["stratum"]) if u["stratum"] in STRATA else len(STRATA), u["rank"]))
    assign_clusters(units)
    head = (f"# arm S statement units at {PIN[:8]} ({STORE}); written by select_pilot.py, do not edit\n"
            "# columns: unit id | stratum | rank in stratum | sha256 rank key | is_10ii_target (tag) | "
            "lam_pole | 10ii nu0-pole (tag) | claims | theorems | copies (same writer input) | writer input sha256 | "
            "cluster (same store statement sha)\n")
    rows = [" | ".join([u["id"], u["stratum"], str(stratum_rank(units, u)), u["rank"], u["target"] or "no",
                        "yes" if u["lam_pole"] else "no", u["pole_10ii"] or "no", " ".join(u["claims"]),
                        " ".join(u["theorems"]),
                        " ; ".join(u["copies"]) or "-", u["input"], u["cluster"]]) for u in units]
    (HERE / "population.txt").write_text(head + "\n".join(rows) + "\n")
    p = pilot(units)
    head = (f"# arm S pilot units at {PIN[:8]}; seed {SEED!r}; written by select_pilot.py, do not edit\n"
            "# columns: unit id | stratum | rank in stratum | sha256 rank key | is_10ii_target (tag) | lam_pole\n")
    rows = [" | ".join([u["id"], u["stratum"], str(stratum_rank(units, u)), u["rank"], u["target"] or "no",
                        "yes" if u["lam_pole"] else "no"]) for u in p]
    (HERE / "pilot-units.txt").write_text(head + "\n".join(rows) + "\n")
    if "--counts" in sys.argv:
        from collections import Counter
        print("population per stratum (status):")
        for s in [*STRATA, LMP]:
            us = [u for u in units if u["stratum"] == s]
            c = Counter(u["status"] for u in us)
            print(f"  {s}: {len(us)} ({', '.join(f'{k} {v}' for k, v in sorted(c.items()))}); "
                  f"lam_pole {sum(u['lam_pole'] for u in us)}; 10.ii targets {sum(bool(u['target']) for u in us)}; "
                  f"10.ii nu0-pole {sum(bool(u['pole_10ii']) for u in us)}; copies folded {sum(len(u['copies']) for u in us)}")
        if "refutation" in STRATA:
            c = Counter(u["check"] for u in units if u["stratum"] == "refutation")
            print("  refutation by check:", dict(sorted(c.items())))
        print(f"total units: {len(units)}")
        print("excluded (claim verdicts, before folding copies):")
        for why, xs in sorted(excluded.items()):
            print(f"  {len(xs)}: {why}")
        print(f"pilot: {len(p)} units, 10.ii targets {sum(bool(u['target']) for u in p)}, "
              f"lam_pole {sum(u['lam_pole'] for u in p)}")

        def ncl(us):
            return len({u["cluster"] for u in us})
        print(f"clusters: {ncl(units)}")
        for s in [*STRATA, LMP]:
            us = [u for u in units if u["stratum"] == s]
            print(f"  {s}: {ncl(us)} clusters of {len(us)} units "
                  f"(VERIFIED {ncl([u for u in us if u['status'] == 'VERIFIED'])}, "
                  f"REFUTED {ncl([u for u in us if u['status'] == 'REFUTED'])})")
        sizes = Counter(u["cluster"] for u in units)
        print("  cluster sizes (size: clusters):", dict(sorted(Counter(sizes.values()).items())))
        print(f"  pilot: {len(p)} units in {ncl(p)} clusters; the {len(units) - len(p)} other units in "
              f"{ncl([u for u in units if u not in p])} clusters")
        tg = [u for u in units if u["target"]]
        print(f"  10.ii scored targets: {len(tg)} units in {ncl(tg)} clusters")
        print("  clusters with more than one unit:")
        for cid, n in sorted(sizes.items()):
            if n > 1:
                print(f"    {cid} ({n}): " + " ; ".join(f"{u['id']}" + (f" [{u['target']}]" if u["target"] else "")
                                                   for u in units if u["cluster"] == cid))
    return 0


if __name__ == "__main__":
    sys.exit(main())
