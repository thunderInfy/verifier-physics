"""Round 5 stage B driver (benchmark/ARTIFACT_PREREG.md s15, 15.B1-15.B7; ANSWERS Q1, Q2, Q13, Q14; s15
CLARIFICATION, ADAPTER RULES; PIN R5 ADAPTER TOOLING; STAGE A CLOSED; the 2026-12-07 STAGE B QUEUE entry).

It turns the frozen adapter manifest (benchmark/adapters_r5/manifest_r5.json) into CheckerResults, verdicts and the
stage B report. It writes no probe code and no verdict rule of its own. Reused unchanged:
* benchmark/stepmap/harvest.py (through harvest_r4.py's copy, `H`): `_probe_config` (sb.sh sandbox, 600 s probe /
  300 s layer 2, AMENDMENT C `decide`, raise sites, construction failures), `gate` and `gate_score` (the 13.5 gate);
* benchmark/stepmap/harvest_r4.py: `pinned_files` (the round-4 checker pin lists), `gate_compare` (item 1 of the
  round-4 Step 0) and `probe_coverage` (the Trixi.jl 'probe coverage' rule of s14 R4-(ii-b) (5));
* benchmark/adapters_r5/manifest_r5.py `check` (the freeze rule), smoke.py `env_check` (harvest_r4's environment
  conditions plus the record commit of population_archives.json), queue_r5.py `load_queue` (the pinned queue);
* benchmark/claims_r5/verdict_r5.py `from_config` / `verdict` (pinned), report_r5.py `build`, `render_md`,
  `positive_control`, `negative_controls`, `control_claim`.

Commands (the order the team runs them is benchmark/claims_r5/RUN_R5.md):
  freeze-check [--freeze C]     manifest_r5.py check must print ok (15.B3 FREEZE)
  check-pins [OUT_JSON]         every pinned file and text (see PINS); mismatch = STOP
  gate RUN                      15.B5 GATE: the 13.5 fixtures and mutants under this driver, compared as round 4's
                                Step 0 item 1 (harvest_r4.gate_compare); any difference = STOP (Q13)
  env-check OUT_JSON            the round-4 environments (/tmp/w0708) of the repositories to be probed
  run RUN                       probe every READY manifest entry; resumable through RUN/state.json
  controls RUN                  15.B5 POSITIVE (pyGIMLi order=3) and NEGATIVE (round-4 ACCEPTED maps) with the
                                round-4 adapters; resumable through RUN/controls.json
  report RUN [--out DIR] [--after-trace FILE]
                                report_r5.build + render_md -> DIR/REPORT_R5_STAGE_B.{json,md}
  dev RUN                       DEV ONLY: the halfheun dry-run adapter through the same probe and verdict path
  gate-files                    the files the 15.B5 gate reads, with sha256 (for the driver's prereg entry)

POPULATION GUARD. `run` and `controls` refuse to start unless a committed preregistration entry
benchmark/prereg/<timestamp>-pin-r5-driver.md exists and the sha256 it names for run_r5.py, report_r5.py,
verdict_r5.py and the round-4 adapter manifest (DRIVER_FILES; and for every other file it names) equal the files on
disk (`require_driver_pin`). `controls` also refuses unless every round-4 adapter, template and instance file equals
the sha256 that manifest records (`require_r4_adapters`). `dev` and the tests do not need the entry; they never
touch benchmark/adapters_r5/adapters/.
"""
from __future__ import annotations

import argparse
import ast
import contextlib
import glob
import hashlib
import importlib.util
import json
import os
import re
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
STEPMAP = os.path.join(ROOT, "benchmark", "stepmap")
A5 = os.path.join(ROOT, "benchmark", "adapters_r5")
PREREG = os.path.join(ROOT, "benchmark", "prereg")
for _p in (ROOT, STEPMAP, HERE):
    if _p not in sys.path:
        sys.path.insert(0, _p)


def _load(name, path):
    if name in sys.modules:
        return sys.modules[name]
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod


R4 = _load("harvest_r4_for_run_r5", os.path.join(STEPMAP, "harvest_r4.py"))
H = R4.H                     # harvest.py, as harvest_r4 loads it
MF = _load("manifest_r5_for_run_r5", os.path.join(A5, "manifest_r5.py"))
SM = _load("smoke_for_run_r5", os.path.join(A5, "smoke.py"))
QR = _load("queue_r5_for_run_r5", os.path.join(A5, "queue_r5.py"))
PI = _load("prereg_index_for_run_r5", os.path.join(PREREG, "index.py"))
PO = _load("pack_output_for_run_r5", os.path.join(A5, "pack_output.py"))   # language tables only; runs nothing

import claims_v0 as C  # noqa: E402
import domain as D  # noqa: E402
import inputs_hash as IH  # noqa: E402
import report_r4  # noqa: E402
import report_r5 as RP  # noqa: E402
import resolve as RS  # noqa: E402
import verdict_r5 as V  # noqa: E402

ME = os.path.abspath(__file__)
REPORT_R5 = os.path.join(HERE, "report_r5.py")
VERDICT_R5 = os.path.join(HERE, "verdict_r5.py")
QUEUE = os.path.join(A5, "QUEUE.json")
MANIFEST = os.path.join(ROOT, MF.MANIFEST_REL)
R4_MANIFEST = R4.MANIFEST    # benchmark/stepmap/adapters/harvest_r4/manifest.json
UNKNOWN, ACCEPTED = V.UNKNOWN, V.ACCEPTED
NOT_RUN_ENV = "NOT RUN (environment)"
LANGUAGE_LABEL = RP.LANGUAGE_LABEL
ADAPTER_COMPILED = RP.ADAPTER_COMPILED   # report_r5's explicit adapter-stage compiled row
STOP = RP.STOP
sha256 = H.sha256
now = H.now


def _rel(p):
    return os.path.relpath(os.path.abspath(p), ROOT)


def _dump(path, doc):
    os.makedirs(os.path.dirname(os.path.abspath(path)), exist_ok=True)
    with open(path + ".tmp", "w") as fh:
        json.dump(doc, fh, indent=1, sort_keys=True, default=str)
        fh.write("\n")
    os.replace(path + ".tmp", path)


# ================================================================ 1. pins

# Every file sha256 named by the dated lines stage B rests on, with the line that names it. check_pins also checks
# that each sha256 still occurs in that line's text (prereg_line), so this table cannot drift from the prereg.
PIN_LINES = {"PIN s15": "- 2026-12-06 PIN s15 (", "STAGE A INPUTS": "- STAGE A INPUTS (2026-12-06)",
             "PIN R5 ADAPTER TOOLING": "- 2026-12-06 PIN R5 ADAPTER TOOLING (",
             "STAGE A CLOSED": "- 2026-12-06 STAGE A CLOSED (", "STAGE B QUEUE": "- 2026-12-07 STAGE B QUEUE (",
             "DEVIATION R5 REPORT": "- 2026-12-08 DEVIATION R5 REPORT ("}
