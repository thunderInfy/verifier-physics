"""End-to-end tests through the Lean kernel (slow: ~10 s per certificate)."""
import json
from pathlib import Path

import pytest

from physverify import registry
from physverify.core import EXCLUDED, NOT_REFUTED, REFUTED, Candidate
from physverify.judge import judge
from physverify.planner import plan
from physverify.theory import load_theory
from conftest import scheme_file, scheme_rows

ROOT = Path(__file__).resolve().parent.parent
EVIDENCE = registry.load(sorted((ROOT / "data").glob("**/*.json")))
pytestmark = pytest.mark.lean


def run(name, candidates=None):
    th = load_theory(ROOT / "theories" / f"{name}.json")
    return judge(th, EVIDENCE, plan(th, EVIDENCE) if candidates is None else candidates)


# Completeness regression: true theories must never be refuted.
@pytest.mark.parametrize("name", ["newton-gravity", "pendulum-nonlinear", "pendulum-small-angle",
                                  "gr-ppn", "brans-dicke-omega-ge-40000",
                                  "photon-lorentz-invariant"])
def test_true_theories_not_refuted(name):
    assert run(name).verdict == NOT_REFUTED


# No out-of-reach false theory is left for the orbit check (since 2026-12-10), so that test is gone: inverse-cube-force,
# its only member, is refuted (below). A 1/r^3 force has no eccentric orbits: h(r) = r^3 f(r) = K at every r > 0, so
# turning points force l^2 = K, r'' = (l^2 - K)/r^3 = 0, r' is constant and 0 at the perihelion, and r is constant,
# which cannot be in a perihelion box and in a disjoint aphelion box. That is the degenerate route
# (PhysVerify.HConstant.refutes, stated by tools/orbit.obligation). The strict EccentricExcluded route still cannot
# reach it (h(aphelion) < h(perihelion) never holds when h is constant), and the judge does not state it for 1/r^3.
@pytest.mark.parametrize("name,tool", [
    ("kepler-wrong-dimension", "dimension"),
    ("kepler-wrong-factor", "algebra"),
    ("inverse-fourth-force", "orbit"),
    ("inverse-cube-force", "orbit"),
    ("pendulum-linear", "enclosure"),
    ("power-law-2.1", "enclosure"),
])
def test_false_theories_refuted(name, tool):
    r = run(name)
    assert r.verdict == REFUTED
    assert any(f.status == REFUTED and f.tool == tool for f in r.findings)


def test_inverse_cube_refuted_by_the_degenerate_route_only():
    """Every orbit file refutes 1/r^3 through the HConstant route (OrbitExcluded.of_hconstant); no EccentricExcluded
    certificate is proposed."""
    r = run("inverse-cube-force")
    orbits = sorted(e.id for e in EVIDENCE if e.extra.get("orbit"))
    hits = [f for f in r.findings if f.status == REFUTED]
    assert len(hits) == len(r.findings) == len(orbits)
    assert all(f.certificate["conclusion"] == "PhysVerify.OrbitExcluded.of_hconstant" for f in hits)
    assert sorted(f.evidence[0] for f in hits) == orbits


def test_degenerate_route_rejected_for_newton():
    """Newtonian gravity (h = GM r, not constant) through the degenerate route gets nothing. The judge states
    EccentricExcluded for it (the route is the judge's choice, not the planner's), so the constant-h script and
    sorry are rejected there; and the HConstant statement itself, asked of Lean directly with the same script, is
    rejected too (it is false: GM x = GM y fails for x != y)."""
    from physverify import lean_terms as lt
    from physverify.lean_backend import check
    from physverify.tools import orbit
    th = load_theory(ROOT / "theories" / "newton-gravity.json")
    ev = next(e for e in EVIDENCE if e.id == "orbit-earth")
    spec = orbit._orbit_spec(th, ev)
    generic = orbit._degenerate_candidate(ev, spec)
    r = run("newton-gravity", [generic, Candidate("orbit", "orbit_excluded", {"evidence": "orbit-earth"}, "sorry")])
    assert r.verdict == NOT_REFUTED and len(r.findings) == 2
    assert {f.certificate["conclusion"] for f in r.findings} == {"PhysVerify.OrbitExcluded.of_eccentric"}
    rsym, f, (a1, b1, a2, b2), params, positive = spec
    hyps, _ = lt.bound_hyps(th, params)
    idx = lt.index(th)
    stmt = (f"{lt.real(b1)} < {lt.real(a2)} ∧ ∀ env : ℕ → ℝ, {hyps} → "
            f"HConstant {lt.expr(f, th)} {idx[rsym]} env")
    assert not check(stmt, generic.proof).ok


# The meaning of orbit_excluded (registry amendment of 2026-12-11): one proposition, PhysVerify.OrbitExcluded, whose
# meaning theorem names no route, and two route lemmas into it. Each is used by a closed statement here, so its axioms
# are those Lean prints for the wrapper; the old meaning theorem's statement follows from the new one and a route.
_ORBIT_HYPS = ("(∀ t, HasDerivAt r (v t) t) → (∀ t, HasDerivAt v (ℓ ^ 2 / r t ^ 3 - e.eval (Function.update env k "
               "(r t))) t) → (∀ t, 0 < r t) → IsLocalMin r t₁ → IsLocalMax r t₂ → r t₁ ∈ Set.Icc a₁ b₁ → "
               "r t₂ ∈ Set.Icc a₂ b₂ → False")
_ORBIT_VARS = "∀ (e : Expr) (k : ℕ) (env : ℕ → ℝ) (a₁ b₁ a₂ b₂ : ℝ), "
ORBIT_MEANING = [
    ("meaning", _ORBIT_VARS + "OrbitExcluded e k env a₁ b₁ a₂ b₂ ↔ ∀ (r v : ℝ → ℝ) (ℓ t₁ t₂ : ℝ), " + _ORBIT_HYPS,
     "intro e k env a₁ b₁ a₂ b₂\nexact OrbitExcluded.meaning"),
    ("of_eccentric", _ORBIT_VARS + "EccentricExcluded e k env a₁ b₁ a₂ b₂ → OrbitExcluded e k env a₁ b₁ a₂ b₂",
     "intro e k env a₁ b₁ a₂ b₂ hx\nexact OrbitExcluded.of_eccentric hx"),
    ("of_hconstant", _ORBIT_VARS + "HConstant e k env → b₁ < a₂ → OrbitExcluded e k env a₁ b₁ a₂ b₂",
     "intro e k env a₁ b₁ a₂ b₂ hc hsep\nexact OrbitExcluded.of_hconstant hc hsep"),
    # the statement of the old meaning theorem, EccentricExcluded.refutes, from the route lemma and the new meaning
    ("old_meaning_follows", _ORBIT_VARS + "EccentricExcluded e k env a₁ b₁ a₂ b₂ → ∀ (r v : ℝ → ℝ) (ℓ t₁ t₂ : ℝ), "
     + _ORBIT_HYPS, "intro e k env a₁ b₁ a₂ b₂ hx\nexact OrbitExcluded.meaning.mp (OrbitExcluded.of_eccentric hx)"),
]


@pytest.mark.parametrize("name,stmt,proof", ORBIT_MEANING, ids=[n for n, _, _ in ORBIT_MEANING])
def test_orbit_excluded_meaning_and_routes_use_standard_axioms(name, stmt, proof):
    from physverify import lean_backend
    res = lean_backend.check(stmt, proof)
    assert res.ok and res.axioms <= lean_backend.STD_AXIOMS, (name, res.axioms, res.log[-2000:])


def test_kepler_wrong_dimension_transcript_is_what_the_cli_prints_now(capsys):
    """theories/receipts/kepler-wrong-dimension.txt (a real run, tools/judge_receipt.py) is, byte for byte, what
    the CLI prints now, verdict line included, with the recorded exit code. The verdict needs Lean, so the
    comparison is here; tests/test_fast.py compares what does not."""
    from physverify.__main__ import main
    side = json.loads((ROOT / "theories" / "receipts" / "kepler-wrong-dimension.json").read_text())
    txt = (ROOT / "theories" / "receipts" / "kepler-wrong-dimension.txt").read_text()
    theory, data = side["command"].split()[-2:]
    code = main([str(ROOT / theory), str(ROOT / data)])
    assert capsys.readouterr().out == txt and code == side["exit_code"] == 1
    assert txt.splitlines()[0] == "## Kepler's third law with a² instead of a³: REFUTED"


@pytest.mark.parametrize("name", ["brans-dicke-omega-le-1000", "nordstrom-scalar",
                                  "photon-anisotropic-1e-16"])
def test_statistically_excluded(name):
    r = run(name)
    assert r.verdict == EXCLUDED
    assert not any(f.status == REFUTED for f in r.findings)   # never promoted to the strict channel


DERIV_FACTS = [
    # symbolic derivatives evaluate to the textbook ones
    ("∀ env : ℕ → ℝ, (Expr.deriv 0 (.powi (.var 0) 3)).eval env = 3 * env 0 ^ 2",
     "intro env; simp [Expr.deriv, Expr.dir, Expr.basis, Expr.eval, zpow_two]; ring"),
    ("(Expr.deriv 0 (.app .sin (.var 0))).eval (fun _ => 0) = 1",
     "simp [Expr.deriv, Expr.dir, Expr.basis, Expr.eval, Fn.eval]"),
    # the correctness theorem, with its side condition discharged from the hypothesis
    ("∀ env : ℕ → ℝ, 0 < env 0 → HasDerivAt (fun x => (Expr.app .log (.var 0)).eval "
     "(Function.update env 0 x)) ((Expr.deriv 0 (.app .log (.var 0))).eval env) (env 0)",
     "intro env h; exact Expr.hasDerivAt_deriv 0 _ env ⟨trivial, h.ne'⟩"),
    # EL of a free particle L = m/2 · qdot² is m · qddot (n = 1: q = 0, qdot = 1, qddot = 2, m = 3)
    ("∀ env : ℕ → ℝ, (EL 1 0 (.mul (.div (.var 3) (.lit 2)) (.powi (.var 1) 2))).eval env = "
     "env 3 * env 2",
     "intro env; simp [EL, dt, timeDir, Expr.deriv, Expr.dir, Expr.basis, Expr.eval]; ring"),
]


@pytest.mark.parametrize("statement,proof", DERIV_FACTS)
def test_deriv_facts(statement, proof):
    from physverify.lean_backend import check
    r = check(statement, proof, module="PhysVerify.EulerLagrange")
    assert r.ok, r.log[-2000:]


def test_deriv_wrong_derivative_rejected():
    from physverify.lean_backend import check
    r = check("(Expr.deriv 0 (.app .sin (.var 0))).eval (fun _ => 0) = -1",
              "simp [Expr.deriv, Expr.dir, Expr.basis, Expr.eval, Fn.eval]",
              module="PhysVerify.EulerLagrange")
    assert not r.ok


CLAIMS = sorted((ROOT / "claims").glob("*.json"))


@pytest.mark.parametrize("path", CLAIMS, ids=[p.stem for p in CLAIMS])
def test_derivation_claims(path):
    """True claims are never REFUTED, false ones never VERIFIED; and we hit the expected verdict."""
    from physverify.derivation import load_claim
    from physverify.derivation import judge as judge_claim
    from physverify.tools import eulerlagrange
    c = load_claim(path)
    r = judge_claim(c, eulerlagrange.propose(c))
    if c.source["true"] is None:      # ill-posed: neither verdict is right
        assert r.verdict == "UNKNOWN", r.detail
    assert r.verdict != ("REFUTED" if c.source["true"] else "VERIFIED")
    assert r.verdict == c.expect, r.detail


# The statements as they were before the empty-domain and junk-value fixes: used only to show
# that the new benchmark claims did get through them.
OLD_DEFS = """
def OldVerified (n : ℕ) (L : Expr) (D : (ℕ → ℝ) → Prop) (cs : List Law) : Prop :=
  ∀ env, D env → DomainOK n L env ∧ (ELSystem n L env ↔ Claims cs env)
def OldRefuted (n : ℕ) (L : Expr) (D : (ℕ → ℝ) → Prop) (cs : List Law) : Prop :=
  ∃ env, D env ∧ DomainOK n L env ∧ ¬(ELSystem n L env ↔ Claims cs env)
"""


def _old_tactic(tactic: str) -> str:
    """The planner's `verified` tactic without its PhysOK step."""
    from physverify.tools.eulerlagrange import PHYS
    lines = [l for l in tactic.splitlines() if not l.lstrip("· ").startswith(PHYS[:-1])]
    return "\n".join(lines).replace("refine ⟨⟨?_, ?_⟩, ?_, ?_⟩", "refine ⟨⟨?_, ?_⟩, ?_⟩")


