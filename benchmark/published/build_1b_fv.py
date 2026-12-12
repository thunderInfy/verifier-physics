"""Published claims, stage 1b, share FV: writes benchmark/published/claims_1b_FV.json and
benchmark/published/specs/1b_fv/*.json.

Like build.py (stage 1), this only formalises; it runs no check. Stage 1's files are not touched: specs reused from
stage 1 are referenced by their stage-1 path, never rewritten. The claims below are the run set of
ADDENDUM_1B_FV.md (section 3); every other sentence is in CANDIDATES_1B_FV.md.

    uv run python benchmark/published/build_1b_fv.py          # write the files
    uv run python benchmark/published/build_1b_fv.py --check  # exit 1 if a written file differs
    uv run python benchmark/published/build_1b_fv.py --table  # the reading table of ADDENDUM_1B_FV.md
"""
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
SPECS = HERE / "specs"
OUT_DIR = SPECS / "1b_fv"

FROZEN_UTC = "2026-12-12T18:59:39Z"
SCOPE_COMMIT = "19cbaf9c"   # the commit that fixed the scope and the run cap (ADDENDUM_1B_FV.md, sections 2-3)
BASE_COMMIT = "2e2c6cc20073d82f683b207c950349f1f06d0416"

# ---------------------------------------------------------------- spec files
SPEC = {}           # new specs, file name -> object
STAGE1 = {          # stage-1 specs reused unchanged (identical scheme and claim), path -> named claims
    "specs/mfa-one-sided-burgers-cc.json": ["consistent", "conservative"],
    "specs/mfa-godunov-burgers-cc.json": ["consistent", "conservative"],
    "specs/mfa-lax-friedrichs-burgers-monotone-1.json": ["monotone_under_cfl"],
    "specs/mfa-conservation-class.json": ["conservation_class"],
    "specs/gs98-rk24-coefficient-positive.json": ["ssp_coefficient"],
}


def spec(fname, name, named, claims=None, pde=None, flux=None, params=None, update=None):
    s = {"name": name}
    if pde is not None:
        s["pde"] = pde
    if params:
        s["params"] = params
    if flux is not None:
        s["scheme"] = {"numerical_flux": flux}
    if update is not None:
        s["scheme"] = {"update": update}
    s["named_claims"] = named
    s["claims"] = claims or {}
    assert fname not in SPEC
    SPEC[fname] = s
    return f"specs/1b_fv/{fname}"


LIN = {"flux": "a*u"}
A1 = {"a": "1"}
UPWIND = "a*uL"
LF_LIN = "a*(uL + uR)/2 - (uR - uL)/(2*lam)"
U2 = {"flux": "u^2"}       # Hesthaven 2018 writes Burgers' equation with f = u^2 (Example 4.4)

S_UP = spec("upwind-linear.json", "Upwind flux a*uL, linear advection a = 1: von Neumann stable for 0 <= nu <= 1; conservative",
            ["von_neumann_stable_under_cfl", "conservative"], {"von_neumann_cfl": ["0", "1"]}, LIN, UPWIND, A1)
S_UP_12 = spec("upwind-linear-vn-1-2.json", "Upwind flux a*uL, linear advection a = 1: von Neumann stable for 1 <= nu <= 2 (read negated: unstable above nu = 1)",
               ["von_neumann_stable_under_cfl"], {"von_neumann_cfl": ["1", "2"]}, LIN, UPWIND, A1)
S_UP_NEG = spec("upwind-wrong-sign-linear.json", "Upwind formula a*uL used with a = -1 (wind from the right): von Neumann stable for -1 <= nu <= 0 (read negated)",
                ["von_neumann_stable_under_cfl"], {"von_neumann_cfl": ["-1", "0"]}, LIN, UPWIND, {"a": "-1"})
S_LF = spec("lax-friedrichs-linear.json", "Lax-Friedrichs, linear advection a = 1: von Neumann stable for 0 <= nu <= 1",
            ["von_neumann_stable_under_cfl"], {"von_neumann_cfl": ["0", "1"]}, LIN, LF_LIN, A1)
S_LF_12 = spec("lax-friedrichs-linear-vn-1-2.json", "Lax-Friedrichs, linear advection a = 1: von Neumann stable for 1 <= nu <= 2 (read negated: unstable above nu = 1)",
               ["von_neumann_stable_under_cfl"], {"von_neumann_cfl": ["1", "2"]}, LIN, LF_LIN, A1)
S_LF_UPD = spec("toro-lax-friedrichs-update-linear.json", "Toro (5.69): Lax-Friedrichs written as its update, linear advection a = 1: conservative",
                ["conservative"], {}, LIN, params=A1, update="(1 + a*lam)/2*um1 + (1 - a*lam)/2*up1")
S_MINMOD = spec("lv02-minmod-limiter-linear-tvd.json", "LeVeque 2002 (6.40) with the minmod limiter (6.39b), linear advection a = 1: TVD for 0 <= nu <= 1",
                ["tvd_under_cfl"], {"tvd_cfl": ["0", "1"]}, LIN, "a*uL + a/2*(1 - a*lam)*minmod(uR - uL, uL - uLL)", A1)
S_MINMOD_CLASS = spec("lv02-minmod-limiter-class.json", "LeVeque 2002: the one-limiter class phi = minmod(1, theta), phi = 0 for theta <= 0: TVD for 0 <= nu <= 1",
                      ["tvd_limiter_class"], {"tvd_limiter_class": {"nu_max": "1", "zero_for_nonpositive_r": True,
                                                                  "pieces": [{"on": "(0, 1]", "lo": "r", "hi": "r"},
                                                                             {"on": "[1, inf)", "lo": "1", "hi": "1"}]}})