PINS = (
    ("PIN s15", "benchmark/R5_DRAFT_QUESTIONS.md", "8a2ba403e16e0c9b0b15e9052e4b70c99e5b0a9a02102e52e99498eab05a1236"),
    ("PIN s15", "benchmark/claims_r5/REPOS.md", "a88838fbee8996ed89dfe4b593bcb72478b6515cfb12b827ebfe0ce337446fe6"),
    ("PIN s15", "benchmark/claims_r5/make_repos.py", "878d033690796d3c07584f48c7f55227f17c2ed10a60946fe38a26ffbea3f065"),
    ("STAGE A INPUTS", "benchmark/claims_r5/WRITER_BRIEF.md",
     "bfc91f0a051723a5746654fe7defb43160e98fec6833cb69f03e5bffacfb3885"),
    ("STAGE A INPUTS", "benchmark/claims_r5/REPOS.md", "a88838fbee8996ed89dfe4b593bcb72478b6515cfb12b827ebfe0ce337446fe6"),
    ("STAGE A INPUTS", "benchmark/claims_r5/make_docs.py",
     "fa702eadd3ac818688c53a78676ca4550358fd39fb77660011b466939368b8b8"),
    ("STAGE A INPUTS", "benchmark/claims_r5/check_evidence.py",
     "e352c6ab7bfdae0b1dac78a5deff6a2e0703e0afe6f89b571e97df063f08d1fd"),
    ("STAGE A INPUTS", "benchmark/claims_r5/claims_v0.py",
     "94a536210519be6ed07603f165589dfca687ffc4c98a928854dd29362a19dc61"),
    ("STAGE A INPUTS", "benchmark/claims_r5/run_writers.sh",
     "863b211331a30fa499636137ae976fd612f12110922fbf8317e943efea204d85"),
    ("STAGE A INPUTS", "benchmark/claims_r5/resolve.py",
     "44a7bcf45795d6bc56401032fd0b6f3ebb822c6058579949e57601d2d7065610"),
    ("STAGE A INPUTS", "benchmark/claims_r5/domain.py",
     "477faa15f480a85c02fd976aa52b9b26e106c092a164198139cd4117cac58805"),
    ("STAGE A INPUTS", "benchmark/claims_r5/tableaux_r5.py",
     "b73c3a7ae1449ce08e7d5f27583fee0e67e9d09a1af8784c8bae93d000212faa"),
    ("STAGE A INPUTS", "benchmark/claims_r5/verdict_r5.py",
     "def2b34cf775a8328dcb59e65046cd5cb3ad1763680fb5527a05b38cb7c054e4"),
    ("STAGE A INPUTS", "benchmark/stepmap/report_r4.py",
     "1bcfe0020713203e87dd64d0c91e22794972e6d8620141d970e6001450dac7cc"),
    ("STAGE A INPUTS", "benchmark/claims_r5/INPUTS_R5.txt",
     "3f03b4901e84bce38b4d4a9c6f74eb8cc5837b6cd474972689217e3690508b0c"),
    ("STAGE A INPUTS", "benchmark/claims_r5/dev/out/xgcm__xgcm/w1/claims.json",
     "fb4d8021715ac0926848092a3a8d6e12dd02ce0538f4e3199ea966f7c474f89b"),
    ("STAGE A INPUTS", "benchmark/claims_r5/dev/out/xgcm__xgcm/w1/claims.json.clean.json",
     "80ade13845ecfb08ba9c94781cf44e804ce54e7a6a130decceaa144ed4967a7a"),
    ("STAGE A INPUTS", "benchmark/claims_r5/dev/out/xgcm__xgcm/w1b/claims.json",
     "37517e5f3dc66819f61f5a7bb8ace1921282415f10551d2defa5c3eb0985b570"),
    ("STAGE A INPUTS", "benchmark/claims_r5/dev/out/xgcm__xgcm/w1b/claims.json.clean.json",
     "adc804efa6662b7d5ad759d04c597da3c523de559d4e66adbfb5b61499b227ec"),
    ("PIN R5 ADAPTER TOOLING", "benchmark/adapters_r5/ADAPTER_WRITER_BRIEF.md",
     "3cfbfc210bdef4d8dd41b104e48bd45795de274f3c66774e868106a7fc3226e4"),
    ("PIN R5 ADAPTER TOOLING", "benchmark/adapters_r5/REWRITE_BRIEF.md",
     "0b0524a09b1346543dd398efcd61a8dded3b60822190339a38dd8e5e678441fd"),
    ("PIN R5 ADAPTER TOOLING", "benchmark/adapters_r5/CONTRACT.md",
     "b1878f108e6a82802fdee89f07ab4b14991f11fd7d5608786f47c5d3c84d16f7"),
    ("PIN R5 ADAPTER TOOLING", "benchmark/adapters_r5/templates/adapter_template.py",
     "bb25433dfc8aea1f12186e8fee7e57931e7785fa623eed5785e9b49da4dd9637"),
    ("PIN R5 ADAPTER TOOLING", "benchmark/adapters_r5/templates/adapter_template.jl",
     "e03fd1fd263be6f70f8e551e233469b6b0b875ff95c036e6ac09d73bb02dc962"),
    ("PIN R5 ADAPTER TOOLING", "benchmark/adapters_r5/make_adapter_inputs.py",
     "2f6b4a6d07a6521d9775a2dd08f72778f6481052383ffe908b50883bb72cd328"),
    ("PIN R5 ADAPTER TOOLING", "benchmark/adapters_r5/pack_output.py",
     "ae1c7a233a7fe16b4f2a3ff9150847df5007e3386fa819e18b125f3fe778f276"),
    ("PIN R5 ADAPTER TOOLING", "benchmark/adapters_r5/EXCLUDED_CANDIDATES.json",
     "111ec32f8d578fd33e81dd5a3cb043138fd5f40dcbcf73219062b99e9c76bcda"),
    ("PIN R5 ADAPTER TOOLING", "benchmark/adapters_r5/SUBTREE_SIZES.json",
     "9b497f32fc7a8258023fbd7c25d3ab420804356cb4a84f2b1e4310541bafefa9"),
    ("PIN R5 ADAPTER TOOLING", "benchmark/adapters_r5/manifest_r5.py",
     "b45de34a14d04e93cdcdfefdae3b8598bb0b32c4fc9e66ed162f83f6abca8720"),
    ("PIN R5 ADAPTER TOOLING", "benchmark/adapters_r5/smoke.py",
     "3c73a48d32dd091aae45a65907cd63a39ae54b97eecaa8507d8ca92648110483"),
    ("PIN R5 ADAPTER TOOLING", "benchmark/adapters_r5/smoke_run.py",
     "01f69bf6b00a216768ca7d0f8eec2738a479b0da889457d4463d6a168d7768ee"),
    ("PIN R5 ADAPTER TOOLING", "benchmark/adapters_r5/smoke_run.jl",
     "b5372b1922cfa73e4dc5ea40936fb91d1de5b111ced29374145b89fdcb2a8bfd"),
    ("DEVIATION R5 REPORT", "benchmark/claims_r5/report_r5.py",
     "7cdf302de8651619d81724c0ec8945d836e9ac80425576f32f5c0444df64475b"),
    ("DEVIATION R5 REPORT", "benchmark/adapters_r5/manifest_r5.json",
     "547acad912af25a20793a5e19c3cea2d04b87e86e5b99048ff6fa59832772b39"),
    ("PIN R5 ADAPTER TOOLING", "benchmark/stepmap/harvest.py",
     "5eb06a33e63e2633d65a52b432c72a5a5c2f2fe199a7a8ba81450e5cdecf6406"),
    ("PIN R5 ADAPTER TOOLING", "physverify/schemes/checks.py",
     "22f61f4d252fbce891f674c04a189742d7726ce1927c390a9d672c543d9d39d8"),
    ("PIN R5 ADAPTER TOOLING", "physverify/__init__.py",
     "6df727cf87494c22018a89678b8c9640a96682529150bf958812e855a427e36e"),
    ("STAGE A CLOSED", "benchmark/claims_r5/SLOTS.json",
     "46e03c775f7d5147c180d9abbec894c08c888028e879f63259db30481e94aaeb"),
    ("STAGE A CLOSED", "benchmark/claims_r5/slot_inputs.py",
     "064d58b3b67ee1379f60a5a522420fee57630ebcd14a20cd51cfb275bb86fbfc"),
    ("STAGE B QUEUE", "benchmark/adapters_r5/QUEUE.json",
     "22165813db14755deb0e52e7d15fb074f1fd8d24f711334b9cb449a6460c5283"),
    ("STAGE B QUEUE", "benchmark/claims_r5/out/usnistgov__fipy/w1/claims.json",
     "de19eaa31eae2e7e17b7db9ca3f3269c8f6a36d97330c4eb9c90350369be489a"),
)
# (line, path, old sha256, superseding line): a pin that a later dated entry replaces. check_pins keeps a row for it:
# the old sha256 must still occur in its own line AND in the superseding line (which names the replacement, filed in
# PINS under the superseding tag), so a pin is never dropped without the entry that replaces it.
SUPERSEDED = (
    ("PIN R5 ADAPTER TOOLING", "benchmark/claims_r5/report_r5.py",
     "ffbeb5eee0468c669be9cfec7e8b9095204af85c6faa14a7140f7fd37b88b725", "DEVIATION R5 REPORT"),
)
assert all(any(t == new and p == path for t, p, _ in PINS) for _, path, _, new in SUPERSEDED)
# the two pinned values that are not file hashes
S15_TEXT = ("PIN s15", "888797891145211bca178bb60fe536bf6b79dbef0cccfe3bd0488ec311b3408d")
BUNDLES_COMBINED = ("STAGE A INPUTS", "9e04e9f48427eada3aeb457ba91848833822b065bd16c3a8df766edeba37d004")


