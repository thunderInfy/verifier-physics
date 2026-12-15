"""Pure-Python tests of the harness: parser, split and alignment, witness search, stager refusal.

Run: uv run pytest -q research/next-paper/fresh-writer/harness/   (not part of tests/: no Lean is run here)
"""

from __future__ import annotations

import json
import re
import sys
from fractions import Fraction
from pathlib import Path

import pytest

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import leanterm as T  # noqa: E402
import stage_writer as SW  # noqa: E402
import structure as S  # noqa: E402
import witness as W  # noqa: E402

ARM = HERE.parents[1] / "g1enc-referee" / "arm-10ii"
UPWIND = ("∀ lam : ℝ, 0 < lam → (0 : ℝ) ≤ ((1 : ℝ) * lam) → ((1 : ℝ) * lam) ≤ (1 : ℝ) → PhysVerify.Scheme.NonnegComb "
          "(fun w : Fin 5 → ℝ => ((w 2) - (lam * (((1 : ℝ) * (w 2)) - ((1 : ℝ) * (w 1))))))")
UPWIND_REF = UPWIND.replace("0 < lam → ", "")


def bundle_statements() -> list[str]:
    out = []
    for f in sorted((ARM / "bundles" / "b10f" / "statements").glob("*.lean")):
        part = f.read_text().split("-- 1. The statement.")[1].split("-- 2.")[0]
        out += re.findall(r"def \w+ : Prop :=\n  (.*)\n", part)
    return out


# ---------------------------------------------------------------- parser

def test_every_arm_statement_parses_and_round_trips():
    stms = bundle_statements()
    assert len(stms) >= 29
    for s in stms:
        t = T.parse(s)
        assert T.parse(T.pr(t)) == t


@pytest.mark.parametrize("text, printed", [
    ("-x^2", "(-(x ^ 2))"),
    ("-a * b", "((-a) * b)"),
    ("a - b - c", "((a - b) - c)"),
    ("a → b → c", "(a → (b → c))"),
    ("a ∧ b → c", "((a ∧ b) → c)"),
    ("f a b + g c", "((f a b) + (g c))"),
    ("x⁻¹ ^ 2", "((x⁻¹) ^ 2)"),
    ("∀ lam > 0, P lam", "(∀ lam, ((lam > 0) → (P lam)))"),
    ("∀ x ∈ Set.Icc (0:ℝ) 1, P x", "(∀ x, ((x ∈ (Set.Icc (0 : ℝ) 1)) → (P x)))"),
    ("NonnegComb fun w => w 2", "(NonnegComb (fun w => (w 2)))"),
    ("λ x ↦ x", "(fun x => x)"),
])
def test_precedence_and_sugar(text, printed):
    assert T.pr(T.parse(text)) == printed


def test_parse_errors():
    for bad in ("∀ lam : ℝ,", "(a + b", "a ++ b", "x ?? y"):
        with pytest.raises(T.ParseError):
            T.parse(bad)


def test_exact_evaluation_with_lean_junk_values():
    w = lambda i: [Fraction(0), Fraction(1), Fraction(2), Fraction(5), Fraction(9)][int(i)]
    assert T.ev(T.parse("(w 3) / ((2 : ℝ) * lam)"), {"w": w, "lam": Fraction(0)}) == 0
    assert T.ev(T.parse("Real.sqrt (((w 3) - (w 1)) ^ (2 : ℕ))"), {"w": w}) == 4
    assert T.ev(T.parse("Real.sqrt (-1)"), {}) == 0
    with pytest.raises(T.Undecidable):
        T.ev(T.parse("Real.sqrt 2"), {})
    assert T.ev(T.parse("lam ∈ Set.Icc (0:ℝ) 1"), {"lam": Fraction(1)}) is True
    assert T.ev(T.parse("lam ∈ Set.Ioo (0:ℝ) 1"), {"lam": Fraction(1)}) is False


def test_beta_and_relation_normalization():
    t = T.normalize(T.parse("∀ q : Fin 1 → ℝ, (fun q : Fin 1 → ℝ => True) q → q 0 > 1"))
    assert T.pr(t) == "(∀ (q : ((Fin 1) → ℝ)), (True → (1 < (q 0))))"


