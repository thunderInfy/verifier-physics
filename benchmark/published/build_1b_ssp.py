"""Published claims, stage 1b, SSP share: writes claims_1b_SSP.json and specs/1b_ssp/*.json.

Same rule as stage 1 (PREREG.md, section 1), applied to the SSP share of the stage-1b sources (ADDENDUM_1B_SSP.md).
Stage 1b only formalises; it runs no check. Rerunning this script rewrites the same bytes. The claim texts, readings
and predictions below are the preregistration of ADDENDUM_1B_SSP.md; after the freeze they are not edited (a correction
is a new dated entry, never an edit). Stage-1 files (build.py, claims.json, specs/*.json) are read, never written.

    uv run python benchmark/published/build_1b_ssp.py          # write the files
    uv run python benchmark/published/build_1b_ssp.py --check  # exit 1 if a written file differs
    uv run python benchmark/published/build_1b_ssp.py --table  # the reading table of ADDENDUM_1B_SSP.md
"""
import json
import sys
from decimal import Decimal, getcontext
from fractions import Fraction
from pathlib import Path

HERE = Path(__file__).resolve().parent
SPECS = HERE / "specs"
SUB = "1b_ssp"

FROZEN_UTC = "2026-12-12T19:08:11Z"
BASE_COMMIT = "2e2c6cc20073d82f683b207c950349f1f06d0416"

# ---------------------------------------------------------------- methods, as we transcribe them
# Shu-Osher form: row i (i = 1..s) lists alpha_i0..alpha_i,i-1 (u^(i) = sum_k alpha_ik u^(k) + dt beta_ik F(u^(k)));
# Butcher form: A (explicit, strictly lower triangular), b. Unlisted coefficients are 0, as the sources say.
Z = "0"


def so(alpha, beta):
    return {"shu_osher": {"alpha": alpha, "beta": beta}}


def bt(A, b):
    return {"butcher": {"A": A, "b": b}}


# GKS11 Example 2.2 (p. 14): the two-stage method "based on the trapezoidal rule", as printed (2.13), and the form (2.14)
HEUN_213 = so([["1"], ["1", Z]], [["1"], ["1/2", "1/2"]])
HEUN_214 = so([["1"], ["3/4", "1/4"]], [["1"], ["1/4", "1/2"]])
# GKS11 p. 19 (2.20), SSPRK(5,3); the last term of u^(5) is printed "0.29786487010104 dt F(u^(1))" (also in GKS09 (3.3))
A53 = [["1"], [Z, "1"], ["0.56656131914033", Z, "0.43343868085967"],
       ["0.09299483444413", "0.00002090369620", Z, "0.90698426185967"],
       ["0.00736132260920", "0.20127980325145", "0.00182955389682", Z, "0.78952932024253"]]
B53_ROWS = [["0.37726891511710"], [Z, "0.37726891511710"], [Z, Z, "0.16352294089771"],
            ["0.00071997378654", Z, Z, "0.34217696850008"]]
SSP53_T1 = so(A53, B53_ROWS + [["0.00277719819460", "0.29788054944717", Z, Z, Z]])    # as printed: 0.00001567934613 + 0.29786487010104 on F(u^(1))
SSP53_T2 = so(A53, B53_ROWS + [["0.00277719819460", "0.00001567934613", Z, Z, "0.29786487010104"]])  # last term on F(u^(4))
# GKS11 p. 23, SSPRK(5,4) (also GKS09 p. 23); the "+" before 0.544974750228521 is missing in print (read as +)
A54 = [["1"], ["0.444370493651235", "0.555629506348765"], ["0.620101851488403", Z, "0.379898148511597"],
       ["0.178079954393132", Z, Z, "0.821920045606868"]]
B54 = [["0.391752226571890"], [Z, "0.368410593050371"], [Z, Z, "0.251891774271694"], [Z, Z, Z, "0.544974750228521"],
       [Z, Z, Z, "0.063692468666290", "0.226007483236906"]]
SSP54_PRINTED = so(A54 + [[Z, Z, "0.517231671970585", "0.096059710526147", "0.386708617503269"]], B54)  # last row of alpha sums to 1 + 1e-15
SSP54_ADJ = so(A54 + [[Z, Z, "0.517231671970585", "0.096059710526147", "0.386708617503268"]], B54)      # last alpha lowered by 1e-15
# GKS11 p. 24 (and p. 87), SSPRK(10,4)
SSP104 = so([["1"], [Z, "1"], [Z, Z, "1"], [Z, Z, Z, "1"], ["3/5", Z, Z, Z, "2/5"],
             [Z, Z, Z, Z, Z, "1"], [Z] * 6 + ["1"], [Z] * 7 + ["1"], [Z] * 8 + ["1"],
             ["1/25", Z, Z, Z, "9/25", Z, Z, Z, Z, "3/5"]],
            [["1/6"], [Z, "1/6"], [Z, Z, "1/6"], [Z, Z, Z, "1/6"], [Z, Z, Z, Z, "1/15"],
             [Z, Z, Z, Z, Z, "1/6"], [Z] * 6 + ["1/6"], [Z] * 7 + ["1/6"], [Z] * 8 + ["1/6"],
             [Z, Z, Z, Z, "3/50", Z, Z, Z, Z, "1/10"]])
# GKS11 Example 3.7 (p. 41): the classical fourth order method
RK4 = bt([[Z, Z, Z, Z], ["1/2", Z, Z, Z], [Z, "1/2", Z, Z], [Z, Z, "1", Z]], ["1/6", "1/3", "1/3", "1/6"])
# GKS11 Example 3.2 (p. 26), (3.5): u^(1) = u^n - dt F(u^n), u^{n+1} = 2 u^n - u^(1); and forward Euler
EX32 = so([["1"], ["2", "-1"]], [["-1"], [Z, Z]])
FE = bt([[Z]], ["1"])
# GKS11 p. 85, Program 6.3 (low-storage SSPRK(4,3))
SSP43_PROG = so([["1"], [Z, "1"], ["2/3", Z, "1/3"], [Z, Z, Z, "1"]], [["1/2"], [Z, "1/2"], [Z, Z, "1/6"], [Z, Z, Z, "1/2"]])
# Stage-1 objects reused (build.py): Gottlieb-Shu 1998 (2.4) = SSPRK(2,2), (3.3) = SSPRK(3,3)
RK33 = so([["1"], ["3/4", "1/4"], ["1/3", Z, "2/3"]], [["1"], [Z, "1/4"], [Z, Z, "2/3"]])


def fr(x):
    f = Fraction(x)
    return str(f.numerator) if f.denominator == 1 else f"{f.numerator}/{f.denominator}"


def ssprk_m2(m):
    """GKS11 p. 84: beta_i,i-1 = 1/(m-1) (i <= m-1), 1/m (i = m); alpha_i,i-1 = 1 (i <= m-1), (m-1)/m (i = m); alpha_m,0 = 1/m."""
    assert m >= 2
    alpha = [[Z] * i for i in range(1, m + 1)]
    beta = [[Z] * i for i in range(1, m + 1)]
    for i in range(1, m + 1):
        alpha[i - 1][i - 1] = "1" if i <= m - 1 else fr(Fraction(m - 1, m))
        beta[i - 1][i - 1] = fr(Fraction(1, m - 1)) if i <= m - 1 else fr(Fraction(1, m))
    alpha[m - 1][0] = fr(Fraction(1, m))        # row m: alpha_m,0 (index 0) and alpha_m,m-1 (index m - 1) differ for m >= 2
    return so(alpha, beta)