def _prereg_hits(tag, entries_dir=None):
    return [ln for ln in PI.lines(directory=entries_dir) if ln.startswith(PIN_LINES[tag])]


def prereg_line(tag, entries_dir=None):
    """The one dated line PIN_LINES[tag] starts (benchmark/prereg/index.py lines(): the frozen file, then the entries
    of benchmark/prereg/, or of entries_dir)."""
    hits = _prereg_hits(tag, entries_dir)
    if len(hits) != 1:
        raise SystemExit(f"expected one prereg line starting {PIN_LINES[tag]!r}, found {len(hits)}")
    return hits[0]


def _in_line(h, tag, entries_dir):
    """h occurs in the one line PIN_LINES[tag] starts; False when there is not exactly one such line."""
    hits = _prereg_hits(tag, entries_dir)
    return len(hits) == 1 and h in hits[0]


def s15_text_sha256():
    """sha256 of s15 of ARTIFACT_PREREG.md from its heading through the ANSWERS line (PIN s15), newline-terminated."""
    t = open(os.path.join(ROOT, "benchmark", "ARTIFACT_PREREG.md"), encoding="utf-8").read().split("\n")
    i = next(k for k, ln in enumerate(t) if ln.startswith("## 15."))
    j = next(k for k, ln in enumerate(t) if ln.startswith("- 2026-12-06 s15 ANSWERS"))
    return hashlib.sha256(("\n".join(t[i:j + 1]) + "\n").encode("utf-8")).hexdigest()


def check_pins(out_json=None, prereg_dir=PREREG, entries_dir=None):
    """Rows for: the round-4 checker pin lists (harvest_r4.pinned_files: PIN_CANDIDATE_R4.md, PIN_POPULATION*.md and
    the files they list), the s15 / stage A / adapter tooling / stage B queue / DEVIATION R5 REPORT files (PINS), each
    superseded pin (SUPERSEDED: its old sha256 must occur in its own line and in the superseding line), the s15 text,
    the stage A combined bundle digest, and, once it exists, every file the driver's own entry names. Dated lines are
    read from benchmark/prereg/ (or entries_dir) through index.py; a missing line is a mismatch. ok = no mismatch."""
    rows = [{"line": "s14/s13 round-4 pin lists", "path": p, "want": w, "got": sha256(os.path.join(ROOT, p))}
            for p, w in R4.pinned_files()]
    for tag, p, w in PINS:
        rows.append({"line": tag, "path": p, "want": w, "got": sha256(os.path.join(ROOT, p)),
                     "in_line": _in_line(w, tag, entries_dir)})
    for tag, p, w, new in SUPERSEDED:
        ok = _in_line(w, tag, entries_dir) and _in_line(w, new, entries_dir)
        rows.append({"line": tag, "path": p, "want": w, "got": w, "superseded_by": new, "in_line": ok})
    rows.append({"line": S15_TEXT[0], "path": "ARTIFACT_PREREG.md s15 text through the ANSWERS line",
                 "want": S15_TEXT[1], "got": s15_text_sha256(),
                 "in_line": _in_line(S15_TEXT[1], S15_TEXT[0], entries_dir)})
    rows.append({"line": BUNDLES_COMBINED[0], "path": "stage A combined bundle digest (inputs_hash.py)",
                 "want": BUNDLES_COMBINED[1], "got": IH.compute()["combined"],
                 "in_line": _in_line(BUNDLES_COMBINED[1], BUNDLES_COMBINED[0], entries_dir)})
    entry = driver_entry(prereg_dir)
    if entry is not None:
        rows += [{"line": os.path.basename(entry["file"]), "path": p, "want": w, "got": _sha_or_none(p)}
                 for p, w in entry["pins"].items()]
    bad = [r for r in rows if r["want"] != r["got"] or r.get("in_line") is False]
    doc = {"at": now(), "files": len(rows), "mismatches": bad, "ok": not bad, "rows": rows,
           "driver_entry": entry and _rel(entry["file"])}
    if out_json:
        _dump(out_json, doc)
    return doc


def _sha_or_none(rel):
    p = os.path.join(ROOT, rel)
    return sha256(p) if os.path.isfile(p) else None


# ================================================================ 2. the driver's own pin (population guard)

DRIVER_SLUG = "pin-r5-driver"
DRIVER_FILES = ("benchmark/claims_r5/run_r5.py", "benchmark/claims_r5/report_r5.py",
                "benchmark/claims_r5/verdict_r5.py", "benchmark/stepmap/adapters/harvest_r4/manifest.json")
_PIN_RE = re.compile(r"((?:benchmark|physverify)/[^\s;:,()`]+) sha256 `?([0-9a-f]{64})\b")


def driver_entry(prereg_dir=PREREG):
    """The entry benchmark/prereg/<timestamp>-pin-r5-driver.md and the {path: sha256} it names, or None.
    S15-OPEN: when several such files exist, the last in prereg order (file name) is the one in force; a changed
    driver is a new entry (a dated deviation entry, RUN_R5.md), never an edit."""
    files = sorted(glob.glob(os.path.join(prereg_dir, f"*-{DRIVER_SLUG}.md")))
    if not files:
        return None
    text = open(files[-1], encoding="utf-8").read()
    pins = {}
    for p, h in _PIN_RE.findall(text):
        if pins.get(p, h) != h:
            raise SystemExit(f"{files[-1]}: two different sha256 for {p}")
        pins[p] = h
    return {"file": files[-1], "pins": pins, "entry_sha256": sha256(files[-1])}


def require_driver_pin(prereg_dir=PREREG):
    """Refuse (SystemExit) any population probe unless the driver's prereg entry exists, is committed and unchanged
    (when it is the repository's own prereg directory), names every DRIVER_FILES path (run_r5.py, report_r5.py,
    verdict_r5.py, the round-4 adapter manifest), and every sha256 it names equals the file on disk. Returns the
    entry."""
    e = driver_entry(prereg_dir)
    if e is None:
        raise SystemExit(f"REFUSED: no preregistration entry *-{DRIVER_SLUG}.md in {prereg_dir}: the driver, "
                         "report_r5.py, verdict_r5.py and the round-4 adapter manifest must be pinned before any "
                         "population probe")
    missing = [p for p in DRIVER_FILES if p not in e["pins"]]
    if missing:
        raise SystemExit(f"REFUSED: {_rel(e['file'])} does not pin {missing}")
    bad = {p: (w, _sha_or_none(p)) for p, w in e["pins"].items() if _sha_or_none(p) != w}
    if bad:
        raise SystemExit("REFUSED: files differ from the sha256 the driver's prereg entry names: " +
                         "; ".join(f"{p}: entry {w[:12]}, disk {str(g)[:12]}" for p, (w, g) in sorted(bad.items())))
    if os.path.realpath(prereg_dir) == os.path.realpath(PREREG):
        rel = os.path.relpath(e["file"], ROOT)
        tracked = subprocess.run(["git", "-C", ROOT, "ls-files", "--error-unmatch", rel], capture_output=True)
        dirty = subprocess.run(["git", "-C", ROOT, "status", "--porcelain", "--", rel], capture_output=True,
                               text=True).stdout.strip()
        if tracked.returncode != 0 or dirty:
            raise SystemExit(f"REFUSED: {rel} is not committed (or has uncommitted changes)")
    return e


# ================================================================ 3. freeze, gate, environments

def freeze_check(root=ROOT, freeze=None):
    """manifest_r5.check: [] = ok (manifest committed, every smoke log strictly before the freeze commit, adapter
    files equal to the manifest); else every reason to refuse."""
    return MF.check(type(MF.ROOT)(root), MF.MANIFEST_REL, freeze)


