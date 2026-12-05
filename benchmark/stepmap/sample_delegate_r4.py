"""Round 4 (s14 R4-(iii) (5)): the seeded proportional sample of the DELEGATE stratum of the round-4 population.

A copy of sample_delegate.py's logic (round 3; that file is not changed), with the round-4 inputs:

- Population: the records of population_r4.json `candidates` with `kept` true and `adapter_kind` "delegate" (the 13.2
  adapter_kind rule, as in round 3).
- If that population has at most SIZE (150) records, all are taken and the JSON says so (`take_all` true).
- Otherwise, allocation: Hamilton (largest remainder) of SIZE * N_r / N over the repositories r of that population,
  N_r its records in r and N their total. Each repository first gets the floor of its quota; the seats left go one each
  to the largest fractional remainders, ties broken by repository name ascending. No forced minimum.
- Within a repository: its ids ordered by sha256(utf-8(SEED + "|" + id)) hex ascending, SEED = '20261205:deleg4';
  the first n_r are taken.

Deterministic and standard library only. It reads population_r4.json and nothing else, imports, probes or runs no
harvested code, and needs no network. `--out` only chooses where the JSON is written (default: delegate_sample_r4.json
next to this file); nothing changes the result. Quotas are compared as exact fractions (integer arithmetic).

Usage: python benchmark/stepmap/sample_delegate_r4.py [--out PATH]
"""

import argparse
import hashlib
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
POPULATION = os.path.join(HERE, "population_r4.json")
OUT = os.path.join(HERE, "delegate_sample_r4.json")

SEED = "20261205:deleg4"
SIZE = 150
KIND = "delegate"
RULE = (
    "Population: population_r4.json candidates with kept true and adapter_kind 'delegate'. If it has at most 150 "
    "records, all are taken. Otherwise allocation: Hamilton largest-remainder allocation of 150*N_r/N over repos "
    "(N = the population's size); each repo gets the floor, the remaining seats go to the largest fractional "
    "remainders, ties by repo name ascending; no forced minimum. Within a repo: ids ordered by "
    "sha256(utf8('20261205:deleg4|' + id)) hex ascending, the first n_r taken."
)


def hamilton(counts, size):
    """{name: n} -> {name: seats}: floor of size*n/total, then one more seat to each of the largest remainders
    (exact, as numerators over total), ties by name ascending."""
    total = sum(counts.values())
    seats = {r: size * n // total for r, n in counts.items()}
    left = size - sum(seats.values())
    order = sorted(counts, key=lambda r: (-(size * counts[r] % total), r))
    for r in order[:left]:
        seats[r] += 1
    return seats


def rank_key(id_):
    return hashlib.sha256((SEED + "|" + id_).encode("utf-8")).hexdigest()


def build(population_path=POPULATION):
    """The sample as a dict, and the population file's sha256."""
    raw = open(population_path, "rb").read()
    doc = json.loads(raw)
    pop = [c for c in doc["candidates"] if c.get("kept") is True and c.get("adapter_kind") == KIND]
    ids_by_repo = {}
    for c in pop:
        ids_by_repo.setdefault(c["repo"], []).append(c["id"])
    ids = [c["id"] for c in pop]
    assert len(set(ids)) == len(ids), "ids are not unique"
    counts = {r: len(v) for r, v in ids_by_repo.items()}
    total = len(pop)
    take_all = total <= SIZE
    seats = dict(counts) if take_all else hamilton(counts, SIZE)
    rows, sample = [], []
    for r in sorted(counts):
        picked = sorted(ids_by_repo[r], key=rank_key)[: seats[r]]
        sample += picked
        num = SIZE * counts[r]
        rows.append({
            "repo": r,
            "N_r": counts[r],
            "quota": "all" if take_all else f"{num // total}+{num % total}/{total}",
            "quota_decimal": "all" if take_all else f"{num / total:.6f}",
            "floor": counts[r] if take_all else num // total,
            "n_r": seats[r],
        })
    assert len(sample) == len(set(sample)) == min(SIZE, total)
    return {
        "what": "round 4 (s14 R4-(iii)) DELEGATE stratum: seeded proportional sample "
                "(benchmark/stepmap/sample_delegate_r4.py)",
        "seed": SEED,
        "size": SIZE,
        "rule": RULE,
        "take_all": take_all,
        "note": ("the DELEGATE stratum has %d maps (<= %d): all are taken, no draw" % (total, SIZE)) if take_all
        else "the DELEGATE stratum has %d maps: %d drawn" % (total, SIZE),
        "population_json_sha256": hashlib.sha256(raw).hexdigest(),
        "population_size": total,
        "repositories": len(counts),
        "per_repo": rows,
        "ids": sorted(sample),
    }


def dumps(sample):
    return json.dumps(sample, indent=1, ensure_ascii=False) + "\n"


def table(sample):
    w = max([len(r["repo"]) for r in sample["per_repo"]] + [5])
    out = [f"{'repo':<{w}}  {'N_r':>5}  {'quota':>11}  {'n_r':>4}"]
    for r in sample["per_repo"]:
        out.append(f"{r['repo']:<{w}}  {r['N_r']:>5}  {r['quota_decimal']:>11}  {r['n_r']:>4}")
    out.append(f"{'total':<{w}}  {sample['population_size']:>5}  {'':>11}  {sum(r['n_r'] for r in sample['per_repo']):>4}")
    return "\n".join(out)


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--out", default=OUT, help="where to write the JSON (does not change it)")
    a = ap.parse_args()
    sample = build()
    with open(a.out, "w", encoding="utf-8", newline="\n") as f:
        f.write(dumps(sample))
    print(table(sample))


if __name__ == "__main__":
    main()