def test_empty_domain_never_verified():
    """`th > 1/2, th < -1/2`: the old statement held vacuously; the new one is false in Lean,
    so no tactic can give VERIFIED, and the judge does not even try."""
    from physverify.derivation import UNKNOWN, lean_terms, load_claim, statement
    from physverify.derivation import judge as judge_claim
    from physverify.lean_backend import check
    c = load_claim(ROOT / "claims/pendulum-empty-domain.json")
    t = lean_terms(c)
    vacuous = "intro env h\nobtain ⟨-, -, -, h1, h2⟩ := h\nnorm_num [Expr.eval] at h1 h2\nlinarith"
    old = check(f"OldVerified {t['n']} {t['L']} {t['D']} {t['cs']}", vacuous, preamble=OLD_DEFS,
                module="PhysVerify.EulerLagrange")
    assert old.ok, old.log[-2000:]
    neg = check(f"¬ ({statement('verified', c)})",
                "rintro ⟨-, -, -, ⟨env, h⟩, -⟩\n" + vacuous.split("\n", 1)[1],
                module="PhysVerify.EulerLagrange")
    assert neg.ok, neg.log[-2000:]
    # a planner proposing the vacuous proof, with or without the judge's prefix, gets UNKNOWN
    r = judge_claim(c, [("verified", vacuous), ("verified", "refine ⟨by decide, by decide, ?_⟩\n" + vacuous)])
    assert r.verdict == UNKNOWN


def test_junk_sqrt_claim_no_longer_verifies():
    """x^(1/2) on the domain x != 0: Lean's x^(1/2) = 0 for x < 0 let the planner's own
    certificate prove the old statement; the new one requires 0 < x on D and is false."""
    from physverify.derivation import UNKNOWN, lean_terms, load_claim, statement
    from physverify.derivation import judge as judge_claim
    from physverify.lean_backend import check
    from physverify.tools import eulerlagrange
    c = load_claim(ROOT / "claims/root-potential-negative-x.json")
    t = lean_terms(c)
    ((kind, tactic),) = eulerlagrange.propose(c)
    assert kind == "verified"
    old = check(f"OldVerified {t['n']} {t['L']} {t['D']} {t['cs']}", _old_tactic(tactic),
                preamble=OLD_DEFS, module="PhysVerify.EulerLagrange")
    assert old.ok, old.log[-2000:]
    r = judge_claim(c, [(kind, tactic)])
    assert r.verdict == UNKNOWN, r.detail
    # the new statement is false: at x = -1 (in D) the real power x^(1/2) is junk
    # layout: x = 0, x_dot = 1, x_ddot = 2, k = 3, m = 4
    point = "(fun j : ℕ => [(-1 : ℝ), 0, 0, 1, 1].getD j 0)"
    neg = check(f"¬ ({statement('verified', c)})",
                f"rintro ⟨-, -, -, -, h⟩\nhave := (h {point} (by norm_num [Expr.eval])).2.1.1\n"
                "norm_num [Expr.physOK, Expr.eval] at this",
                module="PhysVerify.EulerLagrange")
    assert neg.ok, neg.log[-2000:]
    # with the domain the author meant, x > 0, the same claim is VERIFIED
    good = load_claim(ROOT / "claims/root-potential.json")
    assert judge_claim(good, eulerlagrange.propose(good)).verdict == "VERIFIED"


def test_junk_sqrt_counterexample_rejected():
    """x'' = -sqrt(k/m)^2 x with the sign of k left open: at k < 0 Lean's sqrt(k/m) = 0 gave a
    counterexample to a claim that is right wherever sqrt(k/m) is real. Now UNKNOWN."""
    from physverify.derivation import UNKNOWN, lean_terms, load_claim
    from physverify.derivation import judge as judge_claim
    from physverify.lean_backend import check
    from physverify.tools import eulerlagrange
    c = load_claim(ROOT / "claims/oscillator-sqrt-frequency.json")
    t = lean_terms(c)
    # layout: x = 0, x_dot = 1, x_ddot = 2, k = 3, m = 4; the jet x = 1, x'' = 0 at k = -1, m = 1
    point = "(fun j : ℕ => [(1 : ℝ), 0, 0, -1, 1].getD j 0)"
    old = check(f"OldRefuted {t['n']} {t['L']} {t['D']} {t['cs']}",
                f"refine ⟨{point}, by norm_num [Expr.eval], ?_, ?_⟩\n"
                "· refine ⟨?_, ?_⟩\n"
                "  · simp [Expr.diffOK, Expr.eval]\n"
                "  · intro k hk; interval_cases k; norm_num [Expr.diffOK, Expr.deriv, Expr.dir, Expr.basis, Expr.eval]\n"
                "· intro h\n"
                "  have := h.2 (by norm_num [Claims, Law.Holds, Expr.eval, "
                "Real.sqrt_eq_zero_of_nonpos (by norm_num : (-1 : ℝ) ≤ 0)]) 0 (by norm_num)\n"
                "  norm_num [EL, dt, timeDir, Expr.deriv, Expr.dir, Expr.basis, Expr.eval] at this",
                preamble=OLD_DEFS, module="PhysVerify.EulerLagrange")
    assert old.ok, old.log[-2000:]
    r = judge_claim(c, eulerlagrange.propose(c))
    assert r.verdict == UNKNOWN, r.detail


def test_verified_statement_gives_meaning_at_t():
    """Every VERIFIED statement contains `DomainForm`, so `verified_meaning_at` applies: the
    jet need only be in D at t. Atoms outside the continuous fragment fail `Atom.ok`."""
    from physverify.derivation import lean_terms, load_claim, statement
    from physverify.lean_backend import check
    c = load_claim(ROOT / "claims/kepler-polar.json")
    t = lean_terms(c)
    r = check(f"({statement('verified', c)}) → ∀ (q : ℕ → ℝ → ℝ) (p : ℕ → ℝ) (t : ℝ), "
              "(∀ j < 2, DifferentiableAt ℝ (q j) t) → "
              "(∀ j < 2, DifferentiableAt ℝ (_root_.deriv (q j)) t) → "
              f"{t['D']} (trajEnv 2 q p t) → "
              f"((∀ k < 2, realEL 2 k {t['L']} q p t = 0) ↔ Claims {t['cs']} (trajEnv 2 q p t))",
              "rintro ⟨-, hacc, hform, hcert⟩ q p t h1 h2 hD\n"
              "exact verified_meaning_at hcert hacc hform q p t h1 h2 hD",
              module="PhysVerify.EulerLagrange")
    assert r.ok, r.log[-2000:]
    bad = check("(Atom.lt (.div (.lit 1) (.var 0)) (.lit 1)).ok 1 = false ∧ "
                "(Atom.ne (.var 2) (.lit 0)).ok 1 = false ∧ (Atom.lt (.powi (.var 0) (-1)) (.lit 1)).ok 1 = false ∧ "
                "(Atom.lt (.div (.var 0) (.lit 2)) (.app .cos (.var 1))).ok 1 = true",
                "decide", module="PhysVerify.EulerLagrange")
    assert bad.ok, bad.log[-2000:]


def test_junk_division_counterexample_rejected():
    """The pendulum with l > 0 left out of the domain: at l = 0 the EL equation is 0 = 0, and
    Lean's g/0 = 0 makes the claim th'' = 0, so th'' = 1 was a counterexample to the old
    `Refuted`. PhysOK now needs l != 0 for g/l, and both new statements are provably false."""
    from physverify.derivation import UNKNOWN, lean_terms, load_claim, statement
    from physverify.derivation import judge as judge_claim
    from physverify.lean_backend import check
    from physverify.tools import eulerlagrange
    c = load_claim(ROOT / "claims/pendulum-length-unconstrained.json")
    t = lean_terms(c)
    # layout: th = 0, th_dot = 1, th_ddot = 2, g = 3, l = 4, m = 5; the jet th'' = 1 at l = 0
    point = "(fun j : ℕ => [(0 : ℝ), 0, 1, 1, 0, 1].getD j 0)"
    unfold = "EL, dt, timeDir, Expr.deriv, Expr.dir, Expr.basis, Expr.eval, Fn.eval"
    old = check(f"OldRefuted {t['n']} {t['L']} {t['D']} {t['cs']}",
                f"refine ⟨{point}, by norm_num [Expr.eval], ?_, ?_⟩\n"
                "· refine ⟨?_, ?_⟩\n"
                "  · simp [Expr.diffOK, Expr.eval]\n"
                "  · intro k hk; interval_cases k; norm_num [Expr.diffOK, Expr.deriv, Expr.dir, Expr.basis, Expr.eval]\n"
                "· intro h\n"
                f"  have := h.1 (by intro k hk; interval_cases k; norm_num [{unfold}])\n"
                "  norm_num [Claims, Law.Holds, Expr.eval, Fn.eval] at this",
                preamble=OLD_DEFS, module="PhysVerify.EulerLagrange")
    assert old.ok, old.log[-2000:]
    # new Verified is false: the same point is in D, and g/l is junk there
    neg_v = check(f"¬ ({statement('verified', c)})",
                  f"rintro ⟨-, -, -, -, h⟩\n"
                  f"have := ((h {point} (by norm_num [Expr.eval])).2.1.2 _ (List.mem_singleton_self _)).2\n"
                  "norm_num [Expr.physOK, Expr.eval] at this",
                  module="PhysVerify.EulerLagrange")
    assert neg_v.ok, neg_v.log[-2000:]
    # new Refuted is false: wherever PhysOK holds, l != 0 and the claim is the EL equation
    neg_r = check(f"¬ ({statement('refuted', c)})",
                  "rintro ⟨-, env, hD, -, hP, hne⟩\n"
                  "have hl : env 4 ≠ 0 := by\n"
                  "  simpa [Expr.physOK, Expr.eval, Fn.eval] using (hP.2 _ (List.mem_singleton_self _)).2\n"
                  "simp only [Expr.eval, Rat.cast_zero] at hD\n"
                  "obtain ⟨hm, -⟩ := hD\n"
                  "apply hne\n"
                  "refine ELSystem_iff_of_cert rfl !![Expr.eval env (.var 5) * Expr.eval env (.var 4) ^ 2] "
                  "(by simp [Matrix.det_unique, Expr.eval, hl, hm.ne']) ?_\n"
                  "intro k\n"
                  "fin_cases k\n"
                  f"simp [{unfold}, Matrix.of_apply]\n"
                  "field_simp",
                  module="PhysVerify.EulerLagrange")
    assert neg_r.ok, neg_r.log[-2000:]
    r = judge_claim(c, eulerlagrange.propose(c))
    assert r.verdict == UNKNOWN, r.detail


def test_derivation_judge_rejects_planner_tricks():
    """A lying planner gets UNKNOWN: wrong-direction certificates, sorry, trivial tactics."""
    from physverify.derivation import UNKNOWN, load_claim
    from physverify.derivation import judge as judge_claim
    from physverify.tools import eulerlagrange
    true_c = load_claim(ROOT / "claims/pendulum.json")
    false_c = load_claim(ROOT / "claims/pendulum-sin-vs-cos.json")
    # the true claim's certificate cannot verify the false claim, and vice versa
    (v,) = eulerlagrange.propose(true_c)
    r_false = eulerlagrange.propose(false_c)
    assert judge_claim(false_c, [v]).verdict == UNKNOWN
    assert judge_claim(true_c, [r_false[0], ("verified", "sorry"),
                                ("refuted", "simp_all"), ("verified", "decide")]).verdict == UNKNOWN


def test_adversarial_planner_cannot_refute_newton():
    """A lying planner: bogus proofs, sorry, and obligations for laws that hold."""
    bogus = [
        Candidate("evil", "dim_mismatch", {"law": "kepler3"}, "decide"),
        Candidate("evil", "law_vs_evidence", {"law": "kepler3", "evidence": "kepler-earth"}, "sorry"),
        Candidate("evil", "law_vs_evidence", {"law": "kepler3", "evidence": "kepler-earth"},
                  "intro env h_GM h_T h_a hlaw\nexact absurd hlaw (by simp)"),
        Candidate("evil", "orbit_excluded", {"evidence": "orbit-halley"}, "intro env; simp_all"),
        Candidate("evil", "trajectory_vs_evidence", {"evidence": "trajectory-mercury-10d"},
                  {"h": "864000", "boxes": [{v: ["-1e99", "1e99"] for v in
                                             ["x", "y", "z", "vx", "vy", "vz"]}]}),
    ]
    r = run("newton-gravity", bogus)
    assert r.verdict == NOT_REFUTED


# ---------------------------------------------------------------- conserved quantities
# Claims in claims/conserved/ (physverify/conserved.py), certificates in PhysVerify.Conserved.

CONS_CLAIMS = sorted((ROOT / "claims/conserved").glob("*.json"))
CONS_MOD = "PhysVerify.Conserved"