def require_freeze(root=ROOT, freeze=None):
    bad = freeze_check(root, freeze)
    if bad:
        raise SystemExit("REFUSED: manifest_r5.py check does not print ok:\n  " + "\n  ".join(bad))


def gate_files():
    """[(path, sha256)] of what the 15.B5 gate reads: harvest.gate's inputs (fixtures, Julia fixtures, the 13.5
    adapters, mutators, runners, probe), harvest.gate_score's pinned results, and the two round-4 gate reruns that
    harvest_r4.gate_compare compares with."""
    s = "benchmark/stepmap/"
    paths = [s + "sb.sh", s + "harvest.py", s + "harvest_r4.py", s + "fixtures.py", s + "soundness_report.json",
             s + "adapters/pygimli.py", s + "adapters/moose.py", s + "out/run2/pygimli.json", s + "out/run2/moose.json",
             s + "mutants/mutate.py", s + "mutants/mutate_jl.py", s + "mutants/run_mutants.py",
             s + "mutants/run_mutants_jl.py", s + "mutants/mutants.json", s + "mutants/mutants_jl.json",
             s + "mutants/results_run2.json", s + "mutants/results_jl.json", s + "julia/run_probe.jl",
             s + "julia/run_mutants.jl", s + "julia/StepProbe.jl"]
    paths += [f"{s}out/{ref}/gate_score.json" for ref in R4.GATE_REFS]
    for sub in ("false_accept", "equivalent"):
        paths += sorted(f"{s}{sub}/{n}" for n in os.listdir(os.path.join(STEPMAP, sub)) if n.endswith(".py"))
        paths += sorted(f"{s}julia/{sub}/{n}" for n in os.listdir(os.path.join(STEPMAP, "julia", sub))
                        if n.endswith(".jl"))
    return [(p, sha256(os.path.join(ROOT, p))) for p in sorted(set(paths))]


def gate_result(run):
    """Compare RUN/gate_score.json with both round-4 gate reruns (harvest_r4.gate_compare, unchanged). Q13: any
    difference is STOP. -> {'ok', 'compare', 'differences'}.
    S15-OPEN: 'the same expected outcomes as the round-4 Step 0' is read as Step 0 item 1 (the gate itself: 195
    items, 0 verdict changes, the 4 INCREMENT-ONLY flags, increment_as_state refused, rows and summary equal to both
    round-4 reruns). Items 2 and 3 replay round-4 report rules on round-3 state; they test report_r4, not the
    round-5 driver, and are not rerun."""
    cmp = R4.gate_compare(os.path.join(run, "gate_score.json"))
    diffs = [f"{k}: {v}" for k, v in cmp.items() if isinstance(v, dict) and not all(v.values())]
    diffs += [f"{k} = {cmp[k]}" for k in ("increment_only_as_expected", "increment_as_state_refused") if not cmp[k]]
    if cmp["verdict_changes"] or cmp["stop"] or cmp["items"] != 195:
        diffs.append(f"items {cmp['items']}, verdict changes {cmp['verdict_changes']}, stop {cmp['stop']}")
    return {"ok": bool(cmp["ok"]) and not diffs, "compare": cmp, "differences": diffs}


def gate(run):
    """Trace (harvest.gate, every step under sb.sh), score (harvest.gate_score) and compare; writes
    RUN/gate_r5.json. Returns it."""
    H.gate(run)
    H.gate_score(run, os.path.join(run, "gate_score.json"))
    doc = {"what": "round 5 15.B5 GATE (13.5 fixtures and mutants under run_r5.py; compared as round-4 Step 0 item 1)",
           "at": now(), "run_r5_py_sha256": sha256(ME), "harvest_py_sha256": sha256(H.ME), **gate_result(run)}
    _dump(os.path.join(run, "gate_r5.json"), doc)
    return doc


def require_gate(run):
    """The gate must have run in this RUN directory with this driver, and its score must still compare equal."""
    p = os.path.join(run, "gate_r5.json")
    if not os.path.exists(p):
        raise SystemExit(f"REFUSED: no {p}: run `gate RUN` first (15.B5: the gate is rerun first)")
    g = json.load(open(p))
    if g.get("run_r5_py_sha256") != sha256(ME):
        raise SystemExit("REFUSED: the gate ran under another run_r5.py")
    again = gate_result(run)
    if not (g.get("ok") and again["ok"]):
        raise SystemExit(f"{STOP}: 13.5 gate differences (Q13): {again['differences'] or g.get('differences')}")
    return again


CONTROL_REPOS = ("gimli-org/pyGIMLi", "CliMA/ClimaTimeSteppers.jl", "trixi-framework/Trixi.jl", "idaholab/moose")


def env_check(out_json=None, repos=None, manifest=None):
    """Per repository (the READY manifest entries' repositories and the control repositories): smoke.env_check
    (harvest_r4's conditions: round-3 status OK, markers, checkout at the record commit). Not OK -> its maps are
    NOT RUN (environment)."""
    if repos is None:
        man = manifest if manifest is not None else json.load(open(MANIFEST))
        repos = sorted({e["repo"] for e in man["entries"].values() if e["status"] == MF.READY} | set(CONTROL_REPOS))
    rows = {}
    for repo in repos:
        ok, why = SM.env_check(repo, H)
        rows[repo] = {"status": "OK" if ok else "FAILED", "reason": why}
    doc = {"what": "round 5 environment check (benchmark/adapters_r5/smoke.py env_check; the round-4 installs at "
                   f"{H.H3})", "at": now(), "repositories": rows,
           "counts": {"OK": sum(v["status"] == "OK" for v in rows.values()),
                      "FAILED": sum(v["status"] != "OK" for v in rows.values())}}
    if out_json:
        _dump(out_json, doc)
    return doc


# ================================================================ 4. one manifest entry -> one probe -> one outcome

def python_label(adapter_path):
    """The LABEL constant of a Python adapter, read with ast (the adapter is not imported outside the sandbox); the
    configuration name harvest.trace_py_map looks up in maps(src)."""
    tree = ast.parse(open(adapter_path, encoding="utf-8").read())
    for node in tree.body:
        if isinstance(node, ast.Assign) and any(isinstance(t, ast.Name) and t.id == "LABEL" for t in node.targets):
            return ast.literal_eval(node.value)
    raise SystemExit(f"{adapter_path}: no LABEL constant")


def config_name(e, root=ROOT):
    """The configuration name: the Python adapter's LABEL; a Julia adapter (run_probe.jl takes the file, not a name)
    is named by its key.  # S15-OPEN: a name only; it labels the result and never selects a rule"""
    if e["language"] == "python":
        return python_label(os.path.join(root, e["adapter"]))
    return e["key"]


def probe_entry(run, e, env, log, root=ROOT):
    """One manifest entry -> the record state.json keeps. Only READY entries are probed (harvest._probe_config, then
    harvest_r4.probe_coverage); nothing else runs. No fix-and-retry: whatever the probe returns is the result."""
    rec = {"key": e["key"], "repo": e["repo"], "status": e["status"],
           "default_config": bool(e.get("default_config"))}
    if e["status"] != MF.READY:
        return rec
    ev = env.get(e["repo"], {"status": "FAILED", "reason": "no environment recorded"})
    if ev["status"] != "OK":
        # S15-OPEN: environment not OK at run time (README point 9 names smoke time): the adapter resolved, so the
        # claim is reached and its result is UNKNOWN with cause 'NOT RUN (environment)' (round 4's UNKNOWN
        # 'environment'); no probe runs.
        rec["result"] = {"verdict": UNKNOWN, "cause": f"{NOT_RUN_ENV}: {ev.get('reason')}"}
        return rec
    path = os.path.join(root, e["adapter"])
    if sha256(path) != e["adapter_sha256"]:
        raise SystemExit(f"adapter hash differs from the manifest: {e['adapter']}")
    m = {"repo": e["repo"], "language": e["language"]}
    cfg = {"adapter": e["adapter"], "config": config_name(e, root)}
    rec["config"] = cfg["config"]
    res = H._probe_config(run, e["key"], 0, m, cfg, log)
    # S15-OPEN: the round-4 Trixi.jl 'probe coverage' rule (s14 R4-(ii-b) (5), harvest_r4.probe_coverage) is carried
    # into round 5 unchanged: a MethodError on a probe type in a Trixi.jl map is UNKNOWN 'probe coverage' with its
    # stack trace; it changes only the cause text of an UNKNOWN, never a verdict
    rec["result"] = R4.probe_coverage(run, e["key"], 0, m, cfg, res, log)
    return rec


