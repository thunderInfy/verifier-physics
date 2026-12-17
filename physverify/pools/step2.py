"""Step 2 of the refuted pool (milestone M5): the frozen operators and dedup rule of refuted.py, run on linear
advection, and the coarse reading of the count.

Pre-registered in research/next-paper/brief-reading/DECISION.md, section "Step 2: linear advection": this module
imports refuted.py and never changes it. The operators, `mutate`, `judge`, `dedup_key` and the predictions
(`expected_refutes`) are refuted.py's as frozen; what is new here is
  - `coarse_key`, the second reading of "the same base" that the gate must also pass;
  - the advection rows (read by glob from schemes/) and the generator of benchmark/pools/refuted-advection.json,
    whose union with the committed Burgers pool is counted under both readings.

Untrusted (services): nothing here decides a verdict; a base's verdict is schemes.check's, copied by refuted.judge."""
from __future__ import annotations

import hashlib
import json
from pathlib import Path

from physverify import schemes
from physverify.pools import refuted as R
from physverify.schemes import claims as C

NONCONSERVATIVE = "non-conservative update"
UNPARSED = "residual unparsed "          # refuted.failing_class: "residual " + refuted.residual_class's "unparsed <text>"

SCHEMES = "schemes"
CORRECT_GLOB = "advection-*.json"       # the correct advection schemes (no broken-* file matches it)
BROKEN_GLOB = "broken-advection-*.json"  # the existing advection pool
OUT = "benchmark/pools/refuted-advection.json"
SUBSET = ("advection-upwind/swap_lr", "advection-lax-wendroff/add_constant")   # what the test reruns


# ---------------------------------------------------------------- the coarse reading

def coarse_key(base: dict) -> str:
    """The coarse reading of when two refuted bases are one base. It is the frozen `refuted.dedup_key` (same claim,
    same exact checker path, same failing-condition class for each check on the path), with one change: on the claim
    `conservative`, a conservation check whose telescoping residual the rule could not bring to a normal form (the
    class refuted.py records as "residual unparsed <the residual's text>") has the single class "non-conservative
    update". Under the frozen key every such residual is its own class, since its text differs from mutant to mutant;
    under this one they are all one way to fail: the update does not telescope. Residuals the rule did parse keep
    their class. Nothing else changes, and no float enters the key.

    base: a pool record with its `dedup_key` (as written by refuted.judge)."""
    key = base["dedup_key"]
    claim, path, classes = key.split(" | ", 2)
    if claim != "conservative":
        return key
    checks, parts = path.split(" + "), classes.split("; ")
    if len(checks) != len(parts):
        raise ValueError(f"cannot pair the checks and classes of {key!r}")
    parts = [NONCONSERVATIVE if c.split(" ")[0] == "conservation" and p.startswith(UNPARSED) else p
             for c, p in zip(checks, parts)]
    return f"{claim} | {path} | {'; '.join(parts)}"


def readings(bases: list) -> dict:
    """The distinct keys of bases under both readings: {"frozen": [...], "coarse": [...]}, each sorted."""
    return {"frozen": sorted({b["dedup_key"] for b in bases}), "coarse": sorted({coarse_key(b) for b in bases})}


def burgers_bases(doc: dict) -> list:
    """Every exact base of a committed Burgers pool document: its mutants' and its existing pool's."""
    return doc["bases"] + doc["existing_pool"]["bases"]


# ---------------------------------------------------------------- the advection rows and the generator

def _rows(root: Path, pattern: str) -> dict:
    """{file stem: row} for schemes/<pattern>, sorted by file name, each read as schemes.load reads it."""
    return {p.stem: schemes.load(p) for p in sorted((root / SCHEMES).glob(pattern))}


def correct_rows(root: Path) -> dict:
    return {s: r for s, r in _rows(root, CORRECT_GLOB).items() if not s.startswith("broken-")}


def mutants(rows: dict) -> tuple[list, list]:
    """refuted.mutants's loop over these rows (it reads refuted.CORRECT, the Burgers list, so it is not called):
    every (scheme, operator) of rows x OPERATORS in that order, one mutant per `mutant_key` unless a later one names
    a claim the earlier one does not."""
    made, skipped, seen = [], [], {}
    for slug, row in rows.items():
        for op in R.OPERATORS:
            mid = f"{slug}/{op.name}"
            try:
                m = R.mutate(row, op)
            except R.Skip as ex:
                skipped.append((mid, slug, op.name, str(ex)))
                continue
            key = R.mutant_key(m)
            first = seen.get(key)
            if first and set(m["named_claims"]) <= set(first[3]["named_claims"]):
                skipped.append((mid, slug, op.name, f"same mutant as {first[0]}"))
                continue
            seen.setdefault(key, (mid, slug, op, m))
            made.append((mid, slug, op, m))
    return made, skipped


