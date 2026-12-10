"""Fast tests (no Lean)."""
from fractions import Fraction
from pathlib import Path

import pytest

from physverify import units
from physverify.core import Candidate
from physverify.expr import parse, to_str
from physverify.lean_backend import check
from physverify.theory import load_evidence, load_theory
from physverify.tools import algebra, enclosure

ROOT = Path(__file__).resolve().parent.parent
T, D = ROOT / "theories", ROOT / "data"


def test_parse_precedence_and_exponents():
    assert to_str(parse("4*pi^2*a^3/GM")) == "(((4 * (pi)^(2)) * (a)^(3)) / GM)"
    assert parse("x^(1/2)").kind == "rpow" and parse("x^(1/2)").q == Fraction(1, 2)
    assert parse("x^-2.1").q == Fraction(-21, 10)
    assert to_str(parse("-x^2")) == "-((x)^(2))"


def test_dimensions():
    ctx = {"G": units.parse_dim("L^3 M^-1 T^-2"), "m": units.parse_dim("M"), "r": units.parse_dim("L")}
    assert units.dim_of(parse("G*m/r^2"), ctx) == units.parse_dim("L T^-2")
    with pytest.raises(units.DimError):
        units.dim_of(parse("m + r"), ctx)
    with pytest.raises(units.DimError):
        units.dim_of(parse("sin(r)"), ctx)
    assert units.dim_of(parse("sqrt(G*m/r)"), ctx) == units.parse_dim("L T^-1")


def test_sanitizer_blocks_environment_tricks():
    for bad in ["sorry", "native_decide", "set_option maxHeartbeats 0 in simp",
                "#exit", "@[simp] theorem x : True := trivial", "axiom x : False"]:
        r = check("True", bad)
        assert not r.ok and "sanitizer" in r.log


def test_sanitizer_blocks_a_proof_text_that_goes_on_with_commands(monkeypatch):
    """Every attack text of tests/lean_local.py (a proof that ends its block and writes a command: what Lean does
    with them is in tests/test_lean.py) is refused before Lean is called, in `check` and in `check_batch`; the
    honest theorem next to it in the batch is still sent. Tactic texts of the kind our planners write pass."""
    from lean_local import BATCH_ATTACKS
    from physverify import lean_backend as lb
    sent = []
    monkeypatch.setattr(lb, "_run", lambda src, timeout: sent.append(src) or (False, "not run"))
    for name, (proof1, stmt2, proof2, _) in BATCH_ATTACKS.items():
        assert "sanitizer" in lb.check("True", proof1).log, name
        out = lb.check_batch([("t1", "True", proof1), ("t2", stmt2, "trivial")])
        assert not out["t1"].ok and "sanitizer" in out["t1"].log, name
        assert "theorem t1" not in sent[-1] and "theorem t2" in sent[-1], name
    assert len(sent) == len(BATCH_ATTACKS)
    for word in ("macro_rules", "infixl", "infixr", "notation3", "elab_rules", "local", "scoped", "theorem", "lemma",
                 "namespace", "section", "end", "open", "def", "variable", "include", "universe", "export"):
        assert lb._DENY.search(f"trivial\n{word} x"), word
    for honest in ("nlinarith [sq_nonneg (x - y), h.le, mul_pos ha hb]", "intro x hx\npositivity",
                   "simp only [foo_def, defn, Nat.sub_self] at h ⊢", "constructor <;> norm_num",
                   "rw [show (2:ℝ) = 1 + 1 from by norm_num]\nlinear_combination 2 * h1 - h2", "unfold TVD\ndecide",
                   "refine ⟨fun h => ?_, fun h => ?_⟩\nexact h.elim", "field_simp\nring", "ext x\nsimp [endpoint, opening]"):
        assert not lb._DENY.search(honest), honest


def test_interval_planner_finds_no_certificate_for_true_kepler():
    th = load_theory(T / "newton-gravity.json")
    evs = [load_evidence(p) for p in sorted(D.glob("kepler-*.json"))]
    assert len(evs) == 8 and algebra.propose(th, evs) == []


def test_interval_planner_proposes_a_refutation_for_every_planet():
    """Counts proposals only; the refutation itself is checked in Lean
    (tests/test_lean.py::test_false_theories_refuted)."""
    th = load_theory(T / "kepler-wrong-factor.json")
    evs = [load_evidence(p) for p in sorted(D.glob("kepler-*.json"))]
    cands = algebra.propose(th, evs)
    assert len(cands) == 8
    assert {c.args["evidence"] for c in cands} == {e.id for e in evs}
    assert all(c.tool == algebra.NAME and c.kind == "law_vs_evidence" and isinstance(c.proof, str) for c in cands)


