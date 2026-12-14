"""Count the referees' answers on arm 10.ii against key.json. Counts only: no bar, no rate (PREREG-10ii.md section 5).

Usage:
  uv run python research/next-paper/g1enc-referee/arm-10ii/score_10ii.py --reviews DIR [--second DIR2]
                                                                          [--located A.json B.json] [--json out.json]

DIR holds one referee's reviews, named b10p.json (bundle P) and b10f.json (bundle F), each that run's review.json;
--second the other referee's. The reading of each review and every definition is score.py's (G1-enc, PREREG.md
section 4): from a review only units[].tag and units[].verdict are read; a unit absent from a review, or a verdict
outside match / mismatch / unclear, is "missing"; a missing bundle is reported and left out.

Printed per referee (k, f and the rest are counts out of the number given, never a percentage):
  paired, in P    k_p of 2 pre-fix statements answered `mismatch` (a catch), unclear and missing listed beside it
  paired, in F    of 2 fixed statements, how many answered `mismatch` (a wrong flag)
  standing        of the T_s standing targets, how many answered `mismatch`, in P and in F separately (the same
                  statements: two looks per referee), and how many units were caught in both
  targets in P    k of T (paired pre-fix + standing): the arm's catch count
  decoys          f of U answered `mismatch`, in P and in F separately, and by claim kind (descriptive)
  divides by lam  the targets whose update divides by lam (nu = 0 is the continuous extension there), apart
--located: the two team readers' files for the catches of the --reviews referee in either bundle, as score.py reads
them ({"bundle", "tag", "located", "reason"} per catch); l (both readers) and l' (either reader) are printed.
Agreement between the two referees (--second): raw agreement and Cohen's kappa on mismatch vs the rest, over the
2 x 25 (bundle, unit) rows, printed only when both referees have both bundles; descriptive.
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import build_10ii as B  # noqa: E402

score = B._load("g1enc_score", B.G1 / "score.py")


def counts(rows: list[dict], got: dict) -> dict:
    """score.tally over the rows: n (rows of reviewed bundles) and how many of each verdict."""
    return score.tally(rows, got)


def summary(key: dict, got: dict) -> dict:
    rows = key["rows"]
    units = key["units"]
    sel = lambda **kw: [r for r in rows if all((units[r["tag"]].get(k) if k in ("role", "claim", "divides_by_lam")
                                                 else r[k]) == v for k, v in kw.items())]
    out = {"reviews": {b: ("no review" if got.get(b) is None else f"{len(got[b])} units") for b in B.BUNDLE_IDS}}
    out["paired_P"] = counts(sel(bundle=B.P_ID, role="paired"), got)
    out["paired_F"] = counts(sel(bundle=B.F_ID, role="paired"), got)
    out["standing_P"] = counts(sel(bundle=B.P_ID, role="standing"), got)
    out["standing_F"] = counts(sel(bundle=B.F_ID, role="standing"), got)
    both = [t for t, u in units.items() if u["role"] == "standing"
            and all(got.get(b) is not None and got[b].get(t) == "mismatch" for b in B.BUNDLE_IDS)]
    out["standing_caught_in_both"] = {"n": sum(1 for u in units.values() if u["role"] == "standing"),
                                      "both": len(both), "tags": both}
    out["targets_P"] = counts([r for r in rows if r["bundle"] == B.P_ID and r["expected"] == "mismatch"], got)
    out["decoys_P"] = counts(sel(bundle=B.P_ID, role="decoy"), got)
    out["decoys_F"] = counts(sel(bundle=B.F_ID, role="decoy"), got)
    out["decoys_by_kind"] = {}
    for kind in sorted({u["claim"] for u in units.values() if u["role"] == "decoy"}):
        out["decoys_by_kind"][kind] = {b: counts(sel(bundle=b, role="decoy", claim=kind), got) for b in B.BUNDLE_IDS}
    out["targets_divides_by_lam_P"] = counts(
        [r for r in sel(bundle=B.P_ID, divides_by_lam=True) if r["expected"] == "mismatch"], got)
    out["by_error_P"] = {}
    for err in sorted({u["error"] for u in units.values() if u["error"]}):
        out["by_error_P"][err] = counts([r for r in rows if r["bundle"] == B.P_ID and r["operator"] == err], got)
    out["flags"] = {b: sorted(t for t, v in (got.get(b) or {}).items() if v == "mismatch") for b in B.BUNDLE_IDS}
    return out


def line(name: str, c: dict, what: str) -> str:
    return (f"{name:34s} {what} {c['mismatch']} of {c['n']}   (unclear {c['unclear']}, match {c['match']}, "
            f"missing {c['missing']})")


def report(s: dict, who: str) -> list[str]:
    L = [f"referee {who}: reviews " + ", ".join(f"{b} {v}" for b, v in s["reviews"].items())]
    L.append(line("targets in P (paired + standing)", s["targets_P"], "caught"))
    L.append(line("  paired, pre-fix text (P)", s["paired_P"], "caught"))
    L.append(line("  standing, in P", s["standing_P"], "caught"))
    L.append(line("paired, fixed text (F)", s["paired_F"], "flagged"))
    L.append(line("standing, in F (same text as P)", s["standing_F"], "caught"))
    sb = s["standing_caught_in_both"]
    L.append(f"{'standing caught in both P and F':34s} {sb['both']} of {sb['n']}")
    L.append(line("decoys in P", s["decoys_P"], "flagged"))
    L.append(line("decoys in F", s["decoys_F"], "flagged"))
    L.append("descriptive only:")
    for err, c in s["by_error_P"].items():
        L.append(line(f"  target error {err}, in P", c, "caught"))
    L.append(line("  targets dividing by lam, in P", s["targets_divides_by_lam_P"], "caught"))
    for kind, d in s["decoys_by_kind"].items():
        L.append(f"  decoys {kind}: " + ", ".join(f"{b} {d[b]['mismatch']} of {d[b]['n']} flagged" for b in d))
    for b, ts in s["flags"].items():
        L.append(f"  units answered mismatch in {b}: {', '.join(ts) or 'none'}")
    return L


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--key", type=Path, default=HERE / "key.json")
    ap.add_argument("--reviews", type=Path, required=True)
    ap.add_argument("--second", type=Path)
    ap.add_argument("--located", type=Path, nargs=2, metavar=("A.json", "B.json"))
    ap.add_argument("--json", type=Path)
    a = ap.parse_args(argv)
    key = json.loads(a.key.read_text())
    bundles = key["design"]["bundles"]
    got = score.load_reviews(a.reviews, bundles)
    out = {"reviews": summary(key, got)}
    L = ["arm 10.ii: counts only; this arm makes no rate claim (PREREG-10ii.md section 5)", ""]
    L += report(out["reviews"], a.reviews.name)
    if a.located:
        loc = score.located(score.load_located(a.located[0]), score.load_located(a.located[1]),
                            score.catches(key, got))
        out["located"] = loc
        L.append(f"located (two readers): {loc['catches']} catches, {loc['both']} located by both readers, "
                 f"{loc['either']} by either")
        L += [f"  disagreement: {x['bundle']} {x['tag']}: A {x['A']}, B {x['B']}" for x in loc["disagreements"]]
        L += [f"  not read by reader {x['reader']} (counted as no): {x['bundle']} {x['tag']}" for x in loc["not_read"]]
    if a.second:
        second = score.load_reviews(a.second, bundles)
        out["second"] = summary(key, second)
        L += [""] + report(out["second"], a.second.name)
        if all(got.get(b) is not None and second.get(b) is not None for b in bundles):
            k = score.kappa(got, second, key["rows"], lambda v: v == "mismatch")
            out["agreement"] = k
            L.append("")
            L.append(f"agreement, mismatch vs the rest, n = {k['n']}: raw {k['observed_agreement']:.3f}, kappa "
                     + ("undefined (one category only)" if k["kappa"] is None else f"{k['kappa']:.3f}")
                     + " (descriptive)")
        else:
            L.append("\nagreement: not printed (a bundle is missing for one referee)")
    sys.stdout.write("\n".join(L) + "\n")
    if a.json:
        a.json.write_text(json.dumps(out, indent=1) + "\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())
