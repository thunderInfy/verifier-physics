"""Regenerates research/milestone-burgers/END_TO_END.md from the repository as it is.

    uv run python research/milestone-burgers/end_to_end.py           # write END_TO_END.md
    uv run python research/milestone-burgers/end_to_end.py --check   # exit 1 if END_TO_END.md is stale

Every number and verdict in the document comes from a run made here, through the existing entry points:
  - python -m physverify.spec SPEC --check             (physverify/spec/__main__.py: main)
  - python -m physverify.solvers.clawpack SETUP --spec  (physverify/solvers/clawpack.py: main)
  - python -m physverify.spec.convergence SPEC --scheme godunov --run SETUP --json
                                                        (physverify/spec/convergence.py: main)
  - physverify.schemes.check(load(row)) on every flux-equality row of specs/generated/burgers/
No check is reimplemented: this file captures what those print and lays it out. The fixed prose (what each step
means, what the document does not show) is written here; anything it says about a verdict is chosen by the verdict
the run returned, and a verdict this file does not expect is printed as it came, flagged UNEXPECTED. About a minute,
most of it the spec regeneration check.
"""

import contextlib
import decimal
import hashlib
import io
import json
import os
import re
import sys
from fractions import Fraction
from pathlib import Path

from physverify.solvers.clawpack import jump_labels, rounded
from physverify.spec import convergence as C

ROOT = Path(__file__).resolve().parents[2]
DOC = "research/milestone-burgers/END_TO_END.md"
SPEC = "specs/burgers.json"
GEN = "specs/generated/burgers"
FIX = "tests/fixtures/clawpack"
SCHEME = "godunov"

# (setup, what it is). The first two are the setups the milestone names; the fixed-step pair isolates efix.
SETUPS = [
    (f"{FIX}/riemann_book_burgers_setup.py",
     "the notebook's setup as published (efix is a parameter, default False; PyClaw's defaults otherwise)"),
    (f"{FIX}/setup_corrected.py", "the same setup with efix=True written in; everything else as published"),
    (f"{FIX}/setup_fixed_step.py",
     "efix=True, fixed dt (dt/dx = 1/2), no limiter, literal Riemann data (-1, 1), N = 200, T = 1/2"),
    (f"{FIX}/setup_fixed_step_no_efix.py", "setup_fixed_step.py with efix=False; nothing else changed"),
]
ORDER_TRAP = f"{FIX}/setup_default_order.py"
VARIABLE = f"{FIX}/setup_variable_step.py"     # literal Riemann data (-1, 1) with PyClaw's variable dt

# What the brief expected each run to give (the milestone's stated expectation), and the efix the setup writes.
EXPECT = {
    f"{FIX}/riemann_book_burgers_setup.py": ("off (parameter, default False)", "REFUTED, by the efix row"),
    f"{FIX}/setup_corrected.py": ("on", "VERIFIED/COVERED"),
    f"{FIX}/setup_fixed_step.py": ("on", "VERIFIED/COVERED"),
    f"{FIX}/setup_fixed_step_no_efix.py": ("off", "REFUTED, by the efix row"),
}

# The notebook's setup leaves its data to the caller; these are the values of its first run.
NOTEBOOK = f"{FIX}/setup_corrected.py"
NOTEBOOK_ARGS = ["--arg", "q_l=2", "--arg", "q_r=1", "--arg", "N=200", "--arg", "efix=True"]


def sha(path: str) -> str:
    return hashlib.sha256((ROOT / path).read_bytes()).hexdigest()


def capture(fn, argv):
    """(return code, stdout) of an entry point's main(argv)."""
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        try:
            code = fn(argv)
        except SystemExit as e:
            code = e.code
    return code, buf.getvalue()


# ------------------------------------------------------------------ the runs

def run_all() -> dict:
    from physverify.schemes import check, load
    from physverify.solvers import clawpack as K
    from physverify.spec import __main__ as spec_cli

    out = {"regen": capture(spec_cli.main, [SPEC, "--check"]), "setups": {}, "flux": []}
    for setup, _ in SETUPS + [(ORDER_TRAP, ""), (VARIABLE, "")]:
        code, text = capture(K.main, [setup, "--spec", SPEC])
        ccode, js = capture(C.main, [SPEC, "--scheme", SCHEME, "--run", setup, "--json"])
        out["setups"][setup] = {"exit": code, "text": text, "conv_exit": ccode, "conv": json.loads(js)}
    code, js = capture(C.main, [SPEC, "--scheme", SCHEME, "--json"])
    out["spec_level"] = json.loads(js)
    code, js = capture(C.main, [SPEC, "--scheme", SCHEME, "--run", NOTEBOOK, *NOTEBOOK_ARGS, "--json"])
    out["notebook"] = {"exit": code, "route": json.loads(js)["schemes"][0]["run"]["route"]["verdict"]}
    for p in sorted((ROOT / GEN).glob("*flux-equality*.json")):
        row = json.loads(p.read_text())
        c = check(load(str(p)))["claims"][0]
        out["flux"].append({"slug": p.stem, "name": row.get("name", ""), "verdict": c["verdict"],
                            "path": f"{GEN}/{p.name}"})
    return out


