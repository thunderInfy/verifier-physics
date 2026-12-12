"""Round 2, stored: the round-2 cases regenerated to disk with a sha256 manifest, then read from disk (sha256 checked)
by the v4+A6, v4+A4 and frozen stacks, then J0 on every yes. A NEW dated run on regenerated cases: we cannot show
the bytes equal those of the original in-memory run (round 2 kept no Julia text), so this does not re-label it.
This file is the generator and loader only; r2_stored_run.py runs the stacks and J0 on the stored files.

The cases are built exactly as review_r2/r2_run.py's main() builds them (build_cases, truth labels, add_surface, the
batch-B filter; GEN_SEED 20261211 for A and B, GEN_SEED_C 20261213 for C, r2_truth.SEED 7243) and printed with
r2_printer.print_case(flux, style, header=f"case {id}"), as r2_run.run_all prints them. Nothing in review_r2/ is
edited; this file only calls it.

    uv run python benchmark/ec_s4/v4/r2_stored.py generate --dir D            # D/<set>/<id>/{case.jl,helpers.jl}
                                                                              # + D/MANIFEST.json
    uv run python benchmark/ec_s4/v4/r2_stored.py check --dir D [--sample N]  # regenerate, compare every sha256
    uv run python benchmark/ec_s4/v4/r2_stored.py compare-old --dir D         # ids/labels vs the old run's records
"""
from __future__ import annotations

import argparse
import hashlib
import json
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
EC = HERE.parent
R2 = EC / "review_r2"
REPO = HERE.parents[2]
SETS = {"r2A": "A", "r2B": "B", "r2C": "C"}
OLD = {s: EC / "a3prime" / "rerun" / "mutation" / f"cases_{b}.jsonl" for s, b in SETS.items()}


def sha256(b: bytes) -> str:
    return hashlib.sha256(b).hexdigest()


def _r2():
    if str(R2) not in sys.path:
        sys.path.insert(0, str(R2))
    import r2_run  # noqa: PLC0415
    return r2_run


def build(batch):
    """The cases of one batch, in r2_run.main's order, with truth labels (no reader run)."""
    r2_run = _r2()
    import r2_truth  # noqa: PLC0415
    cases, rng = r2_run.build_cases(batch=batch)
    for c in cases:
        c["truth"] = r2_truth.label(c["flux"])
    cases += r2_run.add_surface(cases, rng, batch=batch)
    if batch == "B":
        cases = [c for c in cases if c["group"] in ("seed", "surface", "surface_mutant")]
    return cases


def printed(c):
    from r2_printer import print_case  # noqa: PLC0415
    return print_case(c["flux"], c["style"], header=f"case {c['id']}")


def rows(sets=SETS):
    """(set, case, printed case) for every case; files as UTF-8 bytes."""
    r2_run = _r2()
    import r2_truth  # noqa: PLC0415
    for s in sets:
        b = SETS[s]
        for c in build(b):
            pc = printed(c)
            files = {n: t.encode("utf-8") for n, t in sorted(pc["files"].items())}
            row = {"set": s, "id": c["id"], "group": c["group"], "seed_flux": c["seed"], "ops": c["ops"],
                   "desc": c["desc"], "truth": c["truth"]["label"],
                   "gen_seed": r2_run.GEN_SEED_C if b == "C" else r2_run.GEN_SEED, "truth_seed": r2_truth.SEED,
                   "style": c["style"], "path": pc["path"], "system": pc["system"], "name": pc["name"],
                   "files": {n: {"path": f"{s}/{c['id']}/{n}", "sha256": sha256(v), "bytes": len(v)}
                             for n, v in files.items()}}
            if "parent" in c:
                row["parent"] = c["parent"]
            yield row, files


def generator_files():
    """sha256 of every generator source the cases depend on (review_r2/*.py and this file)."""
    out = {str(p.relative_to(REPO)): sha256(p.read_bytes()) for p in sorted(R2.glob("*.py"))}
    out[str(Path(__file__).resolve().relative_to(REPO))] = sha256(Path(__file__).read_bytes())
    return out


