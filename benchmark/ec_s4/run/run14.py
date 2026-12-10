"""EC stage 4, run 14: run13.py with the A2 tripwire step replaced by the A3' package tripwire (tripwire_a3), in two
parts that are reported separately and never pooled (prereg entry 20261210T153143Z-ec-s4-batch-d-decision.md):

  (a) --known: the 13 known Trixi keys, PRIMARY and S. Every table, count and line says "post hoc on known keys":
      we read these keys, their tripwire hits and the run-13 report before A3' was written.
  (b) --batch-d PATH: batch D, a file in the D7 format given on the command line. This script never looks for it.

Order (fixed; each step runs only if the one before it passed):
  1. guards, before anything else is read: the frozen reader tree (tripwire.check_reader_tree, the Freeze line of
     the latest-dated addendum pin, every earlier pin checked against its sha256); the copy of that tree that
     tripwire_a3 imports (benchmark/ec_s4/a3prime/reader) must have the same tree hash; tripwire_a3.py and
     run/tripwire.py must have the sha256 recorded below. If any guard raises, nothing runs and no key is read.
  2. (b only) the sha256 of the batch D file must equal D_SHA256 (the pin 20261210T180026Z), unless --toy is given;
     on a mismatch D is void, that is written to D_VOID.txt and nothing else runs (part (a) neither). The truth
     script (truth_d.py, truth_d.jl) must have the sha256 of its A-D4b pin (20261210T192817Z). The file must have the
     D7 shape. --toy writes to a separate output dir and labels every output TOY.
  3. (a) the clone at the KEYS.md commit with a clean working tree; the A3' tripwire (tripwire_a3.judge_package) over
     every *.jl under its src/ and ext/; per key, PRIMARY then S, the frozen reader in its own subprocess under
     TIMEOUT_S; the counted verdict is tripwire_a3.combine(tripwire, reader); then the M4 finding as in run 13.
  4. (b) each package of D written into its own temp dir; the A3' tripwire per package, over that package's src/
     and ext/ only (D6: one key's overloads cannot touch another key); per key, PRIMARY then S, the frozen reader
     on its package's src/ in its own subprocess under TIMEOUT_S; counted verdict as in (a).
  5. (b) truth per key: truth_d.run (D4 as amended by A-D4 and A-D4b; exclusion reasons multi-valued, in D4's order).
  6. (b) report: per-key table; false VERIFIED and false REFUTED first, with the label/check disagreement line next
     to them; counts truth x verdict per reading (all keys, and the own_idiom row); exclusions by reason (A-D4, and
     the pre-amendment reading as a secondary column); the power bar on D and on the own_idiom row. The D5 label and
     the named gap sentence of the follow-up (b) stand next to every D count.
No score (Brier, log score, accuracy) is computed here and the predictions files are not read: scoring is a later
step, and an UNDERPOWERED row gets no such headline at all (JSON: "headline_scores_allowed": false).

Usage: uv run python benchmark/ec_s4/run/run14.py --known [--clone PATH] [--out13 DIR]
       uv run python benchmark/ec_s4/run/run14.py --batch-d PATH [--toy] [--out DIR] [--julia PATH]
       (internal) run14.py --one KEYJSON --reading R --clone PATH --result FILE
                  run14.py --one-d KEYJSON --reading R --pkg-dir DIR --result FILE
                  run14.py --m4 PATH --system S --reading R --clone PATH --result FILE
"""
from __future__ import annotations

import argparse
import hashlib
import importlib.util
import json
import platform
import shutil
import subprocess
import sys
import tempfile
import time
from pathlib import Path, PurePosixPath

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
READER_DIR = ROOT / "benchmark" / "ec_s4" / "reader"
A3_DIR = ROOT / "benchmark" / "ec_s4" / "a3prime"
A3_READER = A3_DIR / "reader"
TRUTH_DIR = ROOT / "benchmark" / "ec_s4" / "batch_d"
KEYS_JSON = ROOT / "benchmark" / "ec_s4" / "keys" / "KEYS.json"
DEFAULT_CLONE = Path("/home/quetictech/office-persist/structure_grep_clones/trixi-framework__Trixi.jl")
CLONE_COMMIT = "bf8b8f74d37311527e0cd5a83a212543689bb077"     # KEYS.md line 199, as run13.py
REPO = "trixi-framework/Trixi.jl"
OUT13 = HERE / "out14_13"
OUT_D = HERE / "out14_d"
OUT_TOY = HERE / "out14_toy"

TIMEOUT_S = 20 * 60          # run13.py's wall clock per key per reading, unchanged
READINGS = ("PRIMARY", "S")
DIRECTION13 = {"integer orientation": "orientation", "normal vector": "normal"}
VERDICTS = ("VERIFIED", "REFUTED", "UNKNOWN")
TRUTHS = ("EC", "not EC", "excluded")

