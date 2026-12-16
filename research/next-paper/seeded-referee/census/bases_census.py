"""The census on the actual bases (PREREG.md sections 7 and 8): census.py's counts rerun on the eligible plantable
bases, and the census gate's m_a per confirmatory atom under the final planting rules.

Usage (from the repository root):
  uv run python research/next-paper/seeded-referee/census/bases_census.py           # write BASES.md next to this file
  uv run python research/next-paper/seeded-referee/census/bases_census.py --check   # exit 1 if BASES.md would differ
  ... bases_census.py --labels research/next-paper/seeded-referee/bases/relabel-a1/labels.json \
        --out research/next-paper/seeded-referee/census/BASES-a1.md [--check]
                                                      # PREREG Amendment 1: the census on the relabel (amended harness)

Reads only; no Lean. CENSUS.md and census.py are untouched (census.py's functions are imported, not changed).
The bases are the texts `bases/labels.json` classes "usable" (MATCH, OS-PROVED, LC-PROVED): eligible and not
BINDER-ORDER, the bases that may receive plants (section 7: BINDER-ORDER bases are not in the census on the bases).
Section 1 is census.py's table and arm table (its six atoms O C D H Q N and its own rules) on these bases. Section 2
is the gate: for each atom of the study, the draw clusters with a base that has a site of the atom under the final
rules (`probe/v4/plant4.py` `candidates`, with its rule-bug checks: O and C without the superbee bases; D without
refutation bases; Q-b only where the comparator's os_refute can be stated and, by QB_ROUTE_KINDS, only on claim kind
positive_under_cfl). Whether a site's plant is in the chosen stratum (S2) and not EQUIVALENT needs its label and
truth, decided at the draw (section 8), so these counts are upper bounds on the plantable clusters.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
SR = HERE.parent
ROOT = HERE.parents[3]
sys.dont_write_bytecode = True          # importing the probe and the frozen harness must not write into them
sys.path.insert(0, str(SR / "probe" / "v4"))
import plant4 as Q  # noqa: E402  (imports plant.py, which imports census.py and the frozen harness's parser)

P, CEN = Q.P, Q.CEN
LABELS = SR / "bases" / "labels.json"
OUT = HERE / "BASES.md"
GATE = 10                               # section 8: an atom with m_a >= 10 eligible draw clusters is open
QB_ROUTE_KINDS = ("positive_under_cfl",)  # section 5 / 17
ARMS = (("O", "O", "confirmatory"), ("C", "C", "confirmatory"), ("D", "D (range arm, VERIFIED bases)", "confirmatory"),
        ("D-mono", "D (D-mono c -> c/2 arm)", "confirmatory, part of D"), ("Q-b", "Q-b", "confirmatory"),
        ("N", "N", "confirmatory"), ("Q-a", "Q-a", "anchor, outside the pool"))


def sha(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()


def bases(labels: Path = LABELS) -> list[dict]:
    """One entry per usable text (a writer run and id), with its first unit key's row, cluster and claim kind."""
    lab = json.loads(labels.read_text())
    store = {u["key"]: u for u in json.loads(CEN.STORE_UNITS.read_text())["units"]}
    st = {run: json.loads((ROOT / v["statements"]).read_text()) for run, v in lab["inputs"].items()}
    seen, out = {}, []
    for r in lab["rows"]:
        seen.setdefault((r["run"], r["id"]), []).append(r)
    for (run, wid), rs in seen.items():
        if any(r["class"] != "usable" for r in rs):
            continue
        r = rs[0]
        out.append({"unit_id": r["unit_id"], "key": r["key"], "cluster": r["cluster"], "claims": r["claims"],
                    "verdict": r["verdict"], "spec_file": store[r["key"]]["spec_file"], "text_id": f"{run} {wid}",
                    "base": f"{run} {wid}", "statement": st[run][wid]["statement"]})
    return out


def gate(bs: list[dict]) -> list[dict]:
    refs = Q.refs_all()
    rows = []
    union_d: dict[str, list] = {}
    for arm, name, role in ARMS:
        cand = Q.candidates(bs, arm, refs)
        if arm == "Q-b":
            cand = {b: ps for b, ps in cand.items() if next(x for x in bs if x["base"] == b)["claims"]
                    in QB_ROUTE_KINDS}
        el = [b for b in bs if b["base"] in cand]
        if arm in ("D", "D-mono"):
            for b in el:
                union_d.setdefault(b["base"], []).extend(cand[b["base"]])
        rows.append({"arm": arm, "name": name, "role": role, "bases": len(el),
                     "clusters": sorted({b["cluster"] for b in el}, key=lambda c: int(c[2:])),
                     "spec_files": len({b["spec_file"] for b in el}), "sites": sum(len(cand[b["base"]]) for b in el),
                     "slots": sum(min(P.PER_CLUSTER, len(cand[b["base"]])) for b in el)})
    el = [b for b in bs if b["base"] in union_d]
    rows.insert(4, {"arm": "D all", "name": "D (both arms: m_D)", "role": "confirmatory", "bases": len(el),
                    "clusters": sorted({b["cluster"] for b in el}, key=lambda c: int(c[2:])),
                    "spec_files": len({b["spec_file"] for b in el}),
                    "sites": sum(len(union_d[b["base"]]) for b in el),
                    "slots": sum(min(P.PER_CLUSTER, len(union_d[b["base"]])) for b in el)})
    return rows