def _enclosure_cert():
    th = load_theory(T / "pendulum-linear.json")
    ev = load_evidence(D / "synthetic/pendulum-90deg-SYNTHETIC.json")
    (c,) = enclosure.propose(th, [ev])
    return th, ev, c


def test_enclosure_certificate_replays():
    th, ev, c = _enclosure_cert()
    ok, _ = enclosure.check_certificate({"theory": th, "evidence": ev}, c.proof)
    assert ok


def test_enclosure_checker_rejects_tampered_boxes():
    th, ev, c = _enclosure_cert()
    cert = dict(c.proof)
    # shrink one a-priori box to a point: the Picard inclusion must fail
    b = dict(cert["boxes"][10])
    b["th"] = (b["th"][0], b["th"][0])
    cert["boxes"] = cert["boxes"][:10] + [b] + cert["boxes"][11:]
    ok, why = enclosure.check_certificate({"theory": th, "evidence": ev}, cert)
    assert not ok and "Picard" in why
    # wrong step count / step size
    ok, _ = enclosure.check_certificate({"theory": th, "evidence": ev},
                                        {"h": "1/100", "boxes": c.proof["boxes"]})
    assert not ok


def test_true_pendulum_has_no_enclosure_refutation():
    th = load_theory(T / "pendulum-nonlinear.json")
    ev = load_evidence(D / "synthetic/pendulum-90deg-SYNTHETIC.json")
    # the check was tried, so a candidate is handed over (tests/test_enclosure_undecided.py); it does not refute
    (c,) = enclosure.propose(th, [ev])
    assert enclosure.check_certificate({"theory": th, "evidence": ev}, c.proof) == \
        (False, "enclosure overlaps the observation (no conclusion)")


def test_enclosure_is_sound_on_true_dynamics():
    """Replaying any planner boxes for the TRUE dynamics must enclose the true value."""
    th = load_theory(T / "pendulum-nonlinear.json")
    ev = load_evidence(D / "synthetic/pendulum-90deg-SYNTHETIC.json")
    sys_, P, X0, obs, t_obs = enclosure._setup(th, ev)
    h = t_obs / 200
    boxes = enclosure._search(sys_, X0, P, h, 200, {})
    X = enclosure.replay(sys_, X0, P, h, boxes, {})
    true_theta = -1.40456839931977640201487143378  # mpmath odefun, g = 9.805, L = 1
    assert float(X["th"].a) <= true_theta <= float(X["th"].b)


def test_statistical_family_counts_whole_registry():
    from physverify import registry
    ev = registry.load([D / "sme-photon-kappa-em.json"])[0]   # passing one file must not shrink z
    assert ev.stat["K"] == registry.family_size("registry-2026") == 8
    lo, hi = ev.bounds["kappa_em_XY"]
    v, sg = ev.gauss["kappa_em_XY"]
    assert lo < v - 3 * sg and hi > v + 3 * sg                # z ≈ 3.23 at α = 0.01, K = 8


def test_stricter_alpha_widens_boxes():
    from fractions import Fraction
    from physverify import registry
    a = registry.load([D / "ppn-will2014.json"], Fraction(1, 100))[0].bounds["gamma"]
    b = registry.load([D / "ppn-will2014.json"], Fraction(1, 10000))[0].bounds["gamma"]
    assert b[0] < a[0] and b[1] > a[1]


def test_planner_on_ppn_and_sme():
    from physverify import registry
    from physverify.planner import plan
    ev = registry.load(sorted(D.glob("*.json")))
    expect = {"gr-ppn": 0, "brans-dicke-omega-ge-40000": 0, "photon-lorentz-invariant": 0,
              "brans-dicke-omega-le-1000": 1, "nordstrom-scalar": 1, "photon-anisotropic-1e-16": 1}
    for name, n in expect.items():
        cands = [c for c in plan(load_theory(T / f"{name}.json"), ev) if c.kind == "law_vs_evidence"]
        assert len(cands) == n, name


# ---------------------------------------------------------------- derivation claims

def _claims():
    from physverify.derivation import load_claim
    return [load_claim(p) for p in sorted((ROOT / "claims").glob("*.json"))]


def test_claims_load_and_layout():
    from physverify.derivation import load_claim
    c = load_claim(ROOT / "claims/kepler-polar.json")
    idx = c.index()
    assert [idx[s] for s in ("r", "th", "r_dot", "th_dot", "r_ddot", "th_ddot")] == list(range(6))
    assert idx["GM"] == 6 and idx["m"] == 7          # parameters from 3n, sorted
    assert c.dims["r_ddot"] == units.parse_dim("L T^-2")