# ---------------------------------------------------------------- split and align

def test_split_store_and_reference():
    s, r = S.split(UPWIND), S.split(UPWIND_REF)
    assert s.names == r.names == ["lam"] and not s.neg
    assert len(s.hyps) == 3 and len(r.hyps) == 2
    assert T.head(s.body) == "NonnegComb" and s.body == r.body


@pytest.mark.parametrize("text", [
    "∀ (lam : ℝ) (h : 0 < lam), 0 ≤ lam → lam ≤ 1 → NonnegComb (fun w : Fin 5 → ℝ => w 2)",
    "∀ lam > 0, 0 ≤ lam ∧ lam ≤ 1 → NonnegComb (fun w : Fin 5 → ℝ => w 2)",
    "∀ lam : ℝ, 0 < lam → lam ∈ Set.Icc (0:ℝ) 1 → NonnegComb (fun w : Fin 5 → ℝ => w 2)",
])
def test_split_variants(text):
    sp = S.split(text)
    assert sp.names == ["lam"]
    assert ("bin", "<", ("num", "0"), ("id", "lam")) in sp.hyps
    assert T.head(sp.body) == "NonnegComb"


def test_split_state_binder_ends_the_domain():
    sp = S.split("∀ (lam : ℝ), 0 < lam → ∀ q : Fin 1 → ℝ, (fun q : Fin 1 → ℝ => True) q → q 0 = q 0")
    assert sp.names == ["lam"] and len(sp.hyps) == 1 and sp.body[0] == "bind"


def test_structure_differs():
    r = S.split(UPWIND_REF)
    with pytest.raises(S.StructureError):
        S.rename_params(S.split("∀ lam g : ℝ, NonnegComb (fun w : Fin 5 → ℝ => w 2)"), r)
    with pytest.raises(S.StructureError):
        S.rename_params(S.split("¬ (" + UPWIND_REF + ")"), r)
    f = S.rename_params(S.split("∀ nu : ℝ, 0 ≤ nu → TVD (fun w : Fin 5 → ℝ => w 2)"), r)
    with pytest.raises(S.StructureError):
        S.align(f.body, r.body)


def test_align_pairs_leaves_and_renames():
    r = S.split(UPWIND_REF)
    f = S.rename_params(S.split("∀ nu : ℝ, 0 ≤ nu → nu ≤ 1 → NonnegComb (fun v : Fin 5 → ℝ => (1 - nu) * v 2 + nu * v 1)"), r)
    leaves = S.align(f.body, r.body)
    assert len(leaves) == 1
    lf, lr, scope = leaves[0]
    assert "nu" not in T.free(lf) and "lam" in T.free(lf) and [n for n, _ in scope] == ["w"]
    assert S.align(r.body, r.body) == []


# ---------------------------------------------------------------- witnesses

def test_domain_witness_store_vs_reference():
    s, r = S.split(UPWIND), S.split(UPWIND_REF)
    got = W.domain_witnesses(r.names, s.hyps, r.hyps)
    assert got == {"ref_only": {"lam": Fraction(0)}}
    lf = S.split("∀ lam : ℝ, 0 < lam → (-1 : ℝ) ≤ lam → lam ≤ (1 : ℝ) → P lam")
    lr = S.split("∀ lam : ℝ, (-1 : ℝ) ≤ lam → lam ≤ (1 : ℝ) → P lam")
    p = W.domain_witnesses(lr.names, lf.hyps, lr.hyps)["ref_only"]["lam"]
    assert -1 <= p <= 0
    assert W.domain_witnesses(lr.names, lr.hyps, lr.hyps) == {}


def test_candidates_hold_the_endpoints_and_just_outside():
    r = S.split("∀ lam : ℝ, (0 : ℝ) ≤ ((3 : ℝ) / 2 * lam) → ((3 : ℝ) / 2 * lam) ≤ (1 : ℝ) → P lam")
    vals = {p["lam"] for p in W.candidates(r.names, r.hyps)}
    assert {Fraction(0), Fraction(2, 3), Fraction(2, 3) + Fraction(1, 100), Fraction(-1, 100)} <= vals


