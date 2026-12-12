"""Published claims, stage 1: writes benchmark/published/claims.json and benchmark/published/specs/*.json.

Stage 1 only formalises; it runs no check. Rerunning this script rewrites the same bytes (no timestamps are
computed here). The claim texts, readings and predictions below are the preregistration of PREREG.md;
after the freeze they are not edited (a correction is a new dated entry, never an edit).

    uv run python benchmark/published/build.py          # write the files
    uv run python benchmark/published/build.py --check  # exit 1 if a written file differs
"""
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
SPECS = HERE / "specs"

FROZEN_UTC = "2026-12-12T16:04:15Z"
BASE_COMMIT = "e24e692b1b5a063b5cb8951faa8007595577266f"

# ---------------------------------------------------------------- numerical fluxes, as we transcribe them
BURGERS = {"flux": "u^2/2"}
F = {
    # Mishra, Fjordholm, Abgrall notes, Burgers f = u^2/2 (f'(u) = u)
    "central": "(uL^2 + uR^2)/4",                                     # (4.37)
    "one-sided": "uL^2/2",                                            # (4.38)
    "roe": "(uL^2 + uR^2)/4 - abs(uL + uR)*(uR - uL)/4",              # (4.23) with (4.21): A = (uL + uR)/2
    "lax-friedrichs": "(uL^2 + uR^2)/4 - (uR - uL)/(2*lam)",          # (4.30)
    "rusanov": "(uL^2 + uR^2)/4 - max(abs(uL), abs(uR))*(uR - uL)/2", # (4.32)
    "engquist-osher": "max(uL, 0)^2/2 + min(uR, 0)^2/2",              # (4.36) with omega = 0
    "godunov": "max(max(uL, 0)^2/2, min(uR, 0)^2/2)",                 # (4.15) in the form (4.16), omega = 0
}
EQ = {"central": "(4.37)", "one-sided": "(4.38)", "roe": "(4.23)", "lax-friedrichs": "(4.30)", "rusanov": "(4.32)",
      "engquist-osher": "(4.33)", "godunov": "(4.15)"}
MUSCL_L = "(uL + minmod(uR - uL, uL - uLL)/2)"
MUSCL_R = "(uR - minmod(uRR - uR, uR - uL)/2)"
GS_MUSCL_GODUNOV = f"max(max({MUSCL_L}, 0)^2/2, min({MUSCL_R}, 0)^2/2)"

# Gottlieb-Shu 1998, Shu-Osher form (1.8): row i lists alpha_i0..alpha_i,i-1
RK24 = {"shu_osher": {"alpha": [["1"], ["1/2", "1/2"]], "beta": [["1"], ["0", "1/2"]]}}        # (2.4) = (3.2)
RK25 = {"shu_osher": {"alpha": [["1"], ["1", "0"]], "beta": [["-20"], ["41/40", "-1/40"]]}}    # (2.5)
RK33 = {"shu_osher": {"alpha": [["1"], ["3/4", "1/4"], ["1/3", "0", "2/3"]],
                      "beta": [["1"], ["0", "1/4"], ["0", "0", "2/3"]]}}                         # (3.3)


def singleton(method):
    """Linear conditions that pin every Shu-Osher coefficient to the method's value (a one-member class)."""
    a, b = method["shu_osher"]["alpha"], method["shu_osher"]["beta"]
    out = []
    for i, (ra, rb) in enumerate(zip(a, b), start=1):
        out += [f"alpha_{i}{k} = {v}" for k, v in enumerate(ra)] + [f"beta_{i}{k} = {v}" for k, v in enumerate(rb)]
    return out


# ---------------------------------------------------------------- spec files
SPEC = {}


def spec(fname, name, named, claims=None, pde=None, flux=None, params=None):
    s = {"name": name}
    if pde is not None:
        s["pde"] = pde
    if params:
        s["params"] = params
    if flux is not None:
        s["scheme"] = {"numerical_flux": flux}
    s["named_claims"] = named
    s["claims"] = claims or {}
    assert fname not in SPEC
    SPEC[fname] = s
    return f"specs/{fname}"


S_CEN_LIN = spec("mfa-central-linear.json", "MFA notes (4.37) central flux, linear advection a = 1 (instance of 'even for linear equations')",
                 ["von_neumann_stable_under_cfl", "stable_for_small_cfl"], {"von_neumann_cfl": ["0", "1"]},
                 {"flux": "a*u"}, "a*(uL + uR)/2", {"a": "1"})
S_ONE_ENT = spec("mfa-one-sided-burgers-entropy.json", "MFA notes (4.38) one-sided flux F = f(U_j), Burgers: entropy-solution selection",
                 ["selects_entropy_solution"], {}, BURGERS, F["one-sided"])
S_ROE_ENT = spec("mfa-roe-burgers-entropy.json", "MFA notes (4.23) Roe flux, Burgers: entropy-solution selection",
                 ["selects_entropy_solution"], {}, BURGERS, F["roe"])
S_CONS_CLASS = spec("mfa-conservation-class.json", "MFA notes Theorem 4.5, the 'if' direction: every scheme in finite volume form (4.14) is conservative (4.40)",
                    ["conservation_class"], {"conservation_class": {}})
S_CC = {k: spec(f"mfa-{k}-burgers-cc.json", f"MFA notes {EQ[k]} {k} flux, Burgers: consistency and conservation",
                ["consistent", "conservative"], {}, BURGERS, F[k]) for k in F}