def test_claim_dimension_mirror():
    from physverify.derivation import dims_ok, load_claim
    assert dims_ok(load_claim(ROOT / "claims/pendulum-rearranged.json"))[0]     # `= 0` is fine
    assert not dims_ok(load_claim(ROOT / "claims/pendulum-wrong-dimension.json"))[0]


def test_claim_rejects_acceleration_dependent_lagrangian():
    from physverify.derivation import load_claim
    spec = {"name": "x", "coordinates": ["x"], "symbols": {"x": {"dim": "L"}},
            "lagrangian": "x*x_ddot", "eom": [{"lhs": "x_ddot", "rhs": "0"}]}
    with pytest.raises(ValueError):
        load_claim(spec)


def test_planner_routes_true_and_false_claims():
    """Untrusted planner: certificate attempts for true claims, counterexamples for false."""
    from physverify.tools import eulerlagrange
    for c in _claims():
        if c.source["true"] is None:      # ill-posed: whatever it proposes, Lean must reject
            continue
        kinds = {k for k, _ in eulerlagrange.propose(c)}
        assert kinds == ({"verified"} if c.source["true"] else {"refuted"}), c.name


def test_claim_rejects_acceleration_in_domain():
    from physverify.derivation import load_claim
    spec = {"name": "x", "coordinates": ["x"], "symbols": {"x": {"dim": "L"}, "m": {"dim": "M"}},
            "lagrangian": "m/2*x_dot^2", "domain": ["m > 0", "x_ddot > 0"],
            "eom": [{"lhs": "x_ddot", "rhs": "0"}]}
    with pytest.raises(ValueError, match="accelerations"):
        load_claim(spec)
    spec["domain"] = ["m > 0", "x_ddot*m < 1"]
    with pytest.raises(ValueError, match="accelerations"):
        load_claim(spec)


def test_claim_domain_atoms_are_continuous():
    """D must be open, so its atoms are strict inequalities of continuous expressions."""
    from physverify.derivation import load_claim
    base = {"name": "x", "coordinates": ["x"], "symbols": {"x": {"dim": "L"}, "m": {"dim": "M"}},
            "lagrangian": "m/2*x_dot^2", "eom": [{"lhs": "x_ddot", "rhs": "0"}]}
    for atom in ["1/x < 1", "sqrt(m) > 0", "log(m) > 0", "x^(-1) < 1", "x^(1/2) > 0"]:
        with pytest.raises(ValueError, match="continuous"):
            load_claim({**base, "domain": [atom]})
    load_claim({**base, "domain": ["x > 1/2", "x^2 - m*x < 3", "cos(x) != 0"]})


def test_empty_domain_is_unknown_even_with_planner_tactic():
    """`r > 0, r < 0` must not give a vacuous VERIFIED, even if Lean were to accept the tactic."""
    from physverify.derivation import UNKNOWN, find_witness, judge, load_claim
    from physverify.lean_backend import LeanResult
    c = load_claim(ROOT / "claims/pendulum-empty-domain.json")
    assert c.source["true"] is None and c.expect == UNKNOWN
    assert find_witness(c) is None
    calls = []

    def accept_all(s, p, **kw):
        calls.append(s)
        return LeanResult(True, set(), "")
    vacuous = "intro env ⟨_, _, _, h1, h2⟩\nexfalso\nsimp only [Expr.eval] at h1 h2\nlinarith"
    r = judge(c, [("verified", vacuous), ("verified", "sorry")], check=accept_all)
    assert r.verdict == UNKNOWN and calls == []
    # the same claim with a satisfiable domain does get to Lean
    ok = load_claim({**c.source, "domain": ["m > 0", "l > 0", "g > 0", "th < 1/2", "th > -1/2"]})
    w = find_witness(ok)
    assert w is not None and -Fraction(1, 2) < w["th"] < Fraction(1, 2)
    assert judge(ok, [("verified", vacuous)], check=accept_all).verdict == "VERIFIED"


def test_witness_for_every_well_posed_claim():
    from physverify.derivation import find_witness
    for c in _claims():
        if c.source["true"] is not None:
            assert find_witness(c) is not None, c.name