MIDPOINT = {"shu_osher": {"alpha": [["1"], ["1", "0"]], "beta": [["1/2"], ["0", "1"]]}}   # LeVeque 2002 (10.16)
S_MIDPOINT = spec("lv02-rk-midpoint-coefficient.json", "LeVeque 2002 (10.16), the midpoint Runge-Kutta method: SSP coefficient 0 ('not one of these special methods')",
                  ["ssp_coefficient"], {"ssp_coefficient": {"method": MIDPOINT, "relation": "=", "value": "0"}})
S_MON_CLASS = spec("toro-monotone-flux-class-max-principle.json",
                   "Toro Theorem 13.36 on the class of 3-point conservative schemes with 0 <= dF/da <= L1, -L2 <= dF/db <= 0, lam (L1 + L2) <= 1: local maximum principle",
                   ["local_max_principle_monotone_class"],
                   {"local_max_principle_monotone_class": {"conditions": ["a_lo >= 0", "a_hi <= L1", "b_lo >= -L2", "b_hi <= 0",
                                                                          "lam >= 0", "lam*(L1 + L2) <= 1"]}})
S_BARRIER = spec("toro-godunov-order-barrier.json", "Toro Theorem 13.51: no monotone linear scheme for u_t + a u_x = 0 is second order (any stencil, non-integer nu)",
                 ["godunov_order_barrier"], {"godunov_order_barrier": {}})
S_HES_LF = spec("hes-lax-friedrichs-u2.json", "Hesthaven Example 4.4: Lax-Friedrichs flux for f = u^2 with alpha = 1/lam: consistent",
                ["consistent"], {}, U2, "(uL^2 + uR^2)/2 - (uR - uL)/(2*lam)")
S_HES_LW = spec("hes-lax-wendroff-u2.json", "Hesthaven Example 4.4: Lax-Wendroff flux for f = u^2: consistent",
                ["consistent"], {}, U2, "(uL^2 + uR^2)/2 - lam*(uL + uR)*(uR^2 - uL^2)/2")
S_HES_ROE = spec("hes-roe-u2-entropy.json", "Hesthaven (6.2) with piecewise-constant states (the Roe flux (4.4)), f = u^2: entropy-solution selection",
                 ["selects_entropy_solution"], {}, U2, "(uL^2 + uR^2)/2 - abs(uL + uR)*(uR - uL)/2")
S_HES_EO = spec("hes-engquist-osher-u2-monotone-1.json", "Hesthaven (6.9) Engquist-Osher flux, f = u^2: monotone for lam*max|f'(u)| <= 1",
                ["monotone_under_cfl"], {"monotone_cfl": "1"}, U2, "max(uL, 0)^2 + min(uR, 0)^2")
S_HES_HARTEN = spec("hes-harten-incremental-form.json", "Hesthaven Theorem 8.4 (Harten): C_{j+1/2}, D_{j+1/2} >= 0 and C_{j+1/2} + D_{j+1/2} <= 1 give TVD",
                    ["tvd_incremental_form"], {"tvd_incremental_form": {"C": "d", "D": "c", "conditions": ["c >= 0", "d >= 0", "c + d <= 1"]}})

# ---------------------------------------------------------------- sources
SOURCES = [
    {"id": "LV92", "cite": "R. J. LeVeque, Numerical Methods for Conservation Laws, Lectures in Mathematics ETH Zürich, Birkhäuser, 2nd ed. 1992.",
     "copy": "local PDF (scan with a text layer) supplied by the team, not committed; read as page images; printed page = PDF page - 13.",
     "sections": "10.6, 10.7, 12.1, 13.2, 15.3, 15.4, 15.5, 15.7, 16.2 (text before 16.2.1); every sentence (CANDIDATES_1B_FV.md)."},
    {"id": "LV02", "cite": "R. J. LeVeque, Finite Volume Methods for Hyperbolic Problems, Cambridge University Press, 2002.",
     "copy": "local PDF supplied by the team, not committed; read as page images; printed page = PDF page - 22. "
             "Second citations from LeVeque's lecture slides fvmhp01-25.pdf where a slide restates a run-set claim.",
     "sections": "4.4, 4.6, 4.8, 4.9, 4.11, 4.12, 6.7, 6.8, 6.11, 6.12, 9.11, 12.1, 12.5, 12.6, 12.7, 12.8, 12.9; "
                 "sub-headings 8.3.4, 8.3.5, 10.4.2, 12.12.4; every sentence."},
    {"id": "TORO09", "cite": "E. F. Toro, Riemann Solvers and Numerical Methods for Fluid Dynamics, Springer, 3rd ed. 2009.",
     "copy": "local PDF (OCR scan) supplied by the team, not committed; read as page images, so every quote was checked by eye "
             "against the page image; printed page = PDF page - 28.",
     "sections": "5.2.1, 5.3.2, 5.3.3, 5.3.4, 7.3.1, 10.2.1, 11.1.1, 13.5.1, 13.5.3, 13.6 (text before 13.6.1), 13.6.1, 13.6.2, "
                 "13.7.1-13.7.4, 13.8.1, 13.9.1, 13.9.2; every sentence."},
    {"id": "HES18", "cite": "J. S. Hesthaven, Numerical Methods for Conservation Laws: From Analysis to Algorithms, SIAM, 2018.",
     "copy": "local PDF supplied by the team, not committed; read as page images; printed page = PDF page - 9 (chapter 4), "
             "- 7 (chapter 6); chapters 8-10 as recorded per claim.",
     "sections": "4.1, 4.2, 6.1, 6.2.2, 8.2.1, 8.2.2, 9.1.1, 9.1.2, 10.1.2; every sentence."},
    {"id": "GR21", "cite": "E. Godlewski, P.-A. Raviart, Numerical Approximation of Hyperbolic Systems of Conservation Laws, Springer, 2nd ed. 2021.",
     "copy": "local PDF supplied by the team, not committed; table of contents read only.",
     "sections": "none: by the scope rule (ADDENDUM_1B_FV.md, section 2, item 3) every numerical chapter is about systems, "
                 "boundary conditions or multidimensional problems."},
]