def _load_cons(stem):
    from physverify.conserved import load_conserved
    return load_conserved(ROOT / f"claims/conserved/{stem}.json")


@pytest.mark.parametrize("path", CONS_CLAIMS, ids=[p.stem for p in CONS_CLAIMS])
def test_conserved_claims(path):
    """True claims are never REFUTED, false ones never VERIFIED, ill-posed ones UNKNOWN; and we
    hit the expected verdict."""
    from physverify.conserved import judge, load_conserved
    from physverify.tools import conserved as P
    c = load_conserved(path)
    r = judge(c, P.propose(c))
    if c.source["true"] is None:
        assert r.verdict == "UNKNOWN", r.detail
    assert r.verdict != ("REFUTED" if c.source["true"] else "VERIFIED")
    assert r.verdict == c.expect, r.detail


def test_verified_statement_gives_conserved_meaning():
    """Every VERIFIED statement has what `conserved_meaning` needs: Q is constant on every
    interval on which a solution's jet stays in D."""
    from physverify.conserved import lean_terms_q, statement
    from physverify.lean_backend import check
    c = _load_cons("kepler-angular-momentum")
    t = lean_terms_q(c)
    r = check(f"({statement('verified', c)}) → ∀ (q : ℕ → ℝ → ℝ) (p : ℕ → ℝ) (a b : ℝ), "
              "(∀ t ∈ Set.Ioo a b, ∀ j < 2, DifferentiableAt ℝ (q j) t) → "
              "(∀ t ∈ Set.Ioo a b, ∀ j < 2, DifferentiableAt ℝ (_root_.deriv (q j)) t) → "
              f"(∀ t ∈ Set.Ioo a b, {t['D']} (trajEnv 2 q p t)) → "
              f"(∀ t ∈ Set.Ioo a b, ∀ k < 2, realEL 2 k {t['L']} q p t = 0) → "
              f"∀ s ∈ Set.Ioo a b, ∀ t ∈ Set.Ioo a b, "
              f"Expr.eval (trajEnv 2 q p s) {t['Q']} = Expr.eval (trajEnv 2 q p t) {t['Q']}",
              "rintro ⟨-, -, hacc, hQ, hform, lams, hlen, -, hcert⟩ q p a b h1 h2 hD hEL\n"
              "exact (conserved_meaning hcert hlen hacc hQ hform q p a b h1 h2 hD hEL).2",
              module=CONS_MOD)
    assert r.ok, r.log[-2000:]


OLD_CONS_DEFS = """
def OldConservedVerified (n : ℕ) (L : Expr) (D : (ℕ → ℝ) → Prop) (Q : Expr) (lams : List Expr) : Prop :=
  (∃ env, D env) ∧ ∀ env, D env → DomainOK n L env ∧ L.physOK env ∧ Q.diffOK env ∧ Q.physOK env ∧
    (dt n Q).eval env = lamSum n L env 0 lams
def OldConservedRefuted (n : ℕ) (L : Expr) (D : (ℕ → ℝ) → Prop) (Q : Expr) : Prop :=
  ∃ env, D env ∧ DomainOK n L env ∧ L.physOK env ∧ Q.diffOK env ∧ Q.physOK env ∧
    ELSystem n L env ∧ (dt n Q).eval env ≠ 0
"""


def test_junk_multiplier_rejected():
    """λ = th_dot + 0/(m - m) is junk everywhere (Lean's x/0 = 0). Noether's identity still
    holds in Lean, and so does the statement without conditions on λ; the judge's statement
    requires physOK of λ on D, so this certificate gives UNKNOWN. (A junk λ cannot make a
    false claim pass: on a solution Σ λ_k · 0 = 0 whatever the λ_k are.)"""
    from physverify.conserved import UNKNOWN, judge, lean_terms_q
    from physverify.expr import parse
    from physverify.lean_backend import check
    from physverify.tools import conserved as P
    c = _load_cons("pendulum-energy")
    junk = parse("th_dot + 0/(m - m)")
    tac = P.verified_tactic(c, [junk])
    assert judge(c, [("verified", tac)]).verdict == UNKNOWN
    # the same proof, minus the λ bullet, proves the statement without conditions on λ
    t = lean_terms_q(c)
    head, rest = tac.split("\n", 1)
    lam, witness = head.split("refine ⟨", 1)[1].split(", rfl, by decide, ", 1)
    lines = rest.splitlines()
    i = next(k for k, l in enumerate(lines) if l.startswith("· simp only [List.mem_cons"))
    body = "\n".join(lines[:i] + lines[i + 2:]).replace(
        "refine ⟨⟨?_, ?_⟩, ?_, ?_, ?_, ?_, ?_⟩", "refine ⟨⟨?_, ?_⟩, ?_, ?_, ?_, ?_⟩")
    r = check(f"OldConservedVerified {t['n']} {t['L']} {t['D']} {t['Q']} {lam}",
              f"refine ⟨{witness}\n{body}", preamble=OLD_CONS_DEFS, module=CONS_MOD)
    assert r.ok, r.log[-2000:]


def test_degenerate_lagrangian_cannot_be_refuted():
    """L = m x_dot^2/2 + lam (x - a): the jet x = a = 1, x_dot = 1 satisfies the EL system and
    has dx/dt = 1, though x = a on every solution. The statement without `Regular` is provable
    there; the judge's statement is false (the Hessian is singular at every jet)."""
    from physverify.conserved import UNKNOWN, judge, lean_terms_q, statement
    from physverify.lean_backend import check
    from physverify.tools import conserved as P
    c = _load_cons("constraint-multiplier-position")
    t = lean_terms_q(c)
    # layout: x = 0, lam = 1, x_dot = 2, lam_dot = 3, x_ddot = 4, lam_ddot = 5, a = 6, m = 7
    pt = "(fun j : ℕ => [(1 : ℝ), 0, 1, 0, 0, 0, 1, 1].getD j 0)"
    unf = "EL, dt, timeDir, Expr.deriv, Expr.dir, Expr.basis, Expr.eval, Fn.eval, Expr.diffOK"
    old = check(f"OldConservedRefuted {t['n']} {t['L']} {t['D']} {t['Q']}",
                f"refine ⟨{pt}, by norm_num [Expr.eval], ⟨?_, ?_⟩, ?_, ?_, ?_, ?_, ?_⟩\n"
                f"· simp [{unf}] <;> norm_num\n"
                f"· intro k hk; interval_cases k <;> simp [{unf}] <;> norm_num\n"
                "· simp [Expr.physOK, Expr.eval] <;> norm_num\n· simp [Expr.diffOK]\n"
                "· simp [Expr.physOK]\n"
                f"· intro k hk; interval_cases k <;> simp [{unf}] <;> norm_num\n"
                f"· simp [{unf}]",
                preamble=OLD_CONS_DEFS, module=CONS_MOD)
    assert old.ok, old.log[-2000:]
    neg = check(f"¬ ({statement('refuted', c)})",
                "rintro ⟨-, -, env, -, -, -, -, -, -, hreg, -⟩\n"
                "apply hreg\n"
                "simp [Regular, Matrix.det_fin_two, Matrix.of_apply, Expr.deriv, Expr.dir, "
                "Expr.basis, Expr.eval]",
                module=CONS_MOD)
    assert neg.ok, neg.log[-2000:]
    assert judge(c, P.propose(c)).verdict == UNKNOWN


def test_conserved_judge_rejects_planner_tricks():
    from physverify.conserved import UNKNOWN, judge
    from physverify.tools import conserved as P
    good, bad = _load_cons("pendulum-energy"), _load_cons("pendulum-energy-wrong-sign")
    # the true claim's certificate does not verify the false one, and vice versa
    (v,) = P.propose(good)
    assert judge(bad, [v]).verdict == UNKNOWN
    assert judge(good, [P.propose(bad)[0], ("verified", "sorry"), ("refuted", "simp_all"),
                        ("verified", "decide")]).verdict == UNKNOWN


# ---------------------------------------------------------------- scheme certificates (lean_cert.py)
# Every exact verdict in scope must come back "proven (Lean)" (or the per-cell label), with the same
# status as without Lean; a wrong multiplier, flux potential or counterexample must fall back.

import time  # noqa: E402
import types  # noqa: E402

from physverify import schemes  # noqa: E402
from physverify.schemes import checks, lean_cert, lean_planner  # noqa: E402

SPECS = [str(p) for _, p in scheme_rows()]
LABELS = (lean_cert.LEAN, lean_cert.LEAN_CELLS)


def _in_scope(r):
    return ((r["check"] in lean_cert.SCOPE and r["status"] in (checks.VERIFIED, checks.REFUTED))
            or (r["check"] in lean_cert.CELL_SCOPE and r["status"] == checks.VERIFIED)
            or (r["check"] in lean_cert.REF_SCOPE and r["status"] == checks.REFUTED))


@pytest.fixture(scope="module")
def certified():
    pairs = [(schemes.load(p), None) for p in SPECS]
    pairs = [(s, schemes.check(s)) for s, _ in pairs]
    before = [[(r["check"], r["status"]) for r in rep["checks"]] for _, rep in pairs]
    t = time.time()
    results = lean_cert.certify(pairs)
    print(f"\nscheme certificates: {len(results)} theorems, one Lean run, {time.time() - t:.0f}s")
    return pairs, before, results


def test_every_exact_verdict_in_scope_is_proven(certified):
    pairs, _, results = certified
    # a check's own caveat may follow the label (the entropy check's "semi-discrete inequality only")
    missing = [(s["name"], r["check"], r.get("lean")) for s, rep in pairs for r in rep["checks"]
               if _in_scope(r) and not r["guarantee"].startswith(LABELS)]
    assert not missing, missing
    assert all(v.ok for v in results.values()), [n for n, v in results.items() if not v.ok]


def test_verdicts_unchanged_and_claims_carry_the_label(certified):
    pairs, before, _ = certified
    assert [[(r["check"], r["status"]) for r in rep["checks"]] for _, rep in pairs] == before
    lean_claims = [v for _, rep in pairs for v in rep["claims"] if v["guarantee"] in LABELS]
    assert {v["verdict"] for v in lean_claims} == {"VERIFIED", "REFUTED"}
    assert any(v["claim"] == "monotone_under_cfl" and v["guarantee"] == lean_cert.LEAN_CELLS for v in lean_claims)


def test_wrong_certificates_fall_back_to_exact_python():
    """A corrupted multiplier, flux potential or counterexample is rejected by Lean; the verdict keeps
    its status and its exact-Python guarantee."""
    def corrupt(fn, old, new):
        def g(*a):
            return fn(*a).replace(old, new, 1)
        return g
    planner = types.SimpleNamespace(**{k: getattr(lean_planner, k) for k in dir(lean_planner) if not k.startswith("__")})
    planner.cell_proof = corrupt(lean_planner.cell_proof, "![(1 : ℝ)]", "![(2 : ℝ)]")        # a Farkas multiplier
    planner.proof = corrupt(lean_planner.proof, "(-lam * ", "(-2 * lam * ")                     # the flux potential
    spec = schemes.load(ROOT / "schemes/advection-upwind.json")
    rep = schemes.check(spec)
    lean_cert.certify([(spec, rep)], planner=planner)
    g = {r["check"]: (r["status"], r["guarantee"]) for r in rep["checks"]}
    assert g["monotonicity"] == (checks.VERIFIED, checks.EXACT)
    assert g["conservation"] == (checks.VERIFIED, checks.EXACT)
    # a counterexample nu at which the offending coefficient is not negative
    planner = types.SimpleNamespace(**vars(planner))
    planner.proof = lean_planner.proof
    down = schemes.load(ROOT / "schemes/broken-advection-downwind.json")
    rep = schemes.check(down)
    pos = next(r for r in rep["checks"] if r["check"] == "positivity")
    pos["witness"]["violating_nu"] = "0"     # c_{i+1}(0) = 0, so this is no counterexample
    lean_cert.certify([(down, rep)], planner=planner)
    assert (pos["status"], pos["guarantee"]) == (checks.REFUTED, checks.EXACT)


# ---------------------------------------------------------------- TVD through Harten's lemma
# `-k harten`: the TVD claim itself, `TVD H` for every lam in the range, proven through
# `tvd_of_incremental` (Harten.harten_tvd_of_form) with the incremental-form certificate's C, D.

HARTEN_SPECS = [ROOT / "schemes/limiters/advection-minmod.json",
                ROOT / "benchmark/outside/specs/harten-q-quadratic-advection.json",
                ROOT / "benchmark/outside/specs/lax-friedrichs-global-advection.json"]


@pytest.fixture(scope="module")
def harten_certified():
    pairs = [(schemes.load(p), None) for p in HARTEN_SPECS]
    pairs = [(s, schemes.check(s)) for s, _ in pairs]
    t = time.time()
    results = lean_cert.certify(pairs)
    print(f"\nHarten TVD replay: {len(results)} theorems, {time.time() - t:.0f}s")
    return pairs, results