# pins this script checks before anything runs
D_SHA256 = "afb007252a6ab7e2b852d081ccf495b8c6dd511196c667d130b0a8f9c54fb836"   # prereg 20261210T180026Z
CODE_SHA256 = {   # the A3' package tripwire as frozen with A3' (C3 / C4 ran on it) and the A2 scan it loads
    "benchmark/ec_s4/a3prime/tripwire_a3.py": "4f3c3fd4d2bef5c9e1875dd64711922555a944addb2e6f7367057ff7c2bf04c6",
    "benchmark/ec_s4/run/tripwire.py": "9450df121484261c6248bca3408864413ba3d7afbae95443c0b167b5708a6575",
}
TRUTH_SHA256 = {  # prereg 20261210T192817Z-ec-s4-batch-d-truth-script-pin-a-d4b.md
    "benchmark/ec_s4/batch_d/truth_d.py": "20dbc4135e9f37c25263e8e3d3488ef8de4ca52ca45cb7fb2fb41743cb3073be",
    "benchmark/ec_s4/batch_d/truth_d.jl": "5990d7ef736874bdd7e179de1eccbd7db635a2145c52c38965e05680ef63e50a",
}

POSTHOC = "post hoc on known keys"
D5 = "authored, not harvested; one author, a model like the reader's"
D5_RISK = ("the author is a model of the same family as the one that wrote and reviewed the reader, so blind spots "
           "shared by the two are a risk this batch cannot measure")
GAP = ("named gap: D does not test near-diagonal formula-switch bugs (no key of D has as its only error a wrong "
       "series or a wrong switch point within 5% of the diagonal)")
D_CAPTION = f"Batch D: {D5} ({D5_RISK}); {GAP}."
TOY_LABEL = "TOY (our own toy keys in batch D's format, not batch D)"
D_TAG = f"[D5: {D5}; not tested: near-diagonal formula-switch bugs]"     # next to every D count line
UNDERPOWERED_TEXT ="UNDERPOWERED: no Brier score, log score or accuracy is given as a headline for this row anywhere"
KEY_FIELDS = ("pkg", "file", "line", "name", "system", "direction", "intended", "own_idiom", "idioms")

for p in (str(READER_DIR), str(HERE)):
    if p not in sys.path:
        sys.path.insert(0, p)


class Refused(RuntimeError):
    """A guard or a pin failed: nothing runs."""


class DVoid(Refused):
    """The batch D file does not match its pin: D is void."""


def sha256_file(path: Path) -> str:
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def git(*a, cwd=None) -> str:
    return subprocess.run(["git", *a], capture_output=True, text=True, cwd=cwd, check=True).stdout.strip()


# ---------------------------------------------------------------------------------------------------- 1. guards

def guards() -> dict:
    """Step 1. Raises Refused (or tripwire.ReaderTreeMismatch) unless the reader, its tripwire_a3 copy and the
    tripwire code are the frozen ones. Leaves no reader module imported, so tripwire_a3 can load cleanly after."""
    import tripwire as T
    try:
        tree = T.check_reader_tree()
        pin = T.enforced_pin()
        got = {"files": T.files_tree_hash(A3_READER)}
        head = T.git_head_tree(ROOT, str(A3_READER.relative_to(ROOT)))
        if head is not None:
            got["git HEAD"] = head
        bad = {k: v for k, v in got.items() if v != tree}
        if bad:
            raise T.ReaderTreeMismatch(f"tripwire_a3's reader copy {A3_READER.relative_to(ROOT)} {bad} != frozen "
                                       f"{tree}: refusing to read any key")
    finally:
        for m in ("tripwire", "ec_jl"):
            sys.modules.pop(m, None)
    code = {}
    for rel, want in CODE_SHA256.items():
        have = sha256_file(ROOT / rel)
        if have != want:
            raise Refused(f"{rel} sha256 {have} != {want} (the A3' tripwire as frozen): refusing to read any key")
        code[rel] = have
    return {"reader_tree": tree, "guard_pin": pin.describe(), "a3_reader_copy": got, "code_sha256": code}


def load_tripwire_a3():
    """tripwire_a3 (A3' package tripwire; it loads the frozen A2 scan with the frozen ec_jl, then its reader copy,
    whose tree the guard has checked equals the frozen one). Main process only: key reads run in subprocesses that
    import the frozen reader directly."""
    if str(A3_DIR) not in sys.path:
        sys.path.insert(0, str(A3_DIR))
    import tripwire_a3 as TW
    return TW


# ------------------------------------------------------------------------------------------ file sets and subprocess

def load_tree(root: Path, sub: str) -> dict:
    return {str(p.relative_to(root)): p.read_text(encoding="utf-8", errors="replace")
            for p in sorted((Path(root) / sub).rglob("*.jl"))}


def run_sub(args: list, result: Path, timeout: int):
    """Run this script with `args` in a subprocess under `timeout` seconds of wall clock: (result or None, wall s,
    error text or None)."""
    t0 = time.monotonic()
    cmd = [sys.executable, str(Path(__file__).resolve())] + args + ["--result", str(result)]
    try:
        cp = subprocess.run(cmd, capture_output=True, text=True, timeout=timeout)
    except subprocess.TimeoutExpired:
        return None, round(time.monotonic() - t0, 3), "timeout"
    wall = round(time.monotonic() - t0, 3)
    if cp.returncode != 0 or not result.exists():
        return None, wall, f"exit {cp.returncode}: {cp.stderr[-4000:]}"
    return json.loads(result.read_text()), wall, None