def test_planner_mirror_of_phys_ok():
    from physverify.derivation import load_claim
    from physverify.tools import eulerlagrange
    c = load_claim(ROOT / "claims/root-potential-negative-x.json")
    env = {"x": Fraction(-1), "x_dot": Fraction(1), "x_ddot": Fraction(0), "m": Fraction(1), "k": Fraction(1)}
    assert not eulerlagrange.in_domain(c, env)          # x < 0: x^(1/2) is junk
    assert eulerlagrange.in_domain(c, {**env, "x": Fraction(1, 4)})


def test_planner_mirror_of_phys_ok_division_and_negative_powers():
    """x/0, 0^(-1) and 0^(-1/2) are junk (Lean gives 0); 0^2, 0^3 and 0/2 are not."""
    from physverify.derivation import load_claim
    from physverify.expr import parse
    from physverify.tools import eulerlagrange
    at0 = {"q": Fraction(0)}
    for s in ["-q*(q/q)", "q^(-1)", "q^(-1/2)", "1/(q^2)"]:
        assert not eulerlagrange.phys_ok(parse(s), at0), s
        assert eulerlagrange.phys_ok(parse(s), {"q": Fraction(1, 2)}), s
    for s in ["q^2", "q^3", "q/2"]:
        assert eulerlagrange.phys_ok(parse(s), at0), s
    # the trap claim: l > 0 left out, so D contains l = 0, where g/l is junk
    c = load_claim(ROOT / "claims/pendulum-length-unconstrained.json")
    assert c.source["true"] is None and c.expect == "UNKNOWN"
    env = {"th": Fraction(0), "th_dot": Fraction(0), "th_ddot": Fraction(1), "g": Fraction(1),
           "l": Fraction(0), "m": Fraction(1)}
    assert not eulerlagrange.in_domain(c, env)
    assert eulerlagrange.in_domain(c, {**env, "l": Fraction(-1)})


def test_failed_certificates_give_unknown():
    from physverify.derivation import UNKNOWN, judge
    from physverify.lean_backend import LeanResult
    from physverify.tools import eulerlagrange
    for c in _claims()[:3]:
        r = judge(c, eulerlagrange.propose(c), check=lambda s, p, **kw: LeanResult(False, set(), "no"))
        assert r.verdict == UNKNOWN


def test_judge_statement_is_independent_of_planner():
    from physverify.derivation import load_claim, statement
    c = load_claim(ROOT / "claims/pendulum.json")
    s = statement("verified", c)
    assert s.startswith("dimsOK ") and "NoAccel 1 " in s and "Verified 1 " in s
    assert "Expr.eval env (.lit (0 : ℚ)) < Expr.eval env (.var 5)" in s   # domain m > 0
    # the same atoms in syntactic form, for `DomainForm` (D is open)
    assert "DomainForm 1 " in s and "(.lt (.lit (0 : ℚ)) (.var 5) : Atom)" in s


def test_ill_dimensioned_theory_is_malformed_not_a_physics_verdict():
    """A law that adds a length to a time breaks the contract: the report's verdict is MALFORMED, with the
    contract finding alone, and the CLI exits 3 as it does for a file that does not load."""
    from physverify.__main__ import main
    from physverify.core import MALFORMED
    from physverify.judge import judge, render
    th = load_theory(T / "ill-dimensioned-example.json")
    r = judge(th, [], [])
    assert [f.status for f in r.findings] == [MALFORMED] and "add of L and T" in r.findings[0].claim
    assert r.verdict == MALFORMED
    assert render(r).splitlines()[0] == f"## {th.name}: MALFORMED"
    assert main([str(T / "ill-dimensioned-example.json")]) == 3


def _receipt(name):
    """A judge transcript (theories/receipts/, written by tools/judge_receipt.py on the Lean machine) and its
    sidecar; the transcript is the bytes the sidecar hashed."""
    import hashlib
    import json
    raw = (T / "receipts" / f"{name}.txt").read_bytes()
    side = json.loads((T / "receipts" / f"{name}.json").read_text())
    assert side["transcript"] == f"{name}.txt" and hashlib.sha256(raw).hexdigest() == side["transcript_sha256"]
    return raw.decode(), side