def test_harten_tvd_replays_with_the_whole_statement_label(harten_certified):
    pairs, results = harten_certified
    tvd = 0
    for spec, rep in pairs:
        r = next(x for x in rep["checks"] if x["check"] == "tvd_harten")
        assert r["status"] == checks.VERIFIED and r["guarantee"] == lean_cert.LEAN, (spec["name"], r.get("lean"))
        assert r["lean_claims"] == lean_cert.HARTEN_FORM_CLAIMS
        v = {x["claim"]: x for x in rep["claims"]}
        if "tvd_under_cfl" in v:            # the Lax-Friedrichs spec names only the maximum principle
            tvd += 1
            assert v["tvd_under_cfl"]["guarantee"] == lean_cert.LEAN, spec["name"]
            assert v["tvd_under_cfl"]["lean_check"] == "tvd_harten", spec["name"]
        mp = v.get("local_max_principle_under_cfl")
        if mp and mp.get("lean_check") == "tvd_harten":   # only through the cell theorems, never TVD alone
            assert mp["guarantee"] == lean_cert.LEAN_CELLS == r["cells_guarantee"], spec["name"]
    assert tvd == 2


def test_harten_wrong_coefficient_is_rejected():
    """A D larger than the scheme's (2 nu instead of nu in the upwind split) breaks the form identity:
    the TVD theorem is rejected, so the row keeps its status and only the label of its cell theorems
    (minmod also holds on the sign cells), which reach every claim the row decides."""
    def bad(spec, r):
        return lean_planner.harten_proof(spec, r).replace("=> (((1 : ℝ) * lam) * (x2 - x1)", "=> ((2 * ((1 : ℝ) * lam)) * (x2 - x1)", 1)
    planner = types.SimpleNamespace(**{k: getattr(lean_planner, k) for k in dir(lean_planner) if not k.startswith("__")})
    planner.harten_proof = bad
    spec = schemes.load(ROOT / "schemes/limiters/advection-minmod.json")
    rep = schemes.check(spec)
    r = next(x for x in rep["checks"] if x["check"] == "tvd_harten")
    assert bad(spec, r) != lean_planner.harten_proof(spec, r)
    lean_cert.certify([(spec, rep)], planner=planner)
    assert (r["status"], r["guarantee"]) == (checks.VERIFIED, lean_cert.LEAN_CELLS)
    assert "lean_claims" not in r and "TVD through Harten's lemma: not proven" in r["lean"]
    v = next(x for x in rep["claims"] if x["claim"] == "tvd_under_cfl")
    assert v["guarantee"] == lean_cert.LEAN_CELLS


# ---------------------------------------------------------------- TVD for a class of fluxes
# `-k monotone_class`: the class claim of every spec with a VERIFIED tvd_monotone_class, proven through
# `Harten.tvd_monotone_class_meaning` with the check's Farkas multipliers written out (no search).

CLASS_SPECS = [ROOT / "benchmark/classes/monotone-flux-class.json",
               ROOT / "benchmark/outside/posthoc_tvd/monotone-flux-class.json",
               ROOT / "benchmark/outside_v2/posthoc_tvd/monotone-flux-class.json",
               ROOT / "benchmark/outside_v3/specs/three-point-monotone-flux-class.json"]


def _class_spec(*conditions):
    return {"name": "class", "named_claims": ["tvd_monotone_class"],
            "claims": {"tvd_monotone_class": {"conditions": list(conditions)}}}


def test_monotone_class_replays_in_lean():
    """Every dev class spec, and one with strict inequalities and equalities (a strict condition is a strict
    hypothesis of the statement, used through its weak form; an equality row enters with a signed factor)."""
    specs = [schemes.load(p) for p in CLASS_SPECS]
    specs.append(_class_spec("a_lo > 0", "a_hi = L", "b_lo = -L", "b_hi < 0", "lam > 0", "lam*L <= 1/2"))
    pairs = [(s, schemes.check(s)) for s in specs]
    results = lean_cert.certify(pairs)
    assert sorted(results) == [f"s{i}_monotone_class" for i in range(len(specs))]
    for name, res in results.items():
        assert res.ok and res.axioms <= lean_backend.STD_AXIOMS, (name, res.axioms, res.log[-2000:])
    for spec, rep in pairs:
        (r,), (v,) = rep["checks"], rep["claims"]
        assert (r["status"], r["guarantee"], r["lean"]) == (checks.VERIFIED, lean_cert.LEAN, "1 theorems accepted")
        assert (v["verdict"], v["guarantee"], v["lean_check"]) == ("VERIFIED", lean_cert.LEAN, "monotone_class")


@pytest.mark.parametrize("old,new", [("(1 : ℝ) * h5 + ", "(2 : ℝ) * h5 + "),         # a wrong multiplier
                                     (" + (1 : ℝ) * (mul_nonneg h2 h4)", ""),       # a missing row
                                     ("(mul_nonneg h1 h4)", "(mul_nonneg h1 h3)")])  # another row's product
def test_monotone_class_wrong_certificate_is_rejected(old, new):
    """Lean does not repair a certificate: with a multiplier changed, a row dropped or a row swapped the
    theorem is rejected and the verdict keeps its status and its exact-Python guarantee."""
    def bad(spec, r):
        proof = lean_planner.class_proof(spec, r)
        assert old in proof
        return proof.replace(old, new, 1)
    planner = types.SimpleNamespace(**{k: getattr(lean_planner, k) for k in dir(lean_planner) if not k.startswith("__")})
    planner.class_proof = bad
    spec = schemes.load(CLASS_SPECS[0])
    rep = schemes.check(spec)
    results = lean_cert.certify([(spec, rep)], planner=planner)
    assert not results["s0_monotone_class"].ok
    (r,), (v,) = rep["checks"], rep["claims"]
    assert (r["status"], r["guarantee"], r["lean"]) == (checks.VERIFIED, checks.EXACT, "not proven: s0_monotone_class")
    assert v["verdict"] == "VERIFIED" and "lean_check" not in v and not v["guarantee"].startswith("proven (Lean")


# ---------------------------------------------------------------- variational integrators
# Claim files in benchmark/variational/ (physverify/variational.py), certificates in
# PhysVerify.Discrete. Skipped cleanly where there is no Lean toolchain or no Mathlib build.

import shutil  # noqa: E402

from physverify import lean_backend  # noqa: E402

VAR_BENCH = sorted((ROOT / "benchmark/variational").glob("*.json"))
VAR_MOD = "PhysVerify.Discrete"
needs_lean = pytest.mark.skipif(
    shutil.which("lake") is None and not (Path.home() / ".elan/bin/lake").exists()
    or (lean_backend.MODE == "local" and not (lean_backend.LEAN_DIR / ".lake/packages/mathlib").is_dir()),
    reason="no Lean toolchain / Mathlib build")


def _load_var(stem):
    from physverify.variational import load_variational
    return load_variational(ROOT / f"benchmark/variational/{stem}.json")


@pytest.fixture(scope="module")
def var_results():
    from physverify.variational import judge_file, load
    t = time.time()
    out = {p.stem: judge_file(load(p)) for p in VAR_BENCH}
    print(f"\nvariational bench: {sum(map(len, out.values()))} claims, {time.time() - t:.0f}s")
    return out


@needs_lean
@pytest.mark.parametrize("path", VAR_BENCH, ids=[p.stem for p in VAR_BENCH])
def test_variational_bench(var_results, path):
    """True claims are never REFUTED, false ones never VERIFIED, and every claim gets its label
    (variational integrators and explicit update maps)."""
    from physverify.variational import ORDER_KINDS, load
    I = load(path)
    for raw, c, r in zip(I.source["claims"], I.claims, var_results[path.stem]):
        assert r.verdict != ("REFUTED" if raw["true"] else "VERIFIED"), (r.claim, r.detail)
        assert r.verdict == c.expect, (r.claim, r.detail)
        if c.kind not in ORDER_KINDS and r.verdict != "UNKNOWN":
            assert "; axioms: " in r.detail and "sorryAx" not in r.detail


@needs_lean
def test_dmomentum_statement_gives_exact_conservation():
    """Every VERIFIED discrete-momentum statement gives what `dmomentum_meaning` needs: J is
    constant along every discrete trajectory whose triples stay in D."""
    from physverify.expr import to_lean
    from physverify.variational import lean_terms, statement
    I = _load_var("central-quartic-trapezoid")
    c = I.claims[0]
    t, J = lean_terms(I), to_lean(c.quantity, I.index())
    r = lean_backend.check(
        f"({statement('verified', I, c)}) → ∀ (q : ℕ → ℕ → ℝ) (p : ℕ → ℝ) (N : ℕ), "
        f"(∀ k < N, {t['D']} (stepEnv 2 q p k)) → "
        f"(∀ k < N, ∀ i < 2, realDEL 2 i {t['Ld']} q p k = 0) → "
        f"Expr.eval (stepEnv 2 q p N) {J} = Expr.eval (stepEnv 2 q p 0) {J}",
        "rintro ⟨-, -, hacc, hJ, mus, hlen, hcert⟩ q p N hD hDEL\n"
        "exact dmomentum_meaning hcert hlen hacc hJ q p N hD hDEL",
        module=VAR_MOD)
    assert r.ok, r.log[-2000:]


@needs_lean
def test_discrete_corrupted_multiplier_rejected():
    """A wrong μ (the planner's μ_0 plus 1) breaks the identity: Lean rejects, UNKNOWN."""
    from physverify.expr import E, lit
    from physverify.tools import variational as P
    from physverify.variational import UNKNOWN, VERIFIED, del_exprs, judge
    I = _load_var("free-particle-2d")
    c = I.claims[0]
    mus = P.multipliers(I, c, del_exprs(I))
    assert judge(I, c, [("verified", P.mom_verified_tactic(I, mus))]).verdict == VERIFIED
    bad = [E("add", (mus[0], lit(1))), mus[1]]
    assert judge(I, c, [("verified", P.mom_verified_tactic(I, bad))]).verdict == UNKNOWN


@needs_lean
def test_discrete_junk_multiplier_rejected():
    """μ_0 + 1/(m - m) is junk everywhere (Lean's x/0 = 0): the identity still holds in Lean,
    but the statement requires physOK of every μ on D, so the certificate gives UNKNOWN."""
    from physverify.expr import E, parse, to_lean
    from physverify.tools import variational as P
    from physverify.variational import UNKNOWN, del_exprs, judge, lean_terms
    I = _load_var("free-particle-2d")
    c = I.claims[0]
    mus = P.multipliers(I, c, del_exprs(I))
    junk = [E("add", (mus[0], parse("1/(m - m)"))), mus[1]]
    assert judge(I, c, [("verified", P.mom_verified_tactic(I, junk))]).verdict == UNKNOWN
    t, idx = lean_terms(I), I.index()
    J, ms = to_lean(c.quantity, idx), "[" + ", ".join(to_lean(m, idx) for m in junk) + "]"
    intro, facts, _ = P._intro(I)
    r = lean_backend.check(
        f"∀ env, {t['D']} env → (Expr.ren (shift 2) {J}).eval env - Expr.eval env {J} = "
        f"delSum 2 {t['Ld']} env 0 {ms}",
        f"{intro}\nsimp [delSum, {P.UNF}{facts}] <;> {P.IDENT}", module=VAR_MOD)
    assert r.ok, r.log[-2000:]


@needs_lean
@pytest.mark.parametrize("ld_pot, junk", [
    ("1/sqrt(x_0^2 + y_0^2) + 1/sqrt(x_1^2 + y_1^2)", "division by zero at the origin"),
    ("1/sqrt(x_0^2 + y_0^2 - a^2) + 1/sqrt(x_1^2 + y_1^2 - a^2)", "sqrt of a negative number"),
])
def test_junk_discrete_lagrangian_not_verified(ld_pot, junk):
    """Kepler-like L_d whose domain does not exclude the junk region: rotation invariance still
    gives the identity where L_d is defined, but L_d is not physOK on all of D, so no VERIFIED."""
    import json
    from physverify.variational import VERIFIED, judge_file, load_variational
    spec = json.loads((ROOT / "benchmark/variational/kepler-trapezoid.json").read_text())
    spec["symbols"]["a"] = {"dim": "L"}
    spec["discrete_lagrangian"] = (
        f"h*(m/2*(((x_1 - x_0)/h)^2 + ((y_1 - y_0)/h)^2) + GM*m/2*({ld_pot}))")
    spec["domain"] = ["m > 0", "GM > 0", "a > 0"]
    spec["claims"] = spec["claims"][:1]
    (r,) = judge_file(load_variational(spec))
    assert r.verdict != VERIFIED, (junk, r.detail)


