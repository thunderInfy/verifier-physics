"""Stage the fresh writer's clean-room input for a list of units, or refuse.

Usage:
  uv run python research/next-paper/seeded-referee/harness/stage_writer.py --units units.json --out /tmp/fw/<run>
      --map /tmp/fw/<run>.ids.json [--brief brief.md] [--seed N]
  uv run python research/next-paper/seeded-referee/harness/stage_writer.py --tenii --out ... --map ...

units.json is a JSON list of unit keys (`uid #ci`, as in data/references.json). --tenii takes the arm-10.ii units
(their store statements' keys). Nothing here spawns anything: the `office spawn` command is printed.

What it writes into --out (which must be empty, outside the repository and free of bundle ids):
  common/specs/<id>.json     the unit's spec as the checker reads it, top-level `name` dropped and the per-claim
                             `true`, `expect`, `why` redacted (build_10ii.spec_file);
  common/lib/PhysVerify/Scheme.lean   the library with proofs as `sorry` and comments removed (build_10ii.lib_files);
  common/claimkinds-excerpt.md, common/spec-format-excerpt.md   the excerpts arm 10.ii quotes (its CLAIMKINDS,
                             SPECFORMAT line ranges, through build_v2.md_excerpt);
  common/functions.md        (revision 9) the spec language's functions, abs, min, max and minmod: the header and
                             those rows of the function table of docs/spec-format.md, nothing else (FUNCTIONS,
                             through build_v2.md_excerpt);
  tasks.md                   one line per unit, PREREG-S section 5 (v3): neutral id, spec file, claim kind (registry
                             name), verdict ("holds" / "fails"), statement kind (the stratum), the conclusion to use
                             (select_pilot.conclusion: the predicate, "an identity" or "an inequality 0 ≤ Q");
  schema.md                  the output schema, statements.json, and the Lean context the statements are read in.
Ids are neutral (w01, w02, ... in a seeded order); the id -> unit map goes to --map, outside --out.

Input dedup: two units whose writer input is the same are staged once. The input key of a unit is
`select_pilot.input_sha256` itself (imported, not copied): the staged spec bytes, a newline, and the task line
without tag and spec path. The stager refuses if its staged bytes or visible task line are not what that function
hashes. Units with one key form a group, staged under the first unit key of the group in sorted order.
The --map file is the stage manifest: {"ids": {id: unit key}, "duplicates": {id: [every unit key of its group]},
"input_sha256": {id: key}}; equiv.py scores the one fresh statement of an id against every unit of its group.

Refusals (exit 1, --out removed): the arm-10.ii folder fails its registered hashes (stage_10ii.verify: the builder
and excerpts reused here are the registered ones); a unit's check is not a population stratum; a staged file is not
byte-identical to what was planned; a staged spec or task line is not what select_pilot.input_sha256 hashes; a unit's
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
- Numbers as exact rationals; the update or flux written out as a real expression. Where the task says to state that
  the claim fails, write a statement that says so.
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


SP = B._load("harness_select_pilot", SU.FW / "select_pilot.py")   # the population's own code (one implementation; frozen fresh-writer/, read only)
# PREREG-S section 5: 10.ii's lines of physverify/claimkinds.py plus 61-67 (`entropy_stable_tadmor`, the claim of
# the entropy refutations); without them the 3 entropy units are refused (claim kind not quoted)
_T, _I, _P = B.CLAIMKINDS
CLAIMKINDS = (_T, _I, _P[:2] + [("physverify/claimkinds.py", 61, 67, "python", "entropy_stable_tadmor")] + _P[2:])
BY_CHECK = {c: s for s, cs in SP.STRATA.items() for c in cs}


def pop_unit(ref: dict) -> dict:
    """The fields of select_pilot's unit record that its writer-input hash reads (claims, verdict, stratum, check),
    for one harness unit. Raises KeyError for a check outside the population's strata."""
    lmp = ref["claim"] == "local_max_principle_under_cfl" and ref["lean_check"] == "tvd_harten"
    return {"claims": [ref["claim"]], "status": ref["verdict"], "check": ref["lean_check"],
            "stratum": SP.LMP if lmp else BY_CHECK[ref["lean_check"]]}


def task_fields(ref: dict, spec: dict) -> list[str]:
    """PREREG-S section 5's task-line columns after tag and spec path: claim kind(s), "holds" / "fails", statement
    kind (the stratum), the conclusion to use. stage() checks that these, hashed with the staged spec bytes, give
    select_pilot.input_sha256 exactly, so the line the writer reads is the line the population hashes."""
    u = pop_unit(ref)
    return [" ".join(sorted(u["claims"])), "holds" if u["status"] == "VERIFIED" else "fails", u["stratum"],
            SP.conclusion(u["stratum"], u["check"], spec)]


def input_key(ref: dict, spec: dict) -> str:
    """The writer input of one unit: select_pilot.input_sha256 itself (staged spec bytes, a newline, the task line
    without tag and path); spec is the unit's spec as sign_cover.unit_specs returns it."""
    return SP.input_sha256(pop_unit(ref), spec)


def dedup(keys: list[str], refs: dict, specs: dict) -> dict[str, list[str]]:
    """{representative unit key: [every unit key with the same input key]}, the representative being the first in
    sorted order; specs is {uid: spec} as sign_cover.unit_specs returns it."""
    groups: dict[str, list[str]] = {}
    for k in sorted(keys):
        groups.setdefault(input_key(refs[k], specs[ref_uid(k)]), []).append(k)
    return {g[0]: g for g in groups.values()}