S_MONO = {}
for k, cs in (("lax-friedrichs", ("1/2", "1")), ("rusanov", ("1/2", "1")), ("engquist-osher", ("1/2", "1")),
              ("godunov", ("1/2", "1")), ("central", ("1/2",)), ("one-sided", ("1/2",)), ("roe", ("1/2",))):
    for c in cs:
        S_MONO[k, c] = spec(f"mfa-{k}-burgers-monotone-{c.replace('/', '_')}.json",
                            f"MFA notes {EQ[k]} {k} flux, Burgers: monotone for lam*max|f'(u)| <= {c}",
                            ["monotone_under_cfl"], {"monotone_cfl": c}, BURGERS, F[k])
S_RUS_LIN = spec("mfa-rusanov-linear-monotone-1_2.json", "MFA notes (4.32) Rusanov flux, linear advection a = 1 (instance): monotone for lam*|a| <= 1/2",
                 ["monotone_under_cfl"], {"monotone_cfl": "1/2"}, {"flux": "a*u"},
                 "a*(uL + uR)/2 - abs(a)*(uR - uL)/2", {"a": "1"})
S_GS_FE = spec("gs98-fe-muscl-minmod-godunov-burgers.json",
               "GS98 (2.3): forward Euler, minmod MUSCL, Godunov flux, Burgers: TVD for dt <= dx/(2 max|u|)",
               ["tvd_under_cfl"], {"tvd_cfl": ["0", "1/2"]}, BURGERS, GS_MUSCL_GODUNOV)
S_GS_25 = spec("gs98-rk25-coefficient.json", "GS98 (2.5): SSP coefficient 0 ('clearly non-TVD')",
               ["ssp_coefficient"], {"ssp_coefficient": {"method": RK25, "relation": "=", "value": "0"}})
S_GS_24 = spec("gs98-rk24-coefficient-positive.json", "GS98 (2.4): a TVD Runge-Kutta method (SSP coefficient > 0)",
               ["ssp_coefficient"], {"ssp_coefficient": {"method": RK24, "relation": ">", "value": "0"}})
S_GS_24_STAGES = spec("gs98-rk24-stages-class.json", "GS98 p. 77: every stage of (2.4) keeps what forward Euler keeps, dt <= dt_FE",
                      ["ssp_class_preserves"], {"ssp_class": {"stages": 2, "c": "1", "conditions": singleton(RK24)}})
S_GS_32_C = spec("gs98-rk32-coefficient.json", "GS98 Proposition 3.1: (3.2) has CFL coefficient c = 1",
                 ["ssp_coefficient"], {"ssp_coefficient": {"method": RK24, "relation": "=", "value": "1"}})
S_GS_32_K = spec("gs98-rk32-class.json", "GS98 Proposition 3.1 with Lemma 1.1: (3.2) is TVD under dt <= 1*dt_FE",
                 ["ssp_class_preserves"], {"ssp_class": {"stages": 2, "c": "1", "conditions": singleton(RK24)}})
S_GS_33_C = spec("gs98-rk33-coefficient.json", "GS98 Proposition 3.2: (3.3) has CFL coefficient c = 1",
                 ["ssp_coefficient"], {"ssp_coefficient": {"method": RK33, "relation": "=", "value": "1"}})
S_GS_33_K = spec("gs98-rk33-class.json", "GS98 Proposition 3.2 with Lemma 1.1: (3.3) is TVD under dt <= 1*dt_FE",
                 ["ssp_class_preserves"], {"ssp_class": {"stages": 3, "c": "1", "conditions": singleton(RK33)}})
S_T_TVD = spec("t84-tvd-viscosity-class.json", "Tadmor 1984 Lemma 2.1: lam|df/dv| <= Q <= 1 gives TVD",
               ["tvd_incremental_form"], {"tvd_incremental_form": {"Q": "Q", "nu": "nu", "conditions": ["nu <= Q", "-nu <= Q", "Q <= 1"]}})
S_T_CIR = spec("t84-cir-burgers-entropy.json", "Tadmor 1984 p. 371: CIR scheme Q = lam|df/dv|, Burgers: entropy-solution selection",
               ["selects_entropy_solution"], {}, BURGERS, "(uL^2 + uR^2)/4 - abs(uL + uR)*(uR - uL)/4")
S_T_MAX = spec("t84-max-principle-viscosity-class.json", "Tadmor 1984 Lemma 2.2: lam|df/dv| <= Q <= 1/2 gives a maximum principle",
               ["max_principle_incremental_form"], {"max_principle_incremental_form": {"Q": "Q", "nu": "nu", "conditions": ["nu <= Q", "-nu <= Q", "Q <= 1/2"]}})

