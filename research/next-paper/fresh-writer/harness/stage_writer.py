"""Stage the fresh writer's clean-room input for a list of units, or refuse.

Usage:
  uv run python research/next-paper/fresh-writer/harness/stage_writer.py --units units.json --out /tmp/fw/<run>
      --map /tmp/fw/<run>.ids.json [--brief brief.md] [--seed N]
  uv run python research/next-paper/fresh-writer/harness/stage_writer.py --tenii --out ... --map ...

units.json is a JSON list of unit keys (`uid #ci`, as in data/references.json). --tenii takes the arm-10.ii units
(their store statements' keys). Nothing here spawns anything: the `office spawn` command is printed.

What it writes into --out (which must be empty, outside the repository and free of bundle ids):
  common/specs/<id>.json     the unit's spec as the checker reads it, top-level `name` dropped and the per-claim
                             `true`, `expect`, `why` redacted (build_10ii.spec_file);
  common/lib/PhysVerify/Scheme.lean   the library with proofs as `sorry` and comments removed (build_10ii.lib_files);
  common/claimkinds-excerpt.md, common/spec-format-excerpt.md   the excerpts arm 10.ii quotes (its CLAIMKINDS,
                             SPECFORMAT line ranges, through build_v2.md_excerpt);
  tasks.md                   one line per unit: neutral id, spec file, claim field, the claim kind with its gloss
                             from the registry, and whether to state the claim or that it fails;
  schema.md                  the output schema, statements.json, and the Lean context the statements are read in.
Ids are neutral (w01, w02, ... in a seeded order); the id -> unit map goes to --map, outside --out.

Input dedup: two units whose writer input is the same are staged once. The input key of a unit is the sha256 of its
staged spec bytes (B.spec_file, as written here) and its task line with the neutral id removed (the id column and the
id in the spec path); units with one key form a group, staged under the first unit key of the group in sorted order.
The --map file is the stage manifest: {"ids": {id: unit key}, "duplicates": {id: [every unit key of its group]},
"input_sha256": {id: key}}; equiv.py scores the one fresh statement of an id against every unit of its group.

Refusals (exit 1, --out removed): the arm-10.ii folder fails its registered hashes (stage_10ii.verify: the builder
and excerpts reused here are the registered ones); a staged file is not byte-identical to what was planned; a unit's
claim kind is not quoted in the claim-kinds excerpt; the scan finds a forbidden token in any staged path or byte:
build_v2.FORBIDDEN (outside a library identifier), build_10ii.EXTRA_FORBIDDEN, a bundle id, or WRITER_FORBIDDEN
(the statement template `0 < lam`, the writers' names, the statement-table document, the shape of a store
statement), or the full text of any store or reference statement.
"""

from __future__ import annotations

import argparse
import json
import random
import re
import shlex
import shutil
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import store_units as SU  # noqa: E402

B = SU.B
ROOT = SU.ROOT
STAGE10 = B._load("harness_stage_10ii", SU.ARM / "stage_10ii.py")
stage_run = STAGE10.stage_run
SEED = 20261215
TITLE = "Lean statement writing"
OUTPUT = "statements.json"
WRITER_FORBIDDEN = ["0 < lam", "0<lam", "lean_cert", "lean-certificates", "sign_cover", "lean_measured", "lean_readback",
                    "(fun w : Fin 5 → ℝ =>", "Scheme.NonnegComb (fun", "Scheme.TVD (fun", "Conserves (fun q",
                    "LocalMaxPrinciple (fun w", "MonotoneOn3 (fun", "known restricted", "reference statement",
                    # the statement table of docs/lean-certificates.md (its positivity and conservation rows)
                    "for every lam > 0", "nu = a lam in", "Conserves D (H - u_i)"]
CLAIM_KEYS = {"positive_under_cfl": "claims.positive_cfl", "tvd_under_cfl": "claims.tvd_cfl",
              "local_max_principle_under_cfl": "claims.tvd_cfl", "monotone_under_cfl": "claims.monotone_cfl"}

SCHEMA = """# Output: statements.json

Write one JSON object to `statements.json`, one entry per task id in `tasks.md`:

```json
{
  "w01": {"statement": "<one Lean 4 term of type Prop>", "notes": "<anything you want to say about it>"},
  "w02": {"statement": "...", "notes": "..."}
}
```

- `statement` is the theorem statement only: no `theorem` keyword, no name, no proof, no `:=`.
- It is read in this context, exactly:

  ```lean
  import PhysVerify.Scheme
  open PhysVerify PhysVerify.Scheme
  ```

  The module is `common/lib/PhysVerify/Scheme.lean` (proofs removed). Use its definitions as they are; define
  nothing new.
- Write the statement in the spec's own data: numbers as exact rationals, the update or flux written out as a real
  expression. Where the task says to state that the claim fails, write a statement that says so.
- Every id of `tasks.md` must be present. Use `notes` for any doubt about the spec or the claim.
"""