def generate(d: Path):
    t0 = time.monotonic()
    d.mkdir(parents=True, exist_ok=True)
    man = []
    for row, files in rows():
        for n, v in files.items():
            p = d / row["files"][n]["path"]
            p.parent.mkdir(parents=True, exist_ok=True)
            p.write_bytes(v)
        man.append(row)
        if len(man) % 500 == 0:
            print(f"[{time.strftime('%H:%M:%S')}] {len(man)} cases", flush=True)
    m = {"what": "round 2, stored: round-2 cases regenerated to disk (a new run; the bytes of the original in-memory "
                 "run were never stored, so equality with them cannot be shown)",
         "generator": generator_files(), "python": sys.version.split()[0],
         "counts": {s: sum(r["set"] == s for r in man) for s in SETS}, "cases": man}
    (d / "MANIFEST.json").write_text(json.dumps(m, indent=1, sort_keys=True) + "\n")
    print(f"{len(man)} cases written to {d} in {time.monotonic() - t0:.0f}s")


def manifest(d: Path):
    return json.loads((d / "MANIFEST.json").read_text())


def check(d: Path, sample=None):
    """Regenerate and compare every case's files (sha256 and bytes on disk) with the manifest. sample: keep every
    case whose index is a multiple of len // sample (the regeneration still builds every case: the RNG is shared)."""
    m = manifest(d)
    want = {(r["set"], r["id"]): r for r in m["cases"]}
    seen, bad = 0, []
    step = max(1, len(want) // sample) if sample else 1
    for i, (row, files) in enumerate(rows()):
        k = (row["set"], row["id"])
        if k not in want:
            bad.append(f"{k}: not in manifest")
            continue
        if i % step:
            continue
        seen += 1
        w = want[k]
        for f in ("group", "seed_flux", "ops", "desc", "truth", "style", "path", "system", "name"):
            if row[f] != w[f]:
                bad.append(f"{k}: {f} {row[f]!r} != {w[f]!r}")
        for n, v in files.items():
            if row["files"][n]["sha256"] != w["files"][n]["sha256"]:
                bad.append(f"{k}: {n} regenerated sha256 differs")
            disk = d / w["files"][n]["path"]
            if not disk.exists() or sha256(disk.read_bytes()) != w["files"][n]["sha256"]:
                bad.append(f"{k}: {n} on disk differs from the manifest")
    return seen, bad


def load(d: Path, row):
    """The case's files from disk, refusing any whose sha256 is not the manifest's."""
    files = {}
    for n, f in row["files"].items():
        b = (d / f["path"]).read_bytes()
        if sha256(b) != f["sha256"]:
            raise RuntimeError(f"{f['path']}: sha256 {sha256(b)} != manifest {f['sha256']}")
        files[n] = b.decode("utf-8")
    return files


def compare_old(d: Path):
    """The regenerated cases against the old run's per-case records (a3prime/rerun/mutation/cases_<B>.jsonl: id,
    group, seed, ops, desc, truth label; no Julia text was stored): fields that differ, per set."""
    m = manifest(d)
    res = {}
    for s, p in OLD.items():
        old = {r["id"]: r for r in map(json.loads, p.read_text().splitlines())}
        new = {r["id"]: r for r in m["cases"] if r["set"] == s}
        diff = []
        for i in sorted(set(old) | set(new)):
            o, n = old.get(i), new.get(i)
            if o is None or n is None:
                diff.append({"id": i, "missing_in": "old" if o is None else "new"})
                continue
            for fo, fn in (("group", "group"), ("seed", "seed_flux"), ("ops", "ops"), ("desc", "desc"),
                           ("truth", "truth")):
                if o[fo] != n[fn]:
                    diff.append({"id": i, "field": fo, "old": o[fo], "new": n[fn]})
        res[s] = {"old": len(old), "new": len(new), "differences": diff}
    return res


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("phase", choices=["generate", "check", "compare-old"])
    ap.add_argument("--dir", required=True)
    ap.add_argument("--sample", type=int)
    a = ap.parse_args(argv)
    d = Path(a.dir)
    if a.phase == "generate":
        generate(d)
    elif a.phase == "check":
        seen, bad = check(d, a.sample)
        print(f"checked {seen} cases: {len(bad)} differences")
        for b in bad[:50]:
            print(" ", b)
        sys.exit(1 if bad else 0)
    else:
        r = compare_old(d)
        print(json.dumps({s: {"old": x["old"], "new": x["new"], "differences": len(x["differences"]),
                              "first": x["differences"][:10]} for s, x in r.items()}, indent=1))


if __name__ == "__main__":
    main()