# ------------------------------------------------------------------ grades

LEAN = re.compile(r"Lean theorem")


def grade(r: dict) -> str:
    """The grade of one hypothesis status, from what the report says of it (never raised by this file)."""
    st, a = r["status"], r["assurance"]
    if st == "INPUT":
        return "INPUT (taken from the spec, not checked)"
    if st == "ARGUED":
        return f"ARGUED ({r.get('argued_in', 'file not named')})"
    if st == "NOT CERTIFIED":
        return "not decided"
    if st in ("CERTIFIED", "REFUTED"):
        if LEAN.search(a) and "not Lean" not in a:
            a = "Lean theorem, real arithmetic" if (r.get("lean") or dict()).get("record") else a
            return f"PROVEN ({a})" if st == "CERTIFIED" else f"refuted, PROVEN ({a})"
        if a.startswith("exact check"):
            if st == "CERTIFIED" and r["id"] == "H6" and C.THEOREM_RECORD in r["reason"]:
                return "EXACT at the data; every later step at this λ PROVEN (Lean theorem, real arithmetic)"
            return "EXACT" if st == "CERTIFIED" else "not met (EXACT refutation)"
    raise SystemExit(f"end_to_end.py: no grade for status {st!r}, assurance {a!r}; extend grade() by hand")


def lean_rows(scheme: dict) -> dict:
    """The hypotheses the report rests on the recorded Lean theorem about this spec: {id: theorem name}. Empty when
    the record does not match the spec or its sources (convergence.spec_theorem)."""
    return {h["id"]: h["lean"]["theorem"] for h in scheme["hypotheses"] if h.get("lean", {}).get("record")}


def link_line(text: str, name: str) -> str:
    for ln in text.splitlines():
        if re.match(r"\[[A-Z_]+\] " + re.escape(name) + r":", ln):
            return ln
    return f"(no line {name!r})"


def line_verdict(text: str, name: str) -> str:
    m = re.match(r"\[([A-Z_]+)\]", link_line(text, name))
    return m.group(1) if m else "absent"


# ------------------------------------------------------------------ the claims

# (claim, part/reading, row slug, meaning if VERIFIED, meaning if REFUTED), after FLUX_EQUALITY.md's table.
FLUX_CLAIMS = [
    ("BA-01", "part 1, reading B (shock data: single-wave flux = Godunov)", "flux-equality-murman-godunov-shock",
     "holds for all shock data", "false"),
    ("BA-01", "part 2 (and part 1 reading A: the branches agree at s = 0)", "flux-equality-stationary-shock-flux",
     "holds", "false"),
    ("BA-02", "part 1, reading A (whole fan on one side, flux level), uL >= 0",
     "flux-equality-murman-godunov-left-state-nonnegative", "holds for uL >= 0", "false"),
    ("BA-02", "part 1, reading A (whole fan on one side, flux level), uR <= 0",
     "flux-equality-murman-godunov-right-state-nonpositive", "holds for uR <= 0", "false"),
    ("BA-02", "part 1, reading B (transonic data included)", "broken-flux-equality-murman-godunov-rarefaction",
     "holds", "false: this reading of the printed claim fails at a transonic rarefaction"),
    ("BA-02", "part 3 (the flux for rarefaction data, by its branches)", "flux-equality-roe-single-wave",
     "holds", "false"),
    ("BA-03", "reading A (the full HLL flux = single-wave flux)", "broken-flux-equality-hll-single-wave",
     "holds", "false: this reading of the printed claim fails"),
    ("BA-03", "reading B (Roe average)", "flux-equality-roe-single-wave", "holds", "false"),
    ("BA-03", "reading B (one-wave HLL)", "flux-equality-one-wave-hll-single-wave", "holds", "false"),
    ("BA-04", "part 1 (Roe average satisfies Rankine-Hugoniot; also BA-06 part 1)",
     "flux-equality-roe-average-rankine-hugoniot", "holds", "false"),
    ("BA-04", "part 2 (Roe solver = single-wave solver, flux level)", "flux-equality-roe-single-wave",
     "holds", "false"),
    ("BA-06", "part 1 (as BA-04 part 1)", "flux-equality-roe-average-rankine-hugoniot", "holds", "false"),
    ("BA-06", "part 2 (one-wave HLL = single-wave solver)", "flux-equality-one-wave-hll-single-wave",
     "holds", "false"),
    ("BA-07", "the HLL middle state is the average", "flux-equality-hll-middle-state", "holds", "false"),
    ("BA-08", "part 2, at the flux level (stated as the equality the printed claim denies)",
     "broken-flux-equality-murman-godunov-transonic",
     "the printed claim is false: the fluxes agree on transonic data",
     "the printed claim holds at one transonic point (that it holds at every one is an inequality, not stated)"),
    ("BA-09", "reading B (each wave's averaged effect = its part of the fan, flux at x/t = 0)",
     "flux-equality-entropy-fix-godunov-transonic", "holds", "false"),
    ("BA-10", "part 3, the fix's flux at x/t = 0 (the sign conditions s1 < 0 < s2 are not stated)",
     "flux-equality-entropy-fix-godunov-transonic", "holds", "false"),
    ("BA-11", "speeds uL/2, uR/2 give q_m = 0", "flux-equality-hll-sonic-speeds-middle-state", "holds", "false"),
    ("BA-11", "as a solver: Godunov at a transonic rarefaction", "flux-equality-hll-sonic-speeds-godunov-transonic",
     "holds", "false"),
]

