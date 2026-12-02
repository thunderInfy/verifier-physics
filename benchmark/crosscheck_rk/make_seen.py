"""Write benchmark/artifacts/SEEN.jsonl and the seen-matching check (development, not a result).

    uv run python benchmark/crosscheck_rk/make_seen.py      # SEEN.jsonl + seen_report.json

SEEN.jsonl, one line per tableau: name, family (the method it is a copy of), source, normalized Butcher form
(tools/seen_match.normalize: enclosures, canonical stage order) and the sha256 of that form. It lists every
tableau of the cross-check item set except the mutants (the exact originals and the rounded copies of
make_items.py, the Shu-Osher items without the typo ones), plus: SSPRK(5,4) as printed (alpha[5][4] ...269) and as
stored in ssp.py (...268); NodePy's 30-digit canonical Shu-Osher form (beta = a/r, the u0 coefficient 1 - sum of the
row) and its 15-place rounding; Kutta-Merson; and RK4, SSPRK(2,2), SSPRK(3,3) (already in the set).
Gill appears through its rounded copies (its exact entries are irrational and have no exact text).

seen_report.json: (a) false matches, i.e. pairs of copies of genuinely different methods (different families)
that match, among the copies at each digit count (6, 10, 15 places), and over the whole seen list; (b) for each
family and variant, whether its copies at different digit counts (and its exact original) match each other.
Families: one per method; Heun and SSPRK(2,2) are one method, and so are the Butcher and Shu-Osher SSPRK(3,3);
all SSPRK(5,4) printings are one family.
"""

from __future__ import annotations

import json
import sys
from fractions import Fraction
from itertools import combinations
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent.parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(ROOT / "tools"))

import make_items as M                                    # noqa: E402
import seen_match as SM                                   # noqa: E402

OUT = ROOT / "benchmark" / "artifacts" / "SEEN.jsonl"
FAMILY = {"ssprk22_exact": "heun", "ssprk33_exact": "ssprk33", "ssprk33_d12": "ssprk33", "ssprk33_d12w": "ssprk33",
          "ssprk54_stored": "ssprk54", "ssprk54_printed": "ssprk54"}

# NodePy, nodepy/runge_kutta_method.py, loadRKM, RK['SSP54'] (as quoted in tools/ssp54_source_check.py)
NODEPY = {"r": "1.50818004918983792280394238804",
          "a10": "0.590832892341420170957903537198",
          "a21": "0.555629506348767435446866746921",
          "a32": "0.379898148511596956060493398669",
          "a43": "0.821920045606868811779872375082",
          "a51": "0.287389178564962746518285272323",
          "a53": "0.133743627067130938349876555961",
          "a54": "0.340859977185510849934857861978"}
KUTTA_MERSON = {"A": [["0", "0", "0", "0", "0"], ["1/3", "0", "0", "0", "0"], ["1/6", "1/6", "0", "0", "0"],
                      ["1/8", "0", "3/8", "0", "0"], ["1/2", "0", "-3/2", "2", "0"]],
                "b": ["1/6", "0", "0", "2/3", "1/6"]}


def nodepy_butcher(nplaces=None):
    """NodePy's canonical form (alpha_ij = a_ij, beta_ij = a_ij / r, alpha_i0 += 1 - row sum) as enclosures of its
    printed numbers (or of their rounding to nplaces), converted to Butcher form in interval arithmetic."""
    vals = {k: (v if nplaces is None else M.round_places(Fraction(v), nplaces)) for k, v in NODEPY.items()}
    iv = {k: SM.read(v) for k, v in vals.items()}
    nz = {(1, 0): "a10", (2, 1): "a21", (3, 2): "a32", (4, 3): "a43", (5, 1): "a51", (5, 3): "a53", (5, 4): "a54"}
    r = iv["r"]
    inv_r = (1 / r[1], 1 / r[0])                          # r > 0
    al = [[iv[nz[(i, j)]] if (i, j) in nz else SM.ZERO for j in range(i)] for i in range(1, 6)]
    be = [[SM._mul(x, inv_r) for x in row] for row in al]
    for row in al:
        acc = SM.ZERO
        for x in row:
            acc = SM._add(acc, x)
        row[0] = SM._add(row[0], (1 - acc[1], 1 - acc[0]))
    s = 5
    K = [[SM.ZERO] * s for _ in range(s + 1)]
    for i in range(1, s + 1):
        for k in range(i):
            acc = be[i - 1][k]
            for l in range(k + 1, i):
                acc = SM._add(acc, SM._mul(al[i - 1][l], K[l][k]))
            K[i][k] = acc
    A, b = [K[i][:s] for i in range(s)], K[s][:s]
    return SM._text(SM._form(A, b, None)), vals


