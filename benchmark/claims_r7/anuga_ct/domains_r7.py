"""Round 7 anuga COMPUTED-TRANSCRIBED, phase A, step 1: which domain each claim (#3, #11, #4, #12) is about,
`Generic_Domain` (no forcing) or the shallow-water `Domain`. Writes DOMAINS_R7.{json,md}.

Every quote below is checked verbatim against the file at the given line (repository files only; the upstream lines
read in the scratch checkout are cited as upstream file:line and not re-read here). `--check`: the quotes still match
their files, the MD is the render of the JSON, and the JSON equals a fresh build from the committed shallow-water
traces (traces_sw/, from trace_sw_step.py).
"""
from __future__ import annotations

import argparse
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))
OUT_JSON = os.path.join(HERE, "DOMAINS_R7.json")
OUT_MD = os.path.join(HERE, "DOMAINS_R7.md")
TRACES_SW = os.path.join(HERE, "traces_sw")
SCHEMA = "anuga-ct-domains-r7/1"

RES_RK2 = "benchmark/adapters_r5/adapters/GeoscienceAustralia__anuga_core__evolve-one-rk2-step__908ca2d841/attempt1/resolution.json"
RES_RK3 = "benchmark/adapters_r5/adapters/GeoscienceAustralia__anuga_core__evolve-one-rk3-step__9fac99c102/attempt1/resolution.json"
DOCSTR = "benchmark/claims_r5/docs/GeoscienceAustralia__anuga_core/_docstrings/anuga/abstract_2d_finite_volumes/generic_domain.py.md"
RST = "benchmark/claims_r5/docs/GeoscienceAustralia__anuga_core/docs/source/setup_anuga_script/flow_algorithms.rst"
SCOPE = "benchmark/claims_r7/SCOPE_COMPILED_R7.md"
PREREG = "benchmark/claims_r7/PREREG_R7.md"


def q(path, line, text):
    return {"file": path, "line": line, "text": text}


# The claim evidence is the round 5 resolved claim (run_r5.load_repos + resolve.resolve_repo, index i): #3 and #4 from
# writer A, #11 and #12 from writer B. Their quotes cite the docstring dump and flow_algorithms.rst lines below.
Q = {
    "docstr_rk2": q(DOCSTR, 650, "[docstring: anuga.abstract_2d_finite_volumes.generic_domain.Generic_Domain."
                                 "evolve_one_rk2_step (anuga/abstract_2d_finite_volumes/generic_domain.py, line 2179)]"),
    "docstr_rk3": q(DOCSTR, 659, "[docstring: anuga.abstract_2d_finite_volumes.generic_domain.Generic_Domain."
                                 "evolve_one_rk3_step (anuga/abstract_2d_finite_volumes/generic_domain.py, line 2258)]"),
    "res_rk2": q(RES_RK2, 43, '"value": "Generic_Domain.evolve_one_rk2_step (generic_domain.py:2179), whose state '
                              'updates run in C _update (quantity_openmp.c:634) and _saxpy_centroid_values '
                              '(quantity_openmp.c:606)",'),
    "res_rk3": q(RES_RK3, 43, '"value": "Generic_Domain.evolve_one_rk3_step (generic_domain.py:2258), whose state '
                              'updates run in the Cython quantity_openmp_ext.update (quantity_openmp_ext.pyx:84)",'),
    "res_rk2_nf": q(RES_RK2, 45, '"why_not_forced": "Other sites with the same name: the Domain.evolve_one_rk2_step '
                                 'override in shallow_water/shallow_water_domain.py:6748 (same Quantity.update / saxpy '
                                 'C kernels on CPU; GPU dispatch to _evolve_one_rk2_step_c/_gpu at 6762/6764), '
                                 'gpu_evolve_one_rk2_step in shallow_water/gpu/gpu_kernels.c:686 and its Cython '
                                 'wrapper evolve_one_rk2_step_gpu in shallow_water/sw_domain_gpu_ext.pyx:2275. All '
                                 'perform the state arithmetic in compiled code; the generic one is chosen as the most '
                                 'direct, solver-agnostic owner of the name."'),
    "res_rk3_nf": q(RES_RK3, 45, '"why_not_forced": "Other sites with this name: shallow_water/shallow_water_domain.py:'
                                 '7902 (Domain.evolve_one_rk3_step override, same structure, same Q.update/saxpy Cython '
                                 'kernels, RHS from the compiled shallow-water flux kernels); shallow_water/'
                                 'sw_domain_gpu_ext.pyx:2296 evolve_one_rk3_step_gpu and gpu/gpu_kernels.c:823 '
                                 'gpu_evolve_one_rk3_step (GPU path, C). The generic one is the base definition and is '
                                 'the most directly named."'),
    "scope_11": q(SCOPE, 44, "### 1.1 anuga `evolve_one_rk2_step` / `evolve_one_rk3_step` (claims #3, #11, #4, #12)"),
    "scope_48": q(SCOPE, 48, "- **Python (the scheme).** `Generic_Domain.evolve_one_rk2_step`, "
                             "`abstract_2d_finite_volumes/generic_domain.py:2179`:"),
    "prereg_66": q(PREREG, 66, "3. Scope decisions: anuga generic RK2/RK3 (#3, #11, #4, #12) by COMPUTED-TRANSCRIBED, "
                               "after G1. moose (6 keys, 7"),
    "prereg_69": q(PREREG, 69, "their state update computes x*c/c at each stage (core_kernels.c:2453 at the record "
                               "commit), a nonlinear operation"),
    "ruling_182": q(PREREG, 182, "1. Domain of #3 and #4. They are graded as Generic_Domain claims. Settling line: "
                                 "this file's 2026-12-08 compiled-grades"),
    "rst_7": q(RST, 7, "ANUGA's flow algorithm controls how the shallow water equations are advanced in"),
    "rst_144": q(RST, 144, "DE1 — Runge–Kutta 2, CFL 1.0"),
    "rst_151": q(RST, 151, "* **Time stepping:** 2nd-order Runge–Kutta (Heun's predictor–corrector) —"),
    "rst_181": q(RST, 181, "DE2 — SSP-RK3, CFL 1.0"),
    "rst_188": q(RST, 188, "* **Time stepping:** strong-stability-preserving 3rd-order Runge–Kutta — three"),
}