# The labels of the L1 bound for the notebook's runs (NOTEBOOK_RUNS_STATEMENT.md, Statement N), in the report's own words.
BOUND_LABELS = jump_labels() + ". Floating-point numbers are not covered"
MAX_STEPS = ("with PyClaw's default max_steps very fine grids may stop short of an output (NOTEBOOK_RUNS_STATEMENT.md, \"The step rule "
             "at an output time\")")
BOUND_THEOREMS = ("`pyclaw_jump_bound` in JumpRun.lean (at T itself: `pyclaw_jump_bound_near_at` in JumpTime.lean), from `fan_rate`, `fan_rate_between` (FanRate.lean) and `shock_rate`, "
                  "`shock_rate_between` (ShockRate.lean); in the limit `fan_limit`, `shock_limit`")

# Parts no row states or that are decided only in part, with the reason (FLUX_EQUALITY.md, "Not stated, and why", and claims.json's checker field).
UNKNOWN = [
    ("BA-02", "part 2", "an argument about one-step updates (both conservative, one cell affected, a CFL bound "
     "that is not printed), not an identity between fluxes"),
    ("BA-03, BA-04", "readings about fluctuations (PyClaw's wave-propagation form)", "not stated"),
    ("BA-05", "parts 1-3", "statements about the notebook's runs ((2, 1), (1, 2), (-1, 2), N = 200, efix=False, "
     "PyClaw's variable dt) and their limit under refinement. No kind compares a finite run with the exact "
     "solution at the notebook's grid, part 2 is a property of one finite run, and part 3 is a limit. The scalar "
     "Riemann study (step 5) ran the Roe/Murman flux on (-1, 2) and found it REFUTED_EMPIRICALLY (TESTED, its own "
     "runs at fixed dt/dx); that is related evidence, not this claim. With efix=False the flux is not Godunov's at a "
     "transonic rarefaction, so H9 is not met and the (-1, 2) run is not covered either way. For (2, 1) and (1, 2) the "
     "run is the same as with the fix (argued), so the bound of BA-12 part 3 carries over, with its labels: the L1 error on "
     "[-1, 1] is at most sqrt(2 T dx) + (3/2) dx on every grid, at every time up to the one the run reaches (T = 1/2), and "
     "tends to 0 with dx, up to that time; " + MAX_STEPS + ". \"Good approximations\" at N = 200 has no "
     "measure and is not decided"),
    ("BA-08", "parts 1 and 3", "part 1 is the structure of the exact Riemann solution (a PDE fact); part 3 is "
     "convergence, as BA-05 part 3"),
    ("BA-09", "reading A", "a definition plus W1 + W2 = uR - uL, true by substitution and saying nothing "
     "about the solver; not stated"),
    ("BA-10", "parts 1 and 2; part 3's signs", "parts 1 and 2 are PDE facts; part 3's sign conditions are "
     "inequalities, which the flux-equality form cannot state"),
    ("BA-12", "parts 1-3", "part 1: for (2, 1) and (1, 2) the runs with and without the fix are the same run "
     "in exact arithmetic, because the cell values stay between the two data, so the fix's branch is never taken "
     "(argued; the range bound is proved in Lean for the scheme with accepted steps; the runs also agree bit for bit "
     "on the grids we tested, `notebook_runs.py`). Part 2 has no measure: UNKNOWN. Part 3: with PyClaw's variable dt "
     "the runs are NOT COVERED by H7, but for each of (2, 1), (1, 2) and (-1, 2) there is a direct bound with a rate "
     "(NOTEBOOK_RUNS_STATEMENT.md, Statement N). On every grid, at every time up to the one the run reaches, the L1 error on "
     "[-1, 1] against the entropy solution is at most |a - b| (sqrt(M T dx) + (3/2) dx), with M = max(|a|, |b|) = 2 and "
     "T = 1/2; for (-1, 2) that is 3 (sqrt(dx) + (3/2) dx). So the runs converge as dx -> 0, up to the time each run "
     "reaches: " + MAX_STEPS + ". " + BOUND_LABELS + ". The bound uses no cited convergence theorem. Lean: " + BOUND_THEOREMS +
     ". The convergence report decides the bound's conditions on one run and prints the number. The note has a second proof, through "
     "Osher & Sanders, Theorem 3, with no rate; the code does not use it. Whether a small glitch remains at N = 200 "
     "is not decided"),
]