def test_malformed_transcript_is_what_the_cli_prints_now(capsys):
    """The transcript of the ill-dimensioned example recorded after the fix is, byte for byte, what the CLI
    prints now, with the same exit code (MALFORMED needs no Lean). The transcript recorded before the fix, kept
    as a record of the old headline, differs from it in the verdict word and in the exit code only."""
    from physverify.__main__ import main
    after, side = _receipt("ill-dimensioned-example-after-malformed-fix")
    theory, data = side["command"].split()[-2:]
    assert side["command"] == f"python3 -m physverify {theory} {data}"
    code = main([str(ROOT / theory), str(ROOT / data)])
    assert capsys.readouterr().out == after and code == side["exit_code"] == 3
    assert after.splitlines()[0].endswith(": MALFORMED")
    before, old = _receipt("ill-dimensioned-example-before-malformed-fix")
    assert (old["command"], old["exit_code"]) == (side["command"], 0) and old["note"].startswith("BEFORE the MALFORMED fix")
    assert before != after and before == after.replace(": MALFORMED\n", ": NOT_REFUTED\n", 1)
    same = [k for k in side["trees"] if side["trees"][k] == old["trees"][k]]
    assert sorted(same) == ["data/kepler-earth.json", "lean", theory]      # only physverify/ changed between them


def test_transcripts_are_tied_to_history_by_their_trees():
    """The commit a sidecar names may predate a rebase; its git object ids do not change. The code the "after"
    and kepler transcripts ran at (lean/, physverify/, the theory, the data file) is that of one commit on
    HEAD's history, the one that changed the judge's verdict, and the "before" transcript ran at its parent."""
    import subprocess
    git = lambda *a: subprocess.run(["git", *a], cwd=ROOT, capture_output=True, text=True, check=True).stdout.split()

    def at(c, paths):
        try:
            return dict(zip(paths, git("rev-parse", *(f"{c}:{p}" for p in paths))))
        except subprocess.CalledProcessError:       # a commit older than one of the files
            return None
    _, after = _receipt("ill-dimensioned-example-after-malformed-fix")
    _, before = _receipt("ill-dimensioned-example-before-malformed-fix")
    _, kepler = _receipt("kepler-wrong-dimension")
    paths = list(after["trees"])
    fix = [c for c in git("log", "--first-parent", "--format=%H", "HEAD", "--", "physverify/judge.py")
           if at(c, paths) == after["trees"]]
    assert len(fix) == 1
    assert at(fix[0] + "^", paths) == before["trees"]
    assert at(fix[0], list(kepler["trees"])) == kepler["trees"]


ORBIT_PAIR = [("inverse-fourth-force-on-orbit-earth", "theories/inverse-fourth-force.json", 1,
               "## Central force f = K/r^4 (any K > 0): REFUTED"),
              ("newton-gravity-on-orbit-earth", "theories/newton-gravity.json", 0,
               "## Newtonian gravity: NOT_REFUTED")]


def _blob_id(path):
    """The git object id of a file as it is in the working tree (what `git hash-object` prints)."""
    import hashlib
    raw = path.read_bytes()
    return hashlib.sha1(b"blob %d\0" % len(raw) + raw).hexdigest()


@pytest.mark.parametrize("name,theory,code,verdict", ORBIT_PAIR)
def test_orbit_pair_receipt_says_what_the_pair_claims(name, theory, code, verdict):
    """Two theories of gravity on one orbit file: the transcript of the 1/r⁴ force has the judge's REFUTED
    headline and exit code 1, that of Newtonian gravity NOT_REFUTED and 0. The sidecar's object ids for the
    theory file and the data file are those of the files as they are here, so an edit of either fails this
    test until the receipt is made again."""
    txt, side = _receipt(name)
    assert side["command"] == f"python3 -m physverify {theory} data/orbit-earth.json"
    assert side["exit_code"] == code and txt.splitlines()[0] == verdict
    assert list(side["trees"]) == ["lean", "physverify", theory, "data/orbit-earth.json"]
    for path in (theory, "data/orbit-earth.json"):
        assert side["trees"][path] == _blob_id(ROOT / path), f"{path} changed since the receipt {name} was made"
    assert side["host"] == "lean-build" and "note" not in side


def test_orbit_pair_receipts_are_one_data_file_at_one_commit():
    """The two receipts are comparable: the same data file (by name and by object id), the same commit, the
    same lean/ and physverify/ trees, the same Lean, Mathlib and Python packages. The refuted one has one
    finding, proven in Lean from the orbit's bounds; the other has none."""
    (_, refuted), (_, kept) = (_receipt(name) for name, *_ in ORBIT_PAIR)
    assert refuted["command"].split()[-1] == kept["command"].split()[-1] == "data/orbit-earth.json"
    same = ("commit", "lean_toolchain", "mathlib_rev", "lean_version", "python", "packages", "host")
    assert [refuted[k] for k in same] == [kept[k] for k in same]
    assert sorted(k for k in refuted["trees"] if refuted["trees"][k] == kept["trees"].get(k)) == \
        ["data/orbit-earth.json", "lean", "physverify"]
    txt, _ = _receipt(ORBIT_PAIR[0][0])
    heads = [ln for ln in txt.splitlines() if ln.startswith("- ")]
    assert len(heads) == 1 and heads[0].startswith("- [REFUTED] (orbit, proven) force law f(r) = (K / (r)^(4)) "
                                                   "admits no orbit with perihelion in ")
    assert "    Lean kernel accepted; axioms: Classical.choice, Quot.sound, propext." in txt
    assert _receipt(ORBIT_PAIR[1][0])[0].splitlines()[1:] == ["- no tool found a refutation"]