def units_of(args) -> list[str]:
    if args.tenii:
        st = B.store()
        return sorted(f"{u['uid']} #{u['ci']}" for u in B.tagged(B.select(st)))
    return json.loads(args.units.read_text())


def neutral_ids(keys: list[str], seed: int) -> dict[str, str]:
    order = sorted(keys)
    random.Random(seed).shuffle(order)
    return {f"w{i + 1:02d}": k for i, k in enumerate(order)}


ID_HOLE = "<id>"


def input_key(ref: dict, spec_bytes: bytes) -> str:
    """sha256 of what the writer is given for one unit: the staged spec bytes and the task line without its id."""
    import hashlib
    return hashlib.sha256(spec_bytes + b"\n" + task_line(ID_HOLE, ref).encode()).hexdigest()


def dedup(keys: list[str], refs: dict, specs: dict) -> dict[str, list[str]]:
    """{representative unit key: [every unit key with the same input key]}, the representative being the first in
    sorted order; specs is {uid: spec} as sign_cover.unit_specs returns it."""
    groups: dict[str, list[str]] = {}
    for k in sorted(keys):
        groups.setdefault(input_key(refs[k], B.spec_file(specs[ref_uid(k)])), []).append(k)
    return {g[0]: g for g in groups.values()}


def task_line(nid: str, ref: dict) -> str:
    from physverify.claimkinds import KINDS
    kind = ref["claim"]
    field = CLAIM_KEYS.get(kind, "(no parameter)")
    what = "state that this claim FAILS for this spec" if ref["verdict"] == "REFUTED" else "state the claim"
    return f"| {nid} | common/specs/{nid}.json | {field} | `{kind}`: {KINDS[kind]['gloss']} | {what} |"


def plan(ids: dict[str, str], refs: dict, specs: dict) -> dict[str, bytes]:
    from physverify.claimkinds import KINDS  # noqa: F401  (the gloss is read in task_line)
    files = {f"common/{k}": v for k, v in B.lib_files().items()}
    files["common/claimkinds-excerpt.md"] = B.build_v2.md_excerpt(*B.CLAIMKINDS)
    files["common/spec-format-excerpt.md"] = B.build_v2.md_excerpt(*B.SPECFORMAT)
    rows = []
    for nid, key in sorted(ids.items()):
        ref = refs[key]
        files[f"common/specs/{nid}.json"] = B.spec_file(specs[ref_uid(key)])
        rows.append(task_line(nid, ref))
    files["tasks.md"] = ("# Tasks\n\nFor each row: read the spec, and write ONE Lean statement that says what the "
                         "named claim kind claims for this spec (or, where the last column says so, that the claim "
                         "fails). The claim kinds are defined in `common/claimkinds-excerpt.md`, the spec fields in "
                         "`common/spec-format-excerpt.md`.\n\n| id | spec | claim parameter | claim kind | task |\n"
                         "|---|---|---|---|---|\n" + "\n".join(rows) + "\n").encode()
    files["schema.md"] = SCHEMA.encode()
    return files


def ref_uid(key: str) -> str:
    return key.rsplit(" #", 1)[0]


def scan(root: Path, staged: list[str], secrets: list[str]) -> list[str]:
    """Every staged path and byte: the 10.ii scan (build_v2 tokens, EXTRA_FORBIDDEN, bundle ids) plus WRITER_FORBIDDEN
    and every secret text (store and reference statements)."""
    allowed = B.build_v2.lib_identifiers()
    hits = []
    for rel in staged:
        text = (root / rel).read_bytes().decode("utf-8", errors="replace")
        for name, t in ((f"path {rel}", rel), (rel, text)):
            hits += [f"{name}: bundle id {m.group().decode()!r}" for m in STAGE10.BUNDLE_ID.finditer(t.encode())]
            hits += stage_run.scan_forbidden(name, t, allowed)
            hits += [f"{name}: forbidden {tok!r}" for tok in B.EXTRA_FORBIDDEN + WRITER_FORBIDDEN if tok in t]
            hits += [f"{name}: holds a store or reference statement" for s in secrets if s in t]
    return hits