def _check(files: dict, path: str, system: str, line, name, reading, direction, key_id) -> dict:
    """The frozen reader (benchmark/ec_s4/reader) on one key. Subprocess only."""
    import ec_check as C
    assert Path(C.__file__).resolve().parent == READER_DIR, C.__file__
    r = C.check_key(files, path, system, line=line, name=name, reading=reading, direction=direction, key_id=key_id)
    r["harness"] = {"files_given": len(files)}
    return r


def _one(key: dict, reading: str, clone: Path) -> dict:
    return _check(load_tree(clone, "src"), key["path"], key["system"], key["line"], key["name"], reading,
                  DIRECTION13.get(key["direction"]), key["key_id"])


def _one_d(key: dict, reading: str, pkg_dir: Path) -> dict:
    return _check(load_tree(pkg_dir, "src"), key["file"], key["system"], key["line"], key["name"], reading,
                  key["direction"], f"{key['pkg']}:{key['name']}")


def _m4(path: str, system: str, reading: str, clone: Path) -> dict:
    import ec_m4 as M
    assert Path(M.__file__).resolve().parent == READER_DIR, M.__file__
    files = load_tree(clone, "src")
    v, why, kr = M.read_function(files, path, system, "cons2entropy", reading=reading)
    out = {"path": path, "system": system, "reading": reading, "function": "cons2entropy", "reason": why}
    if why is None:
        m3 = [x.rf for x in M.m3_entropy_vars(kr)]
        out["comparison"] = M.compare_entropy_vars([x.rf for x in v], m3)
        out["v_source"] = [repr(x.rf) for x in v]
    return out


def counted_verdict(TW, tw: dict, r: dict | None, err: str | None) -> tuple[dict, dict]:
    """(reader summary, counted verdict) of one key reading; a harness failure is the reader's UNKNOWN."""
    if r is None:
        reason = "timeout" if err == "timeout" else "harness error"
        r = {"verdict": "UNKNOWN", "reason": reason, "tags": [], "certificate": {"reason_code": reason}}
    reader = {"verdict": r["verdict"], "reason": r["reason"], "reason_code": r["certificate"].get("reason_code"),
              "tags": r["tags"]}
    return reader, TW.combine(tw, r)


def _tw_public(tw: dict) -> dict:
    return {k: tw[k] for k in ("a2_fired", "fired", "remaining", "discharged", "scope_line", "preference_settings",
                               "tags")}


# ------------------------------------------------------------------------------------------- (a) the 13 known keys

def in_stage_keys() -> list:
    return [k for k in json.loads(KEYS_JSON.read_text())["keys"] if k.get("status") == "in"]


def safe_name(key: dict) -> str:
    return f"{Path(key['path']).stem}_L{key['line']}_{key['name']}"


def check_clone(clone: Path) -> tuple[str, str]:
    head = git("-C", str(clone), "rev-parse", "HEAD")
    dirty = git("-C", str(clone), "status", "--porcelain")
    if head != CLONE_COMMIT or dirty:
        raise Refused(f"clone not at the KEYS commit or not clean: HEAD {head}, porcelain {dirty!r}; no key read")
    return head, dirty