# ---------------------------------------------------------------- sources
SOURCES = [
    {"id": "MFA", "cite": "S. Mishra, U. S. Fjordholm, R. Abgrall, Numerical methods for conservation laws and related equations, "
                          "lecture notes (University of Oslo course MAT4301, autumn 2023 copy).",
     "url": "https://www.uio.no/studier/emner/matnat/math/MAT4301/h23/numcl_notes.pdf",
     "copy": "PDF fetched 2026-12-12, sha256 c2614509e080a82f60194afe426425c52dd3e5911f1c27169c074cf238ded9d6 (not committed); "
             "read as page images; printed page numbers equal PDF page numbers.",
     "sections": "Section 4.4, 'Consistent, conservative and monotone schemes', printed pages 48-50 (every sentence). "
                 "Definitions they cite were read for conventions only: (4.10) and its footnote 1 (p. 39), (4.15), (4.16) (p. 40), "
                 "(4.21), (4.23) (p. 42), (4.30), (4.32) (p. 44), (4.33)-(4.36) (pp. 45-46)."},
    {"id": "GS98", "cite": "S. Gottlieb, C.-W. Shu, Total variation diminishing Runge-Kutta schemes, Math. Comp. 67 (1998), no. 221, 73-85.",
     "url": "https://www.ams.org/journals/mcom/1998-67-221/S0025-5718-98-00913-2/S0025-5718-98-00913-2.pdf",
     "copy": "the AMS PDF refused our fetcher (HTTP 403); its text was read through the team's text-extraction tool (office extract), "
             "which keeps the journal page numbers; extract sha256 3983260aabf4fc740d89b74b2ce9e0920dfede2d7d9dd994e06f57244835e7e4 "
             "(not committed). The extraction garbles formulas: every formula below is our transcription of the extracted text, "
             "sentences are verbatim.",
     "sections": "Sections 2 and 3, journal pages 75-79 (every sentence of the body; the proofs in the Appendix not read)."},
    {"id": "T84", "cite": "E. Tadmor, Numerical viscosity and the entropy condition for conservative difference schemes, "
                          "Math. Comp. 43 (1984), no. 168, 369-381.",
     "url": "https://math.umd.edu/~tadmor/pubs/files/Tadmor-II.MathComp1984.pdf",
     "copy": "scanned PDF (no text layer) fetched 2026-12-12, sha256 caf591358c56c1a44dd0406e4d415e81c6cd06d2e2174f07a7ce59aa58c3f34c "
             "(not committed); read as page images.",
     "sections": "Section 2, 'Preliminaries', journal pages 370-372 (every sentence)."},
]

# ---------------------------------------------------------------- claims
# role: 'alternative' = two defensible readings of one sentence (each reported); 'conjunct' = the sentence asserts
# every conjunct; 'instance' = the sentence quantifies over a class (every f, every scheme) and the spec fixes one
# member: a refutation of a universal claim on an instance refutes it, a verification does not verify it.
# polarity 'negated': the source asserts the claim kind FAILS; the source and the checker agree when the
# checker answers REFUTED for the kind.

# readings whose sentence asserts that the kind FAILS: the source agrees with the checker when it answers REFUTED
NEGATED = {"MFA-01.R1", "MFA-01.R2", "MFA-02.R1", "MFA-03.R1", "MFA-06.c3", "MFA-07.c3",
           "MFA-13.central", "MFA-13.one-sided", "MFA-13.roe", "T84-02.R1"}


def R(rid, role, kind, spec_path, predicted, why, choices=(), params=None):
    sv = "REFUTED" if rid in NEGATED else "VERIFIED"
    return {"id": rid, "role": role, "kind": kind, "spec": spec_path, "params": params or {},
            "choices": list(choices), "predicted": predicted, "source_verdict": sv,
            "predicted_agreement": predicted == sv if predicted != "UNKNOWN" else None, "why": why}


MFA_CFL = ("CFL: the notes' (4.10), max_j |f'(U_j)| dt/dx <= 1/2 (p. 39); the max over all j and the checker's 'at each "
           "stencil state' agree for a three-point scheme (any stencil values are part of some grid data)")
MFA_CFL1 = ("CFL: footnote 1 of p. 39, max_j |f'(U_j)| dt/dx <= 1 ('the less strict requirement'); also the bound the "
            "workshop paper attributes to Rusanov's scheme")
BURG = "equation: Burgers, f(u) = u^2/2, the equation of every experiment in Chapter 4 (the sentence is for a general differentiable f)"