def census_rule_clusters(bs: list[dict]) -> dict[str, int]:
    """census.py's own rules, with the superbee bases left out for O and C (the gate's wording, section 8)."""
    out = {}
    for a in CEN.ATOMS:
        el = [b for b in bs if b["sites"][a] and not (a in ("O", "C") and Q.is_superbee(b))]
        out[a] = len({b["cluster"] for b in el})
    return out


def render(labels: Path = LABELS, out: Path = OUT) -> str:
    bs = CEN.census(bases(labels))
    kinds = sorted({b["claims"] for b in bs})
    g = gate(bs)
    cr = census_rule_clusters(bs)
    inputs = [labels] + [ROOT / v["statements"] for v in json.loads(labels.read_text())["inputs"].values()] + [
        CEN.STORE_UNITS, CEN.HARNESS / "leanterm.py", CEN.HARNESS / "structure.py", HERE / "census.py",
        SR / "probe" / "plant.py", SR / "probe" / "v4" / "plant4.py", SR / "harness" / "witness.py"]
    lab_rel = labels.relative_to(ROOT).as_posix()
    if labels == LABELS:
        head = [
            "# Seeded-referee study: the census on the actual bases",
            "",
            "Written by `bases_census.py` (same directory); do not edit. `uv run python research/next-paper/"
            "seeded-referee/census/bases_census.py --check` from the repository root reproduces it byte for byte. "
            "`CENSUS.md` (the census before the base writer run) is unchanged."]
    else:
        head = [
            "# Seeded-referee study: the census on the actual bases, relabelled on the amended harness (PREREG.md "
            "Amendment 1)",
            "",
            "Written by `bases_census.py` (same directory); do not edit. `uv run python research/next-paper/"
            f"seeded-referee/census/bases_census.py --labels {lab_rel} --out {out.relative_to(ROOT).as_posix()} "
            "--check` from the repository root reproduces it byte for byte. `BASES.md` (the census on the first "
            "labelling, `bases/labels.json`) and `CENSUS.md` (the census before the base writer run) are unchanged."]
    lines = head + [
        "",
        "Inputs (sha256):",
        *[f"- `{p.relative_to(ROOT).as_posix()}` {sha(p)}" for p in inputs],
        "",
        f"Bases: the {len(bs)} usable texts of `{lab_rel.removeprefix('research/next-paper/seeded-referee/')}` "
        "(MATCH, OS-PROVED, LC-PROVED), in "
        f"{len({b['cluster'] for b in bs})} draw clusters and {len({b['spec_file'] for b in bs})} spec files. "
        "BINDER-ORDER bases, natural errors and dropped bases are not in it (PREREG.md section 7).",
        "",
        "## 1. census.py's counts on the bases",
        "",
        "census.py's six atoms and rules (its `sites`, `table` and arm table, unchanged): units = texts. Its own "
        "rules, not the study's final planting rules (section 2).",
        "",
        *CEN.table(bs, kinds),
        "",
        "Q and N by arm of their rule:",
        "",
        *CEN.subrules(bs),
        "",
        "## 2. The census gate (PREREG.md sections 8 and 15)",
        "",
        f"m_a = the draw clusters with an eligible site of atom a on the bases, under the final rules (`plant4.candidates`; "
        f"O and C without the superbee bases). An atom with m_a >= {GATE} is open. The slot ceiling is the sum over "
        f"the bases of min(2, sites) (K2): an upper bound on the capacity c_a, which counts only sites whose plant is in "
        "S2 (N and Q-b: a target) and not EQUIVALENT, decided at the draw. Since the quotas are non-binding (q_a = c_a), "
        "an atom under the line is drawn at its capacity and reported with its m_a (section 15).",
        "",
        "| atom | role | bases with a site | m_a (draw clusters) | spec files | sites | slot ceiling (K2) | m_a >= 10 |",
        "|---|---|---:|---:|---:|---:|---:|---|",
    ]
    for r in g:
        lines.append(f"| {r['name']} | {r['role']} | {r['bases']} | {len(r['clusters'])} | {r['spec_files']} | "
                     f"{r['sites']} | {r['slots']} | {'yes' if len(r['clusters']) >= GATE else 'no'} |")
    lines += ["", "Clusters per atom:", ""]
    lines += [f"- {r['name']}: {', '.join(r['clusters']) or '-'}" for r in g]
    lines += ["", "census.py's rules on the same bases, draw clusters per atom (O and C without the superbee bases), for "
              "comparison: " + ", ".join(f"{a} {cr[a]}" for a in CEN.ATOMS) + ". census.py has no Q-b rule (its Q is "
              "the ∃ / ∀-before-implication rule).", "",
              "## 3. Per base: census.py's sites per atom (`.` = not eligible)", ""]
    lines += CEN.unit_rows(bs, "text")
    lines.append("")
    return "\n".join(lines)


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--check", action="store_true", help="exit 1 if the output would differ")
    ap.add_argument("--labels", type=Path, default=LABELS, help="the label table (default: bases/labels.json)")
    ap.add_argument("--out", type=Path, default=OUT, help="the output file (default: BASES.md)")
    a = ap.parse_args(argv)
    labels, out = a.labels.resolve(), a.out.resolve()
    text = render(labels, out)
    if a.check:
        same = out.is_file() and out.read_text(encoding="utf-8") == text
        print("ok" if same else f"differs: {out.relative_to(ROOT)}")
        return 0 if same else 1
    out.write_text(text, encoding="utf-8")
    print(f"wrote {out.relative_to(ROOT)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