def entries_list():
    """[(name, family, source, digits, variant, method)] of the seen list."""
    out, seen_ids = [], set()
    for line in (HERE / "items.jsonl").read_text().splitlines():
        it = json.loads(line)
        if it["operator"] not in ("none", "round") or "typo" in it["source"]:
            continue
        name = it["id"].rsplit("/", 1)[0]
        if name in seen_ids:
            continue
        seen_ids.add(name)
        fam = FAMILY.get(it["source"], it["source"])
        out.append((name, fam, f"benchmark/crosscheck_rk/items.jsonl ({it['variant']})", it["digits"], it["variant"],
                    {it["form"]: it["raw"]}))
    out.append(("kutta_merson/exact", "kutta_merson", "Kutta-Merson (exact)", None, "exact",
                {"butcher": KUTTA_MERSON}))
    return out


def main():
    rows = []
    for name, fam, src, d, var, meth in entries_list():
        norm = SM.normalize(meth)
        rows.append({"name": name, "family": fam, "source": src, "digits": d, "variant": var, "normalized": norm,
                     "sha256": SM.digest(norm), "_m": meth})
    for nplaces, label in ((None, "30-digit as printed"), (15, "rounded to 15 places")):
        norm, vals = nodepy_butcher(nplaces)
        rows.append({"name": f"ssprk54/nodepy{'' if nplaces is None else '15'}", "family": "ssprk54",
                     "source": f"NodePy RK['SSP54'] canonical Shu-Osher form, {label}: {vals}", "digits": nplaces,
                     "variant": "nodepy", "normalized": norm, "sha256": SM.digest(norm), "_m": None, "_norm": norm})
    OUT.parent.mkdir(parents=True, exist_ok=True)
    with open(OUT, "w") as fh:
        for r in rows:
            fh.write(json.dumps({k: v for k, v in r.items() if not k.startswith("_")}, sort_keys=True) + "\n")

    def meets(r1, r2):
        if r1["_m"] is not None and r2["_m"] is not None:
            return SM.match(r1["_m"], r2["_m"])
        f1 = {k: r1["normalized"][k] for k in ("s", "A", "b", "c")}
        f2 = {k: r2["normalized"][k] for k in ("s", "A", "b", "c")}
        conv = lambda f: {"s": f["s"], "A": [[tuple(Fraction(x) for x in e) for e in row] for row in f["A"]],   # noqa
                          "b": [tuple(Fraction(x) for x in e) for e in f["b"]],
                          "c": [tuple(Fraction(x) for x in e) for e in f["c"]]}
        return SM._forms_meet(conv(f1), conv(f2))

    rep = {"n_tableaux": len(rows), "false_matches": {}, "copies_match": {}}
    for d in (6, 10, 15):
        group = [r for r in rows if r["digits"] == d]
        fm = [(a["name"], b["name"]) for a, b in combinations(group, 2) if a["family"] != b["family"] and meets(a, b)]
        rep["false_matches"][str(d)] = {"copies": len(group), "pairs_of_different_methods":
                                        sum(a["family"] != b["family"] for a, b in combinations(group, 2)),
                                        "false_matches": fm}
    fm_all = [(a["name"], b["name"]) for a, b in combinations(rows, 2) if a["family"] != b["family"] and meets(a, b)]
    rep["false_matches"]["all"] = {"copies": len(rows), "false_matches": fm_all}
    fams = sorted({r["family"] for r in rows})
    for fam in fams:
        group = [r for r in rows if r["family"] == fam]
        miss = [(a["name"], b["name"]) for a, b in combinations(group, 2) if not meets(a, b)]
        rep["copies_match"][fam] = {"copies": len(group), "pairs": len(group) * (len(group) - 1) // 2,
                                    "non_matching_pairs": miss}
    (HERE / "seen_report.json").write_text(json.dumps(rep, indent=1, sort_keys=True) + "\n")
    print(json.dumps({d: len(v["false_matches"]) for d, v in rep["false_matches"].items()}),
          {f: len(v["non_matching_pairs"]) for f, v in rep["copies_match"].items()})


if __name__ == "__main__":
    main()