# ---------------------------------------------------------------- claims
NEGATED = {"LV92-01.c2", "LV02-01.R1", "LV02-01.R2", "LV02-05.c1", "LV02-05.c2", "HES-16.R1"}


def R(rid, role, kind, spec_path, predicted, why, choices=()):
    sv = "REFUTED" if rid in NEGATED else "VERIFIED"
    return {"id": rid, "role": role, "kind": kind, "spec": spec_path, "params": {},
            "choices": list(choices), "predicted": predicted, "source_verdict": sv,
            "predicted_agreement": predicted == sv if predicted != "UNKNOWN" else None, "why": why}


LIN1 = "instance: linear advection u_t + a u_x = 0 with a = 1 (nu = a dt/dx covers every a > 0)"
VN = "stability read as von Neumann (l2) stability, the only stability kind; the book proves stability in the 1-norm"
BURG_LV = "instance: Burgers, f = u^2/2, LeVeque's running example (12.1); the sentence is for a general f"
HES_U2 = "f = u^2, Hesthaven's Burgers equation (Example 4.4)"

CLAIMS = [
    # ------------------------------------------------------------ LeVeque 1992
    {"id": "LV92-01", "source": "LV92", "section": "10.6", "page": "111", "pdf_page": "124", "where": "10.6, paragraph after (10.55)",
     "quote": "For the Lax-Friedrichs method we have already seen that (10.55) is also a sufficient condition for stability, hence it is necessary and sufficient.",
     "assumptions": "Lax-Friedrichs for u_t + a u_x = 0: U_j^{n+1} = (U_j-1 + U_j+1)/2 - ak/(2h)(U_j+1 - U_j-1) (Example 10.1, pp. 107-108), "
                    "flux form F = a(uL + uR)/2 - (uR - uL)/(2 lam), lam = k/h; (10.55): |lambda_p k/h| <= 1; stability shown in the 1-norm",
     "polarity": "asserted (sufficient); negated (necessary: unstable outside (10.55))",
     "readings": [
         R("LV92-01.c1", "conjunct", "von_neumann_stable_under_cfl", S_LF, "VERIFIED",
           "|g|^2 = cos^2(theta) + nu^2 sin^2(theta) <= 1 for |nu| <= 1", [LIN1, VN, "range [0, 1] for |nu| <= 1 with a > 0"]),
         R("LV92-01.c2", "conjunct", "von_neumann_stable_under_cfl", S_LF_12, "REFUTED",
           "|g|^2 = 1 + (nu^2 - 1) sin^2(theta) > 1 for nu > 1",
           [LIN1, VN, "'necessary' read on the range [1, 2] outside (10.55) (nu = 1 is stable, so a refutation needs nu > 1); polarity negated"]),
     ],
     "intended": "both conjuncts", "agree_if": "c1 VERIFIED, c2 REFUTED",
     "not_covered": "the 1-norm statement; systems (lambda_p); nu < -1"},
    {"id": "LV92-05", "source": "LV92", "section": "10.7", "page": "112", "pdf_page": "125", "where": "10.7, first sentence",
     "quote": "For the scalar advection equation with a > 0, the one-sided method (10.49) can be applied and is stable provided that (10.50) is satisfied.",
     "assumptions": "(10.49): U_j^{n+1} = U_j - (ak/h)(U_j - U_j-1) (p. 109), flux F = a U_j; (10.50): 0 <= ak/h <= 1; stability shown in the 1-norm (Example 10.2)",
     "polarity": "asserted",
     "readings": [R("LV92-05.R1", "alternative", "von_neumann_stable_under_cfl", S_UP, "VERIFIED",
                   "g = 1 - nu + nu e^{-i theta}, |g| <= 1 for 0 <= nu <= 1", [LIN1, VN, "range [0, 1]: (10.50)"])],
     "intended": "R1", "agree_if": "VERIFIED", "not_covered": "the 1-norm bound itself"},
    {"id": "LV92-06", "source": "LV92", "section": "12.1", "page": "125", "pdf_page": "138", "where": "(12.12)",
     "quote": "This is of the form (12.7) with F(v, w) = (1/2) v^2. (12.12)",
     "assumptions": "'This' is (12.11), upwind for Burgers in conservative form, U_j^{n+1} = U_j - (k/h)[(U_j)^2/2 - (U_j-1)^2/2], stated for U_j >= 0; (12.7) is the conservation form",
     "polarity": "asserted",
     "readings": [R("LV92-06.R1", "alternative", "conservative", "specs/mfa-one-sided-burgers-cc.json", "VERIFIED", "flux form telescopes",
                   ["'is of the form (12.7)' read as the kind conservative (the update is in flux form); see the note on identities in ADDENDUM_1B_FV.md",
                    "stage-1 spec reused: flux uL^2/2, Burgers", "the book's U_j >= 0 is not encoded: conservation is asked on every state, which is more"])],
     "intended": "R1", "agree_if": "VERIFIED", "not_covered": ""},
    {"id": "LV92-08", "source": "LV92", "section": "13.2", "page": "140", "pdf_page": "153", "where": "13.2, after (13.8)",
     "quote": "This shows that Godunov's method can be written in conservation form.",
     "assumptions": "(13.8)-(13.9): F(U_j, U_j+1) = f(u*(U_j, U_j+1)); scalar form (13.24), p. 145: min of f over [u_l, u_r] if u_l <= u_r, max over [u_r, u_l] otherwise; "
                    "for Burgers that is max(max(uL, 0)^2/2, min(uR, 0)^2/2), stage 1's Godunov expression",
     "polarity": "asserted",
     "readings": [R("LV92-08.R1", "instance", "conservative", "specs/mfa-godunov-burgers-cc.json", "VERIFIED", "flux form telescopes",
                   [BURG_LV, "stage-1 spec reused (the same function as (13.24) for Burgers)"])],
     "intended": "R1", "agree_if": "VERIFIED", "not_covered": "systems and other f"},
    {"id": "LV92-10", "source": "LV92", "section": "15.7", "page": "170", "pdf_page": "183", "where": "Example 15.7",
     "quote": "EXAMPLE 15.7. The Lax-Friedrichs method (12.15) is monotone provided the CFL condition is satisfied since H(U^n; j) = (1/2)(U_j-1 + U_j+1) - k/(2h)(f(U_j+1) - f(U_j-1)) (15.41) satisfies (15.42).",
     "assumptions": "(15.42): dH/dU_j-1 = (1 + (k/h) f'(U_j-1))/2, dH/dU_j+1 = (1 - (k/h) f'(U_j+1))/2, the others 0; 'the CFL condition' |k f'(u)/h| <= 1 (Exercise 15.2, p. 169); monotone (15.39)/(15.40)",
     "polarity": "asserted",
     "readings": [R("LV92-10.R1", "instance", "monotone_under_cfl", "specs/mfa-lax-friedrichs-burgers-monotone-1.json", "VERIFIED",
                   "1 +- lam f'(u) >= 0 when lam |f'(u)| <= 1", [BURG_LV, "CFL c = 1: the book's |k f'(u)/h| <= 1", "stage-1 spec reused"])],
     "intended": "R1", "agree_if": "VERIFIED (an instance; a REFUTED would refute the sentence)", "not_covered": "other f"},
    # ------------------------------------------------------------ LeVeque 2002
    {"id": "LV02-01", "source": "LV02", "section": "4.4", "page": "68-69", "pdf_page": "90-91", "where": "4.4, second paragraph (Fig. 4.2(b))",
     "quote": "The method (4.7) would certainly be unstable when applied with such a large time step, no matter how the flux (4.6) was specified, if this numerical flux depended only on Q^n_{i-1} and Q^n_i.",
     "assumptions": "(4.7): Q_i^{n+1} = Q_i - dt/dx [F_{i+1/2} - F_{i-1/2}] (p. 66); 'such a large time step': advection q_t + u q_x = 0, u > 0, with u dt > dx, i.e. nu > 1 (Fig. 4.2(b))",
     "polarity": "negated",
     "readings": [
         R("LV02-01.R1", "instance", "von_neumann_stable_under_cfl", S_UP_12, "REFUTED", "|g(pi)| = |1 - 2 nu| > 1 for nu > 1",
           [LIN1, "member: the upwind flux (4.24), F = u Q_{i-1}", "range [1, 2]: the 'large time step' nu > 1 (nu = 1 is stable)"]),
         R("LV02-01.R2", "instance", "von_neumann_stable_under_cfl", S_LF_12, "REFUTED", "|g|^2 = 1 + (nu^2 - 1) sin^2(theta) > 1 for nu > 1",
           [LIN1, "member: the Lax-Friedrichs flux (4.21), a function of Q_{i-1}, Q_i", "range [1, 2] as R1"]),
     ],
     "intended": "both instances (the sentence is universal over two-point fluxes; a VERIFIED instance would refute it)",
     "agree_if": "both REFUTED",
     "not_covered": "every other two-point flux; as written the sentence is false for an inconsistent flux such as F = 0 (Q^{n+1} = Q^n is stable): we chose consistent members the book defines and did not choose F = 0"},
    {"id": "LV02-03", "source": "LV02", "section": "4.6", "page": "71", "pdf_page": "93", "where": "4.6, after (4.20)",
     "quote": "For a linear hyperbolic equation this method is stable provided ν ≤ 1, where the Courant number ν is defined in (4.17).",
     "assumptions": "(4.20): Q_i^{n+1} = (Q_i-1 + Q_i+1)/2 - dt/(2 dx)[f(Q_i+1) - f(Q_i-1)]; flux form (4.21); nu = dt/dx max_p |lambda^p| (4.17), an absolute value",
     "polarity": "asserted",
     "readings": [R("LV02-03.R1", "instance", "von_neumann_stable_under_cfl", S_LF, "VERIFIED",
                   "|g|^2 = cos^2(theta) + nu^2 sin^2(theta) <= 1 for |nu| <= 1", [LIN1, "range [0, 1] (nu >= 0 by (4.17))"])],
     "intended": "R1 (an instance; a REFUTED would refute the sentence)", "agree_if": "VERIFIED", "not_covered": "systems; a < 0"},
    {"id": "LV02-05", "source": "LV02", "section": "4.9", "page": "74", "pdf_page": "96", "where": "4.9, after (4.27)",
     "quote": "In fact, (4.27) must be satisfied in order for the upwind method to be stable, and also follows from the CFL condition.",
     "assumptions": "(4.25): Q_i^{n+1} = Q_i - u dt/dx (Q_i - Q_i-1), flux (4.24) F = u Q_i-1; (4.27): 0 <= u dt/dx <= 1",
     "polarity": "negated (the method is unstable outside (4.27))",
     "readings": [
         R("LV02-05.c1", "conjunct", "von_neumann_stable_under_cfl", S_UP_12, "REFUTED", "|g(pi)| = |1 - 2 nu| > 1 for nu > 1",
           [LIN1, "range [1, 2], above (4.27) (nu = 1 is stable, so a refutation needs nu > 1)",
            "the kind states the sufficient direction only, so 'must be satisfied' is read on ranges outside (4.27), negated"]),
         R("LV02-05.c2", "conjunct", "von_neumann_stable_under_cfl", S_UP_NEG, "REFUTED", "|g(pi)| = |1 - 2 nu| > 1 for nu < 0",
           ["formula (4.25) used with u < 0 (a = -1): nu = a dt/dx below (4.27)", "range [-1, 0] (nu = 0 is stable, so a refutation needs nu < 0)"]),
     ],
     "intended": "both conjuncts", "agree_if": "both REFUTED",
     "not_covered": "'also follows from the CFL condition' (the CFL condition gives |nu| <= 1, not the sign); instability at every nu outside [0, 1] (each conjunct shows one unstable nu in its range)"},
    {"id": "LV02-08", "source": "LV02", "section": "6.12", "page": "115", "pdf_page": "137", "where": "6.12, first sentence",
     "quote": "For simple limiters such as minmod, it is clear from the derivation as a slope limiter (Section 6.9) that the resulting method is TVD, since it is easy to check that (6.23) is satisfied.",
     "assumptions": "flux-limiter method (6.32)/(6.34), for u > 0 the form (6.40) (p. 115); minmod phi(theta) = minmod(1, theta) (6.39b); "
                    "the CFL condition 0 <= nu <= 1 under which Theorem 6.1 is applied (p. 117); TVD as Definition 6.1 (p. 109)",
     "polarity": "asserted",
     "readings": [
         R("LV02-08.R1", "alternative", "tvd_under_cfl", S_MINMOD, "VERIFIED", "minmod lies in Sweby's region (6.46); Harten's conditions hold for 0 <= nu <= 1",
           [LIN1, "flux a*uL + a/2 (1 - a lam) minmod(uR - uL, uL - uLL): (6.40) with phi = minmod(1, theta), theta = (Q_{i-1} - Q_{i-2})/(Q_i - Q_{i-1})",
            "tvd_cfl [0, 1]: the CFL of p. 117; the sentence states none"]),
         R("LV02-08.R2", "alternative", "tvd_limiter_class", S_MINMOD_CLASS, "VERIFIED", "a one-member class inside Sweby's region",
           ["the one-limiter class phi = minmod(1, r) (lo = hi on each piece), phi = 0 for r <= 0, nu_max = 1"]),
     ],
     "intended": "R1 (the scheme); R2 states the same through the limiter", "agree_if": "both VERIFIED",
     "not_covered": "other 'simple limiters such as minmod' (none named)"},
    {"id": "LV02-15", "source": "LV02", "section": "10.4.2", "page": "195", "pdf_page": "217", "where": "10.4.2, after (10.17), introducing (10.18)",
     "quote": "The Runge–Kutta method (10.16) is not one of these special methods, but the following two-stage second-order Runge–Kutta method is, and is equally easy to apply:",
     "assumptions": "(10.16), p. 194: Q* = Q^n + (1/2) dt L(Q^n), Q^{n+1} = Q^n + dt L(Q*); 'these special methods': TVD time stepping, the method is TVD whenever "
                    "forward Euler (10.17) is (pp. 194-195); (10.18): Q* = Q^n + dt L(Q^n), Q** = Q* + dt L(Q*), Q^{n+1} = (Q^n + Q**)/2",
     "polarity": "negated ((10.16)); asserted ((10.18))",
     "readings": [
         R("LV02-15.c1", "conjunct", "ssp_coefficient", S_MIDPOINT, "VERIFIED",
           "b = (0, 1) has a zero weight on the first stage; r K (I + r K)^{-1} has the entry -r^2/2 < 0 for every r > 0, so the radius of absolute monotonicity is 0",
           ["'not one of these special methods' as: SSP coefficient C = 0, written as the positive claim C = 0, so agreement is VERIFIED (as stage 1's GS-03)",
            "Shu-Osher form as printed: alpha = [[1], [1, 0]], beta = [[1/2], [0, 1]]"]),
         R("LV02-15.c2", "conjunct", "ssp_coefficient", "specs/gs98-rk24-coefficient-positive.json", "VERIFIED", "C = 1 > 0",
           ["(10.18) in Shu-Osher form: u1 = u + dt L(u), u2 = u/2 + u1/2 + dt L(u1)/2, identical to stage 1's GS98 (2.4); stage-1 spec reused",
            "'is [one of these special methods]' as C > 0"]),
     ],
     "intended": "all conjuncts", "agree_if": "both VERIFIED", "not_covered": "'second-order', 'equally easy to apply'"},
    # ------------------------------------------------------------ Toro 2009
    {"id": "TORO-01", "source": "TORO09", "section": "5.2.1", "page": "168", "pdf_page": "196", "where": "(5.17), after (5.16)",
     "quote": "A von-Neumann stability analysis of (5.16) gives ||A||^2 = (1 - c)^2 + 2c(1 - c) cos(theta) + c^2, from which it follows that the scheme is stable if the CFL number c lies between zero and unity; it is conditionally stable with stability condition 0 <= c <= 1. (5.17)",
     "assumptions": "(5.16): u_i^{n+1} = u_i^n - c(u_i^n - u_{i-1}^n), a > 0, c = a dt/dx (5.13), p. 167; numerical flux a*uL",
     "polarity": "asserted",
     "readings": [R("TORO-01.R1", "alternative", "von_neumann_stable_under_cfl", S_UP, "VERIFIED",
                   "|A|^2 = 1 - 2c(1 - c)(1 - cos(theta)) <= 1 for 0 <= c <= 1", [LIN1, "range [0, 1]: (5.17)"])],
     "intended": "R1", "agree_if": "VERIFIED",
     "not_covered": "the printed |A|^2 formula (no kind takes |A|^2); 'conditionally' (instability outside [0, 1])"},
    {"id": "TORO-07", "source": "TORO09", "section": "5.3.2", "page": "177", "pdf_page": "205", "where": "5.3.2, second paragraph",
     "quote": "Godunov's first-order upwind method is a conservative method of the form (5.42), where the intercell numerical fluxes f_{i+1/2} are computed by using solutions of local Riemann problems.",
     "assumptions": "(5.42), p. 175: u_i^{n+1} = u_i^n + dt/dx (f_{i-1/2} - f_{i+1/2}); Godunov flux (5.59), p. 180; for f = a u, a > 0: f_{i+1/2} = a u_i (5.60); "
                    "for Burgers (5.61) from (5.63), p. 182, the same function as max(max(uL, 0)^2/2, min(uR, 0)^2/2)",
     "polarity": "asserted",
     "readings": [
         R("TORO-07.R1", "instance", "conservative", S_UP, "VERIFIED", "flux form telescopes", [LIN1 + "; Godunov flux (5.60) = a*uL"]),
         R("TORO-07.R2", "instance", "conservative", "specs/mfa-godunov-burgers-cc.json", "VERIFIED", "flux form telescopes",
           ["instance: Burgers (5.61), f = u^2/2, Godunov flux (5.63); stage-1 spec reused (the same function)"]),
     ],
     "intended": "both instances (the sentence is for every scalar law)", "agree_if": "both VERIFIED",
     "not_covered": "the description of how the flux is computed"},
    {"id": "TORO-09", "source": "TORO09", "section": "5.3.4", "page": "184", "pdf_page": "212", "where": "5.3.4, after (5.70)",
     "quote": "Therefore, at least for the linear advection equation, one can recast the Lax-Friedrichs scheme in conservative form.",
     "assumptions": "(5.69): u_i^{n+1} = (1 + c)/2 u_{i-1}^n + (1 - c)/2 u_{i+1}^n, c = a dt/dx; the flux (5.70) f_{i+1/2} = (1 + c)/(2c) f(u_i) + (c - 1)/(2c) f(u_{i+1})",
     "polarity": "asserted",
     "readings": [R("TORO-09.R1", "alternative", "conservative", S_LF_UPD, "VERIFIED", "(5.69) is a difference of fluxes: the update telescopes on a periodic grid",
                   [LIN1, "the scheme written as its update (5.69), so that the checker decides conservation of the update itself (with the flux (5.70) it would hold by construction)"])],
     "intended": "R1", "agree_if": "VERIFIED", "not_covered": "the identity '(5.42) with (5.70) gives (5.69)' (the previous sentence, OUT)"},
    {"id": "TORO-12", "source": "TORO09", "section": "13.5.1", "page": "441", "pdf_page": "469", "where": "Theorem 13.36, (13.66)",
     "quote": "Given the data set {u_i^n}, if the solution set {u_i^{n+1}} is obtained with a monotone method (13.63) then max_i{u_i^{n+1}} <= max_i{u_i^n}; min_i{u_i^{n+1}} >= min_i{u_i^n}. (13.66)",
     "assumptions": "monotone: Definition 13.35 (p. 440), H non-decreasing in each argument (13.64), any stencil; scalar law (13.10)",
     "polarity": "asserted",
     "readings": [R("TORO-12.R1", "instance", "local_max_principle_monotone_class", S_MON_CLASS, "VERIFIED",
                   "u_i^{n+1} is a convex combination of u_{i-1}, u_i, u_{i+1} under these bounds",
                   ["the sub-class of three-point conservative schemes with 0 <= dF/da <= L1, -L2 <= dF/db <= 0, lam (L1 + L2) <= 1 (all monotone; conditions as benchmark/classes/monotone-flux-class.json)",
                    "the kind's LOCAL maximum principle is stronger than the global (13.66)"])],
     "intended": "R1 (an instance: a VERIFIED does not verify the theorem for every monotone H; a REFUTED would refute it)", "agree_if": "VERIFIED",
     "not_covered": "monotone schemes that are not three-point conservative"},
    {"id": "TORO-17", "source": "TORO09", "section": "13.5.3", "page": "447", "pdf_page": "475", "where": "Theorem 13.51 (Godunov's Theorem)",
     "quote": "There are no monotone, linear schemes (13.5) for (13.1) of second or higher order of accuracy.",
     "assumptions": "(13.5): linear schemes u_i^{n+1} = sum_k b_k u_{i+k}^n with constant b_k; monotone iff b_k >= 0 (Theorem 13.41); accuracy by the conditions (13.6), p. 417; "
                    "the proof (p. 448) notes second order at integer Courant numbers",
     "polarity": "asserted",
     "readings": [R("TORO-17.R1", "alternative", "godunov_order_barrier", S_BARRIER, "VERIFIED",
                   "sum (k + c)^2 b_k > 0 unless all weight sits on one k = -c, impossible for non-integer c",
                   ["any finite stencil, every non-integer nu: the kind leaves out integer nu; the theorem as printed has no exception, its proof names it"])],
     "intended": "R1", "agree_if": "VERIFIED", "not_covered": "integer Courant numbers (the proof's own exception)"},
    # ------------------------------------------------------------ Hesthaven 2018
    {"id": "HES-01", "source": "HES18", "section": "4.1", "page": "71", "pdf_page": "80", "where": "Theorem 4.2",
     "quote": "A scheme in conservation form with a consistent flux is conservative at the discrete level.",
     "assumptions": "conservation form (4.1): U_j^{n+1} = U_j^n - (k/h)(F_{j+1/2} - F_{j-1/2}), F_{j+1/2} = F(U_{j-p}, ..., U_{j+q}); consistent: F(u, ..., u) = f(u) (p. 71); "
                    "the proof sums over j, periodic case and the case u constant outside [0, L] (p. 72)",
     "polarity": "asserted",
     "readings": [R("HES-01.R1", "alternative", "conservation_class", "specs/mfa-conservation-class.json", "VERIFIED", "telescoping sum on a periodic grid",
                   ["periodic grids (the proof's periodic case)", "any flux stencil (covers every p, q)",
                    "the kind drops the consistency hypothesis, so it states more than the theorem", "stage-1 spec reused (the same class)"])],
     "intended": "R1 (periodic case)", "agree_if": "VERIFIED", "not_covered": "the non-periodic case (4.2), where consistency is used"},
    {"id": "HES-04", "source": "HES18", "section": "4.2", "page": "74", "pdf_page": "83", "where": "Example 4.4, after the two fluxes",
     "quote": "For now it suffices to note that both fluxes are consistent and, for small jumps, they appear very similar.",
     "assumptions": "F_LF(u, v) = (f(u) + f(v))/2 - alpha (v - u)/2, alpha = max_u |f'(u)| (p. 74); F_LW(u, v) = (f(u) + f(v))/2 - (k/(2h)) f'((u + v)/2)(f(v) - f(u)) (p. 74); f = u^2 (Example 4.4)",
     "polarity": "asserted",
     "readings": [
         R("HES-04.c1", "conjunct", "consistent", S_HES_LF, "VERIFIED", "the alpha term vanishes at uL = uR",
           [HES_U2, "alpha = 1/lam, the largest |f'| the CFL condition lam |f'| <= 1 allows (consistency holds for every alpha)"]),
         R("HES-04.c2", "conjunct", "consistent", S_HES_LW, "VERIFIED", "the lam term vanishes at uL = uR",
           [HES_U2, "f'((u + v)/2) = u + v"]),
     ],
     "intended": "both conjuncts", "agree_if": "both VERIFIED", "not_covered": "'for small jumps, they appear very similar' (no kind)"},
    {"id": "HES-16", "source": "HES18", "section": "6.1", "page": "125", "pdf_page": "132", "where": "6.1, after (6.2)",
     "quote": "As we discussed in Ex. 5.9, the simple scheme in (6.2) does not guarantee that the correct entropy solution is computed in the presence of a sonic point.",
     "assumptions": "(6.2): u* = u_l if s >= 0, u_r if s < 0, s = (f(u_l) - f(u_r))/(u_l - u_r); with u_l = u_j, u_r = u_j+1, f(u*) is the Roe flux (4.4) (p. 125); "
                    "Ex. 5.9 (p. 102): the entropy-violating solution for u_l <= 0 <= u_r; Burgers f = u^2",
     "polarity": "negated",
     "readings": [R("HES-16.R1", "alternative", "selects_entropy_solution", S_HES_ROE, "REFUTED",
                   "the stationary expansion shock -1 | 1 (a sonic point at 0) is a steady state: f(-1) = f(1), s = 0",
                   ["piecewise-constant states u_l = u_j, u_r = u_j+1 (the case p. 125 names)", HES_U2,
                    "flux written without a state denominator: (uL^2 + uR^2)/2 - |uL + uR| (uR - uL)/2, equal to f(uL) for uL + uR >= 0 and f(uR) otherwise",
                    "'does not guarantee' is existential: one failing data set confirms it"])],
     "intended": "R1", "agree_if": "REFUTED", "not_covered": ""},
    {"id": "HES-19", "source": "HES18", "section": "6.2.2", "page": "134", "pdf_page": "141", "where": "6.2.2, scalar case, after f* = f(u_s)",
     "quote": "It is easy to show that this flux is monotone.",
     "assumptions": "scalar Engquist-Osher flux (6.9): f* = (f(u_l) + f(u_r))/2 - (1/2) int_{u_l}^{u_r} |f'(u)| du = f+(u_l) + f-(u_r); for f = u^2: max(uL, 0)^2 + min(uR, 0)^2; "
                    "CFL |a| k/h <= 1 (p. 124; printed there as k/(|a| h) <= 1, a misprint); the printed (6.8) has A+ and A- swapped, so the flux is transcribed from (6.9)",
     "polarity": "asserted",
     "readings": [R("HES-19.R1", "instance", "monotone_under_cfl", S_HES_EO, "VERIFIED",
                   "dH/dU_j = 1 - 2 lam |U_j| >= 0, dH/dU_j-1 = 2 lam max(U_j-1, 0) >= 0, dH/dU_j+1 = -2 lam min(U_j+1, 0) >= 0",
                   ["'this flux' as the scalar Engquist-Osher flux (the sentence follows its evaluation in the case f'(u_l) < 0 < f'(u_r))", "instance " + HES_U2, "CFL c = 1 (p. 124)"])],
     "intended": "R1", "agree_if": "VERIFIED", "not_covered": "other f"},
    {"id": "HES-23", "source": "HES18", "section": "8.2.1", "page": "175", "pdf_page": "179", "where": "Theorem 8.4",
     "quote": "Theorem 8.4. Consider a scheme for the periodic scalar conservation law in the form U_j^{n+1} = U_j^n - C_{j-1/2} Delta^- U_j^n + D_{j+1/2} Delta^+ U_j^n, where C_{j-1/2} and D_{j+1/2} are coefficients that may depend on U_j^n. If C_{j+1/2} >= 0, D_{j+1/2} >= 0, C_{j+1/2} + D_{j+1/2} <= 1, the scheme is TVD.",
     "assumptions": "periodic grid; Delta^+ U_j = U_j+1 - U_j, Delta^- U_j = U_j - U_j-1",
     "polarity": "asserted",
     "readings": [R("HES-23.R1", "alternative", "tvd_incremental_form", S_HES_HARTEN, "VERIFIED", "Harten's lemma, which the kind states",
                   ["the book's D_{j+1/2} (on Delta^+ U_j) is the kind's C_{j+1/2}, the book's C_{j-1/2} (on Delta^- U_j) the kind's D_{j-1/2}; "
                    "c, d are the book's C, D at one interface, so c + d <= 1 is the book's C_{j+1/2} + D_{j+1/2} <= 1",
                    "the coefficients may depend on the data: any point of the conditions at each interface"])],
     "intended": "R1", "agree_if": "VERIFIED", "not_covered": ""},
]


