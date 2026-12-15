"""EXPLORATORY (not part of the preregistered analysis): an exact-rational probe of the leaf pairs the harness compares
(`structure.align` on the split statements, the harness's own code, imported read-only), far beyond the harness's
6 points and fixed probe states. For each chosen unit: N seeded random parameter points in the reference's domain A
and random rational states (every stencil entry drawn from a grid that mixes signs and ties, so every branch of
min / max / minmod / abs is hit), each leaf pair evaluated exactly (`leanterm.ev`, Fractions; Real.sqrt of a square
is exact). Reports how many points were evaluated and how many differ, with the first difference. This is
[computational] evidence, not a proof.

Usage (from the repository root):
  uv run python research/next-paper/fresh-writer/runs/pilot/diagnostic/term_probe.py STATEMENTS.json MANIFEST.json \
      SPEC_DIR [N]
"""

from __future__ import annotations

import json
import random
import sys
from fractions import Fraction
from pathlib import Path

HERE = Path(__file__).resolve().parent
HARNESS = HERE.parents[2] / "harness"
sys.path.insert(0, str(HARNESS))
sys.path.insert(0, str(HERE))
import leanterm as T  # noqa: E402
import normalize as NZ  # noqa: E402
import structure as S  # noqa: E402
import witness as W  # noqa: E402

SEED = 20261215
# (id, form): the writer's text as it is, or after N1 then N2. w06 raw is the negative control: the harness pairs
# the writer's nu with the reference's lam by position, and there the terms do differ (a = 3/2).
UNITS = [("w01", "raw"), ("w03", "raw"), ("w05", "N1+N2"), ("w06", "N1+N2"), ("w06", "raw")]
GRID = [Fraction(n, d) for n in range(-4, 5) for d in (1, 2, 3)]


def leaves_of(fresh: str, ref: str):
    rs = S.split(ref)
    fs = S.fit_params(S.split_against(fresh, rs), rs, pin=W.pin_point)
    return rs, fs, S.align(fs.body, rs.body)


def env_for(scope, rng):
    env = {}
    for name, ty in scope:
        n = W.fin_dim(ty)
        env[name] = ("vec", [rng.choice(GRID) for _ in range(n)]) if n else ("num", rng.choice(GRID))
    return env


def probe(fresh: str, ref: str, n: int, rng) -> dict:
    rs, fs, leaves = leaves_of(fresh, ref)
    A = rs.hyps if (rs.quant or "forall") == "forall" else fs.hyps
    pts = []
    while len(pts) < 50:
        p = {x: rng.choice(GRID) / rng.choice((1, 2, 5)) for x in rs.names}
        if W.holds(A, p):
            pts.append(p)
    done = diff = 0
    first = None
    for i in range(n):
        p = pts[i % len(pts)]
        for li, leaf in enumerate(leaves):
            v = W.leaf_values(leaf, p, env_for(leaf.scope, rng))
            if v is None:
                continue
            done += 1
            if W.differs(leaf, *v):
                diff += 1
                first = first or {"leaf": li, "point": {k: str(x) for k, x in p.items()},
                                  "fresh": str(v[0]), "ref": str(v[1])}
    return {"leaves": len(leaves), "evaluated": done, "differ": diff, "first_difference": first}


def main(argv=None) -> int:
    argv = sys.argv[1:] if argv is None else argv
    if len(argv) not in (3, 4):
        print(__doc__)
        return 2
    statements = json.loads(Path(argv[0]).read_text())
    manifest = json.loads(Path(argv[1]).read_text())
    spec_dir = Path(argv[2])
    n = int(argv[3]) if len(argv) == 4 else 2000
    refs = json.loads((HARNESS / "data/references.json").read_text())["references"]
    rng = random.Random(SEED)
    out = {}
    for wid, form in UNITS:
        text = statements[wid]["statement"]
        if form != "raw":
            text = NZ.normalize(text, NZ.spec_a(json.loads((spec_dir / f"{wid}.json").read_text())))[0]
        key = f"{wid} {form}"
        out[key] = probe(text, refs[manifest["ids"][wid]]["statement"], n, rng)
        print(key, json.dumps(out[key]))
    (HERE / "term_probe.json").write_text(json.dumps({"seed": SEED, "n": n, "units": out}, indent=1,
                                                     sort_keys=True) + "\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())
