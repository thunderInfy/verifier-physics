"""Pilot 2 sqrt watch (PREREG-S section 14, OPEN.md item 32): Real.sqrt per unit and per equation leaf.

Reads the run records only: runs/pilot2/writer/s2/statements.json (fresh text), stage-manifest.json (writer id ->
unit key), harness/data/references.json (reference text, field `statement`) and runs/pilot2/score.json (labels; its
`units` texts are checked equal to the two records). Stdlib only, deterministic; prints Markdown.

Leaves: each side's leading negation, binders and hypotheses (the `¬ (...)`, `∀ x,` and `P →` chain) are stripped
first; the remaining body is split into top-level conjuncts (`∧`) and each conjunct into its top-level equation sides
(`=`); a predicate application with no top-level `=` is one leaf. The two sides' leaves are paired by index only when
their counts agree; otherwise the unit is UNALIGNED and only the raw counts are printed for it.

Usage: uv run python research/next-paper/fresh-writer/runs/pilot2/tools/sqrt_watch.py
"""
import json
import sys
from pathlib import Path

RUN = Path(__file__).resolve().parents[1]
FW = RUN.parents[1]
SQRT = "Real.sqrt"
OPEN, CLOSE = "([{", ")]}"


def depths(s: str):
    """(index, char, depth) for every char of s; depth counts (), [] and {}: an opening bracket has the depth outside
    it, a closing bracket the depth outside it too (so the brackets of a top-level group are both at depth 0)."""
    d = 0
    for i, c in enumerate(s):
        if c in CLOSE:
            d -= 1
        yield i, c, d
        if c in OPEN:
            d += 1


def top_positions(s: str, tok: str) -> list[int]:
    """Indices of tok in s at bracket depth 0. For "=", only a bare equals sign (not =>, :=, ==, <=, >=, !=)."""
    out = []
    for i, c, d in depths(s):
        if d != 0 or not s.startswith(tok, i):
            continue
        if tok == "=" and (s[i + 1:i + 2] in ("=", ">") or s[i - 1:i] in (":", "=", "<", ">", "!")):
            continue
        out.append(i)
    return out


def unwrap(s: str) -> str:
    """Drop outer parentheses that enclose the whole string."""
    s = s.strip()
    while s.startswith("(") and s.endswith(")"):
        closing = next(i for i, c, d in depths(s) if c == ")" and d == 0)
        if closing != len(s) - 1:
            break
        s = s[1:-1].strip()
    return s


def body(s: str) -> str:
    """The statement with its leading negation, binders and hypotheses stripped."""
    s = unwrap(s)
    while True:
        if s.startswith("¬"):
            s = unwrap(s[1:])
        elif s.startswith("∀"):
            s = unwrap(s[top_positions(s, ",")[0] + 1:])
        elif top_positions(s, "→"):
            s = unwrap(s[top_positions(s, "→")[0] + 1:])
        else:
            return s


def split(s: str, tok: str) -> list[str]:
    cuts = top_positions(s, tok)
    bounds = [-len(tok)] + cuts + [len(s)]
    return [s[a + len(tok):b].strip() for a, b in zip(bounds, bounds[1:])]


def leaves(s: str) -> list[str]:
    return [unwrap(side) for conj in split(body(s), "∧") for side in split(unwrap(conj), "=")]


def main() -> int:
    stmts = json.loads((RUN / "writer/s2/statements.json").read_text(encoding="utf-8"))
    ids = json.loads((RUN / "writer/s2/stage-manifest.json").read_text(encoding="utf-8"))["ids"]
    refs = json.loads((FW / "harness/data/references.json").read_text(encoding="utf-8"))["references"]
    score = {u["id"]: u for u in json.loads((RUN / "score.json").read_text(encoding="utf-8"))["units"]}
    print("| unit | key | label | sqrt fresh | sqrt ref | leaves fresh/ref | aligned | fresh-sqrt, ref-none leaves "
          "| reverse (ref-sqrt, fresh-none) leaves |")
    print("|---|---|---|---:|---:|---|---|---|---|")
    total = 0
    reverse_units, unaligned_flags = [], []
    for wid in sorted(ids):
        key = ids[wid]
        f, r = stmts[wid]["statement"], refs[key]["statement"]
        if score[wid]["statement"] != f or score[wid]["reference"] != r or score[wid]["key"] != key:
            print(f"score.json's texts for {wid} differ from the records", file=sys.stderr)
            return 1
        fl, rl = leaves(f), leaves(r)
        cf, cr = f.count(SQRT), r.count(SQRT)
        if len(fl) == len(rl):
            fwd = [i for i, (a, b) in enumerate(zip(fl, rl)) if SQRT in a and SQRT not in b]
            rev = [i for i, (a, b) in enumerate(zip(fl, rl)) if SQRT in b and SQRT not in a]
            total += len(fwd)
            aligned = "yes"
            fwd_s = ", ".join(f"leaf {i}" for i in fwd) or "0"
            rev_s = ", ".join(f"leaf {i} (ref {rl[i].count(SQRT)})" for i in rev) or "0"
            if rev:
                reverse_units.append(wid)
        else:
            aligned = "UNALIGNED"
            fwd_s = rev_s = "- (raw counts only)"
            if cf and not cr:
                unaligned_flags.append(wid)
            if cr and not cf:
                reverse_units.append(wid)
        print(f"| {wid} | `{key}` | {score[wid]['label']} | {cf} | {cr} | {len(fl)}/{len(rl)} | {aligned} | {fwd_s} "
              f"| {rev_s} |")
    print()
    print(f"Total, aligned units: equation leaves with Real.sqrt on the fresh side and none on the reference side: "
          f"**{total}**.")
    print(f"UNALIGNED units with Real.sqrt on the fresh side and none on the reference side: "
          f"{', '.join(unaligned_flags) or 'none'}.")
    print(f"Reverse case (reference has Real.sqrt where the fresh side has none): {', '.join(reverse_units) or 'none'}.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