# second citations: LeVeque's lecture slides fvmhp01-25.pdf (PDF pages), where a slide restates the claim; one claim, two citations
SLIDES = "R. J. LeVeque, lecture slides for Finite Volume Methods for Hyperbolic Problems, fvmhp01-25.pdf (local copy, not committed)"
ALSO_CITED = {
    "LV92-05": [{"cite": SLIDES, "pdf_page": "215", "quote": "Can prove that the upwind method is stable provided 0 <= u dt/dx <= 1."}],
    "LV92-06": [{"cite": SLIDES, "pdf_page": "161 (again 505)", "quote": "Conservative: U_i^{n+1} = U_i^n - dt/dx (1/2((U_i^n)^2 - (U_{i-1}^n)^2))"}],
    "LV92-08": [{"cite": SLIDES, "pdf_page": "168", "quote": "F_{i-1/2}^n = ... = f(q_down(Q_{i-1}^n, Q_i^n))."}],
    "LV02-03": [{"cite": SLIDES, "pdf_page": "231", "quote": "This is stable if |lambda_p dt/dx| <= 1 for all p."}],
}


def claims_json():
    for c in CLAIMS:
        c["stage"] = "1b"
        if c["id"] in ALSO_CITED:
            c["also_cited"] = ALSO_CITED[c["id"]]
    return {"frozen_utc": FROZEN_UTC, "scope_commit": SCOPE_COMMIT, "base_commit": BASE_COMMIT, "stage": "1b", "share": "FV",
            "note": "predicted = the checker's verdict for the spec's named claim (the claim kind as stated, never its negation); "
                    "polarity 'negated' means the source asserts that the kind fails, so the source agrees with REFUTED. "
                    "Same schema as claims.json (stage 1) plus 'stage', 'section' and 'pdf_page'. Specs under specs/1b_fv/ are new; "
                    "specs/<name>.json paths are stage-1 files reused unchanged.",
            "sources": SOURCES, "claims": CLAIMS}