def test_body_deciders():
    good = S.split(UPWIND_REF).body
    assert W.decide(good, {"lam": Fraction(1, 2)})[0] is True
    v, proof = W.decide(good, {"lam": Fraction(3, 2)})
    assert v is False and "not_nonnegComb" in proof
    tvd = T.normalize(T.parse("TVD (fun w : Fin 5 → ℝ => w 2 - lam * (w 3 - w 2))"))
    v, proof = W.decide(tvd, {"lam": Fraction(1)})
    assert v is False and proof.startswith("intro h")
    ident = T.normalize(T.parse("∀ q : Fin 1 → ℝ, True → (q 0 + q 0) / 2 = 2 * q 0"))
    assert W.decide(ident, {})[0] is False


def test_body_witness_needs_the_reference_or_a_proof():
    r = S.split("∀ lam : ℝ, (0 : ℝ) ≤ lam → lam ≤ 1 → TVD (fun w : Fin 5 → ℝ => w 2 - lam * (w 2 - w 1))")
    f = S.rename_params(S.split("∀ lam : ℝ, (0 : ℝ) ≤ lam → lam ≤ 1 → TVD (fun w : Fin 5 → ℝ => w 2 - lam * (w 3 - w 2))"), r)
    assert W.body_witness(r.names, f.hyps, r.hyps, f.body, r.body, ref_true=False) is None or \
        "python_only" in W.body_witness(r.names, f.hyps, r.hyps, f.body, r.body, ref_true=False)
    w = W.body_witness(r.names, f.hyps, r.hyps, f.body, r.body, ref_true=True)
    assert w["fresh"] is False and w["proof_ref"] is None


def test_mutants_reach_ascribed_literals_and_powers():
    import mutants as M
    ms = M.mutants("k", "∀ lam : ℝ, (0 : ℝ) ≤ lam → lam ≤ ((3 : ℝ) / 2) → "
                        "NonnegComb (fun w : Fin 5 → ℝ => (w 2) - ((1 : ℝ) / 2) * lam ^ (2 : ℕ) * ((w 2) - (w 1)))")
    ops = {m["operator"] for m in ms}
    assert {"a", "b", "c", "d", "e", "f", "h", "i"} <= ops
    for m in ms:
        assert T.parse(m["statement"]) and m["statement"] != ""


def test_continuation_starts_at_the_theorem_where_lean_stopped():
    import leanrun
    items = [(f"t{i}", "(1 : ℝ) = 1", "norm_num") for i in range(4)]
    spans = leanrun._spans(items, leanrun.HEARTBEATS)
    line = spans["t2"][0] + 1
    log = f"f.lean:{spans['t1'][0]}:3: error: unsolved goals\nf.lean:{line}:5: error: {leanrun.STOPPED} (100)\n"
    assert leanrun._stop_index(items, spans, log) == 2
    assert leanrun._stop_index(items, spans, "") == 4
    assert leanrun._own_errors(log, *spans["t2"]) == []          # the stop message is not the theorem's own error
    assert leanrun._own_errors(log, *spans["t1"]) == ["line 1: unsolved goals"]


# ---------------------------------------------------------------- stager

def test_scan_refuses_a_leaky_folder(tmp_path):
    (tmp_path / "common").mkdir()
    clean = tmp_path / "common" / "a.md"
    clean.write_text("A scheme spec. lam is dt/dx.\n")
    assert SW.scan(tmp_path, ["common/a.md"], []) == []
    for leak in ("∀ lam : ℝ, 0 < lam → ...", "see lean_cert.py", "bundle b10p", "the store's statement: S", "BROKEN"):
        clean.write_text(leak + "\n")
        assert SW.scan(tmp_path, ["common/a.md"], ["the store's statement: S"]), leak
    for doc in ("docs/lean-certificates.md", "physverify/schemes/lean_cert.py"):
        clean.write_bytes((HERE.parents[3] / doc).read_bytes())
        assert SW.scan(tmp_path, ["common/a.md"], []), doc


