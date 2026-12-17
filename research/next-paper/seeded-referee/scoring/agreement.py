"""Agreement between two scored sets over the same items (PREREG.md section 12): raw agreement, Cohen's kappa and
PABAK on the verdict, flagged vs not and three-way.

    uv run python research/next-paper/seeded-referee/scoring/agreement.py \
        --a <scored.json> [<scored.json> ...] --b <scored.json> [...] [--name-a A] [--name-b B] [--out agreement.json]

Each side is one or more files written by score_items.py (one per bundle); the two sides must cover the same items
under the same key. "Agreement between raters" compares two raters; "Test-retest" (section 12, from the ceiling
pilot) runs the same script on one rater's two runs. The names default to each side's `rater` field.

Tables, on all items, on the targets and on the faithful items:
  - flagged vs not: `mismatch` against everything else (`unclear` and missing count as not flagged, section 11);
  - three-way: `match` / `mismatch` / `unclear`, over the items where neither side is missing (the pairs left out are
    counted).
"""

from __future__ import annotations

import argparse
import json
import sys
from fractions import Fraction
from pathlib import Path

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import score_items as SI  # noqa: E402

FORMAT = "seeded-referee agreement, v1"
BINARY = ("mismatch", "not flagged")
THREE = ("match", "mismatch", "unclear")


class Refused(RuntimeError):
    pass


def load_side(paths: list[Path]) -> tuple[dict, str, str]:
    """({item_id: item record}, key sha256, rater label) over one side's scored files."""
    items: dict[str, dict] = {}
    shas, raters = set(), set()
    for p in paths:
        s = json.loads(p.read_text(encoding="utf-8"))
        if s.get("format") != SI.FORMAT:
            raise Refused(f"{p.name}: not a score_items.py output")
        shas.add(s["key_sha256"])
        raters.add(s["rater"])
        for r in s["items"]:
            if r["item_id"] in items:
                raise Refused(f"{p.name}: item {r['item_id']} is scored twice on one side")
            items[r["item_id"]] = r
    if len(shas) != 1:
        raise Refused("one side's files were scored against different keys")
    return items, shas.pop(), " / ".join(sorted(raters))


def binary(v: str) -> str:
    return "mismatch" if v == "mismatch" else "not flagged"


def kappa_table(pairs: list[tuple[str, str]], cats: tuple[str, ...], names: tuple[str, str]) -> dict:
    """Raw agreement, Cohen's kappa (with section 12's degenerate wording) and PABAK over (a, b) category pairs."""
    n = len(pairs)
    counts = {nm: {c: sum(1 for p in pairs if p[i] == c) for c in cats} for i, nm in enumerate(names)}
    joint = {f"{x}|{y}": sum(1 for p in pairs if p == (x, y)) for x in cats for y in cats}
    out = {"n": n, "categories": list(cats), "counts": counts, "joint": joint}
    if n == 0:
        out.update(raw_agreement=None, kappa=None, pabak=None, kappa_text="no items")
        return out
    po = Fraction(sum(1 for a, b in pairs if a == b), n)
    pe = sum(Fraction(counts[names[0]][c], n) * Fraction(counts[names[1]][c], n) for c in cats)
    k = len(cats)
    pabak = (k * po - 1) / (k - 1)
    reasons = []
    for nm in names:
        used = [c for c in cats if counts[nm][c]]
        if len(used) == 1:
            reasons.append(f"{nm} has no {absent_name(used[0])}")
    if pe == 1:
        kappa, text = None, f"kappa undefined ({'; '.join(reasons)})"
    else:
        kappa = (po - pe) / (1 - pe)
        text = f"kappa {_f(kappa)}" + (f" ({'; '.join(reasons)})" if reasons else "")
    out.update(raw_agreement=_f(po), raw_agreement_exact=str(po), kappa=None if kappa is None else _f(kappa),
               kappa_exact=None if kappa is None else str(kappa), pabak=_f(pabak), pabak_exact=str(pabak),
               kappa_text=text)
    return out


def absent_name(only: str) -> str:
    """The verdict a rater that gave only `only` lacks, as section 12 names it: "no `mismatch`" when it never says
    mismatch; "no `match`" when it says only mismatch (it then has no match, which is a verdict)."""
    if only != "mismatch":
        return "mismatch"
    return "match"


def _f(x: Fraction) -> float:
    return round(float(x), 6)


def agreement(a: dict, b: dict, names: tuple[str, str]) -> dict:
    if set(a) != set(b):
        raise Refused(f"the two sides cover different items ({len(set(a) ^ set(b))} differ)")
    order = sorted(a, key=lambda i: (a[i]["kind"], i))
    sets = {"all": order,
            "target": [i for i in order if a[i]["kind"] == "target"],
            "faithful": [i for i in order if a[i]["kind"] == "faithful"]}
    out = {}
    for nm, ids in sets.items():
        bin_pairs = [(binary(a[i]["verdict"]), binary(b[i]["verdict"])) for i in ids]
        three = [i for i in ids if a[i]["verdict"] != "missing" and b[i]["verdict"] != "missing"]
        out[nm] = {
            "flagged_vs_not": kappa_table(bin_pairs, BINARY, names),
            "three_way": dict(kappa_table([(a[i]["verdict"], b[i]["verdict"]) for i in three], THREE, names),
                              left_out_missing=len(ids) - len(three)),
        }
    return out


def summary(res: dict) -> str:
    lines = [f"{res['names'][0]} vs {res['names'][1]}"]
    for nm, t in res["sets"].items():
        for tab in ("flagged_vs_not", "three_way"):
            x = t[tab]
            extra = f", {x['left_out_missing']} left out (missing)" if tab == "three_way" else ""
            lines.append(f"  {nm:8s} {tab:14s} n {x['n']}{extra}: raw agreement {x['raw_agreement']}, "
                         f"PABAK {x['pabak']}, {x['kappa_text']}")
    return "\n".join(lines) + "\n"


def main(argv: list[str]) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--a", nargs="+", type=Path, required=True)
    ap.add_argument("--b", nargs="+", type=Path, required=True)
    ap.add_argument("--name-a")
    ap.add_argument("--name-b")
    ap.add_argument("--out", type=Path)
    o = ap.parse_args(argv)
    try:
        a, sha_a, ra = load_side(o.a)
        b, sha_b, rb = load_side(o.b)
        if sha_a != sha_b:
            raise Refused("the two sides were scored against different keys")
        names = (o.name_a or ra, o.name_b or rb)
        if names[0] == names[1]:
            names = (names[0] + " (a)", names[1] + " (b)")
        res = {"format": FORMAT, "key_sha256": sha_a, "names": list(names), "sets": agreement(a, b, names)}
    except Refused as ex:
        print(f"refused: {ex}", file=sys.stderr)
        return 2
    if o.out:
        o.out.write_text(SI.dumps(res), encoding="utf-8")
    sys.stdout.write(summary(res))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