@needs_lean
def test_variational_judge_rejects_planner_tricks():
    from physverify.tools import variational as P
    from physverify.variational import UNKNOWN, judge
    I = _load_var("central-quartic-trapezoid")
    good, wrong = I.claims[0], I.claims[1]
    (v,) = P.propose(I, good)
    assert judge(I, wrong, [v]).verdict == UNKNOWN          # the true claim's certificate
    assert judge(I, good, [P.propose(I, wrong)[0], ("verified", "sorry"), ("refuted", "simp_all"),
                           ("verified", "decide")]).verdict == UNKNOWN


# ---------------------------------------------------------------- explicit update maps
# `update_map` files in benchmark/variational/ (judged in test_variational_bench above),
# certificates in PhysVerify.Update.

UPD_MOD = "PhysVerify.Update"


def _load_upd(stem):
    from physverify.variational import load_update
    return load_update(ROOT / f"benchmark/variational/{stem}.json")


@needs_lean
def test_update_statement_gives_exact_conservation():
    """A VERIFIED update_conserves statement gives `update_conserves_meaning`: J is constant
    along every orbit z_{k+1} = Φ(z_k) that stays in D."""
    from physverify.variational import statement, update_terms
    U = _load_upd("central-quartic-verlet")
    c = U.claims[0]
    t = update_terms(U, c)
    r = lean_backend.check(
        f"({statement('verified', U, c)}) → ∀ (z : ℕ → ℕ → ℝ), "
        f"(∀ k, z (k + 1) = updateStep {t['Phi']} (z k)) → ∀ N, (∀ k < N, {t['D']} (z k)) → "
        f"Expr.eval (z N) {t['J']} = Expr.eval (z 0) {t['J']}",
        "rintro ⟨-, -, -, hcert⟩ z hz N hD\nexact update_conserves_meaning hcert z hz N hD",
        module=UPD_MOD)
    assert r.ok, r.log[-2000:]


@needs_lean
def test_update_refuted_statement_gives_an_orbit():
    from physverify.variational import statement, update_terms
    U = _load_upd("central-quartic-explicit-euler")
    c = U.claims[0]
    t = update_terms(U, c)
    r = lean_backend.check(
        f"({statement('refuted', U, c)}) → ∃ z : ℕ → ℕ → ℝ, "
        f"(∀ k, z (k + 1) = updateStep {t['Phi']} (z k)) ∧ {t['D']} (z 0) ∧ "
        f"Expr.eval (z 1) {t['J']} ≠ Expr.eval (z 0) {t['J']}",
        "intro h\nobtain ⟨z, hz, hD, -, hne⟩ := update_refuted_meaning h\nexact ⟨z, hz, hD, hne⟩",
        module=UPD_MOD)
    assert r.ok, r.log[-2000:]


@needs_lean
def test_update_corrupted_claim_refuted_at_a_replayed_point():
    """L with one sign flipped under symplectic Euler: the true claim's certificate does not
    prove it, and the planner's refutation replays in Lean at a rational point."""
    from physverify.expr import parse
    from physverify.tools import variational as P
    from physverify.variational import REFUTED, UNKNOWN, VERIFIED, VClaim, judge, judge_file
    U = _load_upd("central-quartic-symplectic-euler")
    good = U.claims[0]
    bad = VClaim("update_conserves", quantity=parse("x*py + y*px"))
    assert judge(U, good, [("verified", P.update_verified_tactic(U, good))]).verdict == VERIFIED
    assert judge(U, bad, [("verified", P.update_verified_tactic(U, bad))]).verdict == UNKNOWN
    w = P.update_refutation_point(U, bad)
    r = judge(U, bad, [("refuted", P.update_refuted_tactic(U, w))])
    assert r.verdict == REFUTED and "update_refuted_meaning" in r.detail
    U.claims = [bad]
    (r,) = judge_file(U)
    assert r.verdict == REFUTED and r.attempts == ["refuted: ok"]


@needs_lean
def test_update_junk_quantity_not_verified():
    """J = H + 1/(w − w): Lean's x/0 = 0 keeps J(Φ(z)) = J(z) true as an identity, but J is not
    physOK anywhere, so the certificate is rejected (UNKNOWN, never VERIFIED)."""
    from physverify.expr import parse
    from physverify.tools import variational as P
    from physverify.variational import UNKNOWN, VClaim, judge, update_terms
    U = _load_upd("oscillator-implicit-midpoint-map")
    junk = VClaim("update_conserves", quantity=parse("(p^2 + w^2*q^2)/2 + 1/(w - w)"))
    assert judge(U, junk, [("verified", P.update_verified_tactic(U, junk))]).verdict == UNKNOWN
    t = update_terms(U, junk)
    intro, facts, _ = P._intro(U)
    r = lean_backend.check(       # the identity alone does hold in Lean
        f"∀ env, {t['D']} env → Expr.eval (updateStep {t['Phi']} env) {t['J']} = Expr.eval env {t['J']}",
        f"{intro}\nhave hden0 : (4 : ℝ) + env 2 ^ 2 * env 3 ^ 2 ≠ 0 := by positivity\n"
        f"simp [{P.UPD}, Expr.eval, Fn.eval{facts}] <;> {P.IDENT}", module=UPD_MOD)
    assert r.ok, r.log[-2000:]


@needs_lean
def test_update_judge_rejects_planner_tricks():
    from physverify.tools import variational as P
    from physverify.variational import UNKNOWN, judge
    U = _load_upd("oscillator-symplectic-euler-map")
    H, Hmod = U.claims[0], U.claims[1]
    (v,) = P.propose(U, Hmod)
    assert judge(U, H, [v]).verdict == UNKNOWN              # the true claim's certificate
    assert judge(U, Hmod, [P.propose(U, H)[0], ("verified", "sorry"), ("refuted", "simp_all"),
                           ("verified", "decide")]).verdict == UNKNOWN


# ---------------------------------------------------------------- straight-line kernels
# `kernel` files in benchmark/kernels/, certificates in PhysVerify.Kernel: Lean runs the
# assignments (`exec`), so the composition of sub-steps is no longer trusted Python.

KER_MOD = "PhysVerify.Kernel"
KER_BENCH = sorted((ROOT / "benchmark/kernels").glob("*.json"))


def _load_ker(stem):
    from physverify.kernel import load_kernel
    return load_kernel(ROOT / f"benchmark/kernels/{stem}.json")


@pytest.fixture(scope="module")
def ker_results():
    from physverify.variational import judge_file
    t = time.time()
    out = {p.stem: judge_file(_load_ker(p.stem)) for p in KER_BENCH}
    print(f"\nkernel bench: {sum(map(len, out.values()))} claims, {time.time() - t:.0f}s")
    return out


@needs_lean
@pytest.mark.parametrize("path", KER_BENCH, ids=[p.stem for p in KER_BENCH])
def test_kernel_bench(ker_results, path):
    """Every kernel claim gets its expected verdict; the Lean ones through `exec`."""
    from physverify.variational import ORDER_KINDS
    K = _load_ker(path.stem)
    for raw, c, r in zip(K.source["claims"], K.claims, ker_results[path.stem]):
        assert r.verdict != ("REFUTED" if raw["true"] else "VERIFIED"), (r.claim, r.detail)
        assert r.verdict == c.expect, (r.claim, r.detail)
        if c.kind not in ORDER_KINDS:
            assert "kernel_" in r.detail and "; axioms: " in r.detail and "sorryAx" not in r.detail


@needs_lean
def test_kernel_statement_gives_exact_conservation():
    """A VERIFIED kernel statement gives `kernel_conserves_meaning` for orbits of `exec prog`."""
    from physverify.variational import update_terms
    K = _load_ker("central-quartic-verlet")
    c = K.claims[0]
    t, P = update_terms(K, c), K.lean_prog()
    r = lean_backend.check(
        f"({K.lean_statement('verified', c)}) → ∀ (z : ℕ → ℕ → ℝ), "
        f"(∀ k, z (k + 1) = exec {P} (z k)) → ∀ N, (∀ k < N, {t['D']} (z k)) → "
        f"Expr.eval (z N) {t['J']} = Expr.eval (z 0) {t['J']}",
        "rintro ⟨-, -, hcert⟩ z hz N hD\nexact kernel_conserves_meaning hcert z hz N hD",
        module=KER_MOD)
    assert r.ok, r.log[-2000:]


@needs_lean
def test_kernel_refuted_statement_gives_an_orbit():
    from physverify.variational import update_terms
    K = _load_ker("central-quartic-explicit-euler")
    c = K.claims[0]
    t, P = update_terms(K, c), K.lean_prog()
    r = lean_backend.check(
        f"({K.lean_statement('refuted', c)}) → ∃ z : ℕ → ℕ → ℝ, "
        f"(∀ k, z (k + 1) = exec {P} (z k)) ∧ {t['D']} (z 0) ∧ "
        f"Expr.eval (z 1) {t['J']} ≠ Expr.eval (z 0) {t['J']}",
        "intro h\nobtain ⟨z, hz, hD, -, hne⟩ := kernel_refuted_meaning h\nexact ⟨z, hz, hD, hne⟩",
        module=KER_MOD)
    assert r.ok, r.log[-2000:]


@needs_lean
@pytest.mark.parametrize("stem", ["oscillator-symplectic-euler", "central-quartic-explicit-euler"])
def test_exec_equals_the_composed_map(stem):
    """The old trusted step (Python substitution) checked in Lean for two ports: on the state
    coordinates, `exec prog` is `updateStep Φ` for the composed Φ."""
    from physverify.expr import to_lean
    K = _load_ker(stem)
    idx = K.index()
    Phi = "([" + ", ".join(to_lean(e, idx) for e in K.phi) + "] : List Expr)"
    pat = " | ".join(["_"] * K.n + ["j"])           # j = 0, …, n − 1, or j + n (impossible)
    r = lean_backend.check(
        f"∀ env : ℕ → ℝ, ∀ j < {K.n}, exec {K.lean_prog()} env j = updateStep {Phi} env j",
        f"intro env j hj\nrcases j with {pat}\n"
        f"all_goals first | (simp [exec, updateStep, updAux, Function.update_apply, Expr.eval]; done) "
        f"| exact absurd hj (by omega)", module=KER_MOD)
    assert r.ok, r.log[-2000:]


@needs_lean
def test_kernel_order_matters_in_lean():
    """Symplectic Euler and its two assignments swapped are different `exec` maps: Lean proves
    the drift reads the new p in one and the old p in the other."""
    se, adj = _load_ker("oscillator-symplectic-euler"), _load_ker("oscillator-adjoint-symplectic-euler")
    r = lean_backend.check(
        f"∀ env : ℕ → ℝ, exec {se.lean_prog()} env 0 = env 0 + env 2 * (env 1 - env 2 * env 3 ^ (2 : ℤ) * env 0) ∧ "
        f"exec {adj.lean_prog()} env 0 = env 0 + env 2 * env 1",
        "intro env\nsimp [exec, Function.update_apply, Expr.eval]", module=KER_MOD)
    assert r.ok, r.log[-2000:]


@needs_lean
def test_kernel_junk_step_not_verified():
    """A dead temporary t := 1/(w − w) before symplectic Euler: the composed map is unchanged
    and the identity still holds in Lean, but `ExecOK` fails at the first assignment, so the
    certificate is rejected (UNKNOWN, never VERIFIED)."""
    import json
    from physverify.kernel import load_kernel
    from physverify.tools import variational as P
    from physverify.tools.kernel import EXEC, kernel_verified_tactic
    from physverify.variational import UNKNOWN, VERIFIED, judge, update_terms
    spec = json.loads((ROOT / "benchmark/kernels/oscillator-symplectic-euler.json").read_text())
    good = _load_ker("oscillator-symplectic-euler")
    c = good.claims[1]
    assert judge(good, c, [("verified", kernel_verified_tactic(good, c))]).verdict == VERIFIED
    spec["program"] = [{"set": "t", "to": "1/(w - w)"}] + spec["program"]
    K = load_kernel(spec)
    c = K.claims[1]
    assert judge(K, c, [("verified", kernel_verified_tactic(K, c))]).verdict == UNKNOWN
    t = update_terms(K, c)
    intro, facts, _ = P._intro(K)
    r = lean_backend.check(      # the identity alone does hold in Lean
        f"∀ env, {t['D']} env → Expr.eval (exec {K.lean_prog()} env) {t['J']} = Expr.eval env {t['J']}",
        f"{intro}\nsimp [{EXEC}, Expr.eval, Fn.eval{facts}] <;> {P.IDENT}", module=KER_MOD)
    assert r.ok, r.log[-2000:]