def run_known(TW, clone: Path, out: Path, meta: dict) -> dict:
    out.mkdir(parents=True, exist_ok=True)
    head, dirty = check_clone(clone)
    t0 = time.monotonic()
    src, ext = load_tree(clone, "src"), load_tree(clone, "ext")
    tw = TW.judge_package(src, ext)
    tw_rec = {"label": POSTHOC, "files": sorted(src) + sorted(ext), **tw, "wall_s": round(time.monotonic() - t0, 3)}
    (out / "tripwire_a3.json").write_text(json.dumps(tw_rec, indent=1, default=str) + "\n")
    print(f"[{POSTHOC}] A3' tripwire: A2 hits {len(tw['a2_hits'])}, discharged {len(tw['discharged'])}, remaining "
          f"{len(tw['remaining'])}, fired={tw['fired']}", flush=True)
    keys = in_stage_keys()
    assert len(keys) == 13, len(keys)
    rows, tmp = [], out / ".tmp"
    tmp.mkdir(exist_ok=True)
    for i, key in enumerate(keys, 1):
        for reading in READINGS:
            res_file = tmp / f"{i}_{reading}.json"
            res_file.unlink(missing_ok=True)
            r, wall, err = run_sub(["--one", json.dumps(key), "--reading", reading, "--clone", str(clone)],
                                   res_file, TIMEOUT_S)
            reader, counted = counted_verdict(TW, tw, r, err)
            rec = {"label": POSTHOC, "n": i, "key_id": key["key_id"], "reading": reading, "wall_s": wall,
                   "harness_error": err, "reader": reader, "counted": counted, "tripwire_a3": _tw_public(tw),
                   "result": r}
            (out / f"{i:02d}_{safe_name(key)}_{reading}.json").write_text(
                json.dumps(rec, indent=1, default=str) + "\n")
            rows.append({"label": POSTHOC, "n": i, "key_id": key["key_id"], "reading": reading,
                         "verdict": counted["verdict"], "reason": counted["reason"],
                         "reason_code": counted["reason_code"], "tags": counted["tags"],
                         "verdict_text": counted["verdict_text"], "reader_verdict": reader["verdict"],
                         "wall_s": wall, "harness_error": err})
            print(f"[{POSTHOC}] [{i:2d} {reading:7s}] {counted['verdict']:8s} {counted['reason']} ({wall} s)",
                  flush=True)
    m4 = []
    for path, system in dict.fromkeys((k["path"], k["system"]) for k in keys):
        for reading in READINGS:
            res_file = tmp / f"m4_{Path(path).stem}_{reading}.json"
            res_file.unlink(missing_ok=True)
            r, wall, err = run_sub(["--m4", path, "--system", system, "--reading", reading, "--clone", str(clone)],
                                   res_file, TIMEOUT_S)
            rec = r if r is not None else {"path": path, "system": system, "reading": reading, "reason": err}
            rec.update(wall_s=wall, harness_error=err, label=POSTHOC)
            (out / f"m4_{Path(path).stem}_{reading}.json").write_text(json.dumps(rec, indent=1, default=str) + "\n")
            m4.append({k: rec.get(k) for k in ("path", "reading", "reason", "wall_s", "harness_error")}
                      | {"equivalent": (rec.get("comparison") or {}).get("equivalent"), "label": POSTHOC})
    shutil.rmtree(tmp)
    counts = {rd: {v: sum(1 for r in rows if r["reading"] == rd and r["verdict"] == v) for v in VERDICTS}
              for rd in READINGS}
    summary = {"label": POSTHOC, **meta, "clone": str(clone), "clone_commit": head, "clone_clean": not dirty,
               "timeout_s": TIMEOUT_S, "file_set": "reader: every *.jl under the clone's src/; A3' tripwire: src/ "
                                                   "and ext/",
               "tripwire_a3": {k: tw_rec[k] for k in ("a2_fired", "fired", "remaining", "discharged", "scope_line",
                                                      "preference_settings", "wall_s")},
               "counts": {"label": POSTHOC, **counts}, "runs": rows, "m4": m4}
    (out / "SUMMARY.json").write_text(json.dumps(summary, indent=1, default=str) + "\n")
    (out / "SUMMARY.md").write_text(known_md(summary, keys))
    return summary


def known_md(s: dict, keys: list) -> str:
    tw = s["tripwire_a3"]
    L = [f"# EC s4 run 14, part (a): the 13 known keys, {POSTHOC.upper()}", "",
         f"Every line, count and table below is {POSTHOC}: these keys, their tripwire hits and the run-13 report "
         "were read before A3' was written. Not evidence of generality; never pooled with batch D.", "",
         f"- ({POSTHOC}) run14.py sha256 `{s['run14_sha256']}` (the worktree HEAD at start is in SUMMARY.json only: a "
         "branch commit id changes on rebase)",
         f"- ({POSTHOC}) frozen reader tree `{s['reader_tree']}`; {s['guard_pin']}",
         f"- ({POSTHOC}) clone `{REPO}` at `{s['clone_commit']}`, clean = {s['clone_clean']}",
         f"- ({POSTHOC}) Python {s['python']}; TIMEOUT {s['timeout_s']} s wall clock per key per reading",
         f"- ({POSTHOC}) A3' tripwire: A2 fired = {tw['a2_fired']}; after A3': fired = {tw['fired']}, "
         f"{len(tw['discharged'])} discharged, {len(tw['remaining'])} remaining"]
    for h in tw["discharged"]:
        L.append(f"  - ({POSTHOC}) discharged: {h['name']} at {h['where']}: {h['a3']}")
    for h in tw["remaining"]:
        L.append(f"  - ({POSTHOC}) REMAINING: {h['name']} at {h['where']}: {h['a3']}")
    c = s["counts"]
    L += ["", f"## Counts ({POSTHOC})", "", "| reading | VERIFIED | REFUTED | UNKNOWN | label |", "|---|---|---|---|---|"]
    for rd in READINGS:
        L.append(f"| {rd} | {c[rd]['VERIFIED']} | {c[rd]['REFUTED']} | {c[rd]['UNKNOWN']} | {POSTHOC} |")
    L += ["", f"## Per key ({POSTHOC})", "",
          "| # | key | reading | counted verdict | reason | tags | reader alone | wall s | label |",
          "|---|---|---|---|---|---|---|---|---|"]
    for r in s["runs"]:
        k = keys[r["n"] - 1]
        L.append(f"| {r['n']} | {Path(k['path']).name}:{k['line']} {k['name']} ({k['direction']}) | {r['reading']} | "
                 f"{r['verdict']} | {r['reason'] or ''} | {' '.join(r['tags'])} | {r['reader_verdict']} | "
                 f"{r['wall_s']} | {POSTHOC} |")
    L += ["", f"## M4 (cons2entropy vs M3 v) ({POSTHOC})", "",
          "| file | reading | equivalent | reason | wall s | label |", "|---|---|---|---|---|---|"]
    for m in s["m4"]:
        L.append(f"| {m['path']} | {m['reading']} | {m['equivalent']} | {m['reason']} | {m['wall_s']} | {POSTHOC} |")
    return "\n".join(L) + "\n"