CLAIMS = [
    {"id": "MFA-01", "source": "MFA", "page": "48", "where": "Section 4.4, after (4.37)",
     "quote": "This flux gives the standard central difference scheme for the conservation law (4.1). As shown before, it ends up being unconditionally unstable, even for linear equations.",
     "assumptions": "flux (4.37): F(U_j, U_j+1) = (f(U_j) + f(U_j+1))/2, scheme (4.14); 'as shown before' points to Lemma 2.3 (p. 14), the energy of the linear central scheme grows at every step 'for any choice of dx, dt'",
     "polarity": "negated",
     "readings": [
         R("MFA-01.R1", "alternative", "von_neumann_stable_under_cfl", S_CEN_LIN, "REFUTED",
           "|g|^2 = 1 + nu^2 sin^2(theta) > 1 for every nu != 0", ["linear instance f = a u, a = 1", "range [0, 1]: 'unconditionally' means no nu in it helps; nu = 0 (dt = 0) is in the range and stable, so a refutation needs nu > 0"]),
         R("MFA-01.R2", "alternative", "stable_for_small_cfl", S_CEN_LIN, "REFUTED",
           "no nu0 > 0 works: same symbol", ["linear instance f = a u, a = 1", "'unconditionally unstable' as: not stable for any small CFL number (closest to 'for any choice of dx, dt')"]),
     ],
     "intended": "R2 (no time step makes it stable); R1 is the weaker 'not stable on all of [0, 1]'",
     "agree_if": "both REFUTED", "not_covered": "nonlinear f: no claim kind states stability of a nonlinear scheme"},
    {"id": "MFA-02", "source": "MFA", "page": "48", "where": "Section 4.4, after (4.38)",
     "quote": "However, with initial data (4.18), the scheme (4.38) reduces to the Roe scheme and provides an incorrect approximation.",
     "assumptions": "Burgers' equation (the preceding sentence: 'If we consider Burgers' equation with initial data (4.17)'); (4.38): F(U_j, U_j+1) = f(U_j); (4.18): U = -1 for x < 0, 1 for x > 0 (a rarefaction)",
     "polarity": "negated",
     "readings": [R("MFA-02.R1", "alternative", "selects_entropy_solution", S_ONE_ENT, "REFUTED",
                   "the stationary expansion shock -1 | 1 is a steady state of F = f(U_j) (f(-1) = f(1)), a non-entropy limit",
                   ["'provides an incorrect approximation' as: its limit is not the entropy solution (the notes' Fig. 4.6(b) shows the stationary shock for the Roe scheme)", "no CFL is stated; the claim kind has none"])],
     "intended": "R1", "agree_if": "REFUTED",
     "not_covered": "'reduces to the Roe scheme' (an identity of two schemes on one data set) is not a claim kind"},
    {"id": "MFA-03", "source": "MFA", "page": "48", "where": "Section 4.4, first paragraph",
     "quote": "However, the Roe scheme (4.23) may not converge to the entropy solution in some cases.",
     "assumptions": "(4.23) with the Roe average (4.21); Burgers in the notes' experiments",
     "polarity": "negated",
     "readings": [R("MFA-03.R1", "instance", "selects_entropy_solution", S_ROE_ENT, "REFUTED",
                   "-1 | 1 is steady for the Roe flux (A = 0 there)", [BURG + "; 'may not ... in some cases' is existential, so one equation with one failure confirms it"])],
     "intended": "R1", "agree_if": "REFUTED", "not_covered": ""},
    {"id": "MFA-04", "source": "MFA", "page": "48", "where": "Theorem 4.5",
     "quote": "Assume that H(0, . . . , 0) = 0. Then (4.39) is conservative if and only if there exists a function F_{j+1/2} = F(U_{j-p+1}, . . . , U_{j+p}) such that (4.39) can be written in the finite volume form (4.14).",
     "assumptions": "conservative means (4.40), sum_j U_j^{n+1} = sum_j U_j^n 'ignoring boundary conditions' (Definition 4.4); (2p+1)-point update (4.39)",
     "polarity": "asserted",
     "readings": [R("MFA-04.R1", "instance", "conservation_class", S_CONS_CLASS, "VERIFIED",
                   "telescoping sum on a periodic grid",
                   ["only the 'if' direction (finite volume form => conservative) is a claim kind; the 'only if' direction (needs H(0,...,0) = 0) is not stated by any kind", "periodic grids for 'ignoring boundary conditions'", "any flux stencil (covers every p)"])],
     "intended": "the whole equivalence; R1 covers one direction only", "agree_if": "VERIFIED",
     "not_covered": "the 'only if' direction"},
    {"id": "MFA-05", "source": "MFA", "page": "49", "where": "Section 4.4.2, after (4.43)",
     "quote": "It is straightforward to check that all the two-point numerical flux functions presented so far are consistent.",
     "assumptions": "consistency (4.43): F(U, ..., U) = f(U) for all U; 'presented so far': Godunov (4.15), Roe (4.23), the two-wave flux (4.26)/(4.27), Lax-Friedrichs (4.30), Rusanov (4.32), Engquist-Osher (4.33), central (4.37), one-sided (4.38)",
     "polarity": "asserted",
     "readings": [R(f"MFA-05.{k}", "conjunct", "consistent", S_CC[k], "VERIFIED", "F(u, u) = u^2/2 by substitution",
                    [BURG, f"flux {EQ[k]} as transcribed in build.py"]) for k in F],
     "intended": "all conjuncts", "agree_if": "every conjunct VERIFIED",
     "not_covered": "the two-wave flux (4.26)/(4.27): its speeds s^l, s^r are left open, so it is no specific scheme"},
    {"id": "MFA-06", "source": "MFA", "page": "49", "where": "Section 4.4.2, last paragraph",
     "quote": "for instance, the central scheme (4.37) is both consistent and conservative, but fails to be stable.",
     "assumptions": "flux (4.37); 'stable' is not defined in Section 4.4; Lemma 2.3 (energy growth) is the notes' instability result",
     "polarity": "asserted (consistent, conservative); negated (stable)",
     "readings": [
         R("MFA-06.c1", "conjunct", "consistent", S_CC["central"], "VERIFIED", "F(u, u) = f(u)", [BURG]),
         R("MFA-06.c2", "conjunct", "conservative", S_CC["central"], "VERIFIED", "flux form", [BURG]),
         R("MFA-06.c3", "conjunct", "von_neumann_stable_under_cfl", S_CEN_LIN, "REFUTED", "as MFA-01.R1",
           ["'fails to be stable' read on the linear instance a = 1 (the only setting in which a stability claim kind exists); polarity negated", "range [0, 1]"]),
     ],
     "intended": "all conjuncts", "agree_if": "c1 VERIFIED, c2 VERIFIED, c3 REFUTED", "not_covered": "stability for nonlinear f"},
    {"id": "MFA-07", "source": "MFA", "page": "49", "where": "Section 4.4.2, last paragraph",
     "quote": "Similarly, the Roe scheme (4.23) is consistent and conservative, but does not converge to the entropy solution in certain numerical experiments.",
     "assumptions": "(4.23) with (4.21); the experiments are Burgers with (4.18) (Fig. 4.6(b), p. 43)",
     "polarity": "asserted (consistent, conservative); negated (entropy solution)",
     "readings": [
         R("MFA-07.c1", "conjunct", "consistent", S_CC["roe"], "VERIFIED", "F(u, u) = f(u)", [BURG]),
         R("MFA-07.c2", "conjunct", "conservative", S_CC["roe"], "VERIFIED", "flux form", [BURG]),
         R("MFA-07.c3", "conjunct", "selects_entropy_solution", S_ROE_ENT, "REFUTED", "as MFA-03.R1",
           [BURG + " (the equation of the experiments the sentence cites)", "polarity negated"]),
     ],
     "intended": "all conjuncts", "agree_if": "c1 VERIFIED, c2 VERIFIED, c3 REFUTED", "not_covered": ""},
    {"id": "MFA-08", "source": "MFA", "page": "49", "where": "Section 4.4.2, last paragraph",
     "quote": "Conservation and consistency are shared by all the schemes discussed until now.",
     "assumptions": "as MFA-05 (the same list of schemes); every one is written in the finite volume form (4.14)",
     "polarity": "asserted",
     "readings": [R(f"MFA-08.{k}", "conjunct", "conservative", S_CC[k], "VERIFIED", "flux form (4.14) telescopes", [BURG]) for k in F],
     "intended": "all conjuncts", "agree_if": "every conjunct VERIFIED",
     "not_covered": "the consistency half is MFA-05's (same specs, not counted twice); the two-wave flux as in MFA-05"},
    {"id": "MFA-09", "source": "MFA", "page": "50", "where": "Section 4.4.4, first bullet",
     "quote": "Assume that the flux function f in (4.1) is a differentiable function. Then the following schemes are monotone: The Lax-Friedrichs scheme (4.30) has a smooth C^1 numerical flux function. [...] The condition (4.45) then follows from the CFL condition (4.10).",
     "assumptions": "monotone: H non-decreasing in each argument (Definition 4.7); (4.30) F = (f(a) + f(b))/2 - dx/(2 dt) (b - a); (4.10)",
     "polarity": "asserted",
     "readings": [
         R("MFA-09.R1", "alternative", "monotone_under_cfl", S_MONO["lax-friedrichs", "1/2"], "VERIFIED",
           "dH/dU_j = 0 and dH/dU_j+-1 = (1 -+ lam f')/2 >= 0 when lam|f'| <= 1", ["instance: " + BURG, MFA_CFL]),
         R("MFA-09.R2", "alternative", "monotone_under_cfl", S_MONO["lax-friedrichs", "1"], "VERIFIED",
           "as R1, the bound 1 is sharp for Lax-Friedrichs", ["instance: " + BURG, MFA_CFL1]),
     ],
     "intended": "R1 (the sentence cites (4.10))", "agree_if": "VERIFIED (an instance; a REFUTED would refute the general sentence)", "not_covered": "other f"},
    {"id": "MFA-10", "source": "MFA", "page": "50", "where": "Section 4.4.4, second bullet",
     "quote": "The Rusanov scheme (4.32) is monotone. The proof follows as above.",
     "assumptions": "(4.32): F = (f(U_j) + f(U_j+1))/2 - max(|f'(U_j)|, |f'(U_j+1)|)/2 (U_j+1 - U_j), the local wave speed s_j+1/2 of (4.31); 'as above' = the Lax-Friedrichs bullet: (4.45) follows from (4.10)",
     "polarity": "asserted",
     "readings": [
         R("MFA-10.R1", "alternative", "monotone_under_cfl", S_MONO["rusanov", "1/2"], "REFUTED",
           "at U_j-1 = -u, U_j = u, U_j+1 = -u: dH/dU_j = 1 - 3 lam u, negative for lam u > 1/3 (the derivative of the local speed max(|a|,|b|) adds to dF/da); the workshop paper reports the sharp bound 1/3",
           ["instance: " + BURG, MFA_CFL]),
         R("MFA-10.R2", "alternative", "monotone_under_cfl", S_MONO["rusanov", "1"], "REFUTED",
           "as R1, 1 > 1/3", ["instance: " + BURG, MFA_CFL1]),
         R("MFA-10.R3", "instance", "monotone_under_cfl", S_RUS_LIN, "VERIFIED",
           "for f = a u the Rusanov flux is the upwind flux, monotone for lam|a| <= 1",
           ["instance: linear advection a = 1 (s_j+1/2 = |a| is constant there)", MFA_CFL]),
     ],
     "intended": "R1: the sentence is for every differentiable f under (4.10); a REFUTED on the Burgers instance refutes it, and the gap is in the one-line proof (dF/da of (4.32) contains the derivative of s_j+1/2, which the Lax-Friedrichs computation does not have)",
     "agree_if": "R1, R2 VERIFIED; we predict REFUTED for both, a predicted disagreement with the source; R3 VERIFIED agrees but does not verify the sentence",
     "not_covered": "other f"},
    {"id": "MFA-11", "source": "MFA", "page": "50", "where": "Section 4.4.4, third bullet",
     "quote": "Furthermore, the CFL condition (4.45) is a consequence of (4.10). Hence, the Engquist-Osher scheme is monotone.",
     "assumptions": "(4.33)/(4.36): F = f^+(U_j) + f^-(U_j+1), f^+(U) = f(max(U, omega)), f^-(U) = f(min(U, omega)) for a convex f with minimum at omega (omega = 0 for Burgers); the notes print the second derivative as dF/da, read as dF/db",
     "polarity": "asserted",
     "readings": [
         R("MFA-11.R1", "alternative", "monotone_under_cfl", S_MONO["engquist-osher", "1/2"], "VERIFIED",
           "dH/dU_j = 1 - lam|U_j| >= 0, dH/dU_j-1 = lam max(U_j-1, 0) >= 0, dH/dU_j+1 = -lam min(U_j+1, 0) >= 0", ["instance: " + BURG, MFA_CFL]),
         R("MFA-11.R2", "alternative", "monotone_under_cfl", S_MONO["engquist-osher", "1"], "VERIFIED", "as R1, bound 1 sharp",
           ["instance: " + BURG, MFA_CFL1]),
     ],
     "intended": "R1", "agree_if": "VERIFIED", "not_covered": "other f"},
    {"id": "MFA-12", "source": "MFA", "page": "50", "where": "Section 4.4.4, fourth bullet",
     "quote": "The Godunov scheme (4.15) has a Lipschitz continuous flux function and is monotone.",
     "assumptions": "(4.15), for Burgers in the form (4.16) with omega = 0 (Exercise 4.1); the Godunov scheme is derived under (4.10) (pp. 39-40); the bullet itself states no CFL",
     "polarity": "asserted",
     "readings": [
         R("MFA-12.R1", "alternative", "monotone_under_cfl", S_MONO["godunov", "1/2"], "VERIFIED",
           "dF/da in [0, max(a, 0)], dF/db in [min(b, 0), 0], so dH/dU_j >= 1 - lam|U_j|", ["instance: " + BURG, MFA_CFL]),
         R("MFA-12.R2", "alternative", "monotone_under_cfl", S_MONO["godunov", "1"], "VERIFIED", "as R1",
           ["instance: " + BURG, MFA_CFL1]),
     ],
     "intended": "R1", "agree_if": "VERIFIED", "not_covered": "other f; the Lipschitz statement (no claim kind)"},
    {"id": "MFA-13", "source": "MFA", "page": "50", "where": "Section 4.4.4, after the bullets",
     "quote": "On the other hand, it is easy to check that the central flux (4.37), the one-sided flux (4.38) and the Roe flux (4.23) are not monotone.",
     "assumptions": "no CFL stated; monotone as Definition 4.7",
     "polarity": "negated",
     "readings": [R(f"MFA-13.{k}", "conjunct", "monotone_under_cfl", S_MONO[k, "1/2"], "REFUTED",
                    {"central": "dH/dU_j+1 = -lam U_j+1/2 < 0 for U_j+1 > 0",
                     "one-sided": "dH/dU_j-1 = lam U_j-1 < 0 for U_j-1 < 0",
                     "roe": "where U_j-1 + U_j > 0 the flux at j-1/2 is f(U_j-1), so dH/dU_j-1 = lam U_j-1 < 0 for U_j-1 < 0 < U_j"}[k],
                    ["instance: " + BURG + "; one failing instance confirms 'not monotone'", "CFL: (4.10), c = 1/2 (the sentence names none; each failure here holds at every c > 0)"])
                  for k in ("central", "one-sided", "roe")],
     "intended": "all conjuncts", "agree_if": "every conjunct REFUTED", "not_covered": ""},
    {"id": "GS-01", "source": "GS98", "page": "76", "where": "Section 2, (2.3)",
     "quote": "It is easy to prove, by using Harten's Lemma [4], that the Euler forward time discretization with this second order MUSCL spatial operator is TVD under the CFL condition (1.6): dt <= dx / (2 max_j |u_j^n|). (2.3)",
     "assumptions": "Burgers (2.1); u^-_{j+1/2} = u_j + minmod(u_j+1 - u_j, u_j - u_j-1)/2, u^+_{j+1/2} = u_j+1 - minmod(u_j+2 - u_j+1, u_j+1 - u_j)/2; h = the Godunov flux of Burgers; minmod(a, b) = (sign a + sign b)/2 min(|a|, |b|) (formula transcribed from the extracted text)",
     "polarity": "asserted",
     "readings": [R("GS-01.R1", "alternative", "tvd_under_cfl", S_GS_FE, "UNKNOWN",
                   "the checker's TVD checks are for f = a u only (docs/spec-format.md 3.5); a limiter spec with a nonlinear flux gets UNKNOWN",
                   ["Godunov flux of Burgers written as max(f(max(u-, 0)), f(min(u+, 0)))", "CFL: lam max|u| <= 1/2 written as tvd_cfl [0, 1/2]; that key bounds nu = a dt/dx, which has no meaning for Burgers, so this transcription is itself uncertain"])],
     "intended": "R1", "agree_if": "VERIFIED (a REFUTED would contradict the paper; UNKNOWN decides nothing)", "not_covered": ""},
    {"id": "GS-02", "source": "GS98", "page": "76", "where": "Section 2, (2.4)",
     "quote": "The TVD second order Runge-Kutta method we consider is the one given in [12]:",
     "assumptions": "(2.4): u1 = u^n + dt L(u^n), u^{n+1} = u^n/2 + u1/2 + dt L(u1)/2; 'TVD' in the paper's sense: TVD under dt <= c dt_1 for some c > 0 whenever forward Euler is TVD under dt <= dt_1 ((1.4)-(1.7))",
     "polarity": "asserted",
     "readings": [R("GS-02.R1", "alternative", "ssp_coefficient", S_GS_24, "VERIFIED", "radius of absolute monotonicity 1 > 0",
                   ["'a TVD Runge-Kutta method' as: SSP coefficient C > 0 (C = the radius of absolute monotonicity, the best c over all Shu-Osher forms)"])],
     "intended": "R1", "agree_if": "VERIFIED", "not_covered": ""},
    {"id": "GS-03", "source": "GS98", "page": "76", "where": "Section 2, after (2.5)",
     "quote": "The second one (2.5) is however clearly non-TVD, since it has negative betas in both stages (i.e. it partially simulates backward in time with wrong upwinding).",
     "assumptions": "(2.5): u1 = u^n - 20 dt L(u^n), u^{n+1} = u^n + (41/40) dt L(u^n) - (1/40) dt L(u1)",
     "polarity": "negated",
     "readings": [R("GS-03.R1", "alternative", "ssp_coefficient", S_GS_25, "VERIFIED",
                   "b = (41/40, -1/40) has a negative weight, so the radius of absolute monotonicity is 0",
                   ["'non-TVD' as: no positive c makes it TVD for every L whose forward Euler step is TVD, i.e. C = 0; written as the positive claim C = 0, so agreement is VERIFIED here (not REFUTED)", "Shu-Osher form as printed: alpha = [[1], [1, 0]], beta = [[-20], [41/40, -1/40]]"])],
     "intended": "R1", "agree_if": "VERIFIED", "not_covered": "the numerical oscillation of Fig. 1 (an experiment)"},
    {"id": "GS-04", "source": "GS98", "page": "77", "where": "Section 2, last paragraph",
     "quote": "On the other hand, the TVD Runge-Kutta method guarantees that each middle stage solution is also TVD.",
     "assumptions": "'the TVD Runge-Kutta method' is (2.4); the time step of the experiment is dt = dx/(2 max_j |u_j^n|), the forward Euler bound (2.3), i.e. c = 1",
     "polarity": "asserted",
     "readings": [R("GS-04.R1", "alternative", "ssp_class_preserves", S_GS_24_STAGES, "VERIFIED",
                   "both stages are convex combinations of forward Euler steps with dt <= dt_FE (Lemma 1.1, min alpha/beta = 1)",
                   ["the class is the single method (2.4), pinned by equalities on its Shu-Osher coefficients", "c = 1 (the experiment's dt is the forward Euler bound)", "the kind's quantifier 'every stage is in S' carries 'each middle stage'"])],
     "intended": "R1", "agree_if": "VERIFIED", "not_covered": ""},
    {"id": "GS-05", "source": "GS98", "page": "78", "where": "Proposition 3.1",
     "quote": "If we require alpha_ik >= 0 and beta_ik >= 0, then the optimal second order TVD Runge-Kutta method (1.8) is given by (3.2) with a CFL coefficient c = 1 in (1.9).",
     "assumptions": "(3.2) is (2.4); (1.9): c = min_{i,k} alpha_ik / beta_ik (Lemma 1.1)",
     "polarity": "asserted",
     "readings": [
         R("GS-05.R1", "alternative", "ssp_coefficient", S_GS_32_C, "VERIFIED", "radius of absolute monotonicity of (3.2) is 1",
           ["c read as the method's SSP coefficient C (best over Shu-Osher forms); the paper's c of (1.9) is the ratio of the printed form; they coincide only if the printed form is optimal"]),
         R("GS-05.R2", "alternative", "ssp_class_preserves", S_GS_32_K, "VERIFIED", "Lemma 1.1 with min alpha/beta = 1",
           ["c read as (1.9) of the printed form: the one-member class of (3.2) keeps what forward Euler keeps under dt <= 1 dt_FE"]),
     ],
     "intended": "R2 (the sentence says 'c = 1 in (1.9)'); R1 is the method-level reading",
     "agree_if": "both VERIFIED",
     "not_covered": "'optimal' (no 2-stage second-order method with alpha, beta >= 0 has c > 1): the order conditions are nonlinear in alpha, beta and the class kinds take linear conditions only"},
    {"id": "GS-06", "source": "GS98", "page": "78", "where": "Proposition 3.2",
     "quote": "If we require alpha_ik >= 0 and beta_ik >= 0, then the optimal third order TVD Runge-Kutta method (1.8) is given by (3.3) with a CFL coefficient c = 1 in (1.9).",
     "assumptions": "(3.3): u1 = u^n + dt L(u^n), u2 = 3/4 u^n + 1/4 u1 + 1/4 dt L(u1), u^{n+1} = 1/3 u^n + 2/3 u2 + 2/3 dt L(u2)",
     "polarity": "asserted",
     "readings": [
         R("GS-06.R1", "alternative", "ssp_coefficient", S_GS_33_C, "VERIFIED", "C(SSPRK(3,3)) = 1 (also the doc example of the kind)",
           ["as GS-05.R1"]),
         R("GS-06.R2", "alternative", "ssp_class_preserves", S_GS_33_K, "VERIFIED", "Lemma 1.1 with min alpha/beta = 1", ["as GS-05.R2"]),
     ],
     "intended": "R2", "agree_if": "both VERIFIED", "not_covered": "'optimal', as GS-05"},
    {"id": "T84-01", "source": "T84", "page": "371", "where": "Lemma 2.1",
     "quote": "The scheme (2.1) is total variation nonincreasing provided its numerical viscosity coefficient, Q_{v+1/2}, satisfies lambda |Delta f_{v+1/2} / Delta v_{v+1/2}| <= Q_{v+1/2} <= 1. (2.8)",
     "assumptions": "incremental form (2.4) with C^{+-}_{v+1/2} = (Q_{v+1/2} -+ lambda Delta f/Delta v)/2 (2.6); lambda = k/dx; Q may depend on the data at each interface",
     "polarity": "asserted",
     "readings": [R("T84-01.R1", "alternative", "tvd_incremental_form", S_T_TVD, "VERIFIED",
                   "(2.8) gives C+, C- >= 0 and C+ + C- = Q <= 1, Harten's conditions (2.9)",
                   ["Tadmor's C^+_{v+1/2}, C^-_{v-1/2} are the kind's C_{j+1/2}, D_{j-1/2}; viscosity form Q, nu with nu = lambda Delta f / Delta v per interface", "conditions |nu| <= Q <= 1 at each interface, no global names"])],
     "intended": "R1", "agree_if": "VERIFIED", "not_covered": ""},
    {"id": "T84-02", "source": "T84", "page": "371", "where": "after Lemma 2.1",
     "quote": "it is well known, for example, that the 3-point Courant-Isaacson-Rees scheme where Q_{v+1/2} = lambda |Delta f_{v+1/2} / Delta v_{v+1/2}|, may admit limit weak solutions violating the physically relevant entropy condition, e.g., [5], [12];",
     "assumptions": "a 3-point scheme is fixed by its Q (Remark p. 371): F = (f_v + f_v+1)/2 - |Delta f/Delta v| (v_v+1 - v_v)/2",
     "polarity": "negated",
     "readings": [R("T84-02.R1", "instance", "selects_entropy_solution", S_T_CIR, "REFUTED",
                   "for Burgers |Delta f/Delta v| = |uL + uR|/2 vanishes at -1 | 1, which is then steady",
                   ["instance: Burgers (our choice; 'may admit' is existential, one f suffices)", "the flux is the same expression as the notes' Roe flux, transcribed separately"])],
     "intended": "R1", "agree_if": "REFUTED", "not_covered": ""},
    {"id": "T84-03", "source": "T84", "page": "372", "where": "Lemma 2.2",
     "quote": "Consider the scheme (2.1) with a numerical viscosity coefficient, Q_{v+1/2}, satisfying lambda |Delta f_{v+1/2} / Delta v_{v+1/2}| <= Q_{v+1/2} <= 1/2. (2.12) Then, the following maximum principle inf_mu [v_mu(t)] <= v_v(t + k) <= sup_mu [v_mu(t)] (2.13) holds.",
     "assumptions": "as T84-01",
     "polarity": "asserted",
     "readings": [R("T84-03.R1", "alternative", "max_principle_incremental_form", S_T_MAX, "VERIFIED",
                   "0 <= C+-, each <= Q <= 1/2, so v_v(t+k) is a convex combination of v_v-1, v_v, v_v+1",
                   ["the kind states the LOCAL maximum principle, stronger than the global (2.13); the paper's proof gives the local one; a REFUTED of the local statement would not refute (2.13)"])],
     "intended": "R1", "agree_if": "VERIFIED", "not_covered": "the global form (2.13) itself is weaker than the kind"},
]