def task_line(nid: str, ref: dict, spec: dict) -> str:
    return f"| {nid} | common/specs/{nid}.json | " + " | ".join(task_fields(ref, spec)) + " |"


def line_problems(ids: dict[str, str], refs: dict, specs: dict) -> list[str]:
    """The staged bytes and the visible task line must be what select_pilot hashes (one implementation of the hash;
    a format drift between the two is a refusal, not a silent change of key)."""
    import hashlib
    bad = []
    for nid, key in sorted(ids.items()):
        ref, spec = refs[key], specs[ref_uid(key)]
        if B.spec_file(spec) != SP.staged_spec(spec):
            bad.append(f"{nid}: staged spec bytes differ from select_pilot.staged_spec")
        mine = hashlib.sha256(B.spec_file(spec) + b"\n" + " | ".join(task_fields(ref, spec)).encode()).hexdigest()
        if mine != input_key(ref, spec):
            bad.append(f"{nid}: the task line shown is not the one select_pilot.input_sha256 hashes")
    return bad


TASKS_HEAD = ("# Tasks\n\nFor each row: read the spec, and write ONE Lean statement about it. Columns: the claim kind "
              "(defined in `common/claimkinds-excerpt.md`; the spec fields are in `common/spec-format-excerpt.md`); "
              "the verdict (\"holds\": state the claim for this spec; \"fails\": state that the claim fails for this "
              "spec); the statement kind; the conclusion to use (a predicate of `common/lib/PhysVerify/Scheme.lean`, "
              "or \"an identity\" / \"an inequality 0 ≤ Q\").\n\n"
              "| id | spec | claim kind | verdict | statement kind | conclusion |\n|---|---|---|---|---|---|\n")


# Revision 9: the spec language's functions (`minmod` above all: the specs use it and no other staged file defines
# it), quoted from the repository with file:line, the same for every run. Not in schema.md, whose staged sha256 is
# pinned (PREREG-S section 15). ANCHORS must be in the quoted lines, else the stager refuses (a moved line range).
# Revision 9 follow-up: only the spec-format.md table (its header and the abs, min / max, minmod rows); the
# physverify/expr.py docstring quoted before named the checker's internals (the AST, its Lean mirror, sign_cells) and
# is no writer input. That the two state the same minmod is a test (tests/test_fresh_writer_tools.py), not staged.
FUNCTIONS = ("The functions of the spec language",
             "Quoted verbatim from the repository, with file:line: the functions a spec may use in its flux or update, "
             "and how each is read.",
             [("docs/spec-format.md", 234, 238, "text", "Functions")])
FUNCTIONS_ANCHORS = ("| Function | Arguments | Read as | In the exact checks |", "| `abs` | 1 | sqrt(x^2) |",
                     "| `min`, `max` | 2 | (a + b -/+ abs(a - b))/2 |",
                     "| `minmod` | 2 | max(0, min(a, b)) + min(0, max(a, b)) |")


def functions_md() -> bytes:
    """common/functions.md: FUNCTIONS quoted through the same excerpt builder as the other two excerpts."""
    return B.build_v2.md_excerpt(*FUNCTIONS)


def functions_problems(text: bytes) -> list[str]:
    return [f"common/functions.md: the quoted lines no longer contain {a!r}" for a in FUNCTIONS_ANCHORS
            if a not in text.decode()]


def plan(ids: dict[str, str], refs: dict, specs: dict) -> dict[str, bytes]:
    files = {f"common/{k}": v for k, v in B.lib_files().items()}
    files["common/claimkinds-excerpt.md"] = B.build_v2.md_excerpt(*CLAIMKINDS)
    files["common/spec-format-excerpt.md"] = B.build_v2.md_excerpt(*B.SPECFORMAT)
    files["common/functions.md"] = functions_md()
    rows = []
    for nid, key in sorted(ids.items()):
        ref = refs[key]
        files[f"common/specs/{nid}.json"] = B.spec_file(specs[ref_uid(key)])
        rows.append(task_line(nid, ref, specs[ref_uid(key)]))
    files["tasks.md"] = (TASKS_HEAD + "\n".join(rows) + "\n").encode()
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
            "input_sha256": {nid: input_key(refs[k], specs[ref_uid(k)]) for nid, k in ids.items()}}


def stage(keys: list[str], out: Path, seed: int = SEED) -> tuple[dict, list[str]]:
    """(stage manifest, problems). On any problem nothing is left in out."""
    if out.exists() and any(out.iterdir()):
        return {}, [f"{out} exists and is not empty"]
    bad = [f"arm 10.ii: {x}" for x in STAGE10.verify()]
    refs = json.loads((SU.FW_HARNESS / "data" / "references.json").read_text())["references"]
    missing = [k for k in keys if k not in refs]
    outside = [k for k in keys if k in refs and refs[k]["lean_check"] not in BY_CHECK]
    if bad or missing or outside:
        return {}, bad + [f"no reference for {k}" for k in missing] + \
            [f"{k}: check {refs[k]['lean_check']} is not a population stratum" for k in outside]
    specs = B.sign_cover().unit_specs({ref_uid(k) for k in keys})
    man = manifest(keys, refs, specs, seed)
    ids = man["ids"]
    files = plan(ids, refs, specs)
    bad += line_problems(ids, refs, specs)
    bad += claim_quoted(refs, ids, files["common/claimkinds-excerpt.md"])
    bad += functions_problems(files["common/functions.md"])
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