# --------------------------------------------------------------------------------------------------- (b) batch D

def load_batch_d(path: Path, toy: bool) -> tuple[dict, str]:
    """Step 2: the sha256 pin (unless toy), then the D7 shape. Raises DVoid / Refused."""
    data_bytes = Path(path).read_bytes()
    sha = hashlib.sha256(data_bytes).hexdigest()
    if not toy and sha != D_SHA256:
        raise DVoid(f"batch D file sha256 {sha} != pinned {D_SHA256}: D is void; nothing run")
    data = json.loads(data_bytes.decode("utf-8"))
    if not isinstance(data, dict) or not isinstance(data.get("packages"), dict) or \
            not isinstance(data.get("keys"), list) or not data["keys"]:
        raise Refused("batch D file is not in the D7 shape {packages: {...}, keys: [...]}")
    for name, files in data["packages"].items():
        if not isinstance(files, dict) or not _safe_part(name):
            raise Refused(f"package {name!r}: not a name -> {{relative path: text}} map")
        for rel, text in files.items():
            if not isinstance(text, str) or not _safe_rel(rel):
                raise Refused(f"package {name!r}: file {rel!r} is not a safe relative path with text")
    for k in data["keys"]:
        missing = [f for f in KEY_FIELDS if f not in k]
        if missing:
            raise Refused(f"key {k.get('pkg')}:{k.get('name')} lacks {missing}")
        if k["pkg"] not in data["packages"] or k["direction"] not in ("orientation", "normal") or \
                k["intended"] not in ("EC", "not EC"):
            raise Refused(f"key {k['pkg']}:{k['name']}: unknown package, direction or intended label")
    return data, sha


def _safe_part(s) -> bool:
    return isinstance(s, str) and s not in ("", ".", "..") and "/" not in s and "\\" not in s and "\0" not in s


def _safe_rel(rel) -> bool:
    if not isinstance(rel, str) or not rel or "\\" in rel or "\0" in rel:
        return False
    p = PurePosixPath(rel)
    return not p.is_absolute() and all(_safe_part(x) for x in p.parts)


def check_truth_pins() -> dict:
    out = {}
    for rel, want in TRUTH_SHA256.items():
        have = sha256_file(ROOT / rel)
        if have != want:
            raise Refused(f"{rel} sha256 {have} != {want} (truth script pin, A-D4b): nothing run")
        out[rel] = have
    return out


def load_truth():
    spec = importlib.util.spec_from_file_location("truth_d", TRUTH_DIR / "truth_d.py")
    mod = importlib.util.module_from_spec(spec)
    sys.modules["truth_d"] = mod
    spec.loader.exec_module(mod)
    return mod


def materialise(packages: dict, root: Path) -> dict:
    """Each package into its own directory under `root`: package name -> directory."""
    dirs = {}
    for i, (name, files) in enumerate(sorted(packages.items()), 1):
        d = root / f"{i:03d}_{name}"
        for rel, text in files.items():
            p = d / rel
            p.parent.mkdir(parents=True, exist_ok=True)
            p.write_text(text, encoding="utf-8")
        dirs[name] = d
    return dirs


def read_d(TW, data: dict, work: Path, out_keys: Path | None = None, label: str = "") -> tuple[list, dict]:
    """Steps 3-4 of (b): materialise, the A3' tripwire per package, the frozen reader per key per reading.
    Returns (one record per key, tripwire result per package)."""
    dirs = materialise(data["packages"], work / "pkgs")
    tws = {}
    for name, d in dirs.items():
        src, ext = load_tree(d, "src"), load_tree(d, "ext")
        tws[name] = TW.judge_package(src, ext) | {"files": sorted(src) + sorted(ext)}
    tmp = work / "res"
    tmp.mkdir(exist_ok=True)
    recs = []
    for i, key in enumerate(data["keys"], 1):
        rec = {"n": i, "key": f"{key['pkg']}:{key['name']}", **{f: key[f] for f in KEY_FIELDS}, "readings": {}}
        tw = tws[key["pkg"]]
        for reading in READINGS:
            res_file = tmp / f"{i}_{reading}.json"
            res_file.unlink(missing_ok=True)
            r, wall, err = run_sub(["--one-d", json.dumps({f: key[f] for f in KEY_FIELDS}), "--reading", reading,
                                    "--pkg-dir", str(dirs[key["pkg"]])], res_file, TIMEOUT_S)
            reader, counted = counted_verdict(TW, tw, r, err)
            rec["readings"][reading] = {"verdict": counted["verdict"], "reason": counted["reason"],
                                        "reason_code": counted["reason_code"], "tags": counted["tags"],
                                        "verdict_text": counted["verdict_text"], "reader": reader,
                                        "wall_s": wall, "harness_error": err}
            if out_keys is not None:
                (out_keys / f"{i:02d}_{key['pkg']}_{key['name']}_{reading}.json").write_text(json.dumps(
                    {"label": label, "n": i, "key": rec["key"], "reading": reading, "reader": reader,
                     "counted": counted, "tripwire_a3": _tw_public(tw), "wall_s": wall, "harness_error": err,
                     "result": r}, indent=1, default=str) + "\n")
            print(f"{label[:4]}[D {i:2d} {reading:7s}] {counted['verdict']:8s} {counted['reason']} ({wall} s)",
                  flush=True)
        recs.append(rec)
    return recs, tws