def test_orbit_pair_transcripts_against_the_judge_now(capsys, monkeypatch):
    """What can be compared without Lean. Newtonian gravity on the orbit file: the transcript is, byte for
    byte, what the CLI prints now, with the recorded exit code (no obligation reaches Lean). The 1/r⁴ force:
    the transcript's finding has the tool, claim and assumptions of the obligation the judge builds now; that
    Lean accepts it (the REFUTED status and the headline) is what the receipt records."""
    from physverify import judge as J, registry
    from physverify.__main__ import main
    from physverify.planner import plan
    txt, side = _receipt(ORBIT_PAIR[1][0])
    theory, data = side["command"].split()[-2:]

    def no_lean(*a, **k):
        raise AssertionError("Newtonian gravity on the orbit file sent an obligation to Lean")
    monkeypatch.setattr(J.lean_backend, "check", no_lean)
    code = main([str(ROOT / theory), str(ROOT / data)])
    assert capsys.readouterr().out == txt and code == side["exit_code"]
    txt, side = _receipt(ORBIT_PAIR[0][0])
    theory, data = side["command"].split()[-2:]
    monkeypatch.setattr(J.lean_backend, "check", lambda s, p: J.lean_backend.LeanResult(False, set(), "no Lean here"))
    th, ev = load_theory(ROOT / theory), registry.load([str(ROOT / data)], registry.DEFAULT_ALPHA)
    (f,) = J.judge(th, ev, plan(th, ev)).findings
    lines = txt.splitlines()
    assert lines[0].startswith(f"## {th.name}: ") and lines[1] == f"- [REFUTED] ({f.tool}, proven) {f.claim}"
    assert [ln[len("    assumes: "):] for ln in lines if ln.startswith("    assumes: ")] == list(f.assumptions)


def test_kepler_transcript_lists_the_obligations_the_judge_builds(monkeypatch):
    """What can be compared without Lean: the findings of the kepler-wrong-dimension transcript carry the tool,
    guarantee, claim and assumptions of the obligations the judge builds now, in its order. That Lean accepts
    them (the REFUTED statuses and the verdict line) is compared in tests/test_lean.py."""
    from physverify import judge as J, registry
    from physverify.planner import plan
    txt, side = _receipt("kepler-wrong-dimension")
    theory, data = side["command"].split()[-2:]
    monkeypatch.setattr(J.lean_backend, "check", lambda s, p: J.lean_backend.LeanResult(False, set(), "no Lean here"))
    th, ev = load_theory(ROOT / theory), registry.load([str(ROOT / data)], registry.DEFAULT_ALPHA)
    r = J.judge(th, ev, plan(th, ev))
    lines = txt.splitlines()
    heads = [ln for ln in lines if ln.startswith("- [")]
    assert len(heads) == 2 and heads == [f"- [REFUTED] ({f.tool}, {f.guarantee}) {f.claim}" for f in r.findings]
    assert [ln[len("    assumes: "):] for ln in lines if ln.startswith("    assumes: ")] == \
        [a for f in r.findings for a in f.assumptions]
    assert lines[0].startswith(f"## {th.name}: ")


KEPLER_ILL = {"name": "Kepler's third law with a time added to a length", "framework": "newtonian-mechanics",
              "symbols": {"T": {"dim": "T"}, "a": {"dim": "L"}},
              "laws": [{"name": "kepler3", "lhs": "T^2", "rhs": "a + T"}]}


def _kepler_ill(tmp_path, **changes):
    import json
    path = tmp_path / "kepler-ill.json"
    path.write_text(json.dumps({**KEPLER_ILL, **changes}))
    return path


def _raise(*a, **k):
    raise AssertionError("an ill-dimensioned theory reached a later phase of the judge")