SW_CONSEQUENCE = (
    "Under the stricter (shallow-water Domain) reading the brief's recipe for a defaulted claim cannot be applied, so "
    "phase A STOPS for this claim: (1) on the shallow-water Domain the rk2/rk3 step never calls "
    "quantity_openmp_ext.update / saxpy_centroid_values / backup_centroid_values (traces_sw/: "
    "quantity_openmp_state_helpers_called is empty); `_update` and its line 638 are not on that path at all. Its state "
    "writers are sw_domain_openmp_ext.update_conserved_quantities (-> core_update_conserved_quantities, "
    "anuga/shallow_water/gpu/core_kernels.c:2400, via sw_domain_openmp.c:402) and saxpy_conserved_quantities "
    "(-> core_saxpy_conserved_quantities, core_kernels.c:2714, which also does the RK3 `/ c` in C); the semi-implicit "
    "writer is the C kernel manning_friction_flat_semi_implicit (friction.py:36), not friction.py:139-140 "
    "(linear_friction, not a default forcing term). (2) That update kernel computes x*c/c (core_kernels.c:2453), "
    "the reason PREREG_R7.md keeps DE1/DE2 NOT REACHED (line 69 below); transcribing it here would contradict that "
    "entry. (3) PREREG_R7.md line 66 calls all four claims 'generic'. The brief says PREREG wins and to STOP on a "
    "difference: the domain of this claim needs a ruling before any phase A piece is graded for it.")

# Phase B step 0 (PREREG_R7.md entry "2026-12-09 Round 7, anuga COMPUTED-TRANSCRIBED: domain of #3/#4 ...", item 1).
GRADED_NARROWED = "the generic RK2/RK3 coefficient table the Generic_Domain docstring describes"
NOT_REACHED_DE = "DE1/DE2 shallow-water path NOT REACHED (compiled, x*c/c at core_kernels.c:2453)"
RULING_NOTE = ("Ruled after phase A, before any phase B run (PREREG_R7.md:182, item 1 of the 2026-12-09 rulings entry): "
               "graded as a Generic_Domain claim, settled by PREREG_R7.md:66. The graded statement is narrowed to '"
               + GRADED_NARROWED + "', not DE1/DE2; every report row carries on its grade line: " + NOT_REACHED_DE
               + ". The phase A analysis below (why the claim was defaulted) is kept as the record of why a ruling "
               "was needed.")
RULED = {"status": "settled", "domain": "Generic_Domain", "settled_by": "prereg_66", "ruling": "ruling_182",
         "phase_a_status": "defaulted (ambiguous)", "graded_statement": GRADED_NARROWED, "not_reached": NOT_REACHED_DE,
         "stop": False}