def run_d(TW, data: dict, sha: str, toy: bool, out: Path, julia: Path, meta: dict,
          reader_only: bool = False) -> dict:
    """Steps 3-6 of (b). `reader_only` (toy mode only; tests without Julia): stop after the reader step and write
    READER_ONLY.json instead of the report."""
    assert toy or not reader_only
    label = (TOY_LABEL + "; " if toy else "") + D_CAPTION
    out.mkdir(parents=True, exist_ok=True)
    work = Path(tempfile.mkdtemp(prefix="run14_d_"))
    try:
        recs, tws = read_d(TW, data, work, out, label)
    finally:
        shutil.rmtree(work, ignore_errors=True)
    (out / "tripwire_a3.json").write_text(json.dumps({"label": label, "packages": tws}, indent=1, default=str) + "\n")
    if reader_only:
        rep = {"label": label, "toy": toy, "reader_only": True, **meta, "batch_d_sha256": sha, "rows": recs}
        (out / "READER_ONLY.json").write_text(json.dumps(rep, indent=1, default=str) + "\n")
        return rep
    truth = load_truth()
    tr = truth.run(data, Path(julia), truth.TIMEOUT_S)
    (out / "TRUTH.json").write_text(json.dumps({"label": label, **tr}, indent=1) + "\n")
    rep = d_report(recs, tr, toy, meta | {"batch_d_sha256": sha, "sha_pin_checked": not toy, "julia": str(julia)})
    (out / "SUMMARY.json").write_text(json.dumps(rep, indent=1, default=str) + "\n")
    (out / "SUMMARY.md").write_text(d_markdown(rep))
    return rep


def _counts(rows: list, reading: str, truth_key: str = "truth") -> dict:
    return {t: {v: sum(1 for r in rows if r[truth_key] == t and r[reading]["verdict"] == v) for v in VERDICTS}
            for t in TRUTHS}


def d_report(recs: list, tr: dict, toy: bool, meta: dict) -> dict:
    """Step 6 as data: rows joined with truth, counts, misses, exclusions, power. Pure (tests call it directly)."""
    label = (TOY_LABEL + "; " if toy else "") + D_CAPTION
    by_key = {r["key"]: r for r in tr["rows"]}
    assert len(by_key) == len(tr["rows"]) == len(recs), "keys must be unique pkg:name and match the truth rows"
    rows = []
    for rec in recs:
        t = by_key[rec["key"]]
        rows.append({"n": rec["n"], "key": rec["key"], "system": rec["system"], "direction": rec["direction"],
                     "intended": rec["intended"], "own_idiom": bool(rec["own_idiom"]), "idioms": rec["idioms"],
                     "check": t["check"], "truth": t["truth"], "reasons": t["reasons"], "usable": t["usable"],
                     "skipped": t["skipped"], "undefined": t["undefined"],
                     "truth_old_reading": t["old_reading"]["truth"],
                     "reasons_old_reading": t["old_reading"]["reasons"],
                     **{rd: rec["readings"][rd] for rd in READINGS}})
    subsets = {"all keys": rows, "own_idiom keys": [r for r in rows if r["own_idiom"]]}
    power = {"all keys": tr["summary"]["power_all"], "own_idiom keys": tr["summary"]["power_own_idiom"]}
    misses = {rd: {"false_VERIFIED": [r["key"] for r in rows if r["truth"] == "not EC" and
                                      r[rd]["verdict"] == "VERIFIED"],
                   "false_REFUTED": [r["key"] for r in rows if r["truth"] == "EC" and r[rd]["verdict"] == "REFUTED"]}
              for rd in READINGS}
    return {
        "label": label, "toy": toy, "d5": D5, "d5_risk": D5_RISK, "named_gap": GAP, **meta,
        "timeout_s": TIMEOUT_S, "rule": tr["rule"], "julia_version": tr["julia_version"],
        "scores": "none computed here; the predictions files are not read by this script",
        "misses": {"label": label, **misses},
        "disagreements": {"label": label, **tr["summary"]["disagreements"]},
        "counts": {name: {"label": label, **{rd: _counts(sub, rd) for rd in READINGS}}
                   for name, sub in subsets.items()},
        "counts_old_reading": {"label": label, **{rd: _counts(rows, rd, "truth_old_reading") for rd in READINGS}},
        "exclusions": {"label": label, "A-D4": tr["summary"], "pre-amendment reading": tr["summary_old_reading"]},
        "power": {name: {"label": label, **pw, "headline_scores_allowed": not pw["underpowered"]}
                  for name, pw in power.items()},
        "rows": rows,
    }