def test_ill_dimensioned_theory_gets_no_obligations(tmp_path):
    """The run that showed the defect: T^2 = a + T against the Earth data. The law can be evaluated in the box
    (metres + seconds, a number that depends on the data file's units), so the algebra tool proposes a
    candidate and the judge used to build and check its obligation. Now the only finding is the contract one."""
    from physverify import registry
    from physverify.core import MALFORMED
    from physverify.judge import judge
    th = load_theory(_kepler_ill(tmp_path))
    ev = registry.load([str(D / "kepler-earth.json")], registry.DEFAULT_ALPHA)
    cand = Candidate("algebra", "law_vs_evidence", {"law": "kepler3", "evidence": "kepler-earth"}, "decide")
    r = judge(th, ev, [cand])
    assert [(f.tool, f.status) for f in r.findings] == [("contract", MALFORMED)]
    assert r.verdict == MALFORMED and r.not_evaluated == 1


def test_malformed_short_circuits_the_judge(monkeypatch):
    """A type error stops the judge as it stops a compiler: for an ill-dimensioned theory no obligation is
    built and no checker is called, whatever candidates are passed; the report says how many were left."""
    from physverify import judge as J
    from physverify.core import MALFORMED
    from physverify.tools import enclosure as E
    th = load_theory(T / "ill-dimensioned-example.json")
    monkeypatch.setattr(J.obligations, "build", _raise)
    monkeypatch.setattr(J.lean_backend, "check", _raise)
    monkeypatch.setattr(E, "check_certificate", _raise)
    monkeypatch.setattr(J, "_verify", _raise)
    r = J.judge(th, [], [Candidate("dimension", "dim_mismatch", {"law": "position"}, "decide")])
    assert [f.status for f in r.findings] == [MALFORMED] and r.verdict == MALFORMED
    assert r.not_evaluated == 1
    assert J.render(r).splitlines() == [
        f"## {th.name}: MALFORMED",
        "- [MALFORMED] (contract) law position: add of L and T in ((v * t) + t)",
        "- 1 candidate(s) not evaluated: the theory is ill-dimensioned"]
    assert J.render(J.judge(th, [], [])).splitlines()[1:] == J.render(r).splitlines()[1:2]    # none passed: no line


def test_every_ill_dimensioned_law_is_reported(tmp_path):
    from physverify.core import MALFORMED
    from physverify.judge import judge
    laws = KEPLER_ILL["laws"] + [{"name": "second", "lhs": "a", "rhs": "T + a^2"}]
    r = judge(load_theory(_kepler_ill(tmp_path, laws=laws)), [], [])
    assert [(f.status, f.claim.split(":")[0]) for f in r.findings] == [(MALFORMED, "law kepler3"), (MALFORMED, "law second")]
    assert r.verdict == MALFORMED and r.not_evaluated == 0


def test_planner_proposes_nothing_for_an_ill_dimensioned_theory(tmp_path, monkeypatch):
    """The proposing tools evaluate the laws numerically; for an ill-dimensioned theory none of them runs."""
    from physverify import planner, registry
    th = load_theory(_kepler_ill(tmp_path))
    ev = registry.load([str(D / "kepler-earth.json")], registry.DEFAULT_ALPHA)
    assert algebra.propose(th, ev)              # the tool alone would propose: the number can be computed
    called = []                                 # (the planner swallows a tool's exception, so record the calls)
    for tool in planner.REGISTRY:
        monkeypatch.setattr(tool, "propose", lambda *a, _n=tool.NAME: called.append(_n) or [])
    assert planner.plan(th, ev) == [] and called == []
    assert planner.plan(load_theory(T / "kepler-wrong-dimension.json"), ev) == [] and len(called) == len(planner.REGISTRY)


def test_well_typed_theory_is_judged_as_before(monkeypatch):
    """The short-circuit touches ill-dimensioned theories only: a well-typed one has every candidate
    evaluated, `not_evaluated` 0 and no extra line."""
    from physverify import judge as J, registry
    from physverify.core import UNKNOWN
    from physverify.planner import plan
    monkeypatch.setattr(J.lean_backend, "check", lambda s, p: J.lean_backend.LeanResult(False, set(), "no Lean here"))
    th = load_theory(T / "kepler-wrong-dimension.json")
    ev = registry.load([str(D / "kepler-earth.json")], registry.DEFAULT_ALPHA)
    cands = plan(th, ev)
    r = J.judge(th, ev, cands)
    assert len(cands) == 2 and [f.status for f in r.findings] == [UNKNOWN, UNKNOWN]
    assert r.not_evaluated == 0 and "not evaluated" not in J.render(r)