def dump(obj):
    return json.dumps(obj, indent=1, ensure_ascii=False) + "\n"


def outputs():
    out = {HERE / "claims_1b_FV.json": dump(claims_json())}
    for fname, s in SPEC.items():
        out[OUT_DIR / fname] = dump(s)
    ids = [r["id"] for c in CLAIMS for r in c["readings"]]
    assert len(ids) == len(set(ids)) and NEGATED <= set(ids)
    used = {r["spec"] for c in CLAIMS for r in c["readings"]}
    assert used == {f"specs/1b_fv/{f}" for f in SPEC} | (used & set(STAGE1)), used
    assert {f"specs/1b_fv/{f}" for f in SPEC} <= used, "unused new spec"
    for c in CLAIMS:
        for r in c["readings"]:
            p = r["spec"]
            named = SPEC[p[len("specs/1b_fv/"):]]["named_claims"] if p.startswith("specs/1b_fv/") else STAGE1[p]
            assert r["kind"] in named, r["id"]
    for p, named in STAGE1.items():   # the reused stage-1 files must exist and name what we rely on
        assert json.loads((HERE / p).read_text())["named_claims"] == named, p
    return out


def table():
    rows = ["| Reading | Source, page (PDF) | Role | Kind | Spec | Predicted | Source agrees if | Predicted agreement |",
            "|---|---|---|---|---|---|---|---|"]
    for c in CLAIMS:
        for r in c["readings"]:
            pa = {True: "yes", False: "**no**", None: "undecided"}[r["predicted_agreement"]]
            rows.append(f"| {r['id']} | {c['source']} p. {c['page']} ({c['pdf_page']}) | {r['role']} | `{r['kind']}` | `{r['spec'][6:]}` "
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
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    for p, t in out.items():
        p.write_text(t)
    print(f"wrote {len(out)} files")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