def d_markdown(rep: dict) -> str:
    label, toy = rep["label"], rep["toy"]
    cap = f"_{label}_"
    tag = d_tag(toy)
    title = ("TOY: " if toy else "") + "EC s4 run 14, part (b): batch D"
    L = [f"# {title}", "", cap, "",
         f"- batch D file sha256 `{rep['batch_d_sha256']}`; " +
         (f"TOY: the pin {D_SHA256} was NOT checked (toy mode)" if toy else f"equals the pin {D_SHA256}"),
         f"- run14.py sha256 `{rep['run14_sha256']}`; frozen reader tree `{rep['reader_tree']}`; "
         f"{rep['guard_pin']}",
         f"- A3' package tripwire per package (D6); TIMEOUT {rep['timeout_s']} s per key per reading; "
         f"truth: {rep['rule']}; Julia {', '.join(rep['julia_version']) or '(none)'}",
         f"- scores: {rep['scores']}", ""]
    # misses first
    L += [f"## {'TOY: ' if toy else ''}False VERIFIED and false REFUTED (counted keys only)", "", cap, ""]
    for rd in READINGS:
        m = rep["misses"][rd]
        L.append(f"- {rd}: false VERIFIED {len(m['false_VERIFIED'])}"
                 + (f" ({', '.join(m['false_VERIFIED'])})" if m["false_VERIFIED"] else "")
                 + f"; false REFUTED {len(m['false_REFUTED'])}"
                 + (f" ({', '.join(m['false_REFUTED'])})" if m["false_REFUTED"] else "") + f". {tag}")
    dis = rep["disagreements"]
    L.append(f"- Label/check disagreements (the author's own reading of its code wrong): {dis['total']} of "
             f"{rep['power']['all keys']['keys']} keys (intended EC, check not EC: {dis['intended_EC_check_not_EC']}; "
             f"intended not EC, check EC: {dis['intended_not_EC_check_EC']})"
             + (f": {', '.join(dis['keys'])}" if dis["keys"] else "") + f". {tag}")
    L.append("")
    # power bar
    L += [f"## {'TOY: ' if toy else ''}Power bar", "", cap, ""]
    for name, pw in rep["power"].items():
        L.append(f"- {name}: {pw['keys']} keys, {pw['excluded']} excluded, counted EC {pw['counted_EC']}, counted "
                 f"not EC {pw['counted_not_EC']}: " + (UNDERPOWERED_TEXT if pw["underpowered"] else
                                                       "not underpowered") + f". {tag}")
    L.append("")
    # counts
    for name, c in rep["counts"].items():
        L += [f"## {'TOY: ' if toy else ''}Counts, truth (A-D4) x counted verdict, {name}", "", cap, ""]
        if rep["power"].get(name, {}).get("underpowered"):
            L += [f"{UNDERPOWERED_TEXT}.", ""]
        L += _count_table(c, tag)
    L += [f"## {'TOY: ' if toy else ''}Counts, truth under the pre-amendment Float64 reading (secondary) x counted "
          "verdict, all keys", "", cap, ""]
    L += _count_table(rep["counts_old_reading"], tag)
    # exclusions
    for which, s in rep["exclusions"].items():
        if which == "label":
            continue
        L += [f"## {'TOY: ' if toy else ''}Exclusions by reason ({which})", "", cap, "",
              f"Distinct excluded keys: {s['distinct_excluded']} of {s['keys']}. A key with several reasons is "
              f"counted under each. {tag}", "",
              "| reason | intended EC | intended not EC |", "|---|---|---|"]
        for b, n in s["excluded_by_intended_and_bucket"]["EC"].items():
            L.append(f"| {b} | {n} | {s['excluded_by_intended_and_bucket']['not EC'][b]} |")
        L.append("")
    # per-key table
    L += [f"## {'TOY: ' if toy else ''}Per key", "", cap, "",
          "| # | key | system | direction | intended | check | truth (A-D4) | reasons | usable | skipped | undefined "
          "| truth (old reading) | own_idiom | idioms | PRIMARY | PRIMARY reason | S | S reason |",
          "|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|"]
    for r in rep["rows"]:
        L.append(f"| {r['n']} | {r['key']} | {r['system']} | {r['direction']} | {r['intended']} | {r['check']} | "
                 f"{r['truth']} | {'; '.join(r['reasons']) or '-'} | {r['usable']} | {r['skipped']} | "
                 f"{r['undefined']} | {r['truth_old_reading']} | {'yes' if r['own_idiom'] else 'no'} | "
                 f"{', '.join(r['idioms']) or '-'} | {r['PRIMARY']['verdict']} | {_cell(r['PRIMARY']['reason'])} | "
                 f"{r['S']['verdict']} | {_cell(r['S']['reason'])} |")
    return "\n".join(L) + "\n"


def d_tag(toy: bool) -> str:
    return ("[TOY] " if toy else "") + D_TAG


def _cell(s) -> str:
    return (s or "-").replace("|", "\\|").replace("\n", " ")