LF_PAIR = ('benchmark/scheme-claims ["../../schemes/advection-lax-friedrichs.json", {}] #0',
           'schemes/advection-lax-friedrichs.json #2')
MINMOD_PAIR = ('benchmark/scheme-claims ["../../schemes/limiters/advection-minmod.json", {}] #1',
               'schemes/limiters/advection-minmod.json #2')
SUPERBEE_PAIR = ('benchmark/scheme-claims ["../../schemes/limiters/advection-superbee.json", {}] #0',
                 'schemes/limiters/advection-superbee.json #2')
SUPERBEE_WIDE_PAIR = ('benchmark/scheme-claims ["../../schemes/limiters/broken-advection-superbee-wide-cfl.json", {}] #0',
                      'schemes/limiters/broken-advection-superbee-wide-cfl.json #0')
UPWIND_PAIR = ('benchmark/outside ["upwind-advection.json", {}] #1', 'schemes/advection-upwind.json #2')


def _dedup(pairs):
    refs = json.loads((HERE / "data" / "references.json").read_text())["references"]
    keys = [k for p in pairs for k in p]
    specs = SW.B.sign_cover().unit_specs({SW.ref_uid(k) for k in keys})
    return SW.dedup(keys, refs, specs), refs, specs


def test_input_dedup_collapses_identical_inputs_only():
    """Item 4. The input key is the staged spec bytes plus the id-free task line. Units whose staged input is
    byte-identical collapse (the superbee wide-CFL tv_increase reading in both stores); root
    schemes/advection-upwind.json #2 stays apart from outside upwind-advection.json #1 (their visible fields differ).
    The LF, minmod and superbee pairs across the two stores do NOT collapse under this key: the benchmark copy
    stages a `named_claims` list with the benchmarked claim only (LF: also no `test` block), which the writer sees.
    The brief expected these three to collapse; that is reported, the key is kept as decided."""
    groups, refs, specs = _dedup([SUPERBEE_WIDE_PAIR, UPWIND_PAIR, LF_PAIR, MINMOD_PAIR, SUPERBEE_PAIR])
    assert groups[sorted(SUPERBEE_WIDE_PAIR)[0]] == sorted(SUPERBEE_WIDE_PAIR)
    for a, b in (UPWIND_PAIR, LF_PAIR, MINMOD_PAIR, SUPERBEE_PAIR):
        assert groups[a] == [a] and groups[b] == [b]
    for a, b in (LF_PAIR, MINMOD_PAIR, SUPERBEE_PAIR):
        sa, sb = (json.loads(SW.B.spec_file(specs[SW.ref_uid(k)])) for k in (a, b))
        assert sa["named_claims"] != sb["named_claims"]
        assert {k: v for k, v in sa.items() if k not in ("named_claims", "test")} == \
            {k: v for k, v in sb.items() if k not in ("named_claims", "test")}


def test_stage_manifest_stages_each_input_once(tmp_path):
    groups, refs, specs = _dedup([SUPERBEE_WIDE_PAIR, UPWIND_PAIR])
    man = SW.manifest([k for p in (SUPERBEE_WIDE_PAIR, UPWIND_PAIR) for k in p], refs, specs)
    assert len(man["ids"]) == 3
    assert sorted(len(v) for v in man["duplicates"].values()) == [1, 1, 2]
    assert all(man["ids"][n] == man["duplicates"][n][0] for n in man["ids"])
    assert len(set(man["input_sha256"].values())) == 3


def test_stage_refuses_and_leaves_nothing(tmp_path, monkeypatch):
    out = tmp_path / "run"
    ids, bad = SW.stage(["no such unit #0"], out)
    assert bad and not out.exists()
    keys = json.loads((HERE / "data" / "references.json").read_text())["references"]
    key = sorted(k for k in keys if not k.endswith("pre-fix"))[0]
    real_plan = SW.plan

    def leaky(*a):
        files = real_plan(*a)
        files["tasks.md"] += b"\nhint: every statement starts with 0 < lam\n"
        return files
    monkeypatch.setattr(SW, "plan", leaky)
    ids, bad = SW.stage([key], out)
    assert any("0 < lam" in x for x in bad) and not out.exists()