def _sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def build(root: Path, only: tuple = ()) -> dict:
    """The advection pool document. only: restrict the mutants to these ids and skip the existing pool (the test's
    subset)."""
    rows = correct_rows(root)
    broken = _rows(root, BROKEN_GLOB)
    made, skipped = mutants(rows)
    if only:
        made = [m for m in made if m[0] in only]
    checked = [R.judge(mid, slug, op.name, m) for mid, slug, op, m in made]
    existing = [] if only else [R.judge(f"scheme/{s}", s, "none (hand-written)", r) for s, r in broken.items()]
    for r in checked + existing:
        for b in r["bases"]:
            b["coarse_key"] = coarse_key(b)
    bases = sorted((b for r in checked for b in r["bases"]), key=lambda b: b["id"])
    old = sorted((b for r in existing for b in r["bases"]), key=lambda b: b["id"])

    by_op = {op.name: {"made": 0, "skipped": 0, C.MALFORMED: 0, C.INCONSISTENT: 0, "exact bases": 0}
             for op in R.OPERATORS}
    for mid, slug, op, reason in skipped:
        by_op[op]["skipped"] += 1
    for r in checked:
        by_op[r["operator"]]["made"] += 1
        by_op[r["operator"]]["exact bases"] += len(r["bases"])
        for v in (C.MALFORMED, C.INCONSISTENT):
            by_op[r["operator"]][v] += any(x == v for x in r["verdicts"].values())
    reasons: dict = {}
    for mid, slug, op, reason in skipped:
        reasons.setdefault("same mutant as an earlier one" if reason.startswith("same mutant as") else reason,
                           []).append(mid)
    ops = {op.name: op for op in R.OPERATORS}
    rows_of = {mid: m for mid, slug, op, m in made}
    missed, unexpected = [], []
    for r in checked:
        miss, extra = R._expected(ops[r["operator"]], rows_of[r["id"]], r["verdicts"])
        missed += [f"{r['id']}: {c} ({r['verdicts'].get(c)})" for c in miss]
        unexpected += [f"{r['id']}: {c}" for c in extra]

    burgers_path = root / R.OUT
    burgers = readings(burgers_bases(json.loads(burgers_path.read_bytes())))
    new, olds, adv = readings(bases), readings(old), readings(bases + old)
    union = {k: sorted(set(burgers[k]) | set(adv[k])) for k in ("frozen", "coarse")}
    collapsed = {k: sorted(set(adv[k]) & set(burgers[k])) for k in ("frozen", "coarse")}
    met = all(len(union[k]) >= R.GATE for k in union)
    gate = "MET" if met else "NOT MET"
    inconsistent = [r["id"] for r in checked + existing if any(v == C.INCONSISTENT for v in r["verdicts"].values())]
    summary = {
        "mutants attempted": len(rows) * len(R.OPERATORS),
        "mutants made (checked)": len(checked),
        "mutants skipped": len(skipped),
        "skipped by reason": {k: sorted(v) for k, v in sorted(reasons.items())},
        "mutants with a MALFORMED claim": sum(any(v == C.MALFORMED for v in r["verdicts"].values()) for r in checked),
        "mutants with an INCONSISTENT claim": sum(any(v == C.INCONSISTENT for v in r["verdicts"].values())
                                                  for r in checked),
        "inputs with an INCONSISTENT claim": inconsistent,
        "by operator": by_op,
        "exact bases (before dedup)": len(bases),
        "exact bases (distinct, frozen)": len(new["frozen"]),
        "exact bases (distinct, coarse)": len(new["coarse"]),
        "float-only refutations": len([f for r in checked for f in r["float_only"]]),
        "existing pool: inputs": len(existing),
        "existing pool: exact bases (before dedup)": len(old),
        "existing pool: exact bases (distinct, frozen)": len(olds["frozen"]),
        "existing pool: exact bases (distinct, coarse)": len(olds["coarse"]),
        "advection: exact bases (distinct, frozen)": len(adv["frozen"]),
        "advection: exact bases (distinct, coarse)": len(adv["coarse"]),
        "burgers: exact bases (distinct, frozen)": len(burgers["frozen"]),
        "burgers: exact bases (distinct, coarse)": len(burgers["coarse"]),
        "advection keys equal to a Burgers key (frozen)": len(collapsed["frozen"]),
        "advection keys equal to a Burgers key (coarse)": len(collapsed["coarse"]),
        "union: exact bases (distinct, frozen)": len(union["frozen"]),
        "union: exact bases (distinct, coarse)": len(union["coarse"]),
        "expected but not refuted": missed,
        "refuted but not expected": unexpected,
    }
    lines = [f"mutants: {len(checked)} made, {len(skipped)} skipped, of {summary['mutants attempted']} "
             "(scheme, operator) pairs",
             f"MALFORMED: {summary['mutants with a MALFORMED claim']} mutants; INCONSISTENT: "
             f"{summary['mutants with an INCONSISTENT claim']} mutants",
             f"exact bases from mutants: {len(bases)} before dedup, {len(new['frozen'])} distinct "
             f"({len(new['coarse'])} coarse)",
             f"float-only refutations (not counted): {summary['float-only refutations']}",
             f"existing pool (broken-advection-* schemes, {len(existing)} inputs): {len(old)} exact bases, "
             f"{len(olds['frozen'])} distinct ({len(olds['coarse'])} coarse)",
             f"advection: {len(adv['frozen'])} distinct exact bases ({len(adv['coarse'])} coarse), of which "
             f"{len(collapsed['frozen'])} ({len(collapsed['coarse'])} coarse) collapse into a Burgers base",
             f"burgers (committed {R.OUT}): {len(burgers['frozen'])} distinct ({len(burgers['coarse'])} coarse)",
             f"union: {len(union['frozen'])} distinct exact bases (frozen reading), {len(union['coarse'])} "
             "(coarse reading)",
             f"gate (>= {R.GATE} distinct exact bases, both readings): {gate}"]
    return {
        "about": ("Step 2 of the refuted pool (milestone M5): the frozen operators and dedup rule of "
                  "physverify/pools/refuted.py run on linear advection (the correct schemes/advection-*.json, the "
                  "existing pool schemes/broken-advection-*.json), generated by `python -m physverify.pools.step2`. "
                  "A base is (input, named claim) with the claim REFUTED, guarantee exact, by "
                  "physverify.schemes.check. The union with the committed Burgers pool is counted under the frozen "
                  "reading (dedup_key) and the coarse reading (coarse_key); the gate needs both. Pre-registered in "
                  "research/next-paper/brief-reading/DECISION.md, section 'Step 2: linear advection'."),
        "inputs": {"schemes": {s: _sha(root / SCHEMES / f"{s}.json") for s in rows},
                   "existing_pool": {s: _sha(root / SCHEMES / f"{s}.json") for s in broken},
                   "burgers_pool": {"path": R.OUT, "sha256": _sha(burgers_path)}},
        "operators": [{"name": op.name, "label": op.label, "precondition": op.precondition,
                       "expected_refutes": list(op.expected_refutes), "expected_mode": op.expected_mode,
                       "source": op.source} for op in R.OPERATORS],
        "dedup_rule": " ".join(R.dedup_key.__doc__.split()),
        "coarse_rule": " ".join(coarse_key.__doc__.split()),
        "summary_lines": lines,
        "summary": summary,
        "mutants": sorted(({k: r[k] for k in ("id", "base_scheme", "operator", "input", "verdicts")} for r in checked),
                          key=lambda r: r["id"]),
        "skipped": [{"id": mid, "reason": reason} for mid, slug, op, reason in sorted(skipped)],
        "bases": bases,
        "float_only": sorted((f for r in checked for f in r["float_only"]), key=lambda f: f["id"]),
        "existing_pool": {"inputs": sorted(({k: r[k] for k in ("id", "input", "verdicts")} for r in existing),
                                           key=lambda r: r["id"]),
                          "bases": old,
                          "float_only": sorted((f for r in existing for f in r["float_only"]), key=lambda f: f["id"])},
        "collapsed_into_burgers": collapsed,
        "union_dedup_keys": union["frozen"],
        "union_coarse_keys": union["coarse"],
    }