def _count_table(c: dict, tag: str) -> list:
    L = []
    for rd in READINGS:
        L += [f"{rd} {tag}", "", "| truth \\ verdict | VERIFIED | REFUTED | UNKNOWN |", "|---|---|---|---|"]
        for t in TRUTHS:
            L.append(f"| {t} | {c[rd][t]['VERIFIED']} | {c[rd][t]['REFUTED']} | {c[rd][t]['UNKNOWN']} |")
        L.append("")
    return L


# ---------------------------------------------------------------------------------------------------- main

def main(a) -> int:
    print(f"TIMEOUT_S = {TIMEOUT_S} (wall clock per key per reading)", flush=True)
    toy = bool(a.toy)
    out_d = Path(a.out) if a.out else (OUT_TOY if toy else OUT_D)
    out13 = Path(a.out13)
    if (toy or a.reader_only) and (a.known or not a.batch_d):
        print("refused: --toy and --reader-only go with --batch-d only, never with --known", flush=True)
        return 5
    if a.reader_only and not toy:
        print("refused: --reader-only is for toy files only", flush=True)
        return 5
    if toy and out_d.resolve() == OUT_D.resolve():
        print(f"refused: --toy may not write to {OUT_D}", flush=True)
        return 5
    if not toy and a.batch_d and out_d.resolve() == OUT_TOY.resolve():
        print(f"refused: batch D may not write to {OUT_TOY}", flush=True)
        return 5
    outs = ([out13] if a.known else []) + ([out_d] if a.batch_d else [])
    prefix = (TOY_LABEL + ": ") if toy else ""

    def refuse(fname: str, msg: str, code: int) -> int:
        for o in outs:
            o.mkdir(parents=True, exist_ok=True)
            (o / fname).write_text(f"{prefix}{msg}\n")
        print(f"{prefix}REFUSED: {msg}", flush=True)
        return code

    # 1. guards
    try:
        g = guards()
    except Exception as e:      # ReaderTreeMismatch, Refused, a missing pinned file: all refuse
        return refuse("GUARD_FAILED.txt", f"{type(e).__name__}: {e}; no key read", 2)

    # 2. batch D pin, truth pin and shape
    data = sha = None
    if a.batch_d:
        try:
            data, sha = load_batch_d(Path(a.batch_d), toy)
            check_truth_pins()
            if not a.reader_only and not Path(a.julia).exists():
                raise Refused(f"no Julia at {a.julia}: the truth step cannot run; no key read")
        except DVoid as e:
            return refuse("D_VOID.txt", str(e), 4)
        except (Refused, ValueError) as e:
            return refuse("D_REFUSED.txt", f"{type(e).__name__}: {e}", 4)
    TW = load_tripwire_a3()
    try:
        head = git("rev-parse", "HEAD", cwd=ROOT)
    except (OSError, subprocess.CalledProcessError):
        head = None
    meta = {"worktree_head": head, "run14_sha256": sha256_file(Path(__file__)), **g,
            "python": sys.version.split()[0], "python_impl": platform.python_implementation()}
    try:
        if a.known:
            run_known(TW, Path(a.clone), out13, meta)
        if a.batch_d:
            run_d(TW, data, sha, toy, out_d, Path(a.julia), meta, a.reader_only)
    except Refused as e:
        return refuse("REFUSED.txt", str(e), 3)
    print("done", flush=True)
    return 0


def parser() -> argparse.ArgumentParser:
    ap = argparse.ArgumentParser(description="EC s4 run 14 (see the module docstring)")
    ap.add_argument("--known", action="store_true", help="part (a): the 13 known keys, post hoc")
    ap.add_argument("--batch-d", help="part (b): path of the batch D JSON file (D7 format)")
    ap.add_argument("--toy", action="store_true", help="toy keys: no sha pin, separate out dir, labelled TOY")
    ap.add_argument("--reader-only", action="store_true",
                    help="with --toy only: stop after the reader step (no Julia; tests)")
    ap.add_argument("--clone", default=str(DEFAULT_CLONE))
    ap.add_argument("--out13", default=str(OUT13))
    ap.add_argument("--out", default=None, help=f"part (b) out dir (default {OUT_D.name}, or {OUT_TOY.name} if --toy)")
    ap.add_argument("--julia", default=str(Path.home() / "office-persist" / "julia" / "bin" / "julia"))
    ap.add_argument("--one")
    ap.add_argument("--one-d")
    ap.add_argument("--pkg-dir")
    ap.add_argument("--m4")
    ap.add_argument("--system")
    ap.add_argument("--reading")
    ap.add_argument("--result")
    return ap


if __name__ == "__main__":
    a = parser().parse_args()
    if a.one:
        Path(a.result).write_text(json.dumps(_one(json.loads(a.one), a.reading, Path(a.clone)), default=str))
    elif a.one_d:
        Path(a.result).write_text(json.dumps(_one_d(json.loads(a.one_d), a.reading, Path(a.pkg_dir)), default=str))
    elif a.m4:
        Path(a.result).write_text(json.dumps(_m4(a.m4, a.system, a.reading, Path(a.clone)), default=str))
    elif a.known or a.batch_d:
        sys.exit(main(a))
    else:
        parser().error("give --known and/or --batch-d PATH")
