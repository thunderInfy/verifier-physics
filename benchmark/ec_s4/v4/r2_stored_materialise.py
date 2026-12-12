"""Round 2, stored: write every case file back to disk from the generator and check it against MANIFEST.json.

The case files (7004 cases, 14008 files, 12.4 MB of content, ~88 MB on disk) are not committed; the generator
(r2_stored.py and review_r2, pinned by sha256 in the manifest and the prereg entry), the seeds and MANIFEST.json
(sha256 and size of every file) are. Regeneration is deterministic, so this reproduces every file byte for byte:

    uv run python benchmark/ec_s4/v4/r2_stored_materialise.py [--dir D]   # D defaults to out/r2_stored/cases_20261212

It regenerates every case with r2_stored.rows() (the generate phase's own rows), writes its files under D, and
checks: each regenerated row's fields and each file's sha256 and size equal the manifest's; the bytes written read
back to the same sha256; no manifest case or file is missing; no file under D is outside the manifest (MANIFEST.json,
README.md and .gitignore aside). Exit 0 only if all hold; MANIFEST.json itself is never written. This is a separate
file so that r2_stored.py stays byte-identical to the generator the manifest and the prereg entry pin.

r2_stored_run.py and r2_stored_j0.py call require() before they read any case and refuse with this command if D
is not materialised. D must hold the committed MANIFEST.json (copy it there for a directory other than the
default).
"""
from __future__ import annotations

import argparse
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import r2_stored as RS  # noqa: E402

DEFAULT = HERE / "out" / "r2_stored" / "cases_20261212"
NOT_CASES = {"MANIFEST.json", "README.md", ".gitignore"}
FIELDS = ("group", "seed_flux", "ops", "desc", "truth", "gen_seed", "truth_seed", "style", "path", "system", "name")


def command(d: Path) -> str:
    return f"uv run python benchmark/ec_s4/v4/r2_stored_materialise.py --dir {d}"


def listed(m: dict) -> dict:
    """{relative path: (sha256, bytes)} of every file in the manifest."""
    return {f["path"]: (f["sha256"], f["bytes"]) for r in m["cases"] for f in r["files"].values()}


def materialise(d: Path, rows=None, log=print):
    """Regenerate every case into d and check it against d/MANIFEST.json. Returns (cases written, problems)."""
    m = RS.manifest(d)
    want = {(r["set"], r["id"]): r for r in m["cases"]}
    files = listed(m)
    bad, seen, written = [], set(), set()
    for row, data in (rows if rows is not None else RS.rows()):
        k = (row["set"], row["id"])
        if k not in want:
            bad.append(f"{k}: regenerated but not in the manifest")
            continue
        seen.add(k)
        w = want[k]
        bad += [f"{k}: {f} {row.get(f)!r} != manifest {w.get(f)!r}" for f in FIELDS if row.get(f) != w.get(f)]
        if set(data) != set(w["files"]):
            bad.append(f"{k}: files {sorted(data)} != manifest {sorted(w['files'])}")
        for n, v in data.items():
            wf = w["files"].get(n)
            if wf is None:
                continue
            if (RS.sha256(v), len(v)) != (wf["sha256"], wf["bytes"]):
                bad.append(f"{wf['path']}: regenerated sha256 / size differ from the manifest")
                continue
            p = d / wf["path"]
            p.parent.mkdir(parents=True, exist_ok=True)
            p.write_bytes(v)
            if RS.sha256(p.read_bytes()) != wf["sha256"]:
                bad.append(f"{wf['path']}: bytes on disk differ from the manifest after writing")
            written.add(wf["path"])
        if len(seen) % 1000 == 0:
            log(f"[{time.strftime('%H:%M:%S')}] {len(seen)} cases")
    bad += [f"{k}: in the manifest, not regenerated" for k in sorted(set(want) - seen)]
    bad += [f"{p}: in the manifest, not written" for p in sorted(set(files) - written)
            if (p.split("/")[0], p.split("/")[1]) in seen]
    extra = sorted(p.relative_to(d).as_posix() for p in d.rglob("*") if p.is_file()) if d.exists() else []
    bad += [f"{p}: on disk, not in the manifest" for p in extra if p not in files and p not in NOT_CASES]
    return len(seen), bad


def problems(d: Path, sha=False):
    """Why d is not materialised (empty list if it is): every manifest file present with its size (and sha256 if
    sha), no other file. Cheap without sha; the runners check each file's sha256 again when they read it."""
    if not (d / "MANIFEST.json").exists():
        return [f"{d}/MANIFEST.json missing"]
    files = listed(RS.manifest(d))
    out = []
    for p, (h, n) in files.items():
        q = d / p
        if not q.is_file():
            out.append(f"{p}: missing")
        elif q.stat().st_size != n or (sha and RS.sha256(q.read_bytes()) != h):
            out.append(f"{p}: differs from the manifest")
    on_disk = {p.relative_to(d).as_posix() for p in d.rglob("*") if p.is_file()}
    out += [f"{p}: not in the manifest" for p in sorted(on_disk - set(files) - NOT_CASES)]
    return out


def require(d: Path):
    """Refuse (SystemExit with the command to run) unless d holds every case file of its manifest."""
    bad = problems(d)
    if bad:
        raise SystemExit(f"{d} is not materialised ({len(bad)} problems, first: {bad[0]}). The case files are not "
                         f"in git; write them, checked against MANIFEST.json, with:\n    {command(d)}")


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--dir", default=str(DEFAULT))
    a = ap.parse_args(argv)
    d = Path(a.dir)
    t0 = time.monotonic()
    n, bad = materialise(d, log=lambda s: print(s, flush=True))
    print(f"materialised {n} cases into {d} in {time.monotonic() - t0:.0f}s: {len(bad)} problems")
    for b in bad[:50]:
        print(" ", b)
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()
