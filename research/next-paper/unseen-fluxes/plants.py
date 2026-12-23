"""Usage: python plants.py DIR [DIR ...] --out FILE.json

Can the judge say no? Each plant changes the tool's recorded answer, or its reading, for strings that were really judged
(DIR as written by judge.py), and hands it to the same `judge.examine` the runner uses. No Lean is needed."""

import argparse
import collections
import concurrent.futures
import json
import re
from fractions import Fraction as Q
from pathlib import Path

import judge

EACH = 5                                                            # strings per plant, except those in ALL


def times(k: Q):
    def plant(r: dict) -> dict | None:
        a = r["answer"]
        return r | {"answer": a | {"R": str(k * Q(a["R"]))}} if a["outcome"] == "certified" and a["R"] != "0" else None
    return plant


def zero(r: dict) -> dict | None:
    a = r["answer"]
    return r | {"answer": a | {"R": "0"}} if r["row"]["kind"] in judge.MONOTONE and a["outcome"] == "certified" else None


def called_inconsistent(r: dict) -> dict | None:
    return r | {"answer": {"outcome": "inconsistent", "reason": "planted"}} if r["answer"]["outcome"] == "certified" else None


def called_certified(r: dict) -> dict | None:
    return r | {"answer": {"outcome": "certified", "R": "1/4", "reason": "planted"}} if r["row"]["kind"] == "I" else None


def swapped(r: dict) -> dict | None:
    if r["answer"]["outcome"] != "certified":
        return None
    return r | {"lean_tree": re.sub(r"\bvar ([01])\b", lambda m: f"var {1 - int(m[1])}", r["lean_tree"])}


def misread(r: dict) -> dict | None:
    """0.05 as 0.5, and any other decimal of two places in the same way (the first one in the string)."""
    if r["answer"]["outcome"] != "certified" or "div 100 num" not in r["lean_tree"]:
        return None
    return r | {"lean_tree": r["lean_tree"].replace("div 100 num", "div 10 num", 1)}


def power_as_product(r: dict) -> dict | None:
    """`x**2` read as `x*2`, in the first place where Lean's reading has a square."""
    if r["answer"]["outcome"] != "certified" or "**" not in r["row"]["flux"] or "pow 2 " not in r["lean_tree"]:
        return None
    return r | {"lean_tree": r["lean_tree"].replace("pow 2 ", "mul num 2 ", 1)}


PLANTS = {"R doubled": times(Q(2)), "R halved": times(Q(1, 2)), "R times 1.05": times(Q(21, 20)),
          "R times 1.01": times(Q(101, 100)), "R times 0.99": times(Q(99, 100)), "uL and uR swapped": swapped,
          "decimal misread": misread, "** read as *": power_as_product, "called inconsistent": called_inconsistent,
          "certified though inconsistent": called_certified, "R = 0 on kind M": zero}

ALL = ("R times 1.05", "R times 1.01", "R times 0.99")              # on every string of kind M or S with a certified R > 0


def caught_by(contradictions: list[str]) -> str:
    """Exact Python if it alone would have been enough. "Only the pair search" is a plant that Python let pass."""
    if not contradictions:
        return "nothing"
    if any(c.startswith("exact Python") for c in contradictions):
        return "exact Python"
    return "only the pair search" if all(c.startswith("a decreasing pair") for c in contradictions) else "another check"


def examine(record: dict) -> dict:
    return judge.examine(record["row"], record["answer"], record["lean_tree"])


def records(folders: list[Path]) -> list[dict]:
    """The judged strings, shortest first."""
    found = [json.loads(p.read_text()) for d in folders for p in sorted((d / "results").glob("*.json"))]
    return sorted(found, key=lambda r: len(r["row"]["flux"]))


def choose(name: str, found: list[dict], each: int) -> list[dict]:
    """The first `each` strings the plant applies to, half of them of kind S if there are as many."""
    fit = [p for r in found if (p := PLANTS[name](r))]
    squares = [p for p in fit if p["row"]["kind"] == "S"][:each // 2]
    return squares + [p for p in fit if p["row"]["kind"] != "S"][:each - len(squares)]


def main() -> None:
    p = argparse.ArgumentParser(usage=__doc__)
    p.add_argument("folders", type=Path, nargs="+")
    p.add_argument("--out", type=Path, required=True)
    a = p.parse_args()
    found = records(a.folders)
    jobs = [(name, r) for name in PLANTS for r in choose(name, found, len(found) if name in ALL else EACH)
            if name not in ALL or r["row"]["kind"] in judge.MONOTONE]
    with concurrent.futures.ThreadPoolExecutor(judge.WORKERS) as pool:
        verdicts = list(pool.map(lambda job: examine(job[1]), jobs))
    table = [{"plant": name, "string": r["row"]["name"], "kind": r["row"]["kind"], "size": r["row"]["size"],
              "planted": r["answer"].get("R"), "caught": bool(v["contradictions"]),
              "caught_by": caught_by(v["contradictions"]), "by": v["contradictions"], "python": v.get("python")} for (name, r), v in zip(jobs, verdicts)]
    a.out.write_text(json.dumps(table, indent=1) + "\n")
    for name in PLANTS:
        some = [t for t in table if t["plant"] == name]
        by = ", ".join(f"{k} {n}" for k, n in collections.Counter(t["caught_by"] for t in some).items())
        print(f"{name}: caught {sum(t['caught'] for t in some)} of {len(some)} ({by}); strings",
              ", ".join(f"{t['string']} ({t['kind']})" for t in some))
        for t in some:
            if not t["caught"]:
                print("   not caught:", t["string"], t["python"])


if __name__ == "__main__":
    main()