def checker_result(cfg_result, repo, config):
    """verdict_r5.from_config with the round-4 labels: Trixi.jl's TRIXI_LABEL (report_r4.label_of) and errata 3 for
    a configuration under the round-4 J = 0 rule (report_r4.J0_R4).
    S15-OPEN: FUNCTION-NOT-A-STEP (not_a_step) is never set by the driver: it needs a reading of the trace, done by
    hand and reported, as 15.B2 asks."""
    return V.from_config(cfg_result, explicit_as_run=config in report_r4.J0_R4,
                         label=report_r4.label_of(repo, config))


def outcome_of(rec):
    """report_r5's outcome for every claim of one manifest entry (its docstring: reached + map + config + result,
    or reached False + cause = the manifest status)."""
    st = rec["status"]
    if st in (MF.NOT_REACHED, MF.NOT_REACHED_EXCLUDED):
        return {"reached": False, "cause": st}
    if st == MF.COMPILED:
        # s15 CLARIFICATION, LANGUAGE: the resolution cites a compiled file, so the claim is OUT OF DOMAIN
        # 'compiled' (language from resolution, not docs). No probe; not an IN DOMAIN outcome. report_r5.build gets
        # the claim keys from the committed adapter-stage records (adapter_compiled_keys) and reports them on their
        # own row (ADAPTER_COMPILED); assemble refuses if this status and that rule disagree.
        return {"out_of_domain": "compiled", "label": LANGUAGE_LABEL, "cause": st}
    if st == MF.NO_FIXED_DT:
        # 15.B2: an adaptive-only API that cannot fix dt is UNKNOWN (adapter), cause 'no fixed-dt entry'
        res = V.CheckerResult(UNKNOWN, cause="adapter: no fixed-dt entry")
        return {"reached": True, "map": rec["key"], "config": None, "result": res}
    if st == MF.UNKNOWN_ADAPTER:
        # the CLARIFICATION: a second smoke failure is UNKNOWN (adapter)
        res = V.CheckerResult(UNKNOWN, cause="adapter: second smoke failure")
        return {"reached": True, "map": rec["key"], "config": None, "result": res}
    if st == MF.NOT_RUN:
        # S15-OPEN: NOT RUN (environment) at smoke time: resolved, never run; UNKNOWN, cause NOT RUN (environment)
        res = V.CheckerResult(UNKNOWN, cause=NOT_RUN_ENV + " (at smoke time)")
        return {"reached": True, "map": rec["key"], "config": None, "result": res,
                "default_config": rec["default_config"]}
    if st == MF.READY:
        if "result" not in rec:
            raise KeyError(f"{rec['key']}: READY but not probed")
        res = checker_result(rec["result"], rec["repo"], rec.get("config"))
        return {"reached": True, "map": rec["key"], "config": rec.get("config"), "result": res,
                "default_config": rec["default_config"]}
    raise SystemExit(f"{rec['key']}: status {st!r} cannot enter the run (manifest_r5.py check refuses it)")


def outcomes_of(queue, records):
    """{claim key: outcome} for every claim key of the queue (one outcome per manifest entry, copied to each of its
    claims)."""
    out = {}
    for qe in queue["entries"]:
        o = outcome_of(records[qe["key"]])
        for ck in qe["claim_keys"]:
            out[ck] = dict(o)
    return out


def check_queue_vs_manifest(queue, manifest):
    """Every queue key has exactly one manifest entry with the same repository and function string, and the manifest
    has no other entry."""
    qk = {e["key"]: e for e in queue["entries"]}
    mk = manifest["entries"]
    bad = [f"{k}: in the queue, not in the manifest" for k in sorted(set(qk) - set(mk))]
    bad += [f"{k}: in the manifest, not in the queue" for k in sorted(set(mk) - set(qk))]
    bad += [f"{k}: repository or function differs" for k in sorted(set(qk) & set(mk))
            if (qk[k]["repo"], qk[k]["function"]) != (mk[k]["repo"], mk[k]["function"])]
    bad += [f"{k}: {mk[k]['status']}" for k in sorted(mk) if mk[k]["status"] in MF.PENDING]
    if bad:
        raise SystemExit("REFUSED: queue and manifest disagree:\n  " + "\n  ".join(bad))


# ================================================================ 5. the run

def _start(run, statef, log, kind_files):
    state = json.load(open(statef)) if os.path.exists(statef) else {"starts": [], "keys": {}}
    hashes = {k: sha256(p) for k, p in kind_files.items()}
    if state["starts"] and {k: state["starts"][0]["sha256"].get(k) for k in hashes} != hashes:
        log.write(f"REFUSED restart {now()}: a driver, decision or manifest file changed since the first start\n")
        raise SystemExit("REFUSED: code or manifest changed since the first start: not the same run (rerun in a new "
                         "RUN directory, under a dated deviation entry)")
    return state, hashes


def harvest_run(run, *, root=ROOT, prereg_dir=PREREG, queue=None, manifest=None, env=None, probe=None,
                freeze=None):
    """The stage B run. Guards, in order: the driver's prereg entry (population guard), the freeze check, the pins,
    the 13.5 gate, queue vs manifest. Then every manifest entry in key order (READY ones probed), resumable through
    RUN/state.json; pins again after the last entry. probe: tests replace probe_entry."""
    os.makedirs(run, exist_ok=True)
    entry = require_driver_pin(prereg_dir)
    require_freeze(root, freeze)
    with open(os.path.join(run, "run.log"), "a") as log:
        statef = os.path.join(run, "state.json")
        mpath = os.path.join(root, MF.MANIFEST_REL)
        state, hashes = _start(run, statef, log, {"run_r5.py": ME, "report_r5.py": REPORT_R5,
                                                  "verdict_r5.py": VERDICT_R5, "manifest": mpath})
        pins = check_pins(os.path.join(run, f"pins_start{len(state['starts'])}.json"), prereg_dir)
        if not pins["ok"]:
            log.write(f"{STOP} {now()}: pinned file mismatch {pins['mismatches']}\n")
            raise SystemExit(f"{STOP}: pinned file mismatch")
        require_gate(run)
        manifest = manifest if manifest is not None else json.load(open(mpath))
        queue = queue if queue is not None else QR.load_queue(QUEUE)
        check_queue_vs_manifest(queue, manifest)
        env = env if env is not None else env_check(os.path.join(run, f"env_check{len(state['starts'])}.json"),
                                                    manifest=manifest)["repositories"]
        state["starts"].append({"at": now(), "sha256": hashes, "driver_entry": _rel(entry["file"]),
                                "driver_entry_sha256": entry["entry_sha256"], "done_before": len(state["keys"])})
        log.write(f"start {now()} {hashes} pins ok ({pins['files']} rows); {len(state['keys'])} keys already done\n")
        log.flush()
        probe = probe or probe_entry
        for key in sorted(manifest["entries"]):
            if key in state["keys"]:
                continue
            e = dict(manifest["entries"][key], key=key)
            log.write(f"key {key} {e['status']} {now()}\n")
            log.flush()
            rec = probe(run, e, env, log, root)
            if "result" in rec:
                log.write(f"  -> {rec['result'].get('verdict')} {rec['result'].get('cause') or ''} {now()}\n")
            state["keys"][key] = rec
            _dump(statef, state)
        _dump(statef, state)
        pins2 = check_pins(os.path.join(run, "pins_after_last_map.json"), prereg_dir)
        log.write(f"run done {now()} ({len(state['keys'])} keys); pins after the last map: "
                  f"{'ok' if pins2['ok'] else 'MISMATCH ' + str(pins2['mismatches'])}\n")
        if not pins2["ok"]:
            raise SystemExit(f"{STOP}: pinned file mismatch after the last map")
    return state


