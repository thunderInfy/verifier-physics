"""The number p of the development rerun of sets 3 and 4 (benchmark/READING_POLICY_PREREG.md, section 11, the line
of 2026-12-02 on the rerun), and the size of set 5 that the size rule gives from it. DEVELOPMENT, NOT A RESULT.

Everything is read from the dev verdict files and, through `benchmark/run_later.py` (`compute`, the same function
`--render` uses), from the items file for the expected values. No item id, claim text or source is printed.

    uv run python benchmark/later_readings/dev_p.py            # print RESULTS_dev.md
    uv run python benchmark/later_readings/dev_p.py --write    # write benchmark/later_readings/RESULTS_dev.md

Definitions (section 11):
- p = fields decided as printed (VERIFIED or REFUTED as printed) / ALL fields of the set (two per item: alone and
  with_hypotheses), fields of items with no claim of a kind included. Every other outcome (NOT_PASSED, UNDECIDED,
  REFUSED, UNKNOWN, MALFORMED, SPEC_ERROR, no spec, no kind, no row) is not decided. Primary.
- the runner's endpoint: decided / fields whose expected value is TRUE or FALSE (decided fields counted there only
  among those fields, as the runner renders them), split into match and wrong.
- Wilson 95% interval of p, z = 1.959964.
- size of set 5: per set, reader r1: p_size = min(p / 2, Wilson lower bound of p), n = ceil(30 / p_size); set 5
  takes the larger n of the two sets; if either r1 p is 0 the stop rule applies. r2 is reported, not used.
- "reconstructed as one forward-Euler step at a writer-chosen dt": the claim entries with a spec that carry the
  writer note `cfl_chosen_by_writer`, k of the n entries with a spec; and how many of those k were decided as
  printed in some field (0 by the carry rule; more is a finding).
- a decided field comes from a B35/B36 kind when a claim run in that field has layer-B row B35 or B36; else from
  an older kind.
"""

from __future__ import annotations

import hashlib
import importlib.util
import json
import math
import subprocess
import sys
from fractions import Fraction
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
DEV = ROOT / "benchmark" / "later_readings" / "DEV_PIN.md"
OUT = ROOT / "benchmark" / "later_readings" / "RESULTS_dev.md"
PARTS = ("v3", "v4")
READERS = ("r1", "r2")
Z = 1.959964
DECIDED = ("VERIFIED", "REFUTED")
NEW_ROWS = ("B35", "B36")
NEED = 30


def _load(name: str, path: Path):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


L = _load("run_later_for_dev_p", ROOT / "benchmark" / "run_later.py")


def wilson(k: int, n: int, z: float = Z) -> tuple[float, float]:
    """Wilson score interval: (p + z^2/2n -+ z sqrt(p(1-p)/n + z^2/4n^2)) / (1 + z^2/n)."""
    if n == 0:
        return (0.0, 1.0)
    p = k / n
    den = 1 + z * z / n
    mid = p + z * z / (2 * n)
    half = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n))
    return (max(0.0, (mid - half) / den), min(1.0, (mid + half) / den))


def size(k: int, n: int) -> int | None:
    """n of set 5 from one set's r1: ceil(30 / min(p/2, Wilson lower)); None when p = 0 (stop rule)."""
    if k == 0:
        return None
    p_size = min(k / n / 2, wilson(k, n)[0])
    return math.ceil(NEED / p_size)


def reader_numbers(v: dict, exp: dict, tally: dict) -> dict:
    """The numbers of one reader's dev verdict file. `exp`: expected values per item and field; `tally`: the
    runner's own tally of the printed verdicts (MATCH / WRONG / ...)."""
    fields = L.FIELDS
    all_fields = len(exp) * len(fields)
    rule = {(c["id"], c["claim"]): c.get("rule") for c in v["claims"]}
    decided = [f for f in v["fields"] if f["printed"] in DECIDED]
    assert all(f["id"] in exp for f in decided)
    new = sum(any(rule.get((f["id"], c)) in NEW_ROWS for c in f["claims"]) for f in decided)
    with_spec = [c for c in v["claims"] if "spec" in c]
    chosen = [c for c in with_spec if "cfl_chosen_by_writer" in (c.get("notes") or [])]
    chosen_decided = sum(any(c.get("printed", {}).get(f) in DECIDED for f in fields) for c in chosen)
    scorable = sum(exp[i][f] in ("TRUE", "FALSE") for i in exp for f in fields)
    lo, hi = wilson(len(decided), all_fields)
    return {"decided": len(decided), "all": all_fields, "p": Fraction(len(decided), all_fields),
            "wilson": (lo, hi), "endpoint_decided": tally["decided"], "scorable": scorable,
            "match": tally["MATCH"], "wrong": tally["WRONG"], "new_kinds": new, "older_kinds": len(decided) - new,
            "with_spec": len(with_spec), "chosen": len(chosen), "chosen_decided": chosen_decided}


def numbers(root: Path = ROOT) -> dict:
    out = {}
    for part in PARTS:
        c = L.compute(root, DEV, part)
        out[part] = {r: reader_numbers(c["readers"][r]["v"], c["expected"], c["readers"][r]["printed"])
                     for r in READERS}
    return out