def check_subset(root: Path, only: tuple = SUBSET) -> bool:
    """Regenerate the mutants `only` and compare their records with the committed file's, byte for byte."""
    committed = json.loads((root / OUT).read_bytes())
    return R._records(build(root, only), only) == R._records(committed, only)


def main(argv=None) -> int:
    import argparse
    ap = argparse.ArgumentParser(description="run the frozen refuted-pool operators on linear advection")
    ap.add_argument("--root", default=".")
    ap.add_argument("--check", action="store_true", help="regenerate and compare with the committed file, byte "
                    "for byte")
    ap.add_argument("--check-subset", action="store_true", help=f"regenerate only {', '.join(SUBSET)} and compare "
                    "their records with the committed file's")
    a = ap.parse_args(argv)
    root = Path(a.root)
    if a.check_subset:
        same = check_subset(root)
        print("advection pool subset: " + ("matches" if same else f"DIFFERS from {OUT}"))
        return 0 if same else 1
    out = R.dump(build(root))
    if a.check:
        same = (root / OUT).read_bytes() == out
        print("advection pool: " + ("matches" if same else f"DIFFERS from {OUT}"))
        return 0 if same else 1
    (root / OUT).parent.mkdir(parents=True, exist_ok=True)
    (root / OUT).write_bytes(out)
    print("\n".join(json.loads(out)["summary_lines"]))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