# ================================================================ 6. controls (15.B5, ANSWERS Q1, Q2, Q14)

# WHERE THE CONTROL MAPS COME FROM: the round-4 adapters, benchmark/stepmap/adapters/harvest_r4/manifest.json
# (R4_MANIFEST), every configuration's adapter (and template) checked against the sha256 that manifest records
# before the first control probe (require_r4_adapters); they
# are probed here with harvest._probe_config exactly as round 4 did. No round-5 adapter is used for a control.
PYGIMLI_MAP = "gimli-org/pyGIMLi:pygimli/solver/solver.py:2763:RungeKutta.step"
# S15-OPEN: the s15 labels -> round-4 maps. 'CTS step_u!' is the lsrk.jl:56 map (the one round 4's own Step 0 calls
# 'CTS step_u!'; the integrators.jl:449 step_u! map runs IMEX tables and is not this control). 'pyGIMLi order=2' has
# no round-4 configuration (round 4 ran order=1, 3, 4, 5): it is reported with no map ('not named' in report_r5).
NEGATIVE_MAPS = {
    "CTS step_u!": ("CliMA/ClimaTimeSteppers.jl:src/solvers/lsrk.jl:56:step_u!", None),
    "Trixi 2N": ("trixi-framework/Trixi.jl:src/time_integration/methods_2N.jl:131:step!", None),
    "Trixi SSP": ("trixi-framework/Trixi.jl:src/time_integration/methods_SSP.jl:170:step!", None),
    "Trixi 3Sstar": ("trixi-framework/Trixi.jl:src/time_integration/methods_3Sstar.jl:175:step!", None),
    "Trixi PERK2": ("trixi-framework/Trixi.jl:src/time_integration/paired_explicit_runge_kutta/methods_PERK2.jl:244:"
                    "step!", None),
    "moose": ("idaholab/moose:test/tests/time_integrators/explicit_ssp_runge_kutta/compute_gold_values.py:35:"
              "SSPRK.solveStep", None),
    "pyGIMLi order=1": (PYGIMLI_MAP, ("pyGIMLi RungeKutta.step order=1",)),
    "pyGIMLi order=2": (PYGIMLI_MAP, ("pyGIMLi RungeKutta.step order=2",)),
}
assert tuple(NEGATIVE_MAPS) == RP.NEGATIVE_CONTROLS


def control_configs(r4_manifest=None):
    """[(label, map id, config index, map record, config record)] to probe: the positive control's order=3
    configuration and every configuration of the negative-control maps that round 4's manifest has."""
    man = r4_manifest or json.load(open(R4_MANIFEST))
    out = []
    want = [("POSITIVE", PYGIMLI_MAP, (RP.O3_CONFIG,))] + [(lab, mid, cf) for lab, (mid, cf) in NEGATIVE_MAPS.items()]
    for lab, mid, only in want:
        m = man["maps"][mid]
        for k, cfg in enumerate(m.get("configs", [])):
            if only is None or cfg["config"] in only:
                out.append((lab, mid, k, m, cfg))
    return out


def r4_adapter_mismatches(r4_manifest=None):
    """Every round-4 adapter, template and instance file (an instance is the adapter file a template configuration
    names) whose sha256 differs from the one the round-4 manifest records, over ALL its configurations (as
    harvest_r4.harvest_run checks before its first map), not only the control ones."""
    man = r4_manifest or json.load(open(R4_MANIFEST))
    bad = []
    for m in man["maps"].values():
        for cfg in m.get("configs", []):
            for path, want in ((cfg["adapter"], cfg["sha256"]), (cfg.get("template"), cfg.get("template_sha256"))):
                if path is not None and _sha_or_none(path) != want:
                    bad.append(path)
    return sorted(set(bad))


def require_r4_adapters(r4_manifest=None):
    bad = r4_adapter_mismatches(r4_manifest)
    if bad:
        raise SystemExit(f"REFUSED: round-4 adapter/template/instance files differ from {_rel(R4_MANIFEST)}: {bad}")


def run_controls(run, *, prereg_dir=PREREG, env=None, probe=None, r4_manifest=None):
    """Probe each control configuration once (RUN/controls.json; a configuration already there is never rerun:
    the founder control claim is evaluated on this one probe, Q1 'runs once'). Refuses to start, before any probe,
    if any round-4 adapter, template or instance file differs from the round-4 manifest (require_r4_adapters); the
    manifest itself is pinned by the driver's prereg entry (DRIVER_FILES)."""
    os.makedirs(run, exist_ok=True)
    require_driver_pin(prereg_dir)
    require_gate(run)
    pins = check_pins(os.path.join(run, "pins_controls.json"), prereg_dir)
    if not pins["ok"]:
        raise SystemExit(f"{STOP}: pinned file mismatch")
    require_r4_adapters(r4_manifest)
    path = os.path.join(run, "controls.json")
    doc = json.load(open(path)) if os.path.exists(path) else {"source": _rel(R4_MANIFEST), "configs": {}}
    env = env if env is not None else env_check(os.path.join(run, "env_check_controls.json"),
                                                repos=sorted(CONTROL_REPOS))["repositories"]
    with open(os.path.join(run, "controls.log"), "a") as log:
        for lab, mid, k, m, cfg in control_configs(r4_manifest):
            if cfg["config"] in doc["configs"]:
                continue
            ev =env.get(m["repo"], {"status": "FAILED", "reason": "no environment recorded"})
            if ev["status"] != "OK":
                res = {"config": cfg["config"], "verdict": UNKNOWN, "cause": f"{NOT_RUN_ENV}: {ev.get('reason')}"}
            else:
                res = (probe or _probe_control)(run, mid, k, m, cfg, log)
            doc["configs"][cfg["config"]] = {"label": lab, "map": mid, "repo": m["repo"], "result": res}
            _dump(path, doc)
    _dump(path, doc)
    return doc


def _probe_control(run, mid, k, m, cfg, log):
    res = H._probe_config(os.path.join(run, "controls"), mid, k, m, cfg, log)
    return R4.probe_coverage(os.path.join(run, "controls"), mid, k, m, cfg, res, log)


def names_config(claim, config):
    """S15-OPEN: a docs claim names a round-4 control configuration when the claim's function string, or the last
    component of its leading dotted name (manifest_r5.function_name), equals a whitespace-separated token of the
    configuration name ('LSRK144NiegemannDiehlBusch' in 'ClimaTimeSteppers step_u! LSRK144NiegemannDiehlBusch',
    'Trixi.PairedExplicitRK2' -> 'PairedExplicitRK2'). Only the function string is read (15.B3: blind to the claim's
    numerics)."""
    if not claim.function:
        return False
    toks = set(config.split())
    return claim.function in toks or MF.function_name(claim.function) in toks


def control_verdicts(controls, claims):
    """controls: controls.json 'configs'; claims: [(repo, claim key, ResolvedClaim)] of the stage B population
    (IN DOMAIN, order non-null). -> (docs_o3 [(claim, Verdict)], per_map {map: [(repo, claim, Verdict)]}, ids
    {label: map}, founder CheckerResult or None)."""
    docs_o3, per_map, ids, o3 = [], {}, {}, None
    for config, c in controls.items():
        res = checker_result(c["result"], c["repo"], config)
        if c["label"] == "POSITIVE":
            o3 = res
        else:
            ids[c["label"]] = c["map"]
        for repo, _, cl in claims:
            if repo != c["repo"] or not names_config(cl, config):
                continue
            v = V.verdict(cl, res)
            if c["label"] == "POSITIVE":
                docs_o3.append((cl, v))
            else:
                per_map.setdefault(c["map"], []).append((repo, cl, v))
    return docs_o3, per_map, ids, o3


# ================================================================ 7. the report

