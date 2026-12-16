"""The `fun`-argument swaps of the final rules, recounted (PREREG.md section 5, the alpha-equivalence guard).

Read only: over the population of `SITES.md` sections 3 and 4 (`key.population_bases`: the eligible writer texts and
every population reference statement, 125 bases) and the final rules of `plant4.py` (`plant4.plants_O`, rule g
applied), it lists the O-swap plants that swap two names bound by one `fun` binder group, counts them and their
distinct plant texts, and checks that none is alpha-equivalent to its base (`plant4.alpha_equivalent`). Only O-swap
swaps two names; the other rules change numerals, relations, ranges or binders. No Lean, no network; it writes only
FUNSWAPS.md (this directory).

  uv run python research/next-paper/seeded-referee/probe/v4/funswaps.py            # writes FUNSWAPS.md
  uv run python research/next-paper/seeded-referee/probe/v4/funswaps.py --check    # exit 1 if FUNSWAPS.md differs
"""

from __future__ import annotations

import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.dont_write_bytecode = True                    # importing the probe and the frozen harness must not write into them
sys.path.insert(0, str(HERE.parent))
sys.path.insert(0, str(HERE))
import key as K  # noqa: E402
import plant4 as Q  # noqa: E402

OUT = HERE / "FUNSWAPS.md"


def fun_swap(text: str, p, leaves: list) -> bool:
    """An O-swap of two names bound by one `fun` binder group (plant4.bound_rename_swap's test, kind `fun`)."""
    if p.rule != "O-swap":
        return False
    a, b = p.original_term.split(" ↔ ")
    if " " in a or " " in b:
        return False                              # a stencil swap (`w 1 ↔ w 2`): numerals, not names
    _, scope = leaves[int(p.slot.split(":")[0].split()[1])]
    return a in scope and scope.get(a) == scope.get(b) and scope[a][1] == "fun"


def recount() -> dict:
    bases = K.population_bases(Q)
    rows = []
    for b in bases:
        text = b["statement"]
        leaves: list = []
        Q._leaf_binders(Q.P.Src.of(text).tree, {}, leaves)
        for p in Q.plants_O(text):
            if fun_swap(text, p, leaves):
                rows.append({"base": b["base"], "cluster": b["cluster"], "slot": p.slot.split(":")[0],
                             "swap": p.original_term, "planted": p.planted,
                             "alpha": Q.alpha_equivalent(text, p.planted)})
    for i, r in enumerate(rows, 1):
        r["id"] = f"F{i:02d}"
    texts: dict = {}
    for r in rows:
        texts.setdefault(r["planted"], []).append(r["id"])
    return {"bases": len(bases), "rows": rows, "texts": texts}


def render(rc: dict) -> str:
    rows, texts = rc["rows"], rc["texts"]
    shared = [ids for ids in texts.values() if len(ids) > 1]
    L = ["# `fun`-argument swaps under the final rules (recount)", "",
         "Written by `funswaps.py` (same directory); do not edit. `uv run python "
         "research/next-paper/seeded-referee/probe/v4/funswaps.py --check` reproduces it. Read only: Python on the "
         "rules' own code (`plant4.plants_O` with rule g, `plant4.alpha_equivalent`), no Lean.", "",
         f"Population: `key.population_bases` ({rc['bases']} bases: the eligible writer texts and every population "
         "reference statement), as `SITES.md` sections 3 and 4. A plant counts if it is an O-swap of two names bound "
         "by one `fun` binder group (the swap rule g keeps: it changes the function, so it is not a rename).", "",
         f"- plants: {len(rows)}",
         f"- distinct plant texts: {len(texts)}",
         f"- texts shared by two or more plants: {len(shared)} "
         f"({'; '.join(' = '.join(ids) for ids in shared) or 'none'})",
         f"- alpha-equivalent to their base (`plant4.alpha_equivalent`): {sum(r['alpha'] for r in rows)}", "",
         "| id | cluster | base | leaf | swap | alpha-equivalent |", "|---|---|---|---|---|---|"]
    for r in rows:
        L.append(f"| {r['id']} | {r['cluster']} | {r['base'].replace('|', '/')} | {r['slot']} | `{r['swap']}` | "
                 f"{'yes' if r['alpha'] else 'no'} |")
    L += ["", "Plant texts (each distinct text once, with the plants that have it):", ""]
    for t, ids in texts.items():
        L += [f"- {', '.join(ids)}:", "", "  ```lean", f"  {t}", "  ```", ""]
    return "\n".join(L).rstrip("\n") + "\n"


def main(argv: list[str]) -> int:
    text = render(recount())
    if "--check" in argv:
        if not OUT.exists() or OUT.read_text() != text:
            print("FUNSWAPS.md differs from the recount", file=sys.stderr)
            return 1
        return 0
    OUT.write_text(text)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