# The per-claim line of the claims decided only in part, in place of "UNKNOWN" for all their parts.
IN_PART = {
    "BA-05": "part 1, reading B (convergence for (2, 1) and (1, 2)): COVERED up to the time each run reaches, with the L1 bound of BA-12 part 3 (proved in "
             "Lean for our transcription of PyClaw's step, which is read and tested, not proved; that these runs are the runs with the fix is argued; not VERIFIED); part 1, reading A, and parts 2 and 3: UNKNOWN",
    "BA-12": "part 1, reading A (identical runs): ARGUED for (2, 1) and (1, 2), no cited theorem; part 3, convergence: "
             "COVERED up to the time each run reaches, with the L1 bound |a - b| (sqrt(M T dx) + (3/2) dx) (proved in Lean for our "
             "transcription of PyClaw's step, which is read and tested, not proved; not VERIFIED); part 2, and the glitch in part 3: UNKNOWN",
}


# ------------------------------------------------------------------ the document

def fence(text: str) -> list:
    return ["```", text.rstrip("\n"), "```"]


def cell(x) -> str:
    return str(x).replace("|", "\\|").replace("\n", " ")


def render(res: dict) -> str:
    sl = res["spec_level"]
    god = sl["schemes"][0]
    cited = sl["cited"]
    S = res["setups"]
    flux = {f["slug"]: f for f in res["flux"]}
    proven = lean_rows(god)
    thm = next(iter(proven.values()), None)
    L = []
    w = L.append

    w("# Burgers milestone, end to end")
    w("")
    w("Generated by `uv run python research/milestone-burgers/end_to_end.py` from the repository; "
      "`--check` exits 1 when this file is stale. Do not edit it by hand: edit the driver and regenerate. "
      "Every verdict below is what the named command printed when the file was generated.")
    w("")
    w("The chain: a spec (`specs/burgers.json`) generates the scheme rows and the solver binding; the scheme "
      f"`{SCHEME}` meets the flux-level hypotheses H1-H5 of the cited convergence theorem; one PyClaw setup is "
      "read by the solver link, which decides the run-level hypotheses H6-H11. When all hold, the theorem "
      "(CITED, not proven here) covers the run. Grades: PROVEN (Lean kernel), EXACT (exact check in Python), "
      "ARGUED (an argument in a named file), CITED, TESTED (float runs on stated data), INPUT (taken, not "
      "checked). " + (
          f"PROVEN here: {', '.join(proven)} for `{SCHEME}`, and H6's extension from the data to every step at a "
          f"fixed λ, by one Lean theorem, `{thm}`, about the flux Lean reads from the bytes of `{SPEC}`. It is a "
          "theorem in real arithmetic, not about PyClaw's floating point. The convergence theorem and the run are "
          "not proven." if proven else
          "No step here is PROVEN: no Lean theorem states any of H1-H11 for this scheme."))
    w("")

    # ---- headline
    w("## Headline")
    w("")
    w("| setup | efix | expected (brief) | link summary, as printed | exit | efix line | matches |")
    w("|---|---|---|---|---|---|---|")
    for setup, _ in SETUPS:
        r = S[setup]
        summ = r["text"].splitlines()[0]
        ef, exp = EXPECT[setup]
        ev = line_verdict(r["text"], "efix")
        if exp.startswith("VERIFIED"):
            ok = summ.startswith("COVERED")
        else:
            ok = summ.startswith("NOT COVERED") and ev == "REFUTED" and summ.startswith("NOT COVERED: H9 not met")
        w(f"| `{Path(setup).name}` | {ef} | {exp} | {cell(summ)} | {r['exit']} | {ev} | "
          f"{'yes' if ok else 'NO (see Findings)'} |")
    w("")
    w("The link's summary vocabulary is COVERED / NOT COVERED / UNDETERMINED; it never prints VERIFIED or "
      "REFUTED for a run. Per-field lines print PASS, REFUTED, UNRESOLVED, CERTIFIED, NOT_CERTIFIED, OPEN.")
    w("")

    # ---- summary of steps
    w("## Steps and grades")
    w("")
    rc, rtext = res["regen"]
    w("| step | what | grade | result |")
    w("|---|---|---|---|")
    w(f"| 1 | spec -> generated files | EXACT (byte equality) | {cell(rtext.strip())} (exit {rc}) |")
    for h in god["hypotheses"]:
        if h["id"] in ("H1", "H2", "H3", "H4", "H5"):
            w(f"| 2 | {h['id']}: {cell(h['hypothesis'][:90])} | {cell(grade(h))} | {h['status']} |")
    w(f"| 3 | the convergence theorem | {cited['label']} | {cell(cited['source'])} |")
    fx = S[f"{FIX}/setup_fixed_step.py"]["conv"]["schemes"][0]
    for h in fx["hypotheses"]:
        if h["id"] in ("H6", "H7", "H7v", "H8", "H9", "H10", "H11"):
            w(f"| 4 | {h['id']} for `setup_fixed_step.py` | {cell(grade(h))} | {h['status']} |")
    w("| 4 | H6-H11 for the other three setups | per setup, step 4 | |")
    w("| 5 | observed convergence | TESTED | step 5 |")
    nv = sum(f["verdict"] == "VERIFIED" for f in res["flux"])
    nr = sum(f["verdict"] == "REFUTED" for f in res["flux"])
    w(f"| 6 | the claims BA-01..BA-12 at the flux level | EXACT | {len(res['flux'])} rows: {nv} VERIFIED, "
      f"{nr} REFUTED, {len(res['flux']) - nv - nr} other |")
    w("")

    # ---- inputs
    w("## Inputs (sha256)")
    w("")
    inputs = [SPEC, f"{GEN}/MANIFEST.json", f"{GEN}/numerics_config.json", f"{GEN}/convergence_report.json",
              f"{GEN}/{SCHEME}.json"] + ([C.THEOREM_RECORD] + [
                  f"{C.THEOREM_DIR}/{n}" for n in json.loads((ROOT / C.THEOREM_RECORD).read_text())["sources"]]
                  if proven else []) + [s for s, _ in SETUPS] + [ORDER_TRAP,
              "research/milestone-burgers/claims.json", "research/milestone-burgers/CLAIMS.md"]
    w("| file | sha256 |")
    w("|---|---|")
    for p in inputs:
        w(f"| `{p}` | `{sha(p)}` |")
    w("")
    w(f"The flux-equality rows' sha256 are in step 6. The spec's sha256 recorded by the convergence report: "
      f"`{sl['spec_sha256']}`.")
    w("")
    w("`claims.json` is not regenerated here: `build_claims.py` reads a checkout of the upstream notebook "
      "repository, which is not part of this repository. Its claim list was frozen on "
      f"{json.loads((ROOT / 'research/milestone-burgers/claims.json').read_text())['frozen']}; the statuses in "
      "step 6 are today's, from today's runs, and do not edit it.")
    w("")

    # ---- step 1
    w("## Step 1: the spec and its generated files")
    w("")
    w(f"Command: `uv run python -m physverify.spec {SPEC} --check` (regenerates in memory, compares byte for "
      "byte with the committed files). Grade: EXACT.")
    w("")
    L.extend(fence(rtext))
    w("")
    w(f"Exit {rc}.")
    w("")

    # ---- step 2
    w(f"## Step 2: the scheme `{SCHEME}` and the flux-level hypotheses")
    w("")
    w(f"Command: `uv run python -m physverify.spec.convergence {SPEC} --scheme {SCHEME} --json` (the spec-level "
      "part comes from the committed convergence_report.json, whose bytes step 1 checked).")
    w("")
    w(f"Flux-level verdict, as printed: **{god['verdict']}**")
    w("")
    w("| # | hypothesis | status | assurance | grade | reason |")
    w("|---|---|---|---|---|---|")
    for h in god["hypotheses"]:
        if h["id"] in ("H1", "H2", "H3", "H4", "H5"):
            w(f"| {h['id']} | {cell(h['hypothesis'])} | {h['status']} | {cell(h['assurance'])} | "
              f"{cell(grade(h))} | {cell(h['reason'])} |")
    w("")
    if proven:
        w(f"PROVEN: {', '.join(proven)}, by `{thm}`. Lean reads `{SPEC}` itself: a reader and a formula parser, "
          "written in Lean, take the file's bytes to the row's flux F and the PDE's flux, and the theorem is about "
          "the real functions those formulas mean. For every real m <= M and λ > 0 with λ·max(|m|, |M|) <= 1 it "
          "gives H2 (the sum over neighbouring cells changes only by the two end fluxes), H3, H4 on [m, M] with "
          "constant max(|m|, |M|), H5 on [m, M], and that data in [m, M] stay there at every later step (H6). H2 "
          "has little content: the spec gives a flux and no separate update, so the flux form is how the update "
          "is defined (docs/spec-format.md). Real arithmetic throughout, no rounding.")
        w("")
        w(f"What was run: `uv run python research/milestone-burgers/check_godunov.py` inserts the bytes of `{SPEC}` "
          f"and runs Lean; its last recorded run is `{C.THEOREM_RECORD}`. The report uses the record only while the "
          "spec, the three Lean sources, the toolchain and the Mathlib pin have the recorded sha256. This document "
          "does not rerun Lean. Trusted: the Lean kernel, Mathlib's definitions, the script that inserts the "
          "bytes, the record, and that the reader's definitions in SpecReader.lean say what the spec format means.")
    else:
        w("No step here is PROVEN. The Lean code covers one-step discrete facts and their induction over steps "
      "(`conserves_of_telescoping` in lean/PhysVerify/Scheme.lean, `tvd_monotone_class_meaning` and "
      "`local_max_principle_monotone_class_meaning` in lean/PhysVerify/Harten.lean, `iterate_le` in "
      "lean/PhysVerify/AllN.lean; CONVERGENCE_SCOPE.md section 5); the report names a Lean theorem for a "
      f"hypothesis only when the kernel accepted one for that row, and for `{SCHEME}` it names none.")
    w("")

    # ---- step 3
    w("## Step 3: the theorem (CITED)")
    w("")
    w(f"- {cited['K']}")
    w(f"- {cited['CM']}")
    for p in cited["provenance"]:
        w(f"- Provenance: {p}")
    w(f"- Source: {cited['source']}.")
    w("")

    # ---- step 4
    w("## Step 4: one run per setup (H6-H11)")
    w("")
    w(f"Commands, for each SETUP below: `uv run python -m physverify.solvers.clawpack SETUP --spec {SPEC}` "
      f"(printed below, unchanged) and `uv run python -m physverify.spec.convergence {SPEC} --scheme {SCHEME} "
      "--run SETUP --json` (the table). The link reads the setup's source and PyClaw's defaults; it does not run "
      "PyClaw. Its per-field checks are exact on what it reads (assurance: \"not proven\").")
    w("")
    for setup, what in SETUPS:
        r = S[setup]
        s = r["conv"]["schemes"][0]
        w(f"### `{setup}`")
        w("")
        w(f"{what}. sha256 `{sha(setup)}`.")
        w("")
        w(f"Link exit {r['exit']}; convergence run-mode exit {r['conv_exit']}.")
        w("")
        L.extend(fence(r["text"]))
        w("")
        w("| # | status | grade | run |")
        w("|---|---|---|---|")
        for h in s["hypotheses"]:
            if h["id"] in ("H6", "H7", "H7v", "H8", "H9", "H10", "H11") or "run" in h:
                w(f"| {h['id']} | {h['status']} | {cell(grade(h))} | {cell(h.get('run', h['reason']))} |")
        info = [f"{x['line']} {x['verdict']}" for x in s["run"]["information"] + s["run"]["other"]]
        w("")
        w(f"Lines that decide no hypothesis: {', '.join(info) if info else 'none'}.")
        w("")

    # ---- step 5
    w("## Step 5: observed convergence (TESTED)")
    w("")
    w(god["tested"])
    w("")
    w("These are float runs at fixed dt/dx on their own data and grids; none of them is the cited theorem, and "
      "none uses the notebook's variable dt.")
    w("")

    # ---- step 6
    w("## Step 6: the claims BA-01..BA-12")
    w("")
    w("Command: `physverify.schemes.check(load(row))` on every `*flux-equality*.json` row under "
      f"`{GEN}/` (exact, by sign cells). Rows and their meanings follow "
      "research/milestone-burgers/FLUX_EQUALITY.md; a row whose verdict is not VERIFIED or REFUTED is printed "
      "as UNEXPECTED.")
    w("")
    w("| claim | part, reading | row | verdict | meaning |")
    w("|---|---|---|---|---|")
    for cid, part, slug, yes, no in FLUX_CLAIMS:
        v = flux[slug]["verdict"] if slug in flux else "MISSING"
        mean = {"VERIFIED": yes, "REFUTED": no}.get(v, "UNEXPECTED")
        w(f"| {cid} | {cell(part)} | `{slug}` | {v} | {cell(mean)} |")
    w("")
    w("Not decided, or only in part, and why:")
    w("")
    for cid, part, why in UNKNOWN:
        w(f"- {cid}, {part}: {why}.")
    w("")
    w("Per claim, today:")
    w("")
    claims = json.loads((ROOT / "research/milestone-burgers/claims.json").read_text())["claims"]
    for c in claims:
        rows = []
        for cid, part, slug, yes, no in FLUX_CLAIMS:
            if cid == c["id"]:
                v = flux.get(slug, {}).get("verdict", "MISSING")
                rows.append((part, v, {"VERIFIED": yes, "REFUTED": no}.get(v, "UNEXPECTED")))
        unk = [part for cid, part, _ in UNKNOWN if c["id"] in cid.split(", ")]
        bits = [f"{p}: row {v}, so {m}" for p, v, m in rows]
        bits += [IN_PART[c["id"]]] if c["id"] in IN_PART else [f"{p}: UNKNOWN" for p in unk]
        w(f"- **{c['id']}** ({c['topic']}): {'; '.join(bits) if bits else 'UNKNOWN'}.")
    w("")
    w("All flux-equality rows (each EXACT):")
    w("")
    w("| row | verdict | sha256 |")
    w("|---|---|---|")
    for f in res["flux"]:
        w(f"| `{f['slug']}` | {f['verdict']} | `{sha(f['path'])}` |")
    w("")

    # ---- what this does not show
    trap = S[ORDER_TRAP]["text"]
    w("## What this does not show")
    w("")
    w("- The convergence theorem is CITED, not proven. [CM] Theorem 1 (convergence, no rate) was read on "
      "page images. The √Δx rate is [S] Theorem 2.1, a secondary statement: [K], read on page images, "
      "proves it for the Lax scheme only. What C_T depends on is not stated in a source we read "
      "(CONVERGENCE_SCOPE.md section 2).")
    w("- The √Δx rate of [S] Theorem 2.1 is an upper bound for all BV data, not a prediction. An observed rate near 1 "
      "(step 5) is consistent with it and is not it (CONVERGENCE_SCOPE.md section 4).")
    w("- Float rounding is not modelled. " + ("The Lean theorem is about real numbers. " if proven else "") + "The link and H10/H11 reason about the scheme in exact arithmetic; "
      "PyClaw runs in float64 (H10_REDUCTION.md, \"Not covered\").")
    w("- H10 for Riemann data is ARGUED, not checked: u0 is not in L1(R), and the reduction to compact support "
      "through finite dependence cones is an argument (H10_REDUCTION.md). " + (
          "H4 is proven on each box [m, M], not on all of R; that a box is enough for the cited theorem, since the "
          "scheme never leaves it, is argued (CONVERGENCE_SCOPE.md section 3)." if "H4" in proven else
          "H4 and H6 also rest on argued steps (CONVERGENCE_SCOPE.md section 3)."))
    w("- One run is one Δx. COVERED says the theorem's hypotheses hold for that run's configuration; it does not "
      "measure the run's error or decide the refinement.")
    w("- The order-2 default trap: PyClaw's ClawSolver1D defaults to order 2 with a minmod limiter, and to "
      f"variable dt. `{ORDER_TRAP}` leaves them unset; the link prints:")
    w("")
    L.extend(fence("\n".join([trap.splitlines()[0], link_line(trap, "order"), link_line(trap, "limiters"),
                              link_line(trap, "time_integrator"), link_line(trap, "dt_variable")[:160] + " ..."])))
    w("")
    w(f"  Link exit {S[ORDER_TRAP]['exit']}.")
    w("- The notebook's own runs are not covered by the link (H7): with PyClaw's default variable dt the link REFUTES H7 "
      "(dt_variable) for both named setups, whatever efix is. `cfl_monitor` (and, with variable dt, "
      "`per_step_monotone`) stay OPEN: PyClaw's Courant check does not bound dt/dx·max|u|. Our bound for one jump, next, does reach them.")
    var, own = S[VARIABLE], S[f"{FIX}/setup_corrected.py"]
    vrun, orun = (x["conv"]["schemes"][0]["run"] for x in (var, own))
    fixed = S[f"{FIX}/setup_fixed_step.py"]
    frun = fixed["conv"]["schemes"][0]["run"]
    froute = frun["route"]
    foff = Fraction(froute["numbers"]["sum_dt_minus_T"])
    fgap = rounded(abs(foff), 2, decimal.ROUND_FLOOR if foff > 0 else decimal.ROUND_CEILING)     # as the report prints it
    w(f"- The convergence report also decides our L1 bound for one jump (NOTEBOOK_RUNS_STATEMENT.md, Statement N), which cites no "
      f"convergence theorem. When the bound holds it decides the verdict and the exit code, for a fixed and a variable step, and the cited "
      f"theorem's result is printed beside it. One exception, for a fixed step: if the accepted steps add up to less than T, by more "
      f"than the tolerance T/10^9, and the cited theorem covers the run, the cited theorem decides. The two say different things: the cited "
      f"theorem that the scheme converges as dx -> 0, our bound how large the error on this grid can be, in real arithmetic, up to T, or "
      f"up to the sum of the accepted steps if the run stopped earlier. For "
      f"`{FIX}/setup_fixed_step.py` our bound says {froute['verdict']} (at most {froute['numbers']['bound_printed']}, "
      f"{'against the exact solution at T' if froute['bound_at'] == '1/2' else 'at the sum of the accepted steps'}; measured on this "
      f"run's last cells at the sum of the accepted steps: {froute['numbers']['error_printed']}, rounded up); its accepted steps add up to "
      f"T {'+' if foff >= 0 else '-'} {fgap}, "
      f"our bound {'covers' if froute['reached_T'] else 'does not cover'} T, "
      f"and the report is decided by {frun['decided_by']}, exit "
      f"{fixed['conv_exit']}. For a variable step our bound is the only one that can cover the run. For `{VARIABLE}` it says {vrun['route']['verdict']}, report "
      f"exit {var['conv_exit']}; the link on its own still prints exit {var['exit']}, as H7 is about the fixed-step theorem. The "
      "report's summary:")
    w("")
    L.extend(fence(vrun["summary"]))
    w("")
    w(f"  For `setup_corrected.py` it says {orun['route']['verdict']}: {'; '.join(orun['route']['reasons'])}. "
      f"With the caller's values given it says {res['notebook']['route']}, report exit {res['notebook']['exit']}: `uv run python -m "
      f"physverify.spec.convergence {SPEC} --scheme {SCHEME} --run {NOTEBOOK} {' '.join(NOTEBOOK_ARGS)}` "
      "(NOTEBOOK_RUNS_STATEMENT.md, which also has (1, 2) and (-1, 2)).")
    w("- It bounds the L1 error of the scheme. When the run reached T it is |a - b| (sqrt(M tau dx) + (3/2) dx + M |T - tau|), against the "
      "exact solution at T, with tau the exact sum of the accepted steps. The theorem holds for any tau; that a sum below T by at most "
      "T/10^9 counts as T is our choice, and its cost is in the last term. When the run stopped earlier it is |a - b| (sqrt(M tau dx) + "
      "(3/2) dx), up to tau (step 6, BA-12). "
      "The bound does not measure the floating-point run. The report measures it separately: the L1 distance of the run's last "
      "cells from the exact solution at the sum of the accepted steps, in exact rationals. That is a number about one run, not a theorem, and "
      "it decides nothing. " + BOUND_LABELS + ".")
    w("- BA-05 and BA-12 (the runs and their limits) are decided only in part (step 6); the other parts listed in step 6 stay UNKNOWN.")
    w("")

    # ---- findings
    w("## Findings against the expected verdicts")
    w("")
    w("The milestone expected \"efix on: VERIFIED\" and \"efix off: REFUTED, by the efix row\". What the link "
      "printed:")
    w("")
    for setup, _ in SETUPS:
        r = S[setup]
        w(f"- `{Path(setup).name}` (efix {EXPECT[setup][0]}): \"{r['text'].splitlines()[0]}\" "
          f"efix line: `{link_line(r['text'], 'efix')}`")
    w("")
    w("No checker was changed to produce these. A run's summary is COVERED or NOT COVERED; a NOT COVERED run is "
      "one the cited theorem does not cover, which does not make the run or its results wrong.")
    w("")
    return "\n".join(L)


def main(argv=None) -> int:
    argv = sys.argv[1:] if argv is None else argv
    if argv not in ([], ["--check"]):
        print(__doc__)
        return 2
    os.chdir(ROOT)
    if str(ROOT) not in sys.path:
        sys.path.insert(0, str(ROOT))
    text = render(run_all())
    path = ROOT / DOC
    if argv == ["--check"]:
        if not path.is_file() or path.read_text() != text:
            print(f"{DOC}: stale; regenerate with uv run python research/milestone-burgers/end_to_end.py")
            return 1
        print(f"{DOC}: up to date")
        return 0
    path.write_text(text)
    print(f"wrote {DOC}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