def _judge_recording_builds(monkeypatch, th):
    """Judge `th` on the dimension tool's own candidates with Lean stubbed out; return (candidates, built)."""
    from physverify import judge as J
    from physverify.tools import dimension
    monkeypatch.setattr(J.lean_backend, "check", lambda s, p: J.lean_backend.LeanResult(False, set(), "no Lean here"))
    real, built = J.obligations.build, []
    monkeypatch.setattr(J.obligations, "build", lambda kind, args, *a: built.append((kind, args, real(kind, args, *a))) or built[-1][2])
    cands = dimension.propose(th)
    J.judge(th, [], cands)
    return cands, built


def test_dim_mismatch_well_dimensioned_sides_build_the_obligation(monkeypatch):
    """The README's dim_mismatch row, one side of the boundary: both sides of a law well-dimensioned but of
    different dimensions -> a dim_mismatch candidate, and the judge builds its Lean obligation."""
    cands, built = _judge_recording_builds(monkeypatch, load_theory(T / "kepler-wrong-dimension.json"))
    assert [c.kind for c in cands] == ["dim_mismatch"]
    assert [(k, a) for k, a, _ in built] == [("dim_mismatch", cands[0].args)]
    assert built[0][2].statement and not built[0][2].skip


def test_dim_mismatch_type_error_inside_a_side_is_malformed_first(monkeypatch):
    """The other side of the boundary: a type error inside one side (length + time) yields no dim_mismatch
    candidate, and the judge returns MALFORMED without building any obligation."""
    from physverify.core import MALFORMED
    from physverify.tools import dimension
    th = load_theory(T / "ill-dimensioned-example.json")
    assert dimension.well_typed_errors(th)
    cands, built = _judge_recording_builds(monkeypatch, th)
    assert cands == [] and built == []
    from physverify import judge as J
    forced = [Candidate("dimension", "dim_mismatch", {"law": "position"}, "decide")]
    assert J.judge(th, [], forced).verdict == MALFORMED and built == []


def test_cli_on_an_ill_dimensioned_theory_prints_the_contract_finding_only(tmp_path, capsys, monkeypatch):
    from physverify import judge as J
    from physverify.__main__ import main
    monkeypatch.setattr(J.obligations, "build", _raise)
    code = main([str(_kepler_ill(tmp_path)), str(D / "kepler-earth.json")])
    out = capsys.readouterr().out
    assert code == 3 and out.splitlines() == [
        f"## {KEPLER_ILL['name']}: MALFORMED",
        "- [MALFORMED] (contract) law kepler3: add of L and T in (a + T)"]
    assert "algebra" not in out


def test_local_lake_build_is_skipped_without_a_local_mathlib(tmp_path):
    """The condition tests/test_lean.py uses before a local `lake build` (the Harten module test), so that
    selecting that test with PHYSVERIFY_LEAN=vm cannot start a Mathlib compile on a machine without a build:
    it does not look at the mode, only at lean/.lake/packages/mathlib being there."""
    from lean_local import has_local_mathlib
    assert not has_local_mathlib(tmp_path)
    (tmp_path / ".lake/packages/mathlib").mkdir(parents=True)
    assert has_local_mathlib(tmp_path)
    # the test that builds locally asks before it calls lake (read, not run: it is a Lean test)
    src = (ROOT / "tests" / "test_lean.py").read_text()
    body = src[src.index("def test_harten_builds_and_instances_use_standard_axioms"):]
    assert 0 < body.index("if not has_local_mathlib(lean_backend.LEAN_DIR):") < body.index("pytest.skip(") < body.index('"lake", "build"')


def test_render_prints_a_guarantee_only_for_a_certificate_that_checked():
    """`[UNKNOWN] (dimension, proven)` put UNKNOWN and "proven" on one line. The bare guarantee is printed for
    REFUTED and EXCLUDED findings only; for any other status it is the guarantee that was sought."""
    from physverify.core import EXCLUDED, OUT_OF_REGIME, PROVEN, REFUTED, STATISTICAL, UNKNOWN, Finding
    from physverify.judge import Report, render
    line = lambda f: render(Report("t", "x", [f])).splitlines()[1]
    unknown = line(Finding("dimension", UNKNOWN, "c", PROVEN, detail="certificate did not check"))
    assert unknown == "- [UNKNOWN] (dimension; guarantee sought: proven) c" and ", proven)" not in unknown
    assert line(Finding("dimension", REFUTED, "c", PROVEN)) == "- [REFUTED] (dimension, proven) c"
    assert line(Finding("ppn", EXCLUDED, "c", STATISTICAL)) == "- [EXCLUDED] (ppn, statistical) c"
    assert line(Finding("enclosure", OUT_OF_REGIME, "c")) == "- [OUT_OF_REGIME] (enclosure) c"      # no guarantee: as before