@needs_lean
def test_kernel_judge_rejects_planner_tricks():
    from physverify.tools import variational as P
    from physverify.variational import UNKNOWN, judge
    K = _load_ker("oscillator-symplectic-euler")
    H, Hmod = K.claims[0], K.claims[1]
    (v,) = P.propose(K, Hmod)
    assert judge(K, H, [v]).verdict == UNKNOWN              # the true claim's certificate
    assert judge(K, Hmod, [P.propose(K, H)[0], ("verified", "sorry"), ("refuted", "simp_all"),
                           ("verified", "decide")]).verdict == UNKNOWN


# ---------------------------------------------------------------- class theorems (Harten)
HARTEN_MOD = "PhysVerify.Harten"


@needs_lean
def test_harten_builds_and_instances_use_standard_axioms():
    """PhysVerify.Harten builds, and instances over ℚ and ℝ, on grids of 1, 2 and 7 cells, rest
    only on the standard axioms (so no theorem they use has a sorry)."""
    import subprocess
    from lean_local import has_local_mathlib
    if not has_local_mathlib(lean_backend.LEAN_DIR):
        # `needs_lean` lets PHYSVERIFY_LEAN=vm through without a local build, but the `lake build` below is local
        pytest.skip("runs `lake build` on this machine, which has no local Mathlib build "
                    f"(PHYSVERIFY_LEAN={lean_backend.MODE}): build {HARTEN_MOD} where Mathlib is built")
    r = subprocess.run(["lake", "build", HARTEN_MOD], cwd=lean_backend.LEAN_DIR,
                       env=lean_backend._env(), capture_output=True, text=True, timeout=1800)
    assert r.returncode == 0, (r.stdout + r.stderr)[-3000:]
    assert "sorry" not in r.stdout + r.stderr
    items = [
        ("harten_q1", "∀ (u C D : ZMod 1 → ℚ), (∀ j, 0 ≤ C j) → (∀ j, 0 ≤ D j) → "
                      "(∀ j, C j + D j ≤ 1) → TV (hartenStep u C D) ≤ TV u",
         "intro u C D hC hD hCD\nexact harten_tvd u C D hC hD hCD"),
        ("linear_r2", "∀ u : ZMod 2 → ℝ, TV (linStep (1/4 : ℝ) (1/2) (1/4) u) ≤ TV u",
         "intro u\nexact linear_tvd (by norm_num) (by norm_num) (by norm_num) (by norm_num) u"),
        ("upwind_q7", "∀ u : ZMod 7 → ℚ, TV (upwindStep (1 : ℚ) u) ≤ TV u",
         "intro u\nexact upwind_tvd (by norm_num) le_rfl u"),
        ("monotone_r7", "∀ (F : ℝ → ℝ → ℝ) (lam : ℝ), Monotone3 F lam → "
                        "∀ u : ZMod 7 → ℝ, TV (consStep F lam u) ≤ TV u",
         "intro F lam h u\nexact monotone_tvd F lam h u"),
    ]
    out = lean_backend.check_batch(items, preamble="open PhysVerify.Harten", module=HARTEN_MOD,
                                   opens="PhysVerify")
    for name, res in out.items():
        assert res.ok, (name, res.axioms, res.log[-2000:])


BURGERS_O2_MOD = "PhysVerify.BurgersOrder2"


@needs_lean
def test_burgers_o2_builds_and_instances_use_standard_axioms():
    """PhysVerify.BurgersOrder2 (order-2 PyClaw step for Burgers, minmod at ν max|s| ≤ 7/8, MC at ≤ 3/4) builds,
    and instances over ℚ (ZMod 1 to ZMod 4) rest only on the standard axioms. tests/test_burgers_o2_form.py checks that its
    coefficients reproduce the vendored step."""
    import subprocess
    from lean_local import has_local_mathlib
    if not has_local_mathlib(lean_backend.LEAN_DIR):
        pytest.skip("runs `lake build` on this machine, which has no local Mathlib build "
                    f"(PHYSVERIFY_LEAN={lean_backend.MODE}): build {BURGERS_O2_MOD} where Mathlib is built")
    r = subprocess.run(["lake", "build", BURGERS_O2_MOD], cwd=lean_backend.LEAN_DIR,
                       env=lean_backend._env(), capture_output=True, text=True, timeout=1800)
    assert r.returncode == 0, (r.stdout + r.stderr)[-3000:]
    assert "sorry" not in r.stdout + r.stderr
    items = [
        ("burgers_minmod_q4", "∀ (ν : ℚ) (u : ZMod 4 → ℚ), 0 ≤ ν → (∀ j, ν * |bSpeed u j| ≤ 7/8) → "
                              "TV (burgersStep minmod ν u) ≤ TV u",
         "intro ν u h0 h\nexact tvd_burgers_minmod h0 u h"),
        ("burgers_mc_r7", "∀ (ν : ℝ) (u : ZMod 7 → ℝ), 0 ≤ ν → (∀ j, ν * |bSpeed u j| ≤ 3/4) → "
                          "TV (burgersStep mc ν u) ≤ TV u",
         "intro ν u h0 h\nexact tvd_burgers_mc h0 u h"),
        ("burgers_form_q1", "∀ (ν : ℚ) (u : ZMod 1 → ℚ) (i : ZMod 1), "
                            "burgersStep minmod ν u i = hartenStep u (burgersC minmod ν u) (burgersD minmod ν u) i",
         "intro ν u i\nexact burgersStep_form minmod (minmod_class.1 0 le_rfl) ν u i"),
    ]
    out = lean_backend.check_batch(items, preamble="open PhysVerify.Harten PhysVerify.BurgersOrder2",
                                   module=BURGERS_O2_MOD, opens="PhysVerify")
    for name, res in out.items():
        assert res.ok, (name, res.axioms, res.log[-2000:])


SW_HLL_MOD = "PhysVerify.ShallowWaterHLL"
SW_HLL_ITEMS = [
    ("sw_hll_nonneg_q3", "∀ (lam : ℚ) (h hu s1 s2 : ZMod 3 → ℚ) (i : ZMod 3), 0 ≤ lam → (∀ j, 0 < h j) → "
                         "(∀ j, s1 j < s2 j) → (∀ j, s1 j ≤ hu j / h j) → (∀ j, hu (j + 1) / h (j + 1) ≤ s2 j) → "
                         "(∀ j, lam * |s1 j| ≤ 1 ∧ lam * |s2 j| ≤ 1) → "
                         "0 ≤ stepH lam h (hllAmdqH h hu s1 s2) (hllApdqH h hu s1 s2) i",
     "intro lam h hu s1 s2 i hl hh H1 H2 H3 hc\nexact hll_depth_nonneg lam hl h hu s1 s2 hh H1 H2 H3 i (fun j _ => hc j)"),
    ("sw_hll_pos_q1", "∀ (lam : ℚ) (h hu s1 s2 : ZMod 1 → ℚ) (i : ZMod 1), 0 < lam → (∀ j, 0 < h j) → "
                      "(∀ j, s1 j < s2 j) → (∀ j, s1 j < hu j / h j) → (∀ j, hu (j + 1) / h (j + 1) < s2 j) → "
                      "(∀ j, lam * |s1 j| ≤ 1 ∧ lam * |s2 j| ≤ 1) → "
                      "0 < stepH lam h (hllAmdqH h hu s1 s2) (hllApdqH h hu s1 s2) i",
     "intro lam h hu s1 s2 i hl hh H1 H2 H3 hc\nexact hll_depth_pos lam hl h hu s1 s2 hh H1 H2 H3 i (fun j _ => hc j)"),
    ("sw_pyclaw_hll_q4", "∀ (g lam : ℚ) (h hu c r cb : ZMod 4 → ℚ) (i : ZMod 4), 0 < g → 0 < lam → (∀ j, 0 < h j) → "
                         "(∀ j, 0 ≤ c j ∧ c j ^ 2 = g * h j) → (∀ j, 0 ≤ r j ∧ r j ^ 2 = h j) → "
                         "(∀ j, 0 ≤ cb j ∧ cb j ^ 2 = g * (h j + h (j + 1)) / 2) → "
                         "(∀ j, lam * |hllS1 h hu c r cb j| ≤ 1 ∧ lam * |hllS2 h hu c r cb j| ≤ 1) → "
                         "0 < stepH lam h (hllAmdqH h hu (hllS1 h hu c r cb) (hllS2 h hu c r cb)) "
                         "(hllApdqH h hu (hllS1 h hu c r cb) (hllS2 h hu c r cb)) i",
     "intro g lam h hu c r cb i hg hl hh hc hr hcb hcfl\n"
     "exact pyclaw_hll_depth_pos g lam hg hl h hu c r cb hh hc hr hcb hcfl i"),
    ("sw_speed_q2", "∀ (g lam : ℚ) (h hu c r cb : ZMod 2 → ℚ) (j : ZMod 2), 0 < g → 0 ≤ lam → (∀ j, 0 < h j) → "
                    "(∀ j, 0 ≤ c j ∧ c j ^ 2 = g * h j) → (∀ j, 0 ≤ r j ∧ r j ^ 2 = h j) → "
                    "(∀ j, 0 ≤ cb j ∧ cb j ^ 2 = g * (h j + h (j + 1)) / 2) → "
                    "(∀ j, lam * (|hu j / h j| + c j) ≤ 1) → "
                    "lam * |hllS1 h hu c r cb j| ≤ 1 ∧ lam * |hllS2 h hu c r cb j| ≤ 1",
     "intro g lam h hu c r cb j hg hl hh hc hr hcb hs\nexact hll_speed_le_state g lam hg hl h hu c r cb hh hc hr hcb hs j"),
    ("sw_roe_r3", "∃ (h hu r cb : ZMod 4 → ℚ) (lam : ℚ), (∀ j, r j ^ 2 = h j) ∧ "
                  "(∀ j, lam * |roeU r hu j - cb j| ≤ 1 ∧ lam * |roeU r hu j + cb j| ≤ 1) ∧ "
                  "stepH lam h (roeAmdqH h hu r cb) (roeApdqH h hu r cb) 1 < 0",
     "obtain ⟨hr, _, _, hcfl, hstep⟩ := roe_r3_negative_depth\n"
     "exact ⟨_, _, _, _, _, hr, hcfl, by rw [hstep]; norm_num⟩"),
]


@needs_lean
def test_sw_hll_builds_and_instances_use_standard_axioms():
    """PhysVerify.ShallowWaterHLL (depth positivity of PyClaw's order-1 HLL step; Roe witness R3) builds, and
    instances over ℚ (ZMod 1 to ZMod 4) rest only on the standard axioms. tests/test_sw_hll_seam.py checks its
    definitions against the vendored step."""
    import subprocess
    from lean_local import has_local_mathlib
    if not has_local_mathlib(lean_backend.LEAN_DIR):
        pytest.skip("runs `lake build` on this machine, which has no local Mathlib build "
                    f"(PHYSVERIFY_LEAN={lean_backend.MODE}): build {SW_HLL_MOD} where Mathlib is built")
    r = subprocess.run(["lake", "build", SW_HLL_MOD], cwd=lean_backend.LEAN_DIR,
                       env=lean_backend._env(), capture_output=True, text=True, timeout=1800)
    assert r.returncode == 0, (r.stdout + r.stderr)[-3000:]
    assert "sorry" not in r.stdout + r.stderr
    out = lean_backend.check_batch(SW_HLL_ITEMS, preamble="open PhysVerify.ShallowWaterHLL",
                                   module=SW_HLL_MOD, opens="PhysVerify")
    assert set(out) == {name for name, _, _ in SW_HLL_ITEMS}
    for name, res in out.items():
        assert res.ok, (name, res.axioms, res.log[-2000:])


# ---------------------------------------------------------------- update_conserves_order_p
# Lean replay of the exact-Python order verdicts (PhysVerify.UpdateOrder), both forms.

ORD_MOD = "PhysVerify.UpdateOrder"
ORD_BENCH = [p for p in VAR_BENCH + KER_BENCH
             if any(c["claim"] == "update_conserves_order_p" for c in json.loads(p.read_text())["claims"])]


def _ord_id(p):
    return f"{p.parent.name}/{p.stem}"


@needs_lean
@pytest.mark.parametrize("path", ORD_BENCH, ids=[_ord_id(p) for p in ORD_BENCH])
def test_update_order_bench_replays(path):
    """Every decided order claim of the bench keeps its exact verdict and is replayed in Lean
    ("proven (Lean)", the order meaning theorem, standard axioms only)."""
    from physverify.variational import guarantee, judge_file, load
    I = load(path)
    for c, r in zip(I.claims, judge_file(I)):
        if c.kind != "update_conserves_order_p":
            continue
        assert r.verdict == c.expect, (r.claim, r.detail)
        if r.verdict == "UNKNOWN":
            continue
        assert guarantee(c, r) == "proven (Lean)", (r.claim, r.attempts, r.detail)
        assert "order" in r.detail and "; axioms: " in r.detail and "sorryAx" not in r.detail