CLAIMS = [
    {"claim": "GeoscienceAustralia/anuga_core#3", "function": "evolve_one_rk2_step",
     "scheme": "Heun's predictor–corrector", "order": 2, "writer": "A",
     **RULED,
     "settling_candidates": ["res_rk2", "scope_48", "prereg_66"],
     "claim_evidence": ["docstr_rk2", "rst_144", "rst_151"],
     "against_generic": ["rst_7", "rst_144", "rst_151", "res_rk2_nf"],
     "why": "The claim's own evidence is split: its function and tableau come from the Generic_Domain docstring "
            "(generic_domain.py.md:650-654), but its scheme name comes only from the DE1 section of "
            "flow_algorithms.rst, which is about the shallow-water equations (rst:7) and is selected with "
            "domain.set_flow_algorithm, a shallow-water Domain method (shallow_water_domain.py:4788). The record's "
            "resolution names Generic_Domain but says itself that the choice was not forced (why_not_forced), and "
            "SCOPE / PREREG inherit that resolution. No line settles which domain the claim is about."},
    {"claim": "GeoscienceAustralia/anuga_core#11", "function": "evolve_one_rk2_step", "scheme": "RK", "order": 2,
     "writer": "B", "status": "settled", "domain": "Generic_Domain",
     "settled_by": "docstr_rk2", "also": ["res_rk2", "scope_48", "prereg_66"],
     "claim_evidence": ["docstr_rk2"], "against_generic": [],
     "why": "The claim's only evidence is the docstring of Generic_Domain.evolve_one_rk2_step (lines 651-654 under "
            "the header at 650, which names the class); the record resolves to the same method.",
     "stop": False},
    {"claim": "GeoscienceAustralia/anuga_core#4", "function": "evolve_one_rk3_step", "scheme": "SSP-RK3", "order": 3,
     "writer": "A", **RULED,
     "settling_candidates": ["res_rk3", "scope_11", "prereg_66"],
     "claim_evidence": ["docstr_rk3", "rst_181", "rst_188"],
     "against_generic": ["rst_7", "rst_181", "rst_188", "res_rk3_nf"],
     "why": "As #3: function and tableau from the Generic_Domain docstring (generic_domain.py.md:659-664), scheme name "
            "only from the DE2 section of flow_algorithms.rst (shallow water, rst:7). The record's resolution names "
            "Generic_Domain but says the choice was not forced."},
    {"claim": "GeoscienceAustralia/anuga_core#12", "function": "evolve_one_rk3_step", "scheme": "RK", "order": 3,
     "writer": "B", "status": "settled", "domain": "Generic_Domain",
     "settled_by": "docstr_rk3", "also": ["res_rk3", "scope_11", "prereg_66"],
     "claim_evidence": ["docstr_rk3"], "against_generic": [],
     "why": "The claim's only evidence is the docstring of Generic_Domain.evolve_one_rk3_step (lines 660-664 under "
            "the header at 659); the record resolves to the same method.",
     "stop": False},
]

RECORD_NOTE = ("The round 5 record's why_not_forced for rk2 says the shallow-water override uses the 'same "
               "Quantity.update / saxpy C kernels on CPU'; the traces in traces_sw/ show it does not (it uses the "
               "sw_domain_openmp_ext kernels). We note this; the record is not edited.")


def verify_quotes() -> list[str]:
    errs = []
    for k, v in Q.items():
        with open(os.path.join(ROOT, v["file"]), encoding="utf-8") as fh:
            lines = fh.read().split("\n")
        got = lines[v["line"] - 1].strip() if v["line"] <= len(lines) else None
        if got != v["text"]:
            errs.append(f"quote {k}: {v['file']}:{v['line']} is {got!r}")
    return errs


def load_sw() -> dict:
    out = {}
    for m in ("rk2", "rk3"):
        with open(os.path.join(TRACES_SW, f"trace_sw_{m}.json")) as fh:
            t = json.load(fh)
        out[m] = {k: t[k] for k in ("flow_algorithm", "forcing_terms", "multiprocessor_mode", "state_writers",
                                    "semi_implicit_writers", "quantity_openmp_state_helpers_called")}
        out[m]["compiled_functions"] = sorted({f"{c['module']}.{c['function']}" for c in t["step_compiled_calls"]})
    return out


def build() -> dict:
    errs = verify_quotes()
    if errs:
        raise SystemExit("\n".join(errs))
    return {"schema": SCHEMA, "quotes": Q, "claims": CLAIMS, "shallow_water_traces": load_sw(),
            "stricter_reading_consequence": SW_CONSEQUENCE, "record_note": RECORD_NOTE, "ruling_note": RULING_NOTE,
            "summary": {c["claim"]: c["status"] + (" (ruling)" if c.get("ruling") else "") + ": " + c["domain"]
                        for c in CLAIMS}}


def dumps(doc: dict) -> str:
    return json.dumps(doc, indent=1, sort_keys=True, ensure_ascii=False) + "\n"


def _quote_md(doc, key):
    v = doc["quotes"][key]
    return f"`{v['file']}:{v['line']}`: \"{v['text']}\""