def set5(nums: dict) -> dict:
    sizes = {part: size(nums[part]["r1"]["decided"], nums[part]["r1"]["all"]) for part in PARTS}
    stop = any(s is None for s in sizes.values())
    return {"sizes": sizes, "stop": stop, "n": None if stop else max(sizes.values())}


def _sha(root: Path, rel: str) -> str:
    return hashlib.sha256((root / rel).read_bytes()).hexdigest()


def inputs(root: Path = ROOT) -> list[str]:
    rels = ["benchmark/later_readings/DEV_PIN.md", "benchmark/run_later.py",
            "benchmark/later_readings/carry_rule.json", "benchmark/later_readings/dev_p.py"]
    for part in PARTS:
        pin = L.load_pin(DEV, part)
        rels += [pin["verdicts"][r] for r in READERS] + [pin["items"]]
    return rels


def _pct(x: float) -> str:
    return f"{100 * x:.1f}%"


def page(root: Path = ROOT, commit: str | None = None) -> str:
    nums, s5 = numbers(root), None
    s5 = set5(nums)
    pin = L.load_pin(DEV, "v3")
    if commit is None:
        commit = subprocess.run(["git", "rev-parse", "HEAD"], cwd=root, capture_output=True, text=True).stdout.strip()
    lines = [
        "# DEVELOPMENT, NOT A RESULT: the number p of the development rerun of sets 3 and 4", "",
        "Development data. The kinds were chosen from the set-4 shapes, so these numbers are optimistic (set 3 is the "
        "less fitted of the two). Section 11 of `benchmark/READING_POLICY_PREREG.md`, the line of 2026-12-02 on the "
        "rerun, defines p and the size rule for set 5. Generated by `benchmark/later_readings/dev_p.py` from the dev "
        "verdict files; the runner's pages are `RESULTS_dev_v3.md` and `RESULTS_dev_v4.md`.", "",
        f"Checker (development pin): `{pin['checker_commit']}`. Tree when generated: `{commit}`.", "",
        "## p per set and reader", "",
        "p = fields decided as printed (VERIFIED or REFUTED as printed) / all fields of the set (two per item, fields "
        "with no kind included). Endpoint = the runner's: decided / fields with an expected value TRUE or FALSE. "
        "Wilson 95%, z = 1.959964.", "",
        "| set | reader | decided / all fields | p | Wilson 95% | endpoint: decided / TRUE-or-FALSE fields | "
        "match | wrong | decided from B35/B36 kinds | from older kinds |",
        "|---|---|---|---|---|---|---|---|---|---|"]
    for part in PARTS:
        for r in READERS:
            x = nums[part][r]
            lo, hi = x["wilson"]
            lines.append(f"| set {part[1]} | {r}{' (primary)' if r == 'r1' else ''} | {x['decided']} / {x['all']} | "
                         f"{_pct(float(x['p']))} | [{_pct(lo)}, {_pct(hi)}] | {x['endpoint_decided']} / "
                         f"{x['scorable']} | {x['match']} | {x['wrong']} | {x['new_kinds']} | {x['older_kinds']} |")
    lines += ["", "## Reconstructed as one forward-Euler step at a writer-chosen dt", "",
              "Entries with a spec that carry the note `cfl_chosen_by_writer`; decided = decided as printed in some "
              "field (0 by the carry rule).", "",
              "| set | reader | reconstructed: k of n entries with a spec | of those decided |", "|---|---|---|---|"]
    for part in PARTS:
        for r in READERS:
            x = nums[part][r]
            lines.append(f"| set {part[1]} | {r} | {x['chosen']} of {x['with_spec']} | {x['chosen_decided']} |")
    lines += ["", "## Size of set 5 (reader r1 of each set; r2 not used)", ""]
    for part in PARTS:
        x, n = nums[part]["r1"], s5["sizes"][part]
        if n is None:
            lines.append(f"- set {part[1]}, r1: p = 0, the stop rule applies.")
        else:
            p_size = min(float(x["p"]) / 2, x["wilson"][0])
            lines.append(f"- set {part[1]}, r1: p_size = min(p/2, Wilson lower) = {p_size:.4f}, n = ceil(30 / p_size) "
                         f"= {n}.")
    if s5["stop"]:
        lines.append("- Stop rule applies: an r1 p is 0, so set 5 is not run as confirmatory (section 11).")
    else:
        lines.append(f"- Set 5 takes the larger: at least {s5['n']} fields.")
    for part in PARTS:
        x = nums[part]["r2"]
        n2 = size(x["decided"], x["all"])
        lines.append(f"- beside it, not used: set {part[1]}, r2 would give "
                     f"{'the stop rule' if n2 is None else f'n = {n2}'}.")
    lines += ["", "## Inputs", "", "| file | sha256 |", "|---|---|"]
    lines += [f"| `{rel}` | `{_sha(root, rel)}` |" for rel in inputs(root)]
    return "\n".join(lines) + "\n"


def main(argv: list[str]) -> int:
    text = page()
    if "--write" in argv:
        OUT.write_text(text)
        print(f"wrote {OUT.relative_to(ROOT)} sha256 {hashlib.sha256(text.encode()).hexdigest()}")
    else:
        sys.stdout.write(text)
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