def claims_json():
    return {"frozen_utc": FROZEN_UTC, "base_commit": BASE_COMMIT, "stage": 1,
            "note": "predicted = the checker's verdict for the spec's named claim (the claim kind as stated, never its negation); "
                    "polarity 'negated' means the source asserts that the kind fails, so the source agrees with REFUTED",
            "sources": SOURCES, "claims": CLAIMS}


def dump(obj):
    return json.dumps(obj, indent=1, ensure_ascii=False) + "\n"


def outputs():
    out = {HERE / "claims.json": dump(claims_json())}
    for fname, s in SPEC.items():
        out[SPECS / fname] = dump(s)
    assert NEGATED <= {r["id"] for c in CLAIMS for r in c["readings"]}
    used = {r["spec"] for c in CLAIMS for r in c["readings"]}
    assert used == {f"specs/{f}" for f in SPEC}, used ^ {f"specs/{f}" for f in SPEC}
    for c in CLAIMS:
        for r in c["readings"]:
            assert r["kind"] in SPEC[r["spec"][len("specs/"):]]["named_claims"], r["id"]
    return out


def table():
    """The reading table of PREREG.md (markdown), from the same data."""
    rows = ["| Reading | Source, page | Role | Kind | Spec | Predicted | Source agrees if | Predicted agreement |",
            "|---|---|---|---|---|---|---|---|"]
    for c in CLAIMS:
        for r in c["readings"]:
            pa = {True: "yes", False: "**no**", None: "undecided"}[r["predicted_agreement"]]
            rows.append(f"| {r['id']} | {c['source']} p. {c['page']} | {r['role']} | `{r['kind']}` | `{r['spec'][6:]}` "
                        f"| {r['predicted']} | {r['source_verdict']} | {pa} |")
    return "\n".join(rows)


def main(argv):
    if "--table" in argv:
        print(table())
        return 0
    out = outputs()
    if "--check" in argv:
        bad = [str(p) for p, t in out.items() if not p.exists() or p.read_text() != t]
        print("\n".join(bad) or "ok")
        return 1 if bad else 0
    SPECS.mkdir(exist_ok=True)
    for p, t in out.items():
        p.write_text(t)
    print(f"wrote {len(out)} files")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