def render_md(doc: dict) -> str:
    L = ["# DOMAINS_R7: which domain anuga claims #3, #11, #4, #12 are about", "",
         "Generated by `domains_r7.py`; `--check` verifies every quote against its file and re-renders this file. "
         "Phase A step 1 (`Generic_Domain`, no forcing, vs the shallow-water `Domain`).", "",
         "| claim | function | scheme (order) | status | domain |", "|---|---|---|---|---|"]
    for c in doc["claims"]:
        st = c["status"] + (" (ruling, PREREG_R7.md:182)" if c.get("ruling") else "")
        dom = c["domain"] + (f"; graded: {c['graded_statement']}; {c['not_reached']}" if c.get("ruling") else "")
        L.append(f"| {c['claim']} | `{c['function']}` | {c['scheme']} ({c['order']}) | {st} | {dom} |")
    for c in doc["claims"]:
        L += ["", f"## {c['claim']}: {c['status']}" + (" (ruling)" if c.get("ruling") else ""), ""]
        if c.get("ruling"):
            L += ["**Ruling.** " + doc["ruling_note"], "",
                  "Settled by:", "", "- " + _quote_md(doc, c["settled_by"]),
                  "- ruling: " + _quote_md(doc, c["ruling"]), "",
                  f"Phase A status (superseded by the ruling): {c['phase_a_status']}. " + c["why"], "",
                  "Lines that name Generic_Domain:", ""] + ["- " + _quote_md(doc, k) for k in c["settling_candidates"]]
            L += ["", "Against the generic reading (why a ruling was needed):", ""] + [
                "- " + _quote_md(doc, k) for k in c["against_generic"]]
            L += ["", "Phase A's STOP text, kept as written and resolved by the ruling: "
                  + doc["stricter_reading_consequence"], "", "- " + _quote_md(doc, "prereg_69")]
        elif c["status"] == "settled":
            L += [c["why"], "", "Settled by (the claim's own evidence):", "", "- " + _quote_md(doc, c["settled_by"]), "",
                  "Agreeing:", ""] + ["- " + _quote_md(doc, k) for k in c["also"]]
        else:
            L += [c["why"], ""]
            L += ["Lines that name Generic_Domain (all from the round 5 resolution, which calls itself not forced):",
                  ""] + ["- " + _quote_md(doc, k) for k in c["settling_candidates"]]
            L += ["", "Against the generic reading:", ""] + ["- " + _quote_md(doc, k) for k in c["against_generic"]]
            L += ["", "**STOP.** " + doc["stricter_reading_consequence"], "",
                  "- " + _quote_md(doc, "prereg_69")]
        L += ["", "Claim evidence lines: " + ", ".join(
            f"`{doc['quotes'][k]['file'].rsplit('/', 1)[1]}:{doc['quotes'][k]['line']}`" for k in c["claim_evidence"])]
    L += ["", "## The shallow-water Domain's step (traces_sw/, demonstration state, doubles, hashes only)", "",
          "| method | flow algorithm | forcing terms | writes the state | writes semi_implicit_update | "
          "quantity_openmp state helpers called |", "|---|---|---|---|---|---|"]
    for m, t in doc["shallow_water_traces"].items():
        L.append(f"| {m} | {t['flow_algorithm']} | {', '.join(t['forcing_terms'])} | "
                 + ", ".join(f"`{x.rsplit('.', 1)[1]}`" for x in t["state_writers"]) + " | "
                 + ", ".join(f"`{x.rsplit('.', 1)[1]}`" for x in t["semi_implicit_writers"]) + " | "
                 + (", ".join(t["quantity_openmp_state_helpers_called"]) or "none") + " |")
    L += ["", "All compiled functions the shallow-water step called: " + ", ".join(
        f"`{x.rsplit('.', 1)[1]}`" for x in sorted(set().union(*[set(t["compiled_functions"])
                                                              for t in doc["shallow_water_traces"].values()]))) + ".",
          "", doc["record_note"], ""]
    return "\n".join(L) + "\n"


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--check", action="store_true")
    a = ap.parse_args(argv)
    doc = build()
    if a.check:
        ok = True
        with open(OUT_JSON) as fh:
            if fh.read() != dumps(doc):
                print("FAIL: the JSON differs from a fresh build")
                ok = False
        with open(OUT_MD) as fh:
            if fh.read() != render_md(doc):
                print("FAIL: the MD is not the render")
                ok = False
        print("OK" if ok else "CHECK FAILED")
        return 0 if ok else 1
    with open(OUT_JSON, "w") as fh:
        fh.write(dumps(doc))
    with open(OUT_MD, "w") as fh:
        fh.write(render_md(doc))
    print(json.dumps(doc["summary"], indent=1))
    return 0


if __name__ == "__main__":
    sys.exit(main())