def load_repos(r5=HERE):
    """[{'repo', 'writer_a', 'writer_b'}] in REPOS.md order from the PRIMARY slots (slot_inputs.primary, sha256-checked),
    loaded as queue_r5.build_queue loads them (a file the loader refuses is a void writer)."""
    by = {}
    for repo, slot, path in QR.primary():
        try:
            cf = C.load(path, writer=slot, repo=repo, evidence_checker=C.check_evidence,
                        bundle_dir=str(IH.bundle_dir(repo)))
            by.setdefault(repo, {})[slot] = cf.claims
        except C.Refused:
            by.setdefault(repo, {})[slot] = None
    return [{"repo": r, "writer_a": by.get(r, {}).get("w1"), "writer_b": by.get(r, {}).get("w2")}
            for r in IH.repos()]


def cited_languages(path):
    """The languages the extension of a cited file allows (pack_output.EXT_LANGS, pinned by PIN R5 ADAPTER TOOLING);
    () for an extension it does not know."""
    return PO.EXT_LANGS.get(os.path.splitext(path)[1].lower(), ())


def adapter_compiled_keys(manifest, resolutions):
    """THE RECLASSIFICATION RULE (s15 CLARIFICATION, LANGUAGE: 'the language of a claim is the language of the file
    the blind adapter session's resolution cites; a compiled file gives OUT OF DOMAIN compiled').
    -> {manifest key: record} of the keys whose claims become OUT OF DOMAIN, row 'compiled, resolved to compiled at
    adapter stage (language from resolution, not docs)' (report_r5.ADAPTER_COMPILED).

    A key fires if and only if BOTH
    (1) its manifest_r5.json entry has status 'NO ADAPTER: compiled', and
    (2) the committed resolution.json of its final attempt (the one the manifest names, with that sha256) has status
        RESOLVED, no adapter file, no_adapter_reason 'compiled', and cites a compiled file: its step site's extension
        allows only compiled languages (pack_output.EXT_LANGS and COMPILED) and its own 'language' is one of them;
        the manifest entry's language and step site equal the resolution's.
    Nothing else fires. A 'NO ADAPTER: compiled' entry that fails (2) does not fire (assemble then refuses, because
    its outcome and this rule disagree).

    Decided from those committed records ALONE, by construction: the arguments are the parsed manifest_r5.json and
    {repository-relative resolution path: parsed resolution.json} (adapter_stage_records reads them). The function
    opens no file and takes no RUN directory, probe output, checker result or verdict; report() calls it on the
    committed files and passes the claim keys (adapter_compiled_claims) to report_r5.build."""
    out = {}
    for key, e in sorted(manifest["entries"].items()):
        if e.get("status") != MF.COMPILED:
            continue
        att = e["attempts"][e["final_attempt"] - 1]
        if att["resolution"] not in resolutions:
            raise SystemExit(f"{key}: no resolution record {att['resolution']} given")
        res = resolutions[att["resolution"]]
        site = res.get("step_site") or {}
        langs = cited_languages(site.get("path") or "")
        if not (res.get("status") == "RESOLVED" and res.get("adapter_file") is None
                and res.get("no_adapter_reason") == "compiled"
                and langs and all(x in PO.COMPILED for x in langs) and res.get("language") in langs
                and e.get("language") == res["language"] and e.get("step_site") == site):
            continue
        out[key] = {"repo": e["repo"], "function": e["function"], "language": res["language"],
                    "step_site": site, "resolution": att["resolution"],
                    "resolution_sha256": att["resolution_sha256"]}
    return out


def adapter_stage_records(root=ROOT):
    """(manifest, {resolution path: record}): manifest_r5.json and the final attempt's resolution.json of every
    'NO ADAPTER: compiled' entry, each checked against the sha256 the manifest records. Committed adapter-stage files
    only: no adapter is imported and nothing under a RUN directory is read."""
    manifest = json.load(open(os.path.join(root, MF.MANIFEST_REL), encoding="utf-8"))
    res = {}
    for key, e in sorted(manifest["entries"].items()):
        if e.get("status") != MF.COMPILED:
            continue
        att = e["attempts"][e["final_attempt"] - 1]
        p = os.path.join(root, att["resolution"])
        if sha256(p) != att["resolution_sha256"]:
            raise SystemExit(f"{key}: {att['resolution']} differs from the sha256 manifest_r5.json records")
        res[att["resolution"]] = json.load(open(p, encoding="utf-8"))
    return manifest, res


def adapter_compiled_claims(fired, queue):
    """{claim key: record with its manifest 'key'} for every claim of the keys adapter_compiled_keys fired on, through
    the pinned queue's claim keys (QUEUE.json, a committed record)."""
    qk = {e["key"]: e for e in queue["entries"]}
    out = {}
    for key, rec in sorted(fired.items()):
        if key not in qk:
            raise SystemExit(f"{key}: resolved to compiled at adapter stage but not in the queue")
        for ck in qk[key]["claim_keys"]:
            out[ck] = dict(rec, key=key)
    return out


def stage_b_claims(repos, classes=None, adapter_compiled=()):
    """[(repo, claim key, ResolvedClaim)] of IN DOMAIN claims with a non-null order (resolve + domain, as report_r5),
    without the claims resolved to compiled at adapter stage."""
    classes = classes or D.repo_classes()
    out = []
    for e in repos:
        rr = RS.resolve_repo(e["repo"], e.get("writer_a"), e.get("writer_b"))
        for i, c in enumerate(rr.claims):
            k = RP.claim_key(e["repo"], i)
            if k not in adapter_compiled and D.in_stage_b(c, D.classify(c, classes[e["repo"]])):
                out.append((e["repo"], k, c))
    return out


def assemble(repos, outcomes, controls, *, adapter_compiled=None, gate_differences=(), hand_checked=(),
             excluded_counts=None, classes=None):
    """report_r5.build (with the adapter-stage compiled stratum `adapter_compiled`, adapter_compiled_claims), then the
    controls from the round-4 control probes (report_r5.positive_control and negative_controls on the docs claims
    that name them), and the STOP list: the 13.5 gate (Q13), the positive control (soundness), and any ORDER-BELOW on
    a negative control (traced before anything else is reported). Refuses if the claims whose outcome is OUT OF
    DOMAIN 'compiled' (manifest status) are not exactly the adapter_compiled claims (the rule)."""
    adapter_compiled = dict(adapter_compiled or {})
    by_status = {k for k, o in outcomes.items() if o.get("out_of_domain") == "compiled"}
    if by_status != set(adapter_compiled):
        raise SystemExit("'NO ADAPTER: compiled' outcomes and the adapter-stage rule disagree: outcome only "
                         f"{sorted(by_status - set(adapter_compiled))}, rule only "
                         f"{sorted(set(adapter_compiled) - by_status)}")
    rep = RP.build(repos, outcomes, classes=classes, gate_differences=gate_differences, hand_checked=hand_checked,
                   excluded_counts=excluded_counts, adapter_compiled=adapter_compiled)
    population = stage_b_claims(repos, classes, adapter_compiled)
    docs_o3, per_map, ids, o3 = control_verdicts(controls, population)
    pos = RP.positive_control(docs_o3, None)
    founder = None
    if pos["founder_needed"]:
        if o3 is None:
            raise SystemExit("the positive control needs the founder control claim, but the order=3 configuration "
                             "has not been probed (run `controls RUN`)")
        founder = V.verdict(RP.control_claim(), o3)
        pos = RP.positive_control(docs_o3, founder)
    # S15-OPEN: CONTROL CONFIGURATIONS ADD (ClimaTimeSteppers SSP333, ARK2GKC) have no round-4 adapter
    # configuration and no round-5 adapter here; report_r5 reports them 'not run' until the team adds them
    neg = RP.negative_controls(per_map, ids)
    for r in neg:
        if r["control"] not in ids:
            r["note"] = "no round-4 configuration with this name (round 4 ran pyGIMLi order=1, 3, 4, 5)"
    rep["controls"]["positive"] = pos
    rep["controls"]["negative"] = neg
    rep["controls"]["source"] = (f"control maps probed with the round-4 adapters of {_rel(R4_MANIFEST)}; the founder "
                                 f"control claim is '{RP.CONTROL_LABEL}', outside every rate")
    stop = ["13.5 gate: a difference (Q13)"] if gate_differences else []
    if pos["stop"]:
        stop.append("positive control (soundness)")
    stop += [f"negative control {r['control']}: ORDER-BELOW, traced before anything else is reported"
             for r in neg if r.get("trace_first")]
    rep["stop"] = stop
    rep["what"] = "round 5 stage B report (benchmark/claims_r5/run_r5.py; report_r5.build)"
    return rep