def claim_quoted(refs: dict, ids: dict, excerpt: bytes) -> list[str]:
    text = excerpt.decode()
    return [f"{nid}: claim kind {refs[k]['claim']} is not in the claim-kinds excerpt" for nid, k in ids.items()
            if f'"{refs[k]["claim"]}"' not in text]


def manifest(keys: list[str], refs: dict, specs: dict, seed: int = SEED) -> dict:
    """The stage manifest: neutral ids for the distinct inputs, each id's group of unit keys, each id's input key."""
    groups = dedup(keys, refs, specs)
    ids = neutral_ids(list(groups), seed)
    return {"ids": ids, "duplicates": {nid: groups[k] for nid, k in ids.items()},
            "input_sha256": {nid: input_key(refs[k], B.spec_file(specs[ref_uid(k)])) for nid, k in ids.items()}}


def stage(keys: list[str], out: Path, seed: int = SEED) -> tuple[dict, list[str]]:
    """(stage manifest, problems). On any problem nothing is left in out."""
    if out.exists() and any(out.iterdir()):
        return {}, [f"{out} exists and is not empty"]
    bad = [f"arm 10.ii: {x}" for x in STAGE10.verify()]
    refs = json.loads((HERE / "data" / "references.json").read_text())["references"]
    missing = [k for k in keys if k not in refs]
    if bad or missing:
        return {}, bad + [f"no reference for {k}" for k in missing]
    specs = B.sign_cover().unit_specs({ref_uid(k) for k in keys})
    man = manifest(keys, refs, specs, seed)
    ids = man["ids"]
    files = plan(ids, refs, specs)
    bad += claim_quoted(refs, ids, files["common/claimkinds-excerpt.md"])
    for rel, data in sorted(files.items()):
        p = out / rel
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_bytes(data)
    staged = stage_run.files_under(out)
    if staged != sorted(files, key=str.encode):
        bad.append(f"staged files {staged} are not the planned ones")
    bad += [f"{rel}: not byte-identical to the plan" for rel in staged
            if rel in files and (out / rel).read_bytes() != files[rel]]
    secrets = sorted({r[f] for r in refs.values() for f in ("statement", "source_statement")})
    bad += scan(out, staged, secrets)
    if bad:
        shutil.rmtree(out, ignore_errors=True)
    return man, bad


def spawn_command(out: Path, brief: Path | None) -> str:
    files = " ".join(f"--file {shlex.quote(str(out / x))}" for x in ("common", "tasks.md", "schema.md"))
    task = shlex.quote(str(brief)) if brief else "<the writer brief>"
    return f"office spawn {stage_run.CODEX_FLAGS} --title {shlex.quote(TITLE)} --output {OUTPUT} --task-file {task} {files}"


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    g = ap.add_mutually_exclusive_group(required=True)
    g.add_argument("--units", type=Path)
    g.add_argument("--tenii", action="store_true")
    ap.add_argument("--out", type=Path, required=True)
    ap.add_argument("--map", type=Path, required=True)
    ap.add_argument("--brief", type=Path)
    ap.add_argument("--seed", type=int, default=SEED)
    a = ap.parse_args(argv)
    out, mp = a.out.resolve(), a.map.resolve()
    for p, what in ((out, "--out"), (mp, "--map")):
        if p == ROOT or ROOT in p.parents:
            print(f"REFUSED: {what} {p} is inside the repository")
            return 1
    if mp == out or out in mp.parents:
        print("REFUSED: --map must be outside --out (the writer must not see the id map)")
        return 1
    if STAGE10.BUNDLE_ID.search(str(out).encode()) or re.search(r"pre-?fix|target|decoy", str(out)):
        print(f"REFUSED: the staging path {out} names a bundle id or a role; use a neutral run id")
        return 1
    keys = units_of(a)
    man, bad = stage(keys, out, a.seed)
    if bad:
        print("REFUSED:")
        print("\n".join(bad))
        return 1
    mp.parent.mkdir(parents=True, exist_ok=True)
    mp.write_text(json.dumps(man, indent=1, ensure_ascii=False, sort_keys=True) + "\n")
    print(f"staged {len(man['ids'])} distinct inputs for {len(keys)} units in {out} (common/, tasks.md, schema.md); "
          "byte-identical to the plan; scan: 0 hits")
    print(f"id map: {mp} (keep it away from the session)")
    print("spawn (not run here):")
    print("  " + spawn_command(out, a.brief))
    if not a.brief:
        print("  (no --brief given: the writer brief is not part of this harness)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