def ssprk_n2_3(n):
    """GKS11 pp. 85-86: m = n^2; alpha_i,i-1 = (n-1)/(2n-1) if i = n(n+1)/2, else 1; alpha_{n(n+1)/2,(n-1)(n-2)/2} = n/(2n-1);
    beta_i,i-1 = alpha_i,i-1/(n^2 - n)."""
    m, j = n * n, n * (n + 1) // 2
    alpha = [[Z] * i for i in range(1, m + 1)]
    beta = [[Z] * i for i in range(1, m + 1)]
    for i in range(1, m + 1):
        a = Fraction(n - 1, 2 * n - 1) if i == j else Fraction(1)
        alpha[i - 1][i - 1] = fr(a)
        beta[i - 1][i - 1] = fr(a / (n * n - n))
    alpha[j - 1][(n - 1) * (n - 2) // 2] = fr(Fraction(n, 2 * n - 1))
    return so(alpha, beta)


def gst_low_storage():
    """GST01 pp. 101-102: the 3-stage low-storage method (4.4) with c = 0.924574 and the printed z1..z6, B2, B3, A2, A3
    ('6c2' in A2 read as 6c^2, the printed 'z1' in B2 and B3 read as z_1). Converted to its Butcher tableau (an identity
    between two forms): du_i = A_i du_{i-1} + dt F(u_{i-1}), u_i = u_{i-1} + B_i du_i, B_1 = c, u^{n+1} = u_3. Computed in
    50-digit decimal arithmetic, each tableau entry written to 30 decimal places."""
    getcontext().prec = 50
    c = Decimal("0.924574")
    z1 = (36 * c**4 + 36 * c**3 - 135 * c**2 + 84 * c - 12).sqrt()
    z2 = 2 * c**2 + c - 2
    z3 = 12 * c**4 - 18 * c**3 + 18 * c**2 - 11 * c + 2
    z4 = 36 * c**4 - 36 * c**3 + 13 * c**2 - 8 * c + 4
    z5 = 69 * c**3 - 62 * c**2 + 28 * c - 8
    z6 = 34 * c**4 - 46 * c**3 + 34 * c**2 - 13 * c + 2
    B2 = (12 * c * (c - 1) * (3 * z2 - z1) - (3 * z2 - z1) ** 2) / (144 * c * (3 * c - 2) * (c - 1) ** 2)
    B3 = -24 * (3 * c - 2) * (c - 1) ** 2 / ((3 * z2 - z1) ** 2 - 12 * c * (c - 1) * (3 * z2 - z1))
    A2 = (-z1 * (6 * c**2 - 4 * c + 1) + 3 * z3) / ((2 * c + 1) * z1 - 3 * (c + 2) * (2 * c - 1) ** 2)
    A3 = (-z1 * z4 + 108 * (2 * c - 1) * c**5 - 3 * (2 * c - 1) * z5) / (24 * z1 * c * (c - 1) ** 4 + 72 * c * z6 + 72 * c**6 * (2 * c - 13))
    B, A = [c, B2, B3], [None, A2, A3]
    u, du = [[Decimal(0)] * 3], [Decimal(0)] * 3
    for i in range(1, 4):
        du = [(A[i - 1] * du[k] if i > 1 else Decimal(0)) + (Decimal(1) if k == i - 1 else Decimal(0)) for k in range(3)]
        u.append([u[i - 1][k] + B[i - 1] * du[k] for k in range(3)])
    q = Decimal(10) ** -30
    show = lambda x: format(x.quantize(q), "f")
    return bt([[show(x) for x in u[i]] for i in range(3)], [show(x) for x in u[3]])


GST_LS3 = gst_low_storage()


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
    return f"specs/{SUB}/{fname}"


def coef(fname, name, method, rel, value=None, other=None):
    cfg = {"method": method, "relation": rel}
    if other is not None:
        cfg["other"] = other
    else:
        cfg["value"] = value
    return spec(fname, name, ["ssp_coefficient"], {"ssp_coefficient": cfg})


def klass(fname, name, stages, c, conditions=None, families=None, exists=False):
    cfg = {"stages": stages, "c": c}
    if conditions:
        cfg["conditions"] = conditions
    if families:
        cfg["families"] = families
    kind = "ssp_class_preserves_exists" if exists else "ssp_class_preserves"
    key = "ssp_class_preserves_exists" if exists else "ssp_class"
    return spec(fname, name, [kind], {key: cfg})


# stage-1 specs reused unchanged (identical method and claim)
S1_RK22_C1 = "specs/gs98-rk32-coefficient.json"   # C((2.4) = SSPRK(2,2)) = 1
S1_RK33_C1 = "specs/gs98-rk33-coefficient.json"   # C((3.3) = SSPRK(3,3)) = 1
S1_RK22_K1 = "specs/gs98-rk32-class.json"         # one-member class of SSPRK(2,2), c = 1
S1_RK33_K1 = "specs/gs98-rk33-class.json"         # one-member class of SSPRK(3,3), c = 1
STAGE1 = {S1_RK22_C1: "ssp_coefficient", S1_RK33_C1: "ssp_coefficient",
          S1_RK22_K1: "ssp_class_preserves", S1_RK33_K1: "ssp_class_preserves"}

ALL4 = ["alpha_nonneg", "beta_nonneg", "alpha_row_sums_1", "ratio_c"]
BUTCHER2 = ["alpha_10 = 1", "alpha_20 = 1", "alpha_21 = 0"]   # 2-stage Shu-Osher form whose betas are the Butcher a_21, b_1, b_2

S_UPW_1 = spec("gks11-upwind-fe-linear-1.json", "GKS11 Example 2.1, (2.5): forward Euler with the backward difference, u_t + u_x = 0: von Neumann stable for dt/dx <= 1",
               ["von_neumann_stable_under_cfl"], {"von_neumann_cfl": ["0", "1"]}, {"flux": "a*u"}, "a*uL", {"a": "1"})
S_UPW_11 = spec("gks11-upwind-fe-linear-11_10.json", "GKS11 Example 2.1, sharp reading: von Neumann stable on [0, 11/10] (the sharp reading says no)",
                ["von_neumann_stable_under_cfl"], {"von_neumann_cfl": ["0", "11/10"]}, {"flux": "a*u"}, "a*uL", {"a": "1"})
S_T21 = klass("gks11-thm21-class-s3-c1.json", "GKS11 Theorem 2.1 (instance s = 3, c = 1): alpha, beta >= 0, rows of alpha sum to 1, c beta <= alpha",
              3, "1", families=ALL4)
S_T11_NR = klass("gks09-thm11-class-s3-c1-no-rowsum.json", "GKS09 Theorem 1.1 as its hypotheses read (instance s = 3, c = 1): alpha, beta >= 0, c beta <= alpha, no row-sum condition",
                 3, "1", families=["alpha_nonneg", "beta_nonneg", "ratio_c"])
S_H214_K = klass("gks11-heun-214-class-c1_2.json", "GKS11 (2.14): the one-member class of this Shu-Osher form keeps what forward Euler keeps under dt <= dt_FE/2",
                 2, "1/2", conditions=singleton(HEUN_214))
S_H214_C = coef("gks11-heun-214-coefficient-ge-1_2.json", "GKS11 (2.14) yields C(alpha, beta) = 1/2: the method's C >= 1/2", HEUN_214, ">=", "1/2")
S_H213_GT = coef("gks11-heun-213-coefficient-gt-1_2.json", "GKS11 Example 2.2 'still not optimal': C of the method (2.13) > 1/2", HEUN_213, ">", "1/2")
S_H213_EQ = coef("gks11-heun-213-coefficient-eq-1.json", "GKS11 Example 2.2 'the optimal value of C(alpha, beta) for this method': C of (2.13) = 1", HEUN_213, "=", "1")
S53 = {}
for t, m in (("t1", SSP53_T1), ("t2", SSP53_T2)):
    note = "as printed (last term on F(u^(1)))" if t == "t1" else "last term on F(u^(4))"
    S53[t, "lo"] = coef(f"gks11-ssprk53-{t}-ge-2_625.json", f"GKS11 (2.20) SSPRK(5,3), {note}: C_eff ~ 0.53, lower end C >= 2.625", m, ">=", "2.625")
    S53[t, "hi"] = coef(f"gks11-ssprk53-{t}-lt-2_675.json", f"GKS11 (2.20) SSPRK(5,3), {note}: C_eff ~ 0.53, upper end C < 2.675", m, "<", "2.675")
    S53[t, "cmp"] = coef(f"gks11-ssprk53-{t}-gt-5_3.json", f"GKS11 (2.20) SSPRK(5,3), {note}: C/5 > C(SSPRK(3,3))/3 = 1/3, i.e. C > 5/3", m, ">", "5/3")
S54_P = coef("gks11-ssprk54-printed-ge-1_5075.json", "GKS11 p. 23 SSPRK(5,4) as printed (last row of alpha sums to 1 + 1e-15): C = 1.508, lower end", SSP54_PRINTED, ">=", "1.5075")
S54_LO = coef("gks11-ssprk54-ge-1_5075.json", "GKS11 p. 23 SSPRK(5,4) (last alpha lowered by 1e-15): C = 1.508, lower end C >= 1.5075", SSP54_ADJ, ">=", "1.5075")
S54_HI = coef("gks11-ssprk54-lt-1_5085.json", "GKS11 p. 23 SSPRK(5,4) (last alpha lowered by 1e-15): C = 1.508, upper end C < 1.5085", SSP54_ADJ, "<", "1.5085")
S54_CMP = coef("gks11-ssprk54-lt-5_3.json", "GKS11 p. 23 SSPRK(5,4): 'slightly less efficient than SSPRK(3,3)', C/5 < 1/3, i.e. C < 5/3", SSP54_ADJ, "<", "5/3")
S104_TWICE = coef("gks11-ssprk104-ge-6_032.json", "GKS11 p. 23 'twice as large a value of C_eff' (literal, at least twice): C(SSPRK(10,4))/10 >= 2 x 1.508/5, i.e. C >= 6.032", SSP104, ">=", "6.032")
S104_GT2 = coef("gks11-ssprk104-gt-3_016.json", "GKS11 pp. 23-24: C_eff(SSPRK(10,4)) > C_eff(SSPRK(5,4)) = 1.508/5, i.e. C > 3.016", SSP104, ">", "3.016")
S104_EQ = coef("gks11-ssprk104-eq-6.json", "GKS11 p. 24 SSPRK(10,4): C = 6", SSP104, "=", "6")
S104_GT33 = coef("gks11-ssprk104-gt-10_3.json", "GKS11 p. 24: C_eff(SSPRK(10,4)) > C_eff(SSPRK(3,3)) = 1/3, i.e. C > 10/3", SSP104, ">", "10/3")
S_RK4 = coef("gks11-rk4-eq-0.json", "GKS11 p. 22 (and Example 3.7): the classical fourth order method has SSP coefficient 0", RK4, "=", "0")
S_EX32 = coef("gks11-ex32-eq-1.json", "GKS11 Example 3.2: the reducible method (3.5), as printed, has C = 1 (the C of the forward Euler method it reduces to)", EX32, "=", "1")
S_FE = coef("gks11-forward-euler-eq-1.json", "GKS11 Example 3.2: forward Euler, the reduced form of (3.5), has C = 1", FE, "=", "1")
S_O52 = {
    ("A", "exists"): klass("gks11-obs52-a21-neg-exists.json", "GKS11 Observation 5.2, A >= 0 (instance s = 2, a_21 = -1, c = 1/10): some method with a_21 = -1 keeps it (the observation says none)",
                           2, "1/10", conditions=BUTCHER2 + ["beta_10 = -1"], exists=True),
    ("A", "all"): klass("gks11-obs52-a21-neg-all.json", "GKS11 Observation 5.2, A >= 0 (instance s = 2, a_21 = -1, c = 1/10): every method with a_21 = -1 keeps it (the observation says no)",
                        2, "1/10", conditions=BUTCHER2 + ["beta_10 = -1"]),
    ("b", "exists"): klass("gks11-obs52-b2-neg-exists.json", "GKS11 Observation 5.2, b >= 0 (instance s = 2, b_2 = -1, c = 1/10): some method with b_2 = -1 keeps it (the observation says none)",
                           2, "1/10", conditions=BUTCHER2 + ["beta_21 = -1"], exists=True),
    ("b", "all"): klass("gks11-obs52-b2-neg-all.json", "GKS11 Observation 5.2, b >= 0 (instance s = 2, b_2 = -1, c = 1/10): every method with b_2 = -1 keeps it (the observation says no)",
                        2, "1/10", conditions=BUTCHER2 + ["beta_21 = -1"]),
}
S_CLES = {
    "exists": klass("gks11-c-le-s-s2-exists.json", "GKS11 p. 73, C <= s (instance s = 2, c = 21/10, first order b_1 + b_2 = 1): some 2-stage first order method keeps it under dt <= 2.1 dt_FE (the source says none)",
                    2, "21/10", conditions=BUTCHER2 + ["beta_20 + beta_21 = 1"], exists=True),
    "all": klass("gks11-c-le-s-s2-all.json", "GKS11 p. 73, C <= s (instance s = 2, c = 21/10, first order b_1 + b_2 = 1): every 2-stage first order method keeps it under dt <= 2.1 dt_FE (the source says no)",
                 2, "21/10", conditions=BUTCHER2 + ["beta_20 + beta_21 = 1"]),
}
S54_T_LO = coef("gks11-ssprk54-ge-1_8825.json", "GKS11 Table 6.1: SSPRK(5,4) C_eff = 0.377, lower end C/5 >= 0.3765, i.e. C >= 1.8825", SSP54_ADJ, ">=", "1.8825")
S54_T_HI = coef("gks11-ssprk54-lt-1_8875.json", "GKS11 Table 6.1: SSPRK(5,4) C_eff = 0.377, upper end C/5 < 0.3775, i.e. C < 1.8875", SSP54_ADJ, "<", "1.8875")
S_M2 = {m: coef(f"gks11-ssprk-m2-m{m}-eq-{m - 1}.json", f"GKS11 p. 84 low-storage SSPRK(m,2), m = {m}: C = m - 1 = {m - 1}", ssprk_m2(m), "=", str(m - 1))
        for m in (3, 10)}
S43_EQ = coef("gks11-ssprk43-eq-2.json", "GKS11 p. 85 Program 6.3, low-storage SSPRK(4,3): C = 2 (printed 'three-stage fourth order')", SSP43_PROG, "=", "2")
S43_GT = coef("gks11-ssprk43-gt-ssprk33.json", "GKS11 p. 85 'the four-stage method is 50% more efficient' (weak reading): C(SSPRK(4,3)) > C(SSPRK(3,3))", SSP43_PROG, ">", other=RK33)
S_N23 = {n: coef(f"gks11-ssprk-n2-3-n{n}-eq-{n * n - n}.json", f"GKS11 pp. 85-86 low-storage SSPRK(n^2,3), n = {n} (m = {n * n}): C = n^2 - n = {n * n - n}",
                 ssprk_n2_3(n), "=", str(n * n - n)) for n in (3, 4)}
S_LS_LO = coef("gst01-low-storage-ge-0_315.json", "GST01 pp. 101-102: the 3-stage low-storage method, 'CFL coefficient c = 0.32', lower end C >= 0.315", GST_LS3, ">=", "0.315")
S_LS_HI = coef("gst01-low-storage-lt-0_325.json", "GST01 pp. 101-102: the 3-stage low-storage method, 'CFL coefficient c = 0.32', upper end C < 0.325", GST_LS3, "<", "0.325")
S_LS_GE = coef("gst01-low-storage-ge-0_32.json", "GST01 pp. 101-102: the 3-stage low-storage method, C >= 0.32 (the coefficient as a certified lower bound)", GST_LS3, ">=", "0.32")
S_LS_CMP = coef("gst01-low-storage-lt-rk33.json", "GST01 p. 102: the low-storage method is 'less optimal than (4.2) in terms of CFL coefficient': C(it) < C((4.2))", GST_LS3, "<", other=RK33)

# ---------------------------------------------------------------- sources
NOHASH = ("sha256 not recorded: the session that wrote this addendum could open the file only through a page-image "
          "reader (no shell access to the folder), so it could not hash it")
SOURCES = [
    {"id": "GKS11", "cite": "S. Gottlieb, D. Ketcheson, C.-W. Shu, Strong Stability Preserving Runge-Kutta and Multistep Time Discretizations, "
                            "World Scientific, 2011.",
     "copy": "the team's local PDF (Gottlieb-Ketcheson-Shu-2011-SSP_book.pdf, not committed), read as page images; printed page = PDF page - 13; " + NOHASH + ".",
     "sections": "Chapters 2, 3, 5, 6 (printed pp. 9-42 and 63-90, PDF pp. 22-55 and 76-103), every sentence."},
    {"id": "GKS09", "cite": "S. Gottlieb, D. I. Ketcheson, C.-W. Shu, High order strong stability preserving time discretizations, "
                            "J. Sci. Comput. 38 (2009) 251-289; read in the preprint dated April 17, 2008 (page numbers of the preprint).",
     "copy": "the team's local PDF (sspreview.pdf, 47 pages, not committed), read as page images; printed page = PDF page; " + NOHASH + ".",
     "sections": "Sections 1.3, 2 (introduction), 2.1, 3 (introduction), 3.1 with Tables 3.3 and 3.4, 3.1.1 (pp. 11-14, 18-19, 22-27), every sentence."},
    {"id": "GST01", "cite": "S. Gottlieb, C.-W. Shu, E. Tadmor, Strong stability-preserving high-order time discretization methods, "
                            "SIAM Review 43 (2001) 89-112.",
     "copy": "the team's local PDF (Gottlieb-Shu-Tadmor.SIREV-01.pdf, not committed), read as page images; journal page = PDF page + 88; " + NOHASH + ".",
     "sections": "Sections 2 and 4 (journal pp. 90-93, 100-103), every sentence."},
    {"id": "KGM11", "cite": "D. I. Ketcheson, S. Gottlieb, C. B. Macdonald, Strong stability preserving two-step Runge-Kutta methods, arXiv:1106.3626v1 (2011).",
     "copy": "the team's local PDF (1106.3626v1.pdf, not committed), read as page images; printed page = PDF page; " + NOHASH + ".",
     "sections": "Section 1 (pp. 1-4), every sentence."},
    {"id": "HNW87", "cite": "E. Hairer, S. P. Norsett, G. Wanner, Solving Ordinary Differential Equations I: Nonstiff Problems, Springer, 1st ed. 1987.",
     "copy": "the team's local OCR scan (not committed); table of contents read as page images (printed pp. vii-xiii = PDF pp. 11-17; "
             "printed page = PDF page - 18); " + NOHASH + ".",
     "sections": "none chosen: no section on SSP coefficients, the Shu-Osher form or absolute monotonicity (table of contents); order "
                 "conditions and orders of Runge-Kutta methods are out of scope by rule (a)."},
    {"id": "AM225", "cite": "C. H. Rycroft, AM225: General structure of Runge-Kutta order conditions, course notes (Harvard), 6 pp.",
     "copy": "the team's local PDF (am225_order_cond.pdf, not committed), all 6 pages read as images; " + NOHASH + ".",
     "sections": "none chosen: every page is about order conditions (out of scope by rule (a))."},
]

# ---------------------------------------------------------------- claims
NEGATED = {"GKS-01.R2", "GKS-14.A-exists", "GKS-14.A-all", "GKS-14.b-exists", "GKS-14.b-all",
           "GKS-15.exists", "GKS-15.all"}


def kind_of(path):
    if path in STAGE1:
        return STAGE1[path]
    return SPEC[path[len(f"specs/{SUB}/"):]]["named_claims"][0]


def R(rid, role, spec_path, predicted, why, choices=()):
    sv = "REFUTED" if rid in NEGATED else "VERIFIED"
    return {"id": rid, "role": role, "kind": kind_of(spec_path), "spec": spec_path, "params": {},
            "choices": list(choices), "predicted": predicted, "source_verdict": sv,
            "predicted_agreement": predicted == sv if predicted not in ("UNKNOWN", "MALFORMED") else None, "why": why}


C_DEF = ("C read as the method's SSP coefficient, the best min alpha/beta over all its Shu-Osher forms (GKS11 p. 33, "
         "'the SSP coefficient of a method' as the largest C(alpha, beta)), the checker's radius of absolute monotonicity")
ROUND2 = "the decimal read as rounded to its last printed digit: half a unit of that digit on each side, as two conjuncts (the kind takes one relation per spec)"
C33 = "C(SSPRK(3,3)) = 1 as the same page states, so C_eff comparisons with SSPRK(3,3) become comparisons with a number"
C54 = "C(SSPRK(5,4)) = 1.508 as the book states (p. 23); the kind compares C with a number or with another method's C, never a multiple of it"
T54 = ("method: SSPRK(5,4) as printed, except that the last alpha of the last row is lowered by 1e-15 (0.386708617503269 -> "
       "...268) so that the row sums to 1 (as printed it sums to 1 + 1e-15, which the checker's Shu-Osher reader rejects); "
       "the same adjustment physverify makes for its named method ssprk54")
BUT = ("the class written as 2-stage Shu-Osher forms with alpha_10 = alpha_20 = 1, alpha_21 = 0, whose betas are the Butcher "
       "a_21 = beta_10, b_1 = beta_20, b_2 = beta_21 (each Butcher tableau is such a form); conditions linear")

CLAIMS = [
    {"id": "GKS-01", "source": "GKS11", "page": "10 (PDF 23)", "where": "Example 2.1, after (2.5)",
     "quote": "A standard von Neumann L^2 stability analysis of this method shows that it is stable for Dt/Dx <= 1.",
     "assumptions": "u_t + u_x = 0 (2.3), periodic; (2.4) u_x ~ (u_j - u_j-1)/Dx; (2.5) u_j^{n+1} = u_j^n - (Dt/Dx)(u_j^n - u_j-1^n)",
     "polarity": "asserted",
     "readings": [
         R("GKS-01.R1", "alternative", S_UPW_1, "VERIFIED", "g = 1 - nu(1 - e^{-i theta}), |g|^2 = 1 - 2 nu (1 - nu)(1 - cos theta) <= 1 for 0 <= nu <= 1",
           ["flux a*uL with a = 1 (upwind for a > 0) gives (2.5) exactly", "range [0, 1]: the sufficient condition as stated"]),
         R("GKS-01.R2", "alternative", S_UPW_11, "REFUTED", "for nu in (1, 11/10], theta = pi: |g| = |1 - 2 nu| > 1",
           ["the sharp reading ('stable for Dt/Dx <= 1' as THE condition, so unstable beyond 1), written as 'not stable on [0, 11/10]' (11/10 our choice of a point beyond 1); polarity negated"]),
     ],
     "intended": "R1 (the sentence states a sufficient condition); R2 is the sharp reading the phrase is often given", "agree_if": "R1 VERIFIED; R2 REFUTED",
     "not_covered": "", "duplicates": []},
    {"id": "GKS-02", "source": "GKS11", "page": "12-13 (PDF 25-26)", "where": "Theorem 2.1, (2.10), (2.11)",
     "quote": "If the forward Euler method applied to (2.2) is strongly stable under the time step restriction Dt <= Dt_FE, i.e. (2.6) holds, and if alpha_ij, beta_ij >= 0, then the solution obtained by the Runge-Kutta method (2.10) satisfies the strong stability bound ||u^{n+1}|| <= ||u^n|| under the time step restriction Dt <= C(alpha,beta) Dt_FE, (2.11) where C(alpha,beta) = min_{i,j} alpha_ij/beta_ij, and the ratio is understood as infinite if beta_ij = 0.",
     "assumptions": "(2.10) Shu-Osher form with 'consistency requires that sum_j alpha_ij = 1' (p. 12); ||.|| any convex functional (2.6)",
     "polarity": "asserted",
     "readings": [
         R("GKS-02.R1", "instance", S_T21, "VERIFIED", "the targets are the class conditions themselves; Farkas certificates are immediate",
           ["instance s = 3, c = 1 (the theorem is for every s and every alpha, beta; c beta <= alpha for all i, k is 'dt <= C(alpha, beta) dt_FE' at c)",
            "the kind's conclusion is every stage, the theorem's the new step; the proof shows every stage"]),
         R("GKS-02.R2", "alternative", S_T11_NR, "REFUTED", "without sum_k alpha_ik = 1 the class contains forms whose rows do not sum to 1: F = 0 keeps S = {1} and the first such stage leaves it",
           ["GKS09 Theorem 1.1 lists alpha, beta >= 0 as its hypotheses and states consistency in the sentence before (p. 12), not in the theorem: this reading drops it",
            "instance s = 3, c = 1"]),
     ],
     "intended": "R1 (every copy states consistency next to the form); R2 is the literal hypothesis list of GKS09 and is not what the review means",
     "agree_if": "R1 VERIFIED (R2 VERIFIED would be needed for the literal hypothesis list; we predict REFUTED)", "not_covered": "the multistep parts of the GKS09 and KGM11 copies",
     "duplicates": ["GKS11 Theorem 3.1, p. 28 (PDF 41), explicit part", "GKS09 Theorem 1.1, p. 12", "GST01 Lemma 2.1, p. 92 (PDF 4)", "KGM11 p. 3, after (1.7)"]},
    {"id": "GKS-03", "source": "GKS11", "page": "14 (PDF 27)", "where": "Example 2.2, (2.14)",
     "quote": "For instance, u^{n+1} = 3/4 u^(0) + 1/4 Dt F(u^(0)) + 1/4 u^(1) + 1/2 Dt F(u^(1)) (2.14) yields C(alpha,beta) = 1/2.",
     "assumptions": "the method of (2.13) (u^(1) = u^(0) + Dt F(u^(0))); C(alpha, beta) of Theorem 2.1",
     "polarity": "asserted",
     "readings": [
         R("GKS-03.R1", "alternative", S_H214_K, "VERIFIED", "min alpha/beta of (2.14) is min(1/1, (3/4)/(1/4), (1/4)/(1/2)) = 1/2, the Shu-Osher lemma applies",
           ["the value of one form read as: the one-member class of that form keeps what forward Euler keeps under dt <= 1/2 dt_FE (stage 1's reading of 'c = 1 in (1.9)')"]),
         R("GKS-03.R2", "alternative", S_H214_C, "VERIFIED", "C of the method is 1 >= 1/2", ["method-level reading: a form with ratio 1/2 shows C >= 1/2", C_DEF]),
     ],
     "intended": "R1", "agree_if": "both VERIFIED", "not_covered": "",
     "duplicates": ["GKS11 Example 3.1, (3.2), p. 25 (PDF 38)", "GKS11 Example 3.6, canonical form at r = 1/2, pp. 37-38 (PDF 50-51)"]},
    {"id": "GKS-04", "source": "GKS11", "page": "14 (PDF 27)", "where": "Example 2.2, (2.15)",
     "quote": "This is still not optimal; rewriting (2.13c) as u^{n+1} = 1/2 u^(0) + 1/2 u^(1) + 1/2 Dt F(u^(1)) (2.15) yields C(alpha,beta) = 1.",
     "assumptions": "as GKS-03; (2.15) with u^(1) = u^(0) + Dt F(u^(0)) is SSPRK(2,2), the stage-1 method (2.4) of Gottlieb-Shu 1998",
     "polarity": "asserted",
     "readings": [
         R("GKS-04.c1", "conjunct", S_H213_GT, "VERIFIED", "C = 1 > 1/2", ["'still not optimal' = C of the method exceeds the 1/2 of (2.14)", "method entered in its printed form (2.13)", C_DEF]),
         R("GKS-04.c2", "conjunct", S1_RK22_K1, "VERIFIED", "min alpha/beta of (2.15) = 1",
           ["'(2.15) yields 1' read as the one-member class of (2.15), c = 1: the stage-1 spec gs98-rk32-class.json is this class (same coefficients)"]),
     ],
     "intended": "both conjuncts", "agree_if": "both VERIFIED", "not_covered": "",
     "duplicates": ["GKS11 Example 3.1, (3.3), p. 25 (PDF 38)", "GKS11 Example 3.6, canonical form at r = 1, p. 38 (PDF 51)", "GKS11 Example 3.1, 'to obtain a positive value of C(alpha,beta)', p. 25", "GKS11 (3.4), pp. 25-26: forms with C(alpha, beta) = 2 alpha^ (none above 1)"]},
    {"id": "GKS-05", "source": "GKS11", "page": "14 (PDF 27)", "where": "Example 2.2, last sentence",
     "quote": "In fact, this is the optimal value of C(alpha,beta) for this method.",
     "assumptions": "'optimal' over the Shu-Osher forms of the one method (2.13), which is the definition of the method's SSP coefficient (p. 33), not optimality over a class",
     "polarity": "asserted",
     "readings": [R("GKS-05.R1", "alternative", S_H213_EQ, "VERIFIED", "radius of absolute monotonicity of A = [[0,0],[1,0]], b = (1/2,1/2) is 1",
                    ["method entered in its printed form (2.13) (C does not depend on the form)", C_DEF])],
     "intended": "R1", "agree_if": "VERIFIED", "not_covered": "",
     "duplicates": ["GKS11 Example 3.1, 'the largest possible value of C(alpha,beta) for this method', p. 25 (PDF 38)", "GKS11 Example 3.6, 'if we take r > 1, we find that alpha_31 < 0', p. 38 (PDF 51)"]},
    {"id": "GKS-06", "source": "GKS11", "page": "19 (PDF 32)", "where": "after Theorem 2.3",
     "quote": "Although both the SSPRK(2,2) and SSPRK(3,3) methods have SSP coefficient C = 1, which permits a time step of the same size as forward Euler would permit, it is clear that the computational cost is double and triple (respectively) that of the forward Euler.",
     "assumptions": "SSPRK(2,2) (2.16) and SSPRK(3,3) (Theorem 2.3), the same coefficients as Gottlieb-Shu 1998 (2.4) and (3.3) (stage-1 GS-05, GS-06)",
     "polarity": "asserted",
     "readings": [
         R("GKS-06.ssprk22", "conjunct", S1_RK22_C1, "VERIFIED", "C(SSPRK(2,2)) = 1 (stage-1 spec, same method)", [C_DEF]),
         R("GKS-06.ssprk33", "conjunct", S1_RK33_C1, "VERIFIED", "C(SSPRK(3,3)) = 1 (stage-1 spec, same method)", [C_DEF]),
         R("GKS-06.gst-22", "alternative", S1_RK22_K1, "VERIFIED", "min alpha/beta of the printed form = 1",
           ["GST01 Proposition 4.1 says 'CFL coefficient c = 1 in (2.10)', the ratio of the printed form: the one-member class, c = 1 (stage-1 spec)"]),
         R("GKS-06.gst-33", "alternative", S1_RK33_K1, "VERIFIED", "min alpha/beta of the printed form = 1", ["as GKS-06.gst-22, for (4.2)"]),
     ],
     "intended": "the two conjuncts; the GST01 copy also the two class readings", "agree_if": "all VERIFIED",
     "not_covered": "the cost clause; 'optimal' in the GST01 copy (a class defined by order)",
     "duplicates": ["GKS11 p. 19 'the effective SSP coefficient is C_eff = 1/2 and C_eff = 1/3'", "GKS11 p. 85 'The three-stage third order method has C = 1 and C_eff = 1/3'",
                    "GKS11 Table 6.1 rows SSPRK(2,2) 0.500, SSPRK(3,3) 0.333, p. 84", "GKS09 p. 22 (two sentences), Table 3.3 (m = 2, 3), Table 3.4, p. 27",
                    "GST01 Proposition 4.1, (4.1) and (4.2), p. 100 (PDF 12)", "stage 1: Gottlieb-Shu 1998 Propositions 3.1, 3.2 (claims GS-05, GS-06)"]},
    {"id": "GKS-07", "source": "GKS11", "page": "19 (PDF 32)", "where": "(2.20)",
     "quote": "For instance, the optimal five-stage, third order method SSPRK(5,3) [(2.20)] has C_eff ~ 0.53, larger than that of SSPRK(3,3).",
     "assumptions": "C_eff = C/m, m the number of function evaluations (p. 19); (2.20) printed with 14-digit decimals",
     "polarity": "asserted",
     "readings": [
         R("GKS-07.T2.lo", "conjunct", S53["t2", "lo"], "VERIFIED", "the optimal SSPRK(5,3) has C ~ 2.65; the 14-digit decimals move it by far less than 0.025",
           ["transcription T2: last term on F(u^(4)) (with it the printed decimals satisfy the third order conditions to 3e-10; as printed they are first order only)", ROUND2]),
         R("GKS-07.T2.hi", "conjunct", S53["t2", "hi"], "VERIFIED", "as T2.lo", ["transcription T2", ROUND2]),
         R("GKS-07.T2.cmp", "conjunct", S53["t2", "cmp"], "VERIFIED", "2.65 > 5/3", ["transcription T2", C33]),
         R("GKS-07.T1.lo", "conjunct", S53["t1", "lo"], "REFUTED", "as printed the weight 0.2979 sits on F(u^(1)) with alpha_51 = 0.2013 and u^(4) enters without an F term: not the optimised method, and we see no reason its C stays above 2.625 (low confidence)",
           ["transcription T1: as printed in both GKS11 and GKS09 (last term on F(u^(1)), so beta_51 = 0.00001567934613 + 0.29786487010104)", ROUND2]),
         R("GKS-07.T1.hi", "conjunct", S53["t1", "hi"], "VERIFIED", "as T1.lo: we expect C below 2.675", ["transcription T1", ROUND2]),
         R("GKS-07.T1.cmp", "conjunct", S53["t1", "cmp"], "REFUTED", "the printed form's own ratio is 0.676 (alpha_51/beta_51); we expect C well below 5/3 (low confidence)", ["transcription T1", C33]),
     ],
     "intended": "the T2 conjuncts (the printed last superscript is almost surely a misprint: we checked the page images of GKS11 p. 19 and GKS09 p. 23, both print (1)); the T1 conjuncts are the formula as printed",
     "agree_if": "all conjuncts of a transcription VERIFIED", "not_covered": "'optimal', 'third order'",
     "duplicates": ["GKS09 p. 23, (3.3) (the same misprint)", "GKS09 Table 3.3, m = 5, p = 3: 0.53"]},
    {"id": "GKS-08", "source": "GKS11", "page": "22 (PDF 35)", "where": "proof of Theorem 2.4, Special Case I",
     "quote": "But beta21 = 1/2, so in the case where all beta_ij's are non-negative, the SSP coefficient (2.11) is equal to zero.",
     "assumptions": "the classical fourth order method (Special Case I with w3 = 1/3; its tableau printed in Example 3.7, p. 41)",
     "polarity": "asserted (C = 0, written as the positive claim, as stage-1 GS-03)",
     "readings": [R("GKS-08.R1", "alternative", S_RK4, "VERIFIED", "b and A have zeros where K needs positive entries: the radius of absolute monotonicity of RK4 is 0",
                    ["Butcher tableau of Example 3.7", C_DEF, "'not SSP' written as C = 0, so agreement is VERIFIED"])],
     "intended": "R1", "agree_if": "VERIFIED", "not_covered": "",
     "duplicates": ["GKS11 Example 3.7, 'C(beta_0) = 0', p. 41 (PDF 54)", "GKS11 Example 3.7, the monotonicity counterexample at Dt = Dt_FE, p. 42 (PDF 55) (C < 1)"]},
    {"id": "GKS-09", "source": "GKS11", "page": "23 (PDF 36)", "where": "SSPRK(5,4), after the display",
     "quote": "This method has SSP coefficient C = 1.508, and effective SSP coefficient C_eff = 0.302, which means that this method is higher order and only slightly less efficient than the popular SSPRK(3,3).",
     "assumptions": "SSPRK(5,4) printed with 15-digit decimals (the '+' before 0.544974750228521 missing in print, read as +); C_eff = C/5",
     "polarity": "asserted",
     "readings": [
         R("GKS-09.printed", "alternative", S54_P, "MALFORMED", "the last row of alpha as printed sums to 1 + 1e-15; the checker's Shu-Osher reader requires row sums of exactly 1",
           ["the 15-digit decimals exactly as printed", ROUND2 + " (lower end only: the form is the point of this reading)"]),
         R("GKS-09.lo", "conjunct", S54_LO, "VERIFIED", "C(SSPRK(5,4)) = 1.5082 in the literature", [T54, ROUND2]),
         R("GKS-09.hi", "conjunct", S54_HI, "VERIFIED", "1.5082 < 1.5085", [T54, ROUND2]),
         R("GKS-09.cmp", "conjunct", S54_CMP, "VERIFIED", "1.508/5 = 0.302 < 1/3", [T54, C33, "'slightly' not covered"]),
     ],
     "intended": "the three conjuncts (lo, hi, cmp); C_eff = 0.302 rounded gives 1.5075 <= C < 1.5125, implied by lo and hi",
     "agree_if": "lo, hi, cmp VERIFIED", "not_covered": "'higher order'; 'numerically found to be optimal' (next sentence, OUT)",
     "duplicates": ["GKS09 p. 23", "GKS09 Table 3.3, m = 5, p = 4: 0.30"]},
    {"id": "GKS-10", "source": "GKS11", "page": "23 (PDF 36)", "where": "after SSPRK(5,4)",
     "quote": "If we are willing to add more stages, we can obtain a method (developed in [55]) with twice as large a value of C_eff.",
     "assumptions": "'a method' is SSPRK(10,4), printed on p. 24; compared with SSPRK(5,4), C_eff = 0.302 (p. 23)",
     "polarity": "asserted",
     "readings": [
         R("GKS-10.R1", "alternative", S104_TWICE, "REFUTED", "C(SSPRK(10,4)) = 6 < 6.032: C_eff 0.6 is 1.99 times 0.302",
           ["literal 'at least twice': C/10 >= 2 x 0.302 with " + C54]),
         R("GKS-10.R2", "alternative", S104_GT2, "VERIFIED", "6 > 3.016", ["weak reading 'a larger C_eff': C/10 > 1.508/5", C54]),
     ],
     "intended": "neither exactly: 'twice' is approximate in the book's own numbers (3/5 against 0.302) and no tolerance is stated; R1 is the literal bound, R2 the part that holds whatever the tolerance",
     "agree_if": "R1 VERIFIED for the literal sentence; R2 VERIFIED for its weak part", "not_covered": "the approximate 'twice' (no tolerance stated)", "duplicates": []},
    {"id": "GKS-11", "source": "GKS11", "page": "24 (PDF 37)", "where": "SSPRK(10,4), after the display",
     "quote": "This method has SSP coefficient C = 6, and effective SSP coefficient C_eff = 3/5.",
     "assumptions": "SSPRK(10,4) with rational coefficients as printed", "polarity": "asserted",
     "readings": [R("GKS-11.R1", "alternative", S104_EQ, "VERIFIED", "C(SSPRK(10,4)) = 6 (Ketcheson 2008; the threshold factor R_10,4 = 6 bounds it above)", [C_DEF])],
     "intended": "R1", "agree_if": "VERIFIED", "not_covered": "",
     "duplicates": ["GKS11 p. 87 'C = R_10,4 = 6'", "GKS11 Table 6.1 SSPRK(10,4) 0.600", "GKS09 pp. 25-26 (3.6) 'c = 6'", "GKS09 Tables 3.3 (m = 10, p = 4: 0.60) and 3.4 (0.600)"]},
    {"id": "GKS-12", "source": "GKS11", "page": "24 (PDF 37)", "where": "after SSPRK(10,4)",
     "quote": "As we see from the effective SSP coefficient, the cost of additional stages is more than offset by the larger SSP coefficient.",
     "assumptions": "SSPRK(10,4) against the methods with fewer stages just discussed", "polarity": "asserted",
     "readings": [
         R("GKS-12.R1", "alternative", S104_GT2, "VERIFIED", "6/10 > 1.508/5", ["against SSPRK(5,4) (the method the paragraph adds stages to): C/10 > 1.508/5", C54]),
         R("GKS-12.R2", "alternative", S104_GT33, "VERIFIED", "6/10 > 1/3", ["against SSPRK(3,3) (the efficiency baseline of p. 23)", C33]),
     ],
     "intended": "R1", "agree_if": "VERIFIED", "not_covered": "", "duplicates": []},
    {"id": "GKS-13", "source": "GKS11", "page": "26 (PDF 39)", "where": "Example 3.2",
     "quote": "However, this method is reducible: (3.5b) can be rewritten as u^{n+1} = u^n + Dt F(u^n), which is just the forward Euler method, with C(alpha,beta) = 1.",
     "assumptions": "(3.5): u^(1) = u^n - Dt F(u^n), u^{n+1} = 2 u^n - u^(1); the book defines the SSP coefficient for irreducible methods ('restricting our discussion to irreducible methods', p. 33), so a reducible method has the C of its reduced form",
     "polarity": "asserted",
     "readings": [
         R("GKS-13.R1", "alternative", S_EX32, "REFUTED", "the checker takes the radius of absolute monotonicity of the tableau as entered: K has the entry a_21 = -1, so P(r) has -r there and C = 0; the kind's meaning is every stage, and u^(1) = u^n - Dt F(u^n) is a backward step",
           ["the method (3.5) as printed has C = 1 (the book's convention: C of the reduced method)"]),
         R("GKS-13.R2", "alternative", S_FE, "VERIFIED", "C(forward Euler) = 1", ["the reduced form itself, forward Euler"]),
     ],
     "intended": "R1 under the book's convention; a REFUTED there is a convention difference (reducible methods), not an error of either side, and will be reported as such",
     "agree_if": "R1 VERIFIED (predicted REFUTED); R2 VERIFIED", "not_covered": "'reducible' (an identity between two forms)", "duplicates": []},
    {"id": "GKS-14", "source": "GKS11", "page": "65 (PDF 78)", "where": "Observation 5.2, first sentence",
     "quote": "Any Runge-Kutta method with positive SSP coefficient, C > 0, has non-negative coefficients and weights: A >= 0, b >= 0.",
     "assumptions": "Butcher form; no consistency needed; implicit methods are outside every kind (explicit part only)",
     "polarity": "negated (no method with a negative entry has C > 0)",
     "readings": [
         R("GKS-14.A-exists", "instance", S_O52["A", "exists"], "UNKNOWN", "the kind is VERIFIED by a member it finds and never REFUTED; the observation says there is no member to find",
           ["instance s = 2, a_21 = -1 (one negative entry), c = 1/10 (one positive c)", BUT, "the faithful form 'no member keeps it', polarity negated"]),
         R("GKS-14.A-all", "instance", S_O52["A", "all"], "REFUTED", "every member has beta_10 = -1, so P(c) has a negative entry: a class witness",
           ["as A-exists, written as 'every member keeps it' (negated): weaker than the observation, which says no member does"]),
         R("GKS-14.b-exists", "instance", S_O52["b", "exists"], "UNKNOWN", "as A-exists", ["instance s = 2, b_2 = -1, c = 1/10", BUT, "polarity negated"]),
         R("GKS-14.b-all", "instance", S_O52["b", "all"], "REFUTED", "every member has beta_21 = -1: a class witness", ["as b-exists, 'every member keeps it' (negated)"]),
     ],
     "intended": "the -exists readings (faithful), which the kind cannot refute; the -all readings are the part a REFUTED can confirm",
     "agree_if": "every reading REFUTED (the -exists ones we predict UNKNOWN: undecided)",
     "not_covered": "implicit methods; the second sentence (b > 0 for irreducible methods: irreducibility is not a linear condition, OUT)",
     "duplicates": ["GKS11 p. 63, 'A >= 0 and b > 0, to have a non-zero SSP coefficient' (announcement; the b > 0 part needs irreducibility)"]},
    {"id": "GKS-15", "source": "GKS11", "page": "73 (PDF 86)", "where": "end of Remark 5.2",
     "quote": "Since the SSP coefficient C is no larger than the threshold factor R, this implies that the SSP coefficient of any explicit Runge-Kutta or multistep methods, (or even any multistep multi-stage method) is at most equal to its number of stages.",
     "assumptions": "Remark 5.2 (p. 72) is stated for methods 'of order p >= 1'; for an explicit Runge-Kutta method that is sum_j b_j = 1",
     "polarity": "negated (no explicit s-stage first order method has C > s)",
     "readings": [
         R("GKS-15.exists", "instance", S_CLES["exists"], "UNKNOWN", "as GKS-14.A-exists: the exists kind is never refuted",
           ["instance s = 2, c = 21/10 (a c above s)", BUT, "first order: beta_20 + beta_21 = 1 (b_1 + b_2 = 1), linear in this parametrisation", "polarity negated"]),
         R("GKS-15.all", "instance", S_CLES["all"], "REFUTED", "any member violates c beta <= alpha at c = 2.1 and, its C being <= 2, has a negative entry of v(2.1) or P(2.1): a class witness",
           ["as exists, written as 'every member keeps it' (negated)"]),
     ],
     "intended": "the exists reading (faithful); the all reading is the part a REFUTED can confirm",
     "agree_if": "both REFUTED (exists predicted UNKNOWN: undecided)", "not_covered": "multistep and multistep multi-stage methods; the threshold factor R",
     "duplicates": ["GKS11 p. 69 'For explicit methods, we will show that C_eff <= 1'", "GKS11 p. 83 'any explicit Runge-Kutta method must have effective SSP coefficient C_eff <= 1'"]},
    {"id": "GKS-16", "source": "GKS11", "page": "84 (PDF 97)", "where": "Table 6.1, row SSPRK(5,4)",
     "quote": "SSPRK(5,4)  0.377  3S  (the table row: Popular Method, C_eff, Storage)",
     "assumptions": "the table's column is C_eff = C/m (p. 19), m = 5 for SSPRK(5,4) (p. 23)", "polarity": "asserted",
     "readings": [
         R("GKS-16.lo", "conjunct", S54_T_LO, "REFUTED", "C = 1.508 (p. 23), so C/5 = 0.302; 0.377 is 1.508/4", [T54, ROUND2]),
         R("GKS-16.hi", "conjunct", S54_T_HI, "VERIFIED", "1.508 < 1.8875", [T54, ROUND2]),
     ],
     "intended": "both conjuncts (as printed); a REFUTED of lo would be an error of the table (we checked the entry on the page images of GKS11 p. 84 and GKS09 p. 27: both print 0.377)",
     "agree_if": "both VERIFIED", "not_covered": "the storage column", "duplicates": ["GKS09 Table 3.4, p. 27"]},
    {"id": "GKS-17", "source": "GKS11", "page": "84 (PDF 97)", "where": "Low-storage SSPRK(m,2), (6.5)",
     "quote": "Low-storage SSPRK(m,2): The m-stage method in this family has SSP coefficient m - 1, hence C_eff = (m-1)/m.",
     "assumptions": "the printed non-zero entries of the low-storage form; m >= 2 (m = 1 divides by 0; no range printed)", "polarity": "asserted",
     "readings": [R(f"GKS-17.m{m}", "instance", S_M2[m], "VERIFIED", f"each stage is a forward Euler step of size dt/(m-1) and the last row averages: C = m - 1 = {m - 1}",
                    [f"instance m = {m}" + (" (Example 6.1's SSPRK(3,2))" if m == 3 else " (a larger member)"), C_DEF]) for m in (3, 10)],
     "intended": "all instances", "agree_if": "every instance VERIFIED (an instance does not verify the family)", "not_covered": "other m",
     "duplicates": ["GKS11 Table 6.1 'SSPRK(m,2) 1 - 1/m'", "GKS09 p. 25, (3.4) 'These methods are SSP with c = m - 1'", "GKS09 Table 3.3 p = 2 column, Table 3.4"]},
    {"id": "GKS-18", "source": "GKS11", "page": "85 (PDF 98)", "where": "Section 6.2.2, above Program 6.3",
     "quote": "The three-stage fourth order method has C = 2 and C_eff = 1/2.",
     "assumptions": "a misprint for the four-stage third order method: the paragraph is on 'The three- and four-stage third order SSP Runge-Kutta methods', Program 6.3 below is 'Low-storage SSPRK(4,3)', C_eff = C/4 = 1/2, and no explicit three-stage fourth order SSP method exists",
     "polarity": "asserted",
     "readings": [R("GKS-18.R1", "alternative", S43_EQ, "VERIFIED", "SSPRK(4,3) has C = 2 (also the n = 2 member of SSPRK(n^2,3), C = n^2 - n)",
                    ["the method is that of Program 6.3 (q2 = q1 + dt/2 F(q1); q2 = q2 + dt/2 F(q2); q2 = 2/3 q1 + 1/3 (q2 + dt/2 F(q2)); q2 = q2 + dt/2 F(q2))", C_DEF])],
     "intended": "R1 (the literal 'three-stage fourth order method' names no printed method and cannot be written)", "agree_if": "VERIFIED", "not_covered": "",
     "duplicates": ["GKS11 Table 6.1 'SSPRK(4,3) 0.500'", "GKS09 p. 25 (3.5) n = 2", "GKS09 Table 3.3, m = 4, p = 3: 0.5"]},
    {"id": "GKS-19", "source": "GKS11", "page": "85 (PDF 98)", "where": "Section 6.2.2",
     "quote": "Since the four-stage method is 50% more efficient and requires the same amount of memory, it seems always preferable to the three-stage method.",
     "assumptions": "'efficient' = C_eff (the chapter's measure); SSPRK(4,3) of Program 6.3 against SSPRK(3,3)", "polarity": "asserted",
     "readings": [
         R("GKS-19.R1", "alternative", S43_EQ, "VERIFIED", "C(SSPRK(4,3))/4 = 1/2 = 1.5 x 1/3", ["exact '50%': C/4 = 1.5 x C(SSPRK(3,3))/3, i.e. C = 2, with " + C33]),
         R("GKS-19.R2", "alternative", S43_GT, "VERIFIED", "2 > 1", ["weak reading: C(SSPRK(4,3)) > C(SSPRK(3,3)) (method against method)"]),
     ],
     "intended": "R1", "agree_if": "both VERIFIED", "not_covered": "'same amount of memory', 'preferable'",
     "duplicates": ["GKS09 p. 25 'The four-stage method is 50% more efficient and requires the same amount of memory as the three-stage method.'"]},
    {"id": "GKS-20", "source": "GKS11", "page": "85-86 (PDF 98-99)", "where": "Low-storage SSPRK(n^2,3)",
     "quote": "The m-stage method given by [the coefficients] has an SSP coefficient C = R_{m,1,3} = n^2 - n, and an effective C_eff = 1 - 1/n.",
     "assumptions": "'Let n > 2 be an integer', m = n^2 (the printed formulas for alpha_i,i-1, alpha_{n(n+1)/2,(n-1)(n-2)/2}, beta_i,i-1 = alpha_i,i-1/(n^2 - n)); p. 86 calls the n = 2 method the 'first member'",
     "polarity": "asserted",
     "readings": [R(f"GKS-20.n{n}", "instance", S_N23[n], "VERIFIED", f"C = n^2 - n = {n * n - n} (Ketcheson 2008)",
                    [f"instance n = {n}" + (" (the printed instance m = 9)" if n == 3 else ""), "n = 2 (the 'first member', reading n >= 2) is the method of GKS-18, not repeated", C_DEF]) for n in (3, 4)],
     "intended": "all instances", "agree_if": "every instance VERIFIED", "not_covered": "R_{m,1,3} (threshold factor); other n",
     "duplicates": ["GKS11 Table 6.1 'SSPRK(n^2,3) 1 - 1/n'", "GKS09 p. 25 (3.5) 'with SSP coefficient c = n^2 - n' and 'c_eff = 1 - 1/n'", "GKS09 Tables 3.3 (m = 9: 0.67), 3.4"]},
    {"id": "GST-01", "source": "GST01", "page": "101-102 (PDF 13-14)", "where": "Section 4.2, after (4.4)",
     "quote": "Following Carpenter and Kennedy [1], the best SSP third-order method found by numerical search in [6] is given by the system [z1, ..., z6, B2, B3, A2, A3] with c = 0.924574, resulting in a CFL coefficient c = 0.32 in (2.6).",
     "assumptions": "the low-storage form (4.4) with m = 3, B_1 = c; (2.6) dt <= c dt_FE",
     "polarity": "asserted",
     "readings": [
         R("GST-01.lo", "conjunct", S_LS_LO, "VERIFIED", "we expect the method's C near 0.32, as the paper reports (low confidence: no independent value known to us)",
           ["'6c2' in A2 read as 6c^2 and 'z1' in B2, B3 as z_1 (with these the tableau is third order to 1e-46; with 12c it is not even consistent: our arithmetic, not the checker)",
            "tableau entries computed from the printed formulas and written to 30 decimals (build_1b_ssp.py, gst_low_storage)", ROUND2]),
         R("GST-01.hi", "conjunct", S_LS_HI, "VERIFIED", "as lo", ["as lo", ROUND2]),
         R("GST-01.ge", "alternative", S_LS_GE, "VERIFIED", "if the paper's 0.32 is the min alpha/beta of a form, C >= 0.32 (low confidence)",
           ["'CFL coefficient c = 0.32' read as a certified lower bound (the ratio of some Shu-Osher form) rather than a rounded value"]),
     ],
     "intended": "lo and hi (the number as a rounded value)", "agree_if": "all VERIFIED", "not_covered": "'best ... found by numerical search', 'third-order'", "duplicates": []},
    {"id": "GST-02", "source": "GST01", "page": "102 (PDF 14)", "where": "Section 4.2",
     "quote": "This is of course less optimal than (4.2) in terms of CFL coefficient, but the low-storage form is useful for large-scale calculations.",
     "assumptions": "the method of GST-01 against (4.2) = SSPRK(3,3)", "polarity": "asserted",
     "readings": [R("GST-02.R1", "alternative", S_LS_CMP, "VERIFIED", "C ~ 0.32 < 1 = C(SSPRK(3,3))", ["'less optimal ... in terms of CFL coefficient' = smaller C", "as GST-01 for the tableau"])],
     "intended": "R1", "agree_if": "VERIFIED", "not_covered": "'useful for large-scale calculations'", "duplicates": []},
]

UNITS = [("GKS11 Ch. 2", lambda c: c["source"] == "GKS11" and int(c["page"].split()[0].split("-")[0]) <= 24),
         ("GKS11 Ch. 3", lambda c: c["source"] == "GKS11" and 25 <= int(c["page"].split()[0].split("-")[0]) <= 42),
         ("GKS11 Ch. 5", lambda c: c["source"] == "GKS11" and 63 <= int(c["page"].split()[0].split("-")[0]) <= 76),
         ("GKS11 Ch. 6", lambda c: c["source"] == "GKS11" and 77 <= int(c["page"].split()[0].split("-")[0]) <= 90),
         ("GKS09", lambda c: c["source"] == "GKS09"), ("GST01", lambda c: c["source"] == "GST01"), ("KGM11", lambda c: c["source"] == "KGM11")]


def run_set():
    """The rule of ADDENDUM_1B_SSP.md section 2: all IN claims if at most 25, else 3 per unit, then round-robin."""
    per = [[c["id"] for c in CLAIMS if f(c)] for _, f in UNITS]
    if len(CLAIMS) <= 25:
        return {c["id"] for c in CLAIMS}
    chosen = [i for p in per for i in p[:3]]
    k = 3
    while len(chosen) < 25 and any(len(p) > k for p in per):
        for p in per:
            if len(p) > k and len(chosen) < 25:
                chosen.append(p[k])
        k += 1
    return set(chosen)


def claims_json():
    rs = run_set()
    claims = [{**c, "stage": "1b", "run": c["id"] in rs} for c in CLAIMS]
    return {"frozen_utc": FROZEN_UTC, "base_commit": BASE_COMMIT, "stage": "1b", "share": "SSP",
            "note": "same schema as claims.json (stage 1) plus 'stage', 'run' and 'duplicates' per claim; predicted = the checker's "
                    "verdict for the spec's named claim (the kind as stated, never its negation); polarity 'negated' means the source "
                    "asserts that the kind fails, so the source agrees with REFUTED; predicted_agreement is null where the prediction is "
                    "UNKNOWN or MALFORMED; specs under specs/1b_ssp/ are new, the four specs/gs98-*.json are stage-1 specs reused unchanged",
            "sources": SOURCES, "claims": claims}


def dump(obj):
    return json.dumps(obj, indent=1, ensure_ascii=False) + "\n"


def check_methods():
    """Arithmetic sanity of the transcriptions (no checker): every Shu-Osher row sums to 1 except the as-printed SSPRK(5,4)."""
    for name, m in (("HEUN_213", HEUN_213), ("HEUN_214", HEUN_214), ("SSP53_T1", SSP53_T1), ("SSP53_T2", SSP53_T2),
                    ("SSP54_ADJ", SSP54_ADJ), ("SSP104", SSP104), ("EX32", EX32), ("SSP43_PROG", SSP43_PROG), ("RK33", RK33)):
        for row in m["shu_osher"]["alpha"]:
            assert sum(Fraction(x) for x in row) == 1, (name, row)
    assert sum(Fraction(x) for x in SSP54_PRINTED["shu_osher"]["alpha"][-1]) == 1 + Fraction(1, 10**15)
    assert ssprk_n2_3(2) == SSP43_PROG, "Program 6.3 is the n = 2 member of SSPRK(n^2,3)"
    assert ssprk_m2(2) == so([["1"], ["1/2", "1/2"]], [["1"], [Z, "1/2"]]), "SSPRK(2,2) is the m = 2 member of SSPRK(m,2)"
    assert sum(Fraction(x) for x in SSP53_T1["shu_osher"]["beta"][-1]) == sum(Fraction(x) for x in SSP53_T2["shu_osher"]["beta"][-1])


def outputs():
    check_methods()
    out = {HERE / "claims_1b_SSP.json": dump(claims_json())}
    for fname, s in SPEC.items():
        out[SPECS / SUB / fname] = dump(s)
    ids = {r["id"] for c in CLAIMS for r in c["readings"]}
    assert NEGATED <= ids, NEGATED - ids
    assert len(ids) == sum(len(c["readings"]) for c in CLAIMS)
    used = {r["spec"] for c in CLAIMS for r in c["readings"]}
    assert used == {f"specs/{SUB}/{f}" for f in SPEC} | set(STAGE1), used ^ ({f"specs/{SUB}/{f}" for f in SPEC} | set(STAGE1))
    for p in STAGE1:
        assert (HERE / p).exists(), p
    return out


def table():
    """The reading table of ADDENDUM_1B_SSP.md (markdown), from the same data."""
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
    (SPECS / SUB).mkdir(parents=True, exist_ok=True)
    for p, t in out.items():
        p.write_text(t)
    print(f"wrote {len(out)} files")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