def report(run, out_dir=HERE, after_trace=None, hand_checked=()):
    """Write OUT_DIR/REPORT_R5_STAGE_B.{json,md}. With a STOP and no --after-trace (the committed trace), only
    RUN/STOP.json is written and the command exits non-zero."""
    state = json.load(open(os.path.join(run, "state.json")))
    controls = json.load(open(os.path.join(run, "controls.json")))["configs"]
    queue = QR.load_queue(QUEUE)
    manifest = json.load(open(MANIFEST))
    rebuilt = {e["key"]: e["claim_keys"] for e in QR.build_queue()["entries"]}
    if rebuilt != {e["key"]: e["claim_keys"] for e in queue["entries"]}:
        raise SystemExit("the PRIMARY claims no longer give the pinned queue's keys")
    g = gate_result(run)
    # the adapter-stage compiled stratum: committed manifest + resolutions only, decided before any RUN output is used
    fired = adapter_compiled_keys(*adapter_stage_records())
    rep = assemble(load_repos(), outcomes_of(queue, state["keys"]), controls,
                   adapter_compiled=adapter_compiled_claims(fired, queue), gate_differences=g["differences"],
                   hand_checked=hand_checked, excluded_counts=manifest.get("excluded_dir_candidates"))
    rep["driver"] = {"run_r5_py": sha256(ME), "report_r5_py": sha256(REPORT_R5), "verdict_r5_py": sha256(VERDICT_R5),
                     "manifest_r5_json": sha256(MANIFEST), "state_starts": state["starts"]}
    write_report(rep, run, out_dir, after_trace)
    return rep


def write_report(rep, run, out_dir, after_trace=None):
    """A STOP without a trace: only RUN/STOP.json, and exit non-zero (the trace comes before anything else is
    reported). Otherwise OUT_DIR/REPORT_R5_STAGE_B.{json,md}, the STOP list kept at the top.
    S15-OPEN: 'traced before anything else is reported' is enforced as: no report file until a trace file is named
    (--after-trace); the trace itself is the team's ('model-session review, founder-recorded')."""
    if rep["stop"] and not after_trace:
        _dump(os.path.join(run, "STOP.json"), {"stop": rep["stop"], "controls": rep["controls"]})
        raise SystemExit(f"{STOP}: {rep['stop']}; trace first, then `report RUN --after-trace TRACE`")
    if after_trace:
        rep["trace"] = {"file": after_trace, "sha256": sha256(after_trace)}
    _dump(os.path.join(out_dir, "REPORT_R5_STAGE_B.json"), rep)
    with open(os.path.join(out_dir, "REPORT_R5_STAGE_B.md"), "w") as fh:
        fh.write(RP.render_md(rep))


# ================================================================ 8. DEV ONLY: the halfheun dry run

DEV_REPO = "dev/halfheun"   # not a population repository
DEV_ADAPTER = "benchmark/adapters_r5/dev/dry_run/attempt1/adapter.py"
DEV_SRC = os.path.join(A5, "dev", "inputs", "halfheun", "src")


@contextlib.contextmanager
def dev_env(run, key, src=DEV_SRC):
    """DEV ONLY. harvest._probe_config reads the repository's source and Python from H.H3 (/tmp/w0708/h3). For the
    fake repository we point H.H3, for the duration of one probe, at a folder inside the probe's own work directory
    (the one directory sb.sh makes writable and visible): src/<dev> links to the dev source and py/<dev>/bin/python
    execs this worktree's .venv Python. Population entries never pass through here."""
    w = os.path.join(run, "w", hashlib.sha256(key.encode()).hexdigest()[:16], "0")
    h3 = os.path.join(w, "h3")
    d = H.repo_dir(DEV_REPO)
    os.makedirs(os.path.join(h3, "src"), exist_ok=True)
    os.makedirs(os.path.join(h3, "py", d, "bin"), exist_ok=True)
    link = os.path.join(h3, "src", d)
    if not os.path.islink(link):
        os.symlink(os.path.abspath(src), link)
    py = os.path.join(h3, "py", d, "bin", "python")
    with open(py, "w") as fh:
        fh.write(f'#!/bin/sh\nexec "{H.PY}" "$@"\n')
    os.chmod(py, 0o755)
    old = H.H3
    H.H3 = h3
    try:
        yield
    finally:
        H.H3 = old


def dev_entry():
    return {"key": "DEV__halfheun", "repo": DEV_REPO, "status": MF.READY, "language": "python",
            "adapter": DEV_ADAPTER, "adapter_sha256": sha256(os.path.join(ROOT, DEV_ADAPTER)), "default_config": False}


def dev_claim(order=2, time_dependence="non-autonomous", scheme="half-step Heun (DEV)"):
    """A synthetic resolved claim on the fake repository (DEV ONLY; not docs-derived)."""
    return RS.ResolvedClaim(repo=DEV_REPO, function="HalfStepHeun", scheme=scheme,
                            tableau_source=C.TableauSource("unstated", None), order=order, contract="unstated",
                            eltype="unstated", time_dependence=time_dependence, method_class="explicit_rk",
                            provenance="DEV ONLY", writers=(), order_source=RS.ORDER_STATED)


def dev_run(run):
    """DEV ONLY: the dry-run adapter through probe_entry -> outcome_of -> verdict_r5, with claims of order 2 and 3."""
    e = dev_entry()
    os.makedirs(run, exist_ok=True)
    with open(os.path.join(run, "dev.log"), "a") as log, dev_env(run, e["key"]):
        rec = probe_entry(run, e, {DEV_REPO: {"status": "OK"}}, log)
    o = outcome_of(rec)
    doc = {"what": "DEV ONLY: halfheun dry-run adapter (not a population repository)", "record": rec,
           "verdicts": {str(p): V.render(V.verdict(dev_claim(p), o["result"])) for p in (2, 3)}}
    _dump(os.path.join(run, "dev.json"), doc)
    return doc, o


# ================================================================ CLI

def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    sub = ap.add_subparsers(dest="cmd", required=True)
    f = sub.add_parser("freeze-check")
    f.add_argument("--freeze")
    p = sub.add_parser("check-pins")
    p.add_argument("out", nargs="?")
    for name in ("gate", "run", "controls", "dev"):
        sub.add_parser(name).add_argument("run")
    e = sub.add_parser("env-check")
    e.add_argument("out")
    r = sub.add_parser("report")
    r.add_argument("run")
    r.add_argument("--out", default=HERE)
    r.add_argument("--after-trace")
    r.add_argument("--hand-checked", help="JSON list of claim keys with a DEFAULT-CONFIG hand-check record")
    sub.add_parser("gate-files")
    a = ap.parse_args(argv)
    if a.cmd == "freeze-check":
        bad = freeze_check(freeze=a.freeze)
        print(json.dumps({"ok": not bad, "refused": bad}, indent=1))
        return 1 if bad else 0
    if a.cmd == "check-pins":
        d = check_pins(a.out)
        print(json.dumps({k: d[k] for k in ("files", "mismatches", "ok", "driver_entry")}, indent=1))
        return 0 if d["ok"] else 1
    if a.cmd == "gate":
        d = gate(a.run)
        print(json.dumps({k: d[k] for k in ("ok", "differences")}, indent=1))
        return 0 if d["ok"] else 1
    if a.cmd == "env-check":
        print(json.dumps(env_check(a.out)["counts"]))
    elif a.cmd == "run":
        harvest_run(a.run)
    elif a.cmd == "controls":
        run_controls(a.run)
    elif a.cmd == "report":
        hc = json.load(open(a.hand_checked)) if a.hand_checked else ()
        rep = report(a.run, a.out, a.after_trace, hc)
        print(json.dumps({"stop": rep["stop"]}))
    elif a.cmd == "dev":
        doc, _ = dev_run(a.run)
        print(json.dumps(doc["verdicts"], indent=1))
    elif a.cmd == "gate-files":
        for p, h in gate_files():
            print(f"{p} sha256 {h}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