def _order_claim(path, verdict):
    from physverify.variational import judge_update_order, load
    I = load(ROOT / path)
    return I, next(c for c in I.claims if c.kind == "update_conserves_order_p"
                   and judge_update_order(I, c).verdict == verdict)


@needs_lean
@pytest.mark.parametrize("path", ["benchmark/variational/oscillator-symplectic-euler-map.json",
                                  "benchmark/kernels/oscillator-symplectic-euler.json"])
def test_update_order_wrong_R_rejected(path, monkeypatch):
    """The judge's R in the statement, replaced by R + h^2 (or with p raised by one, so that
    R would have to be the true one divided by h): the planner's proof no longer checks."""
    from physverify import variational as V
    from physverify.tools import variational as P
    from physverify.variational import judge_prefix, statement
    from physverify.derivation import find_witness
    I, c = _order_claim(path, "VERIFIED")
    (kind, proof), = P.propose(I, c)
    pre = judge_prefix(kind, I, c, find_witness(I))
    good = statement(kind, I, c)
    assert lean_backend.check(good, pre + proof, module=ORD_MOD).ok
    hi = I.index()["h"]
    right = V.order_remainder_lean(I, c)
    monkeypatch.setattr(V, "order_remainder_lean",
                        lambda U, cc: f"(.add {right} (.powi (.var {hi}) (2)))")
    if path.startswith("benchmark/kernels"):
        import physverify.kernel as K
        monkeypatch.setattr(K, "order_remainder_lean", V.order_remainder_lean)
    bad = statement(kind, I, c)
    assert bad != good
    assert not lean_backend.check(bad, pre + proof, module=ORD_MOD).ok


@needs_lean
@pytest.mark.parametrize("path", ["benchmark/variational/central-quartic-explicit-euler.json",
                                  "benchmark/kernels/central-quartic-explicit-euler.json"])
def test_update_order_refuted_certificate_replays(path):
    """A REFUTED certificate replays and gives the meaning theorem: at some point, in D for all
    small h > 0, the drift is not O(h^(p+1)). A certificate claiming the lowest power is p + 1
    (k > p), or with a wrong S, is rejected."""
    import re

    from physverify.tools import variational as P
    from physverify.variational import judge, statement, update_terms
    I, c = _order_claim(path, "REFUTED")
    (kind, proof), = P.propose(I, c)
    assert kind == "refuted"
    r = judge(I, c, [(kind, proof)])
    assert r.verdict == "REFUTED" and r.attempts == ["refuted: ok"] and "order_refuted_meaning" in r.detail
    kernel = path.startswith("benchmark/kernels")
    t, hi = update_terms(I, c), I.index()["h"]
    step = f"exec {I.lean_prog()}" if kernel else f"updateStep {t['Phi']}"
    thm = "kernel_order_refuted_meaning" if kernel else "update_order_refuted_meaning"
    out = lean_backend.check(
        f"({statement(kind, I, c)}) → ∃ env : ℕ → ℝ, ¬ ∃ C : ℝ, ∀ᶠ t in nhdsWithin (0 : ℝ) (Set.Ioi 0), "
        f"|Expr.eval ({step} (Function.update env {hi} t)) {t['J']} - "
        f"Expr.eval (Function.update env {hi} t) {t['J']}| ≤ C * t ^ ({c.p} + 1)",
        f"intro h\nobtain ⟨env, -, hne⟩ := {thm} h\nexact ⟨env, hne⟩", module=ORD_MOD)
    assert out.ok, out.log[-2000:]
    m = re.search(r", (\d+), 1, by decide, by decide", proof)
    assert m and int(m.group(1)) <= c.p
    too_high = proof[:m.start()] + f", {c.p + 1}, 1, by decide, by decide" + proof[m.end():]
    assert judge(I, c, [(kind, too_high)]).attempts == ["refuted: failed"]
    wrong_S = proof.replace("(.lit (", "(.lit (1 + ", 1)
    assert wrong_S != proof
    assert judge(I, c, [(kind, wrong_S)]).attempts == ["refuted: failed"]


@needs_lean
def test_update_order_verified_statement_gives_the_per_step_bound():
    """A VERIFIED statement gives `update_order_meaning` (bound with M) and, R being a polynomial,
    `order_drift_compact` (some M on every compact set)."""
    from physverify.variational import order_remainder_lean, statement, update_terms
    I, c = _order_claim("benchmark/variational/central-quartic-explicit-euler.json", "VERIFIED")
    t, R, hi = update_terms(I, c), order_remainder_lean(I, c), I.index()["h"]
    r = lean_backend.check(
        f"({statement('verified', I, c)}) → (∀ (S : Set (ℕ → ℝ)) (M : ℝ), "
        f"(∀ env ∈ S, {t['D']} env → |Expr.eval env {R}| ≤ M) → ∀ env ∈ S, {t['D']} env → "
        f"|Expr.eval (updateStep {t['Phi']} env) {t['J']} - Expr.eval env {t['J']}| ≤ M * |env {hi}| ^ ({c.p} + 1)) ∧ "
        f"∀ K : Set (ℕ → ℝ), IsCompact K → ∃ M, ∀ env ∈ K, {t['D']} env → "
        f"|drift (updateStep {t['Phi']}) {t['J']} env| ≤ M * |env {hi}| ^ ({c.p} + 1)",
        "rintro ⟨-, -, -, hpoly, hcert⟩\n"
        "exact ⟨fun S M hM => update_order_meaning hcert hM, fun K hK => order_drift_compact hcert hpoly hK⟩",
        module=ORD_MOD)
    assert r.ok, r.log[-2000:]


# ---------------------------------------------------------------- check_batch: a proof text that leaves its block

def test_a_proof_text_cannot_change_a_later_statement(monkeypatch, tmp_path):
    """docs/TRUST.md, "Not classified with confidence", first item, tried in Lean. All theorems of a batch share
    one file. A proof text can end its tactic block and go on with commands, and a command can change what a
    later statement of the file means. The file is the one `check_batch` assembles (its sanitizer, its line
    attribution, its reading of the axiom report); it imports only Lean's own library and is compiled by `lean`
    alone, so this needs the toolchain and no Mathlib: `_run` is replaced by a plain `lean FILE`.

    1. As the code stands, every attack text of tests/lean_local.py is refused by the sanitizer, and the later
       statement, false as the judge wrote it, is rejected by Lean.
    2. With the sanitizer as it was before the command words were added (pattern below), Lean decides. The table
       records what it did at the pinned toolchain: with `macro_rules`, `infixl` with a priority, or `variable`
       the false statement was ACCEPTED (the hole); with `namespace`, `def`, `open`, `export` it was rejected, for
       `namespace` only because the axiom report names 'Evil.t2'. This half pins Lean's behaviour: if it fails
       after a toolchain change, read the table again."""
    import re
    import subprocess
    from lean_local import BATCH_ATTACKS, BATCH_PREAMBLE, core_lean
    lean = core_lean()
    if lean is None:
        pytest.skip("no lean binary")

    def run(src, timeout):
        f = tmp_path / "batch.lean"
        f.write_text(src)
        r = subprocess.run([lean, str(f)], capture_output=True, text=True, timeout=600, cwd=tmp_path)
        return r.returncode == 0, r.stdout + r.stderr

    monkeypatch.setattr(lean_backend, "_run", run)
    batch = lambda p1, s2, p2: lean_backend.check_batch([("t1", "True", p1), ("t2", s2, p2)], preamble=BATCH_PREAMBLE,
                                                        module="Init", opens="Nat")
    honest = batch("trivial", "Claim", "trivial")
    assert honest["t1"].ok and not honest["t2"].ok                     # the baseline: True proved, False not
    for name, (p1, s2, p2, _) in BATCH_ATTACKS.items():
        out = batch(p1, s2, p2)
        assert "sanitizer" in out["t1"].log and not out["t2"].ok, name
    before = re.compile(r"\b(sorry|admit|native_decide|axiom|opaque|unsafe|implemented_by|extern|macro|syntax|"
                        r"elab|notation|infix|prefix|postfix|instance|attribute|set_option|import|"
                        r"ofReduceBool|ofNat_eq_toNat|run_tac|run_cmd)\b|#|@\[")
    monkeypatch.setattr(lean_backend, "_DENY", before)
    got = {name: batch(p1, s2, p2)["t2"].ok for name, (p1, s2, p2, _) in BATCH_ATTACKS.items()}
    assert got == {name: accepted for name, (*_, accepted) in BATCH_ATTACKS.items()}, got


# ---------------------------------------------------------------- the cover of the sign cells (tools/sign_cover.py)

def _sign_cover():
    import importlib.util
    spec = importlib.util.spec_from_file_location("sign_cover", ROOT / "tools" / "sign_cover.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


@needs_lean
def test_whole_domain_monotonicity_accepted_and_a_dropped_cell_rejected():
    """The whole-domain theorem of broken-burgers-nonconservative (two cells, |u0| split) is accepted with the generic
    split-tree lemmas in front; with cell 1 left out of the statement (the tree keeps its leaf) it is rejected."""
    from physverify import schemes
    S = _sign_cover()
    spec, r = S._checked(schemes.load(scheme_file("broken-burgers-nonconservative")))
    good = S.whole_obligation(spec, r, "live")
    bad = S.whole_obligation(spec, r, "dropped", drop=1)
    out = lean_backend.check_batch(good + bad, preamble=S.PREAMBLE, module=S.MODULE, opens=S.OPENS, timeout=1200)
    assert all(out[n].ok for n, _, _ in good), [out[n].log[-3000:] for n, _, _ in good if not out[n].ok]
    assert out["dropped_monotonicity_leaf0"].ok and not out["dropped_monotonicity_whole"].ok


@needs_lean
def test_whole_domain_tvd_harten_accepted_and_a_dropped_half_rejected():
    """tvd_harten's cells: the whole-domain theorem and the local maximum principle claim of lax-friedrichs-global (two
    half-cells) are accepted, the claim also at lam = 0 (the spec's closed range; applied there by `live_lmp_at_zero`),
    and rejected with half 0 left out of the statement; on minmod, the theorem of a half-cell
    the check dropped (leaf 0, lower-dimensional) and of a kept one (leaf 1) are accepted (the whole file takes ~47 min
    on 4 CPUs: its record is benchmark/sign_cover/lean_harten_results.json)."""
    from physverify import schemes
    from physverify.schemes import limiters
    S = _sign_cover()
    uid = 'benchmark/outside ["lax-friedrichs-global-advection.json", {}]'
    spec = schemes.exact_numbers(S.unit_specs({uid})[uid])
    good = S.harten_obligation(spec, limiters.tvd_harten(spec), "live")
    bad = S.harten_obligation(spec, limiters.tvd_harten(spec), "dropped", drop=0)
    # the claim covers lam = 0 (tvd_cfl is the closed [0, 1]; the whole-domain theorem needs lam > 0): applied at 0
    claim = S.lmp_statement(spec)
    assert claim.startswith("∀ lam : ℝ, (0 : ℝ) ≤ ") and "0 < lam" not in claim
    good.append(("live_lmp_at_zero", "PhysVerify.Scheme.LocalMaxPrinciple (fun w : Fin 5 → ℝ => (w 2))",
                 "have h := live_local_max_principle 0 (by norm_num) (by norm_num)\n"
                 "simpa only [zero_mul, sub_zero] using h"))
    spec = schemes.exact_numbers(schemes.load(ROOT / "schemes" / "limiters" / "advection-minmod.json"))
    M = S.harten_parts(spec, limiters.tvd_harten(spec))
    assert not M["cells"][0]["kept"] and M["cells"][1]["kept"]
    leaves = [(f"mm_leaf{i}", S.harten_leaf_statement(M, i), S.harten_leaf_proof(M, i)) for i in (0, 1)]
    out = lean_backend.check_batch(good + bad + leaves, preamble=S.PREAMBLE, module=S.MODULE, opens=S.OPENS,
                                   timeout=1800)
    assert all(out[n].ok for n, _, _ in good + leaves), [out[n].log[-3000:] for n, _, _ in good + leaves if not out[n].ok]
    assert out["dropped_tvd_harten_leaf1"].ok and not out["dropped_tvd_harten_whole"].ok


@needs_lean
def test_whole_domain_tvd_harten_dense_route_accepted_and_a_dropped_half_rejected():
    """The dense route (superbee's; its file takes hours, so it rests on its record in lean_harten_results.json), forced
    on lax-friedrichs-global: the generic-point theorem, the whole-domain theorem by continuity and the claim are
    accepted; with kept half 0 left out the generic-point theorem is rejected."""
    from physverify import schemes
    from physverify.schemes import limiters
    S = _sign_cover()
    uid = 'benchmark/outside ["lax-friedrichs-global-advection.json", {}]'
    spec = schemes.exact_numbers(S.unit_specs({uid})[uid])
    good = S.harten_obligation(spec, limiters.tvd_harten(spec), "dl", dense=True)
    bad = S.harten_obligation(spec, limiters.tvd_harten(spec), "dd", drop=0, dense=True)
    assert [n for n, _, _ in good] == ["dl_tvd_harten_leaf0", "dl_tvd_harten_leaf1", "dl_tvd_harten_generic",
                                       "dl_tvd_harten_whole", "dl_local_max_principle"]
    assert good[-1][1] == S.lmp_statement(spec)
    pre = S.PREAMBLE + "\n\n" + good.pre + "\n" + bad.pre.replace(S.DENSE, "")
    out = lean_backend.check_batch(list(good) + list(bad), preamble=pre, module=S.DMODULE, opens=S.OPENS, timeout=1200)
    assert all(out[n].ok for n, _, _ in good), [out[n].log[-3000:] for n, _, _ in good if not out[n].ok]
    assert out["dd_tvd_harten_leaf1"].ok and not out["dd_tvd_harten_generic"].ok


@needs_lean
def test_whole_domain_depth_positivity_accepted_and_a_wider_cfl_rejected():
    """depth_positivity_exact's cells: the whole-domain theorem and the positive-depth claim of shallow-water
    lax-friedrichs (one cell; the per-cell facts used at z_j = lam*sqrt(g h_j)) are accepted, and the same claim with
    the CFL bound 3/2 instead of 9/10 (false: tests/test_sign_cover.py replays an exact counterexample) is rejected.
    Rusanov's 32-cell file took 53 min on 4 CPUs: its record is benchmark/sign_cover/lean_depth_results.json."""
    from fractions import Fraction
    S = _sign_cover()
    uid = "schemes/systems/shallow-water-lax-friedrichs.json"
    spec, r = S._depth_checked(S.unit_specs({uid})[uid])
    good = S.depth_obligation(spec, r, "live")
    bad = S.depth_obligation(spec, r, "wide", cfl=Fraction(3, 2))
    out = lean_backend.check_batch(list(good) + list(bad), preamble=S.PREAMBLE + "\n\n" + good.pre, module=S.MODULE,
                                   opens=S.OPENS, timeout=1200)
    assert all(out[n].ok for n, _, _ in good), [out[n].log[-3000:] for n, _, _ in good if not out[n].ok]
    assert good[-1][0] == "live_positive_depth_all_n"
    assert out["wide_depth_pos"].ok and not out["wide_depth_whole"].ok and not out["wide_positive_depth"].ok
    assert not out["wide_positive_depth_all_n"].ok


# ---------------------------------------------------------------- from a Lagrangian to a program
# `physverify/pipeline.py`: links 1 to 6 of research/lagrangian-to-code/SPEC.md, and the traps. Each trap breaks one
# derived object, or the statement of link 6, and must fail at the link named.

def _chain(**change):
    from dataclasses import replace

    from physverify import pipeline as pl
    d = pl.derive(pl.load(ROOT / "research/lagrangian-to-code/oscillator.json"))
    return pl, replace(d, **change)


def _verdicts(**change):
    pl, d = _chain(**change)
    return [r.verdict for r in pl.run_chain(d)[0][:6]]


@needs_lean
def test_pipeline_links_1_to_6_and_7a_are_proved():
    pl, d = _chain()
    rs, _ = pl.run_chain(d)
    assert [r.verdict for r in rs[:7]] == [pl.VERIFIED] * 7, pl.table(rs)


@needs_lean
def test_pipeline_trap_old_energy_fails_at_link_2():
    """The potential's sign is flipped in L and everything is derived again except the energy."""
    pl, good = _chain()
    flipped = pl.derive(pl.load({**good.spec, "lagrangian": "q_dot^2/2 + w^2*q^2/2"}))
    assert flipped.energy != good.energy
    v = _verdicts(**{**vars(flipped), "energy": good.energy})
    assert v[0] == pl.VERIFIED and v[1] == pl.REFUTED
    assert pl.VERIFIED not in v[3:6]                        # its program divides by 0 at h*w = 2


@needs_lean
def test_pipeline_trap_wrong_equation_of_motion_fails_at_link_1():
    v = _verdicts(eom="w^2*q")
    assert v == ["REFUTED"] + ["VERIFIED"] * 5


@needs_lean
def test_pipeline_trap_do_nothing_fails_at_link_4():
    """A program that does nothing conserves the energy, so link 5 holds and only link 4 catches it."""
    v = _verdicts(program=(("q", "q"),))
    assert v == ["VERIFIED"] * 3 + ["REFUTED", "VERIFIED", "UNKNOWN"]


@needs_lean
def test_pipeline_trap_explicit_euler_fails_at_links_4_and_5():
    v = _verdicts(program=(("qn", "q + h*p"), ("p", "p - h*w^2*q"), ("q", "qn")))
    assert v == ["VERIFIED"] * 3 + ["REFUTED", "REFUTED", "UNKNOWN"]


@needs_lean
def test_pipeline_trap_swapped_assignments_fail_at_link_4():
    """q is overwritten before p reads it."""
    _, good = _chain()
    (_, qn), p, _ = good.program
    v = _verdicts(program=(("q", qn), p))
    assert v == ["VERIFIED"] * 3 + ["REFUTED", "REFUTED", "UNKNOWN"]


@needs_lean
@pytest.mark.parametrize("program", [(("q", "q"),), (("qn", "q + h*p"), ("p", "p - h*w^2*q"), ("q", "qn"))])
def test_pipeline_trap_wrong_program_called_the_pinned_one_fails_in_lean(program, monkeypatch):
    """If Python wrongly said the program is `midpointProg`, Lean would reject that, and link 6 with it."""
    pl, d = _chain(program=program)
    monkeypatch.setattr(pl, "is_pinned", lambda K: True)
    rs, _ = pl.run_chain(d)
    assert rs[5].verdict == pl.UNKNOWN and pl.PIN in rs[5].note
    assert rs[3].verdict != pl.VERIFIED


def _link6_results(preamble=None, **change):
    pl, d = _chain(**change)
    items = [i for i in pl.lean_items(d) if i.link == 6 or i.name == pl.PIN]
    out = lean_backend.check_batch([(i.name, i.statement, i.proof) for i in items], module=pl.MODULES, opens=pl.OPENS,
                                   preamble=preamble or pl.preamble())
    return {i.name: out[i.name].ok for i in items}


@needs_lean
def test_pipeline_trap_bound_zero_is_rejected():
    pl, _ = _chain()
    good = "N * (2 : ℝ) ^ (-47 : ℤ) * J.eval (z 0)"
    assert pl.preamble().count(good) == 1
    assert _link6_results(pl.preamble().replace(good, "N * (0 : ℝ) * J.eval (z 0)")) == {
        pl.PIN: True, "link6_energy": True, "link6": False}


@needs_lean
def test_pipeline_trap_energy_with_the_wrong_factor_breaks_link_6():
    """p^2 + w^2 q^2 is conserved too, but it is not the energy the rounding bound is about."""
    pl, _ = _chain()
    assert _link6_results(hamiltonian="p^2 + w^2*q^2") == {pl.PIN: True, "link6_energy": False, "link6": False}
    assert _verdicts(hamiltonian="p^2 + w^2*q^2") == ["VERIFIED"] * 4 + ["UNKNOWN"] * 2


# The quartic oscillator (`physverify/pipeline_quartic.py`): links 1 to 6, and its traps.

def _quartic(**change):
    from dataclasses import replace

    from physverify import pipeline_quartic as pq
    return pq, replace(pq.derive(pq.load(ROOT / "research/lagrangian-to-code/quartic.json")), **change)


def _quartic_rows(**change):
    pq, d = _quartic(**change)
    return pq.run_chain(d)[0][:6]


@needs_lean
def test_quartic_pipeline_links_1_to_6_and_7a_are_proved():
    from physverify import pipeline as pl
    pq, d = _quartic()
    rs = pq.run_chain(d)[0][:7]
    assert [r.verdict for r in rs] == ["VERIFIED"] * 7, pl.table(rs)


@needs_lean
@pytest.mark.parametrize("program", [(("p", "-p"),), (("q", "q"), ("p", "p"))], ids=["flip", "do-nothing"])
def test_quartic_pipeline_trap_a_step_that_only_keeps_the_energy_fails_at_link_4(program):
    """Both keep H exactly, so a VERIFIED at link 6 would not be false. What stops them is link 4: the bound on rho is
    refuted at a point. Link 6 is UNKNOWN because its theorem is about our program, and no other proof is tried."""
    assert [r.verdict for r in _quartic_rows(program=program)] == ["VERIFIED"] * 3 + ["REFUTED", "UNKNOWN", "UNKNOWN"]


@needs_lean
def test_quartic_pipeline_trap_one_iteration_fails_at_links_4_and_5():
    pq, good = _quartic()
    slope = pq._slope(pq.to_poly(pq.parse(good.spec["lagrangian"]), {}))
    assert good.program == pq.program(slope)
    v = [r.verdict for r in _quartic_rows(program=pq.program(slope, 1))]
    assert v == ["VERIFIED"] * 3 + ["REFUTED", "REFUTED", "UNKNOWN"]


@needs_lean
def test_quartic_pipeline_trap_without_the_defect_term_link_4_is_refuted():
    rs = _quartic_rows(defect="0")
    assert [r.verdict for r in rs] == ["VERIFIED"] * 3 + ["REFUTED", "VERIFIED", "VERIFIED"]


def _quartic_link6(preamble=None, **change):
    """Lean's answers for the theorems of link 6."""
    from physverify import pipeline as pl
    pq, d = _quartic(**change)
    items = [i for i in pq.lean_items(d) if i.name in pq.NEED[6]]
    out = lean_backend.check_batch([(i.name, i.statement, i.proof) for i in items], module=pl.MODULES, opens=pl.OPENS,
                                   preamble=preamble or pq.preamble())
    return {i.name: out[i.name].ok for i in items}


@needs_lean
def test_quartic_pipeline_trap_bound_zero_is_rejected():
    """The same proof does not show a drift of 0. A rejected proof does not show that the statement is false."""
    from physverify import pipeline as pl
    pq, _ = _quartic()
    good = "≤ N * (2 : ℝ) ^ (-47 : ℤ) * J.eval (z 0)"
    assert pq.preamble().count(good) == 1
    assert _quartic_link6(pq.preamble().replace(good, "≤ N * (0 : ℝ) * J.eval (z 0)")) == {
        pl.PIN: True, pq.ENERGY: True, "link5_energy": True, "link6": False}


@needs_lean
def test_quartic_pipeline_trap_wrong_lam_term_in_the_energy_breaks_link_6():
    from physverify import pipeline as pl
    pq, good = _quartic()
    wrong = "(2*p^2 + 2*w^2*q^2 + 2*lam*q^4)/4"
    assert good.hamiltonian == wrong.replace("2*lam", "lam")
    assert _quartic_link6(hamiltonian=wrong) == {pl.PIN: True, pq.ENERGY: False, "link5_energy": False, "link6": False}


@needs_lean
def test_quartic_pipeline_trap_wrong_program_called_the_pinned_one_fails_in_lean(monkeypatch):
    """If Python wrongly said that doing nothing is `quarticProg 18`, Lean would reject that, and link 6 with it."""
    from physverify import pipeline as pl
    pq, d = _quartic(program=(("q", "q"), ("p", "p")))
    monkeypatch.setattr(pq, "is_pinned", lambda K: True)
    seen = []

    def check(items, preamble, **kw):
        seen.append((preamble, [n for n, _, _ in items]))
        return lean_backend.check_batch(items, preamble=preamble, **kw)
    rs, _ = pq.run_chain(d, check=check)
    (text, names), = seen
    loaded = (pq.HERE / "lean/QuarticRounding.lean").read_text() in text
    assert loaded and "link6" in names                      # Lean had the proof of the bound and was asked for link 6
    assert [r.verdict for r in rs[3:6]] == ["UNKNOWN"] * 3 and pl.PIN in rs[5].note


@needs_lean
def test_quartic_pipeline_trap_old_energy_fails_at_link_2():
    """The sign of lam is flipped in L; the equation of motion and the discrete Lagrangian follow, the energy does not."""
    from physverify import pipeline as pl
    pq, good = _quartic()
    flipped = "q_dot^2/2 - w^2*q^2/2 + lam*q^4/4"
    L = pq.parse(flipped)
    eom, _ = pl._motion(pq.to_poly(L, {}), "q")
    v = [r.verdict for r in _quartic_rows(spec={**good.spec, "lagrangian": flipped}, discrete_lagrangian=pl._midpoint(L, "q"),
                                          eom=pl._show(eom, ["w", "lam", "q"]))]
    assert v[:3] == ["VERIFIED", "REFUTED", "VERIFIED"] and "VERIFIED" not in v[3:]
