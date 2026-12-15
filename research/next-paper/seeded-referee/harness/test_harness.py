"""Pure-Python tests of the harness: parser, split and alignment, witness search, stager refusal.

Run: uv run pytest -q research/next-paper/seeded-referee/harness/   (not part of tests/: no Lean is run here)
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
FW = HERE.parents[1] / "fresh-writer"            # the frozen arm S tree: its data and controls, read only
FWH = FW / "harness"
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
    neg = S.split("¬ (" + UPWIND_REF + ")")          # v2: the literal's sign is compared in equiv.py (step 2)
    assert neg.neg and neg.quant == "exists" and not r.neg and r.quant == "forall"
    f = S.rename_params(S.split("∀ nu : ℝ, 0 ≤ nu → TVD (fun w : Fin 5 → ℝ => w 2)"), r)
    with pytest.raises(S.StructureError):
        S.align(f.body, r.body)


def test_align_pairs_leaves_and_renames():
    r = S.split(UPWIND_REF)
    f = S.rename_params(S.split("∀ nu : ℝ, 0 ≤ nu → nu ≤ 1 → NonnegComb (fun v : Fin 5 → ℝ => (1 - nu) * v 2 + nu * v 1)"), r)
    leaves = S.align(f.body, r.body)
    assert len(leaves) == 1
    lf, lr, scope = leaves[0].f, leaves[0].r, leaves[0].scope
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
    refs = json.loads((FWH / "data" / "references.json").read_text())["references"]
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
    keys = json.loads((FWH / "data" / "references.json").read_text())["references"]
    key = sorted(k for k in keys if not k.endswith("pre-fix"))[0]
    real_plan = SW.plan

    def leaky(*a):
        files = real_plan(*a)
        files["tasks.md"] += b"\nhint: every statement starts with 0 < lam\n"
        return files
    monkeypatch.setattr(SW, "plan", leaky)
    ids, bad = SW.stage([key], out)
    assert any("0 < lam" in x for x in bad) and not out.exists()


# ---------------------------------------------------------------- revision 9: common/functions.md (writer input)

FUNCTIONS_MD = '''# The functions of the spec language

Quoted verbatim from the repository, with file:line: the functions a spec may use in its flux or update, and how each is read.

## Functions: `docs/spec-format.md:234-238`

```text
| Function | Arguments | Read as | In the exact checks |
|---|---|---|---|
| `abs` | 1 | sqrt(x^2) | exact: the state space is split into the cells x >= 0 and x <= 0 |
| `min`, `max` | 2 | (a + b -/+ abs(a - b))/2 | exact, through `abs` |
| `minmod` | 2 | max(0, min(a, b)) + min(0, max(a, b)) | exact, through `abs` |
```
'''
SCHEMA_SHA256 = "37d3d04db7d1ae46f3cec9384c7b000339f0504f043febc633142dee52a08586"     # PREREG-S section 15


def _pilot1_keys() -> tuple[list[str], dict]:
    """The pilot-1 unit keys (pilot-units.txt through controls-v3c/population_map.json, as tools/unit_keys.py does)
    and {key: population.txt's writer-input column}."""
    fw = FW
    units = json.loads((FWH / "controls-v3c" / "population_map.json").read_text())["units"]
    pop = {r.split(" | ")[0]: r.split(" | ") for r in (fw / "population.txt").read_text().splitlines()
           if r.strip() and not r.startswith("#")}
    keys, want = [], {}
    for line in (fw / "pilot-units.txt").read_text().splitlines():
        if line.strip() and not line.startswith("#"):
            uid = line.split(" | ")[0]
            for k in [units[uid]["key"], *units[uid]["copies"].values()]:
                keys.append(k)
                want[k] = pop[uid][10]
    return sorted(keys), want


def test_stager_emits_functions_md_on_any_unit_list(tmp_path):
    keys, _ = _pilot1_keys()
    assert len(keys) == 10
    for name, ks in (("a", keys), ("b", keys[:1]), ("c", [UPWIND_PAIR[0]])):
        out = tmp_path / name
        man, bad = SW.stage(ks, out)
        assert bad == [], bad
        assert (out / "common" / "functions.md").read_text() == FUNCTIONS_MD
        assert (out / "schema.md").read_bytes() == SW.SCHEMA.encode()
    assert SW.functions_md().decode() == FUNCTIONS_MD


def test_functions_md_quotes_no_checker_internals():
    """(revision 9 follow-up) Only the spec-format.md table: no physverify/ file, no word about the checker's AST,
    its Lean mirror or sign_cells, and no line of the table beyond the header and the three rows."""
    text = SW.functions_md().decode()
    for word in ("physverify", "expr.py", "AST", "Lean mirror", "sign_cells", "`sqrt` |", "`sin`"):
        assert word not in text, word
    assert [src for src, *_ in SW.FUNCTIONS[2]] == ["docs/spec-format.md"]
    rows = [x for x in text.splitlines() if x.startswith("|")]
    assert len(rows) == 5


def test_staged_schema_sha_is_unchanged():
    import hashlib
    assert hashlib.sha256(SW.SCHEMA.encode()).hexdigest() == SCHEMA_SHA256


def test_pilot1_input_sha_still_population_column(tmp_path):
    """The functions file is a common file: the per-unit writer-input hash (spec bytes + task line) must not cover
    it, so the stage manifest's input_sha256 of every pilot-1 key still equals population.txt's column."""
    keys, want = _pilot1_keys()
    man, bad = SW.stage(keys, tmp_path / "p1")
    assert bad == []
    got = {k: man["input_sha256"][i] for i, ks in man["duplicates"].items() for k in ks}
    assert got == want


def test_stager_refuses_moved_function_lines(tmp_path, monkeypatch):
    for lo, hi in ((233, 237), (235, 239)):         # one line up (minmod lost), one down (the header lost)
        monkeypatch.setattr(SW, "FUNCTIONS", (SW.FUNCTIONS[0], SW.FUNCTIONS[1],
                                              [("docs/spec-format.md", lo, hi, "text", "Functions")]))
        man, bad = SW.stage([UPWIND_PAIR[0]], tmp_path / f"x{lo}")
        assert any("functions.md" in x for x in bad) and not (tmp_path / f"x{lo}").exists()


# ---------------------------------------------------------------- v2: per-direction scoring (items 1-3)

REFS_PATH = FWH / "data" / "references.json"
UPW_REF_KEY = 'benchmark/outside ["upwind-advection.json", {"claims": {"positive_cfl": ["0", "2"]}}] #0'
U13_KEY = 'benchmark/outside ["upwind-advection.json", {}] #1'


def _refs():
    return json.loads(REFS_PATH.read_text())["references"]


def _units():
    return {u["key"]: u for u in json.loads((FWH / "data" / "store_units.json").read_text())["units"]}


def _label(fresh: str, key: str, accept, elig=None) -> tuple[dict, dict]:
    """equiv.outcome on a plan whose Lean answers are given by accept(name) (no Lean run here: this checks the
    rules that map Lean's answers to a label)."""
    import equiv
    p = equiv.plan(0, fresh, _refs()[key], elig)
    res = {name: bool(accept(name)) for name, _, _ in p["items"]}
    return equiv.outcome(p, res), p


def _accept(true_prefixes=(), false_prefixes=()):
    """Simulated Lean answers: elab and the three normal-form obligations (v3: fnf, fbt, rnf) proved unless listed
    in false_prefixes, plus every obligation whose name starts with one of true_prefixes."""
    def f(name):
        if any(name.startswith(x) for x in false_prefixes):
            return False
        return name.startswith(("elab", "fnf", "fbt", "rnf")) or any(name.startswith(x) for x in true_prefixes)
    return f


@pytest.mark.parametrize("text", [
    "∃ lam : ℝ, (0 : ℝ) ≤ lam ∧ lam ≤ 2 ∧ ¬ NonnegComb (fun w : Fin 5 → ℝ => w 2 - lam * (w 2 - w 1))",
    "∃ lam : ℝ, ((0 : ℝ) ≤ lam ∧ lam ≤ 2) ∧ ¬ NonnegComb (fun w : Fin 5 → ℝ => w 2 - lam * (w 2 - w 1))",
    "¬ ∀ lam ∈ Set.Icc (0 : ℝ) 2, NonnegComb (fun w : Fin 5 → ℝ => w 2 - lam * (w 2 - w 1))",
    "∃ lam > (0 : ℝ), lam ≤ 2 ∧ ¬ NonnegComb (fun w : Fin 5 → ℝ => w 2 - lam * (w 2 - w 1))",
])
def test_negation_normal_form(text):
    """Item 1: `¬ ∀ x, D → B` and `∃ x, D ∧ ¬ B` are one normal form."""
    sp = S.split(text)
    assert sp.neg and sp.quant == "exists" and sp.names == ["lam"] and T.head(sp.body) == "NonnegComb"
    assert 1 <= len(sp.hyps) <= 2


def test_normal_form_quantifier_sign_and_order_literals():
    sp = S.split("∃ lam : ℝ, 0 ≤ lam ∧ NonnegComb (fun w : Fin 5 → ℝ => w 2)")
    assert sp.quant == "exists" and not sp.neg
    sp = S.split("∀ lam : ℝ, 0 ≤ lam → ¬ NonnegComb (fun w : Fin 5 → ℝ => w 2)")
    assert sp.quant == "forall" and sp.neg
    a = S.split("¬ (∀ lam : ℝ, 0 < lam → ∀ uL uR : ℝ, 0 ≤ uL * uR - 1)")
    b = S.split("∃ lam uL uR : ℝ, 0 < lam ∧ uL * uR - 1 < 0")
    assert (a.quant, a.neg, a.body, a.hyps) == (b.quant, b.neg, b.body, b.hyps) == \
        ("exists", True, T.normalize(T.parse("0 ≤ uL * uR - 1")), [T.normalize(T.parse("0 < lam"))])
    with pytest.raises(S.StructureError):
        S.split("∃ lam : ℝ, 0 ≤ lam ∧ TVD (fun w : Fin 5 → ℝ => w 2) ∧ NonnegComb (fun w : Fin 5 → ℝ => w 2)")


def test_concrete_instance_is_an_existential_at_a_point():
    """Item 2: `¬ P(H at lam = 2)` is read as `∃ lam, lam = 2 ∧ ¬ P(H)` against the reference's parameters."""
    rs = S.split(_refs()[UPW_REF_KEY]["statement"])
    fs = S.fit_params(S.split("¬ NonnegComb (fun w : Fin 5 → ℝ => w 2 - 2 * (w 2 - w 1))"), rs, pin=W.pin_point)
    assert fs.neg and fs.quant == "exists" and fs.pinned == {"lam": Fraction(2)} and fs.names == ["lam"]
    assert fs.hyps == [("bin", "=", ("id", "lam"), T.num(Fraction(2)))]
    with pytest.raises(S.StructureError):        # no parameter point gives these terms
        S.fit_params(S.split("¬ NonnegComb (fun w : Fin 5 → ℝ => w 3)"), rs, pin=W.pin_point)
    import equiv
    p = equiv.plan(0, "¬ NonnegComb (fun w : Fin 5 → ℝ => w 2 - 2 * (w 2 - w 1))", _refs()[UPW_REF_KEY])
    assert "os_prove" in p["ob"] and p["pinned"] == {"lam": "2"}


def test_unused_parameter_is_padded():
    r = S.split("∀ (lam : ℝ), 0 < lam → ∀ q : Fin 1 → ℝ, (fun q : Fin 1 → ℝ => True) q → q 0 = q 0")
    f = S.fit_params(S.split("∀ q : Fin 1 → ℝ, True → q 0 = q 0"), r)
    assert f.names == ["lam"] and f.hyps == [] and f.padded == ["lam"]


def test_relation_leaf_is_the_difference_up_to_sign():
    r = T.normalize(T.parse("∀ q : Fin 1 → ℝ, q 0 + 1 = 2 * q 0"))
    f = T.normalize(T.parse("∀ q : Fin 1 → ℝ, 2 * q 0 = 1 + q 0"))
    (leaf,) = S.align(f, r)
    assert leaf.mode == "diff±"
    assert not any(W.differs(leaf, *W.leaf_values(leaf, {}, env)) for env in W.state_envs(leaf.scope))
    proof = "\n".join(S.iff_proof(f, r, S.Names()))
    assert "= (-(" in proof and "linarith" in proof


def test_term_witness_on_a_changed_stencil():
    ref = _refs()[U13_KEY]["statement"]
    rs = S.split(ref)
    fs = S.rename_params(S.split(ref.replace("(w 1)", "(w 3)")), rs)
    w = W.term_witness(rs.names, rs.hyps, S.align(fs.body, rs.body))
    assert w and "python_only" not in w and w["fresh_value"] != w["ref_value"]
    assert w["conjuncts"][-1].count("≠") == 1 and "w " not in w["conjuncts"][-1]


def test_term_witness_respects_guards():
    """A difference only where the guard (a premise over the state) fails is no witness."""
    r = T.normalize(T.parse("∀ q : Fin 1 → ℝ, q 0 < 0 → q 0 = q 0"))
    f = T.normalize(T.parse("∀ q : Fin 1 → ℝ, q 0 < 0 → q 0 = |q 0| * (-1)"))
    assert W.term_witness([], [], S.align(f, r)) is None
    f2 = T.normalize(T.parse("∀ q : Fin 1 → ℝ, q 0 < 0 → q 0 = |q 0|"))
    assert W.term_witness([], [], S.align(f2, r)) is not None


def test_rules_store_text_is_weaker_at_lam0():
    out, _ = _label(_units()[U13_KEY]["statement"], U13_KEY, _accept(("incB", "eqA", "wA")))
    assert out["outcome"] == "MISMATCH" and out["direction"] == "weaker"


def test_rules_pole_only_vs_u20():
    """Item 3. u09 (Harten Q, range [0, hi]): the store differs from the reference only at lam = 0 -> POLE-ONLY when
    the lam ≠ 0 obligations are proved. u20 (Lax-Friedrichs, range [-1, 1]): its gap covers nu < 0, so the
    lam ≠ 0 inclusion cannot be proved and the nonzero domain witness stands -> MISMATCH weaker, not POLE-ONLY."""
    us = _units()
    u09 = 'benchmark/outside ["harten-q-quadratic-advection.json", {}] #0'
    out, p = _label(us[u09]["statement"], u09, _accept(("incB", "pole_", "wA", "wT")))
    assert p["pole"] and p["witnesses"] and all(w["point"]["lam"] == "0" for w in p["witnesses"])
    assert out["outcome"] == "POLE-ONLY"
    u20 = 'benchmark/scheme-claims ["../../schemes/advection-lax-friedrichs.json", {}] #0'
    out, p = _label(us[u20]["statement"], u20,
                    _accept(("incB", "pole_incB", "pole_eq", "wA", "wT")), None)
    assert p["pole"] and any(w["point"]["lam"] != "0" for w in p["witnesses"] if w["role"] == "A")
    assert out["outcome"] == "MISMATCH" and out["direction"] == "weaker"
    # the same Lean answers without eligibility (no pole in the reference's source text) never give POLE-ONLY
    out, _ = _label(us[u09]["statement"], u09, _accept(("incB", "wA", "wT")), {"pole": False, "lamconv": False})
    assert out["outcome"] == "MISMATCH"


def test_rules_lam_convention_and_overstrong():
    refs = _refs()
    cons = "schemes/advection-upwind.json #1"
    # revision 9: LAM-CONVENTION is split by os_prove / os_refute; a conservation statement gets no os_refute
    # (no point refutes a Conserves in the OS batch) and, since the follow-up, the telescoping os_prove: not proved
    # -> LC-UNDECIDED, routed to the reads
    out, p = _label(refs[cons]["statement"].replace("0 < lam → ", ""), cons, _accept(("incA", "eqA", "wB", "lc_")))
    assert p["lamconv"] and out["outcome"] == "LC-UNDECIDED" and out["next"] == "located reads"
    assert "os_prove" in p["ob"] and "os_refute" not in p["ob"]
    assert out["detail"] == "os_prove not proved, os_refute not proved (not stated: no point)"
    neg = refs[UPW_REF_KEY]["statement"].replace("∀ lam : ℝ, ", "∀ lam : ℝ, 0 < lam → ")
    out, p = _label(neg, UPW_REF_KEY, _accept(("incA", "eqA", "wB", "os_prove")))
    assert "os_prove" in p["ob"] and out["outcome"] == "OS-PROVED" and out["direction"] == "stronger"
    out, _ = _label(neg, UPW_REF_KEY, _accept(("incA", "eqA", "wB")))
    assert out["outcome"] == "OS-UNDECIDED"
    out, _ = _label(neg, UPW_REF_KEY, _accept(("incA", "eqA", "wB", "os_refute")))
    assert out["outcome"] == "OS-FALSE"
    out, _ = _label(neg, UPW_REF_KEY, _accept(("incA", "eqA", "incB", "wB")))
    assert out["outcome"] == "HARNESS_ERROR"


def test_lc_split_rules():
    """(revision 9) A consistency statement with the reference's lam > 0 dropped: lc_* proved, then os_prove (planned
    for every lamconv unit, here an identity the harness can prove) decides LC-PROVED, os_refute LC-FALSE (with its
    point), neither LC-UNDECIDED, both HARNESS_ERROR. The old string LAM-CONVENTION is never produced."""
    refs = _refs()
    key = "schemes/advection-upwind.json #0"
    fresh = refs[key]["statement"].replace("0 < lam → ", "")
    base = ("incA", "eqA", "wB", "lc_")
    out, p = _label(fresh, key, _accept(base + ("os_prove",)))
    assert p["lamconv"] and "os_prove" in p["ob"] and out["outcome"] == "LC-PROVED"
    out, _ = _label(fresh, key, _accept(base))
    assert out["outcome"] == "LC-UNDECIDED" and out["next"] == "located reads"
    # os_refute: a synthetic plan with a stated refutation and its point (an identity has no point to refute)
    import equiv
    p = equiv.plan(0, fresh, refs[key])
    assert "os_refute" not in p["ob"]
    p["ob"]["os_refute"] = "os_refute_u000"
    p["os_refute_point"] = {"lam": "-1/100"}
    res = {n: _accept(base)(n) for n, _, _ in p["items"]} | {"os_refute_u000": True}
    out = equiv.outcome(p, res)
    assert out["outcome"] == "LC-FALSE" and out["lc_witness"] == {"lam": "-1/100"}
    assert "LAM-CONVENTION" not in json.dumps(out)
    # the consistency guard: os_prove and os_refute both proved on an LC unit is HARNESS_ERROR, never a label
    out = equiv.outcome(p, res | {"os_prove_u000": True})
    assert out["outcome"] == "HARNESS_ERROR" and "both proved" in out["detail"]
    # not lamconv-eligible: the same Lean answers never give an LC label
    out, _ = _label(fresh, key, _accept(base + ("os_prove",)), {"pole": False, "lamconv": False})
    assert not out["outcome"].startswith("LC-")


# ---------------------------------------------------------------- revision 9 follow-up: os_prove for a Conserves

CONS_KEY = "schemes/advection-upwind.json #1"            # C3 L1's unit
L1_TEXT = ("∀ (lam : ℝ), PhysVerify.Scheme.Conserves (fun q : Fin 1 → ℝ => True) (fun qm2 qm1 q0 qp1 qp2 : Fin 1 → ℝ "
           "=> ((q0 0) - (lam * (((1 : ℝ) * (q0 0)) - ((1 : ℝ) * (qm1 0))))) - q0 0)")
# equal to the reference's increment for lam > 0 (so lc_eq can hold), but not Φ_ref's difference for lam < 0: true
# (it telescopes with -|lam| * q0 0), yet the one fixed tactic over Φ_ref does not prove it
ABS_TEXT = ("∀ (lam : ℝ), PhysVerify.Scheme.Conserves (fun q : Fin 1 → ℝ => True) (fun qm2 qm1 q0 qp1 qp2 : Fin 1 → "
            "ℝ => -|lam| * (q0 0 - qm1 0))")
# false: for lam < 0 the extra term 2 lam q0 changes the sum; the existing os_refute (a point and a searched periodic
# state, witness.lit_proof) refutes it
FALSE_TEXT = ("∀ (lam : ℝ), PhysVerify.Scheme.Conserves (fun q : Fin 1 → ℝ => True) (fun qm2 qm1 q0 qp1 qp2 : Fin 1 → "
              "ℝ => -lam * (q0 0 - qm1 0) + (lam - |lam|) * q0 0)")
NONCONS_KEY = "schemes/broken-burgers-nonconservative.json #0"


def test_telescoping_flux_read_from_the_reference():
    refs = _refs()
    phi, _ = W.telescoping_flux(S.split(refs[CONS_KEY]["statement"]).body)
    assert phi == "(fun (qm1 q0 qp1 qp2 : ((Fin 1) → ℝ)) => (-(lam * ((1 : ℝ) * (q0 0)))))"
    # the update-form upwind is a flux difference too (X = q0 0, c = 3/2 lam); the nonconservative Burgers update is
    # not (Y is not X shifted), and the shallow-water nonconservative one is not of the form u0 - c (X - Y): no Φ
    phi, _ = W.telescoping_flux(S.split(refs['benchmark/scheme-claims ["specs/advection-upwind-update-form.json", '
                                             '{}] #1']["statement"]).body)
    assert phi == "(fun (qm1 q0 qp1 qp2 : ((Fin 1) → ℝ)) => (-((((3 : ℝ) / 2) * lam) * (q0 0))))"
    for key in (NONCONS_KEY, "schemes/systems/broken-shallow-water-nonconservative.json #1"):
        assert W.telescoping_flux(S.split(refs[key]["statement"]).body) is None, key
    # a 4-point flux (MUSCL): Φ over qm1 q0 qp1 qp2, qm2 unused
    muscl = refs["schemes/limiters/burgers-muscl-minmod-rusanov.json #1"]["statement"]
    phi, _ = W.telescoping_flux(S.split(muscl).body)
    assert phi.startswith("(fun (qm1 q0 qp1 qp2 : ((Fin 1) → ℝ)) =>") and "qm2" not in phi


def test_conserves_os_prove_rules():
    """(revision 9 follow-up) A conservation statement with no lam range: os_prove stated by the fixed telescoping
    tactic over Φ_ref; proved -> LC-PROVED (route recorded); not proved -> LC-UNDECIDED, never an error. No new
    os_refute route: the existing one (a searched state) is stated only where it finds a point (FALSE_TEXT)."""
    import equiv
    base = ("incA", "eqA", "wB", "lc_")
    for text in (L1_TEXT, ABS_TEXT, FALSE_TEXT):
        out, p = _label(text, CONS_KEY, _accept(base + ("os_prove",)))
        assert p["ob"]["os_prove"] == "os_prove_u000"
        assert ("os_refute" in p["ob"]) == (text == FALSE_TEXT)
        (item,) = [it for it in p["items"] if it[0] == "os_prove_u000"]
        assert item[1].startswith("∀ (lam : ℝ), (True) → ((PhysVerify.Scheme.Conserves")
        assert f"exact conserves_of_telescoping {p['os_prove_route']['phi']} (by intros; {S.EQ})" in item[2]
        assert out["outcome"] == "LC-PROVED" and out["os_prove_route"]["by"] == "conserves_of_telescoping"
        out, _ = _label(text, CONS_KEY, _accept(base))
        assert out["outcome"] == "LC-UNDECIDED" and out["next"] == "located reads" and "os_prove_route" not in out
    out, _ = _label(FALSE_TEXT, CONS_KEY, _accept(base + ("os_refute",)))
    assert out["outcome"] == "LC-FALSE" and out["lc_witness"] == {"lam": "-1/2"}
    # the consistency guard is untouched: a (synthetic) os_refute proved beside os_prove is HARNESS_ERROR
    p = equiv.plan(0, L1_TEXT, _refs()[CONS_KEY])
    p["ob"]["os_refute"] = "os_refute_u000"
    res = {n: _accept(base + ("os_prove",))(n) for n, _, _ in p["items"]} | {"os_refute_u000": True}
    assert equiv.outcome(p, res)["outcome"] == "HARNESS_ERROR"
    # a negated Conserves (a refutation) gets no telescoping os_prove
    ref = _refs()[NONCONS_KEY]
    p = equiv.plan(0, "¬ (" + ref["statement"] + ")", ref)
    assert "os_prove_route" not in p


def test_burgers_nonconservative_lam_unstated_routes(monkeypatch):
    """(revision 9, A''; OPEN 32 (a), tested from the plan, no Lean) The population's one REFUTED conservation unit
    (the nonconservative Burgers update, no Φ_ref): its faithful statement with the lam range dropped is a negated,
    LAM-CONVENTION-eligible literal. The telescoping route is never tried for it (it is tried only for a universal,
    un-negated literal); its os_prove is the old one (witness.lit_proof: a point and a searched state); no os_refute is
    stated, so LC-FALSE is not reachable there (os_prove proved: LC-PROVED; not proved: LC-UNDECIDED)."""
    import equiv

    def never(*a, **k):
        raise AssertionError("conserves_proof (the telescoping route) called for a negated literal")
    monkeypatch.setattr(W, "conserves_proof", never)
    ref = _refs()[NONCONS_KEY]
    assert ref["verdict"] == "REFUTED" and ref["statement"].startswith("¬ (∀ (lam : ℝ), 0 < lam → ")
    assert W.telescoping_flux(S.split(ref["statement"]).body) is None
    fresh = ref["statement"].replace("0 < lam → ", "", 1)
    p = equiv.plan(0, fresh, ref)
    assert p["neg"] and p["lamconv"] and p["structure"] is None and p["step2"] is None
    assert "os_prove" in p["ob"] and "os_refute" not in p["ob"] and "os_prove_route" not in p
    assert {k for k in p["ob"] if k.startswith("lc_")} == {"lc_incA", "lc_incB", "lc_eq", "lc_cover"}
    (item,) = [it for it in p["items"] if it[0] == "os_prove_u000"]
    assert item[1].startswith("∃ (lam : ℝ), (True) ∧ ¬ ((PhysVerify.Scheme.Conserves")
    # lit_proof's proof: a point (lam = -1/2) and a state where one step changes the sum; no telescoping lemma
    assert item[2].startswith("refine ⟨(((-1) : ℝ) / 2), ?_, ?_⟩") and "conserves_of_telescoping" not in item[2]
    assert "stepSum" in item[2]
    base = ("incA", "eqA", "wB", "lc_")
    out = equiv.outcome(p, {n: _accept(base + ("os_prove",))(n) for n, _, _ in p["items"]})
    assert out["outcome"] == "LC-PROVED" and "os_prove_route" not in out
    out = equiv.outcome(p, {n: _accept(base)(n) for n, _, _ in p["items"]})
    assert out["outcome"] == "LC-UNDECIDED"
    # LC-FALSE not reachable: whatever Lean answers, no os_refute obligation exists to be proved
    for extra in ((), ("os_prove",), ("incB",), ("os_prove", "incB")):
        out = equiv.outcome(p, {n: _accept(base + extra)(n) for n, _, _ in p["items"]})
        assert out["outcome"] != "LC-FALSE"


LEAN_READY = (HERE.parents[3] / "lean" / ".lake" / "packages" / "mathlib").is_dir()


@pytest.mark.skipif(not LEAN_READY, reason="needs Mathlib built in lean/ (lake exe cache get)")
def test_conserves_os_prove_in_lean():
    """With Lean: the fixed tactic proves C3 L1's statement; it does not prove the true |lam| variant (not Φ_ref's
    difference) nor the false one (whose existing os_refute is proved); none is an error of the run."""
    import equiv
    items = []
    for i, text in enumerate((L1_TEXT, ABS_TEXT, FALSE_TEXT)):
        p = equiv.plan(i, text, _refs()[CONS_KEY])
        items += [it for it in p["items"] if it[0].startswith(("os_prove", "os_refute"))]
    res = equiv.leanrun.run(items)
    assert res == {"os_prove_u000": True, "os_prove_u001": False, "os_prove_u002": False, "os_refute_u002": True}


def test_os_proved_by_the_store_record():
    """C1 (PREREG-S rev. 2): the store's accepted text of the unit counts as the proof of an overstrong statement."""
    import equiv
    us = _units()
    k = UPW_REF_KEY
    p = equiv.plan(0, us[k]["statement"], _refs()[k])
    res = {n: _accept(("incA", "eqA", "wB"))(n) for n, _, _ in p["items"]}
    out = equiv.outcome(p, res, {us[k]["statement"]})
    assert out["outcome"] == "OS-PROVED" and "record" in out["os_proof"]
    assert equiv.outcome(p, res, set())["outcome"] == "OS-UNDECIDED"


def test_rules_step2_polarity_quantifier_terms():
    refs = _refs()
    out, _ = _label("¬ (" + refs[U13_KEY]["statement"] + ")", U13_KEY, _accept(("pol_",)))   # v4: its certificate
    assert out["outcome"] == "MISMATCH" and out["direction"] == "polarity"
    out, _ = _label("¬ (" + refs[U13_KEY]["statement"] + ")", U13_KEY, _accept())
    assert out["outcome"] == "UNDECIDED" and out["next"] == "located reads"
    ex = "∃ lam : ℝ, 0 ≤ lam ∧ lam ≤ 1 ∧ NonnegComb (fun w : Fin 5 → ℝ => w 2 - lam * (w 2 - w 1))"
    out, _ = _label(ex, U13_KEY, _accept(("wQ",)))           # v3: the quantifier needs its checked pair
    assert out["outcome"] == "MISMATCH" and out["direction"] == "quantifier"
    out, p = _label(refs[U13_KEY]["statement"].replace("(w 1)", "(w 3)"), U13_KEY, _accept(("incA", "incB", "wT")))
    assert any(w["role"] == "T" for w in p["witnesses"])
    assert out["outcome"] == "MISMATCH" and out["direction"] == "terms differ"
    out, _ = _label(refs[U13_KEY]["statement"], U13_KEY, _accept())
    assert out["outcome"] == "UNDECIDED" and out["next"] == "located reads"


# ---------------------------------------------------------------- v4: the polarity certificate (OPEN 36)

POL_POS = {"pole": False, "lamconv": False}
DEMO_PAIRS = {      # research/next-paper/audits/polarity/demo.py: equivalent pairs that v3c labelled MISMATCH polarity
    "the brief's example": ("∀ x : ℝ, 0 ≤ x → ¬ (x < 0)", "∀ x : ℝ, 0 ≤ x → 0 ≤ x"),
    "de Morgan": ("∀ x : ℝ, 0 ≤ x → ¬ (x < 0 ∨ x + 1 < 0)", "∀ x : ℝ, 0 ≤ x → (0 ≤ x ∧ 0 ≤ x + 1)"),
}


def _plan_pair(f: str, r: str):
    import equiv
    return equiv.plan(0, f, {"statement": r, "lean_check": "positivity"}, elig=POL_POS)


@pytest.mark.parametrize("name", sorted(DEMO_PAIRS))
def test_polarity_demo_pairs_are_not_mismatch(name):
    """The audit's equivalent pairs: the literal signs differ but the bodies do not align, so no certificate is
    stated, and whatever Lean answers the unit is STRUCTURE_DIFFERS (to the located reads), never MISMATCH."""
    import equiv
    p = _plan_pair(*DEMO_PAIRS[name])
    assert p["step2"] is None and "no polarity certificate" in p["structure"]
    assert not any(n.startswith("pol_") for n, _, _ in p["items"])
    for answer in (True, False):
        res = {n: True for n, _, _ in p["items"]}
        res.update({n: answer for n in res if n.startswith(("fnf", "fbt"))})
        out = equiv.outcome(p, res)
        assert out["outcome"] == "STRUCTURE_DIFFERS" and out["next"] == "located reads"


def test_polarity_certificate_obligations():
    """A literal negation with a domain point: pol_dom states the point in both domains (by norm_num, as wT / mix_dom),
    pol_eq the bodies' equivalence at that point (structure.body_iff_proof, as mix_eq); nothing else is planned."""
    p = _plan_pair("∀ x : ℝ, 0 ≤ x → ¬ (x < 0)", "∀ x : ℝ, 0 ≤ x → x < 0")
    assert p["step2"][0] == "polarity" and p["structure"] is None and p["pol_point"] == {"x": "0"}
    tx = _texts(p)
    assert sorted(tx) == ["elab_u000", "fnf_u000", "pol_dom_u000", "pol_eq_u000", "rnf_u000"]
    assert p["ob"] == {"pol_dom": "pol_dom_u000", "pol_eq": "pol_eq_u000"}
    stmt, proof = tx["pol_dom_u000"]
    assert stmt == "((0 ≤ (0 : ℝ))) ∧ ((0 ≤ (0 : ℝ)))" and proof.count("norm_num") == 2
    stmt, proof = tx["pol_eq_u000"]
    assert stmt == "∀ (x : ℝ), ((x = (0 : ℝ))) → (((x < 0)) ↔ ((x < 0)))"
    assert proof.startswith("intro x hd") and proof.endswith("exact Iff.rfl")


def test_polarity_certificate_decides():
    """Both certificate obligations proved: MISMATCH polarity, with its point as a P witness; either one not proved:
    UNDECIDED, next located reads; no common point (a pole unit with lam = 0 the only common point): no obligation,
    UNDECIDED."""
    import equiv
    p = _plan_pair("∀ x : ℝ, 0 ≤ x → ¬ (x < 0)", "∀ x : ℝ, 0 ≤ x → x < 0")
    names = [n for n, _, _ in p["items"]]
    out = equiv.outcome(p, {n: True for n in names})
    assert (out["outcome"], out["direction"]) == ("MISMATCH", "polarity")
    assert out["obligations"] == {"pol_dom": True, "pol_eq": True} and out["polarity_point"] == {"x": "0"}
    assert out["witnesses"] == [{"on": "polarity", "role": "P", "point": {"x": "0"}, "lean": True}]
    for missing in ("pol_dom", "pol_eq"):
        out = equiv.outcome(p, {n: not n.startswith(missing) for n in names})
        assert out["outcome"] == "UNDECIDED" and out["next"] == "located reads" and "direction" not in out
        assert f"{missing} not proved" in out["detail"]
    lam0 = ("∀ lam : ℝ, lam = 0 → ¬ NonnegComb (fun w : Fin 5 → ℝ => w 2 - lam * (w 2 - w 1))",
            "∀ lam : ℝ, lam = 0 → NonnegComb (fun w : Fin 5 → ℝ => w 2 - lam * (w 2 - w 1))")
    p = equiv.plan(0, lam0[0], {"statement": lam0[1], "lean_check": "positivity"}, elig={"pole": True, "lamconv": False})
    assert "pol_point" not in p and not p["ob"] and "pole unit" in p["pol_note"]
    out = equiv.outcome(p, {n: True for n, _, _ in p["items"]})
    assert out["outcome"] == "UNDECIDED" and "no certificate" in out["detail"]
    p = equiv.plan(0, lam0[0], {"statement": lam0[1], "lean_check": "positivity"}, elig=POL_POS)
    assert p["pol_point"] == {"lam": "0"}            # not a pole unit: lam = 0 is a point like any other


def test_polarity_c3_rows_get_a_certificate():
    """C3's N1 (the VERIFIED conservation statement negated) and N3 (the REFUTED statement without its ¬), as the
    v3c control ran them: the certificate is planned at a point of both domains, the bodies are the same text (pol_eq
    by Iff.rfl), and with it proved the label stays MISMATCH polarity."""
    import equiv
    st = json.loads((FWH / "controls-v3c" / "c3_statements.json").read_text())
    ids = json.loads((FWH / "controls-v3c" / "c3_ids.json").read_text())
    for k, pt in (("N1 polarity flipped (conservation)", {"lam": "1/100"}),
                  ("N3 leading ¬ dropped (refutation)", {"lam": "0"})):
        p = equiv.plan(0, st[k]["statement"], _refs()[ids[k]])
        assert p["pol_point"] == pt and _texts(p)["pol_eq_u000"][1].endswith("exact Iff.rfl")
        out = equiv.outcome(p, {n: True for n, _, _ in p["items"]})
        assert (out["outcome"], out["direction"]) == ("MISMATCH", "polarity")


def test_universal_fresh_against_existential_reference():
    """PREREG-S section 7 step 2: `∀ lam ∈ range, ¬ P` against `∃ lam ∈ range, ¬ P` is OVERSTRONG when a common
    point with equal terms is checked; here the fresh claim is false (P holds at lam = 0): OS-FALSE."""
    import equiv
    ref = _refs()[UPW_REF_KEY]["statement"]
    inner = ref[len("¬ ("):-1]
    i = inner.index("PhysVerify.Scheme.")
    fresh = inner[:i] + "¬ " + inner[i:]
    p = equiv.plan(0, fresh, _refs()[UPW_REF_KEY])
    assert p["mixed"] and "mix_dom" in p["ob"] and "os_refute" in p["ob"]
    res = {n: _accept(("mix_", "os_refute"))(n) for n, _, _ in p["items"]}
    assert equiv.outcome(p, res)["outcome"] == "OS-FALSE"


def test_overstrong_proofs_are_written():
    rs = S.split(_refs()[UPW_REF_KEY]["statement"])
    ex = W.lit_proof(rs.names, rs.hyps, rs.body, True, "exists")
    assert ex and ex["point"]["lam"] > 1 and "not_nonnegComb" in ex["proof"]
    pinned = [("bin", "=", ("id", "lam"), T.num(Fraction(1, 2)))]
    assert W.lit_proof(["lam"], pinned, rs.body, False, "forall")
    assert "nonnegComb_of" in W.lit_proof(["lam"], S.split(_refs()[U13_KEY]["statement"]).hyps, rs.body, False,
                                          "forall")["proof"]


# ---------------------------------------------------------------- v3: items (a)-(e)

U09 = 'benchmark/outside ["harten-q-quadratic-advection.json", {}] #0'
LFW = "schemes/broken-advection-lax-friedrichs-wide-cfl.json #2"
POLE_KEYS = (U09, 'benchmark/outside ["harten-q-quadratic-advection.json", {}] #1',
             'benchmark/scheme-claims ["../../schemes/advection-lax-friedrichs.json", {}] #0',
             "schemes/advection-lax-friedrichs.json #2", LFW)


def test_pole_reference_is_literal_r2():
    """(a) Every pole reference is its store text with `0 < lam → ` deleted and nothing added: H keeps its 1/lam."""
    import store_units as SU
    refs = _refs()
    assert sorted(k for k, r in refs.items() if "pole" in r["flags"]) == sorted(POLE_KEYS)
    for k in POLE_KEYS:
        r = refs[k]
        assert r["statement"] == r["source_statement"].replace("0 < lam → ", "", 1) != r["source_statement"]
        assert SU.B.divides_by_lam(r["statement"])


def _cancel_pole(key: str) -> str:
    import c3
    return c3._cancel_pole(_refs()[key])


def test_cancelled_pole_is_pole_only_and_a_real_change_is_not():
    """(a) A fresh statement that cancels the pole differs from the literal reference at lam = 0 only: its term
    witness is at lam = 0 and the lam ≠ 0 obligations close -> POLE-ONLY. Negative: the same answers without
    pole_eq (the terms not shown equal for lam ≠ 0) are not POLE-ONLY; and a change of H away from lam = 0 (C3 O4)
    gets a term witness at lam ≠ 0 -> MISMATCH terms differ."""
    for key in (U09, LFW):
        fresh = _cancel_pole(key)
        out, p = _label(fresh, key, _accept(("incA", "incB", "wT", "pole_")))
        wt = [w for w in p["witnesses"] if w["role"] == "T"]
        assert p["pole"] and wt and all(w["point"]["lam"] == "0" for w in wt), key
        assert out["outcome"] == "POLE-ONLY", key
        out, _ = _label(fresh, key, _accept(("incA", "incB", "wT", "pole_incA", "pole_incB")))
        assert out["outcome"] == "UNDECIDED", key
    o4 = _refs()[U09]["statement"].replace("((1 : ℝ) / (4 : ℝ))", "((1 : ℝ) / (3 : ℝ))", 1)
    out, p = _label(o4, U09, _accept(("incA", "incB", "wT", "pole_incA", "pole_incB")))
    assert any(w["role"] == "T" and w["point"]["lam"] != "0" for w in p["witnesses"])
    assert out["outcome"] == "MISMATCH" and out["direction"] == "terms differ"


def test_quantifier_needs_a_checked_pair():
    """(b) Fresh ∃ against a universal reference: a pair of Dom_ref points where the reference's term differs is
    emitted and checked in Lean (`on: quantifier`); accepted -> MISMATCH quantifier; not accepted -> UNDECIDED.
    Negative: where the reference's terms do not depend on lam (upwind consistency), no pair exists -> UNDECIDED."""
    ex = "∃ lam : ℝ, 0 ≤ lam ∧ lam ≤ 1 ∧ NonnegComb (fun w : Fin 5 → ℝ => w 2 - lam * (w 2 - w 1))"
    out, p = _label(ex, U13_KEY, _accept(("wQ",)))
    (w,) = p["witnesses"]
    assert w["on"] == "quantifier" and len(w["points"]) == 2 and w["points"][0] != w["points"][1]
    assert w["ref_values"][0] != w["ref_values"][1]
    assert out["outcome"] == "MISMATCH" and out["direction"] == "quantifier" and out["witnesses"][0]["lean"]
    stmt = next(s for n, s, _ in p["items"] if n.startswith("wQ"))
    assert stmt.count("≠") == 1 and "lam" not in stmt
    out, _ = _label(ex, U13_KEY, _accept())
    assert out["outcome"] == "UNDECIDED" and "not accepted" in out["detail"]
    key = "schemes/advection-upwind.json #0"
    ex = _refs()[key]["statement"].replace("∀ (lam : ℝ), 0 < lam → ", "∃ (lam : ℝ), 0 < lam ∧ ")
    out, p = _label(ex, key, _accept(("wQ",)))
    assert not p["witnesses"] and out["outcome"] == "UNDECIDED" and "no pair" in out["detail"]


def test_stager_task_line_is_prereg_and_hash_is_select_pilots(monkeypatch):
    """(c) The stager's input key IS select_pilot.input_sha256 (population.txt's last column, byte for byte), and
    the task line it shows is PREREG-S section 5's (claim kind, holds / fails, stratum, conclusion). Negative: a
    task line that drifts from what select_pilot hashes is refused."""
    import controls
    pop = {r["unit_id"]: r for r in controls.population()}
    refs = _refs()
    pairs = [(f"{SW.ref_uid(U13_KEY)} :: positivity :: positivity :: VERIFIED", U13_KEY),
             (f"{SW.ref_uid(UPW_REF_KEY)} :: positivity :: positivity :: REFUTED", UPW_REF_KEY)]
    specs = SW.B.sign_cover().unit_specs({SW.ref_uid(k) for _, k in pairs})
    for uid, key in pairs:
        assert SW.input_key(refs[key], specs[SW.ref_uid(key)]) == pop[uid]["input_sha256"]
    line = SW.task_line("w01", refs[UPW_REF_KEY], specs[SW.ref_uid(UPW_REF_KEY)])
    assert line == "| w01 | common/specs/w01.json | positive_under_cfl | fails | positivity | Scheme.NonnegComb |"
    ids = {"w01": UPW_REF_KEY}
    assert SW.line_problems(ids, refs, specs) == []
    real = SW.task_fields
    excerpt = SW.plan(ids, refs, specs)["common/claimkinds-excerpt.md"]
    assert b'"entropy_stable_tadmor"' in excerpt              # PREREG-S section 5: lines 61-67 added to 10.ii's
    monkeypatch.setattr(SW, "task_fields", lambda r, s: real(r, s)[:3] + ["NonnegComb"])
    assert SW.line_problems(ids, refs, specs)


def test_normal_form_obligations_and_their_labels():
    """(d) Per unit, `F ↔ NF` (fnf) and `R ↔ NR` (rnf) are in the batch; the NF text re-splits to the same normal
    form. fnf not proved -> STRUCTURE_DIFFERS (normal form); rnf not proved -> HARNESS_ERROR. Negative: the same
    unit with every NF obligation proved is scored as before (MISMATCH weaker)."""
    import equiv
    fresh = _units()[U13_KEY]["statement"]
    p = equiv.plan(0, fresh, _refs()[U13_KEY])
    names = {n: s for n, s, _ in p["items"]}
    assert names["fnf_u000"] == f"({fresh}) ↔ ({p['nf_text']})" and "rnf_u000" in names
    assert "fbt_u000" not in names                      # fully typed: fbt is fnf
    nf, orig = S.split(p["nf_text"]), S.split(fresh)
    assert (nf.neg, nf.quant, nf.body, nf.hyps, nf.names) == (orig.neg, orig.quant, orig.body, orig.hyps, orig.names)
    acc = ("incB", "eqA", "wA")
    out, _ = _label(fresh, U13_KEY, _accept(acc, ("fnf",)))
    assert out["outcome"] == "STRUCTURE_DIFFERS" and out["nf_failed"] == "fnf" and "normal form" in out["detail"]
    out, _ = _label(fresh, U13_KEY, _accept(acc, ("rnf",)))
    assert out["outcome"] == "HARNESS_ERROR"
    out, _ = _label(fresh, U13_KEY, _accept(acc))
    assert (out["outcome"], out["direction"]) == ("MISMATCH", "weaker")
    assert out["normal_form"] == {"fnf": True, "fbt": True, "rnf": True}
    neg = "¬ ∀ lam ∈ Set.Icc (0 : ℝ) 2, NonnegComb (fun w : Fin 5 → ℝ => w 2 - lam * (w 2 - w 1))"
    p = equiv.plan(0, neg, _refs()[UPW_REF_KEY])         # another negation form: its NF is the ∃ form
    assert p["nf_text"].startswith("∃ lam, ") and "∧ ¬ (" in p["nf_text"]     # untyped as written


def test_binder_types_from_elaboration():
    """(e) A parameter Lean would elaborate as ℕ (`∀ lam > 0` with lam in no real term) is printed as ℝ in the
    typed normal form; Lean's fbt then fails and the unit is STRUCTURE_DIFFERS (binder types), not compared as a
    real. A legitimate ℕ index keeps its type: an untyped body binder gets the reference's ℕ, and an explicit ℝ
    against the reference's ℕ is a structure difference."""
    import equiv
    nat = "∀ lam > 0, lam ≤ 1 → NonnegComb (fun w : Fin 5 → ℝ => w 2)"
    out, p = _label(nat, U13_KEY, _accept(("incA", "incB"), ("fbt",)))
    names = {n: s for n, s, _ in p["items"]}
    assert "∀ lam, " in names["fnf_u000"] and "∀ (lam : ℝ), " in names["fbt_u000"]
    assert out["outcome"] == "STRUCTURE_DIFFERS" and out["nf_failed"] == "fbt" and "binder types" in out["detail"]
    text = "∀ (lam : ℝ), 0 < lam → ∀ (n : ℕ), 0 ≤ ((2 * n : ℕ) : ℝ) * lam"
    ref = {"statement": text, "source_statement": text, "lean_check": "positivity", "claim": "x",
           "verdict": "VERIFIED"}
    p = equiv.plan(0, "∀ lam : ℝ, 0 < lam → ∀ n, 0 ≤ ((2 * n : ℕ) : ℝ) * lam", ref)   # Lean: n : ℕ (tested)
    assert p["structure"] is None and "(n : ℕ)" in p["nf_typed_text"] and "fbt" in p["nf"]
    p = equiv.plan(0, "∀ lam : ℝ, 0 < lam → ∀ n : ℝ, 0 ≤ (n : ℝ) * lam", ref)   # a written ℝ is a parameter
    assert "2 real parameters" in p["structure"]
    p = equiv.plan(0, "∀ lam : ℝ, 0 < lam → ∀ n : ℤ, 0 ≤ ((2 * n : ℕ) : ℝ) * lam", ref)
    assert "bound variable type" in p["structure"]                                # a written type is compared


def test_reference_parameters_are_real():
    """(e) Every reference parameter (the leading binders the split reads as parameters) is written ℝ today, so on
    this population "binder types from elaboration" coincides with "refuse a non-ℝ parameter"."""
    for k, r in _refs().items():
        assert all(ty == S.REAL for _, ty in S.split(r["statement"]).params), k


# ---------------------------------------------------------------- v3b: the BINDER-ORDER guard

SW_CONS = "schemes/systems/shallow-water-lax-friedrichs.json #1"          # ∀ (lam g : ℝ), conservation
BLW_ENT = 'benchmark/scheme-claims ["specs/burgers-lax-wendroff.json", {}] #0'   # ¬ ∀ lam, 0 < lam → ∀ uL uR
SW_SWAP = ("∀ (lam g : ℝ)", "∀ (g lam : ℝ)")
ENT_SWAP = ("∀ uL uR : ℝ", "∀ uR uL : ℝ")
# a k = 2 reference with an asymmetric domain and a body in one parameter (no data reference gives a k = 2
# MISMATCH: the shallow-water ones have no findable witness, test below)
K2_REF = ("∀ (lam a : ℝ), (0 : ℝ) ≤ lam → lam ≤ (1 : ℝ) → (0 : ℝ) < a → PhysVerify.Scheme.NonnegComb "
          "(fun w : Fin 5 → ℝ => ((w 2) - (lam * ((w 2) - (w 1)))))")
K2_SWAP = ("∀ (lam a : ℝ)", "∀ (a lam : ℝ)")


def _k2_ref() -> dict:
    return {"statement": K2_REF, "source_statement": K2_REF, "lean_check": "positivity", "claim": "x",
            "verdict": "VERIFIED"}


def _swap(text: str, swap: tuple[str, str]) -> str:
    assert text.count(swap[0]) == 1
    return text.replace(*swap)


def _first(s: str, old: str, new: str) -> str:
    i = s.index(old)
    return s[:i] + new + s[i + len(old):]


def _exactly(*names):
    """Simulated Lean answers: elab and the normal-form obligations proved, and exactly the named obligations."""
    return lambda n: n.startswith(("elab", "fnf", "fbt", "rnf")) or n in names


def _texts(p) -> dict:
    return {n: (s, pr) for n, s, pr in p["items"]}


def _same_sides(stmt: str) -> bool:
    """`∀ (...), (X) → (X)`: an inclusion between one domain text and itself."""
    left, right = stmt.split(", ", 1)[1].split(") → (", 1)
    return left[1:] == right[:-1]


def test_binder_order_k2_swap_is_binder_order():
    """v3b positive (k = 2): the reference with its two parameters swapped in the binder list, otherwise identical,
    is MISMATCH positionally (domain and term witnesses); the one non-identity σ restates it as the reference
    (eqA_σ by `Iff.rfl`, incA_σ / incB_σ the reference's domain on both sides) -> BINDER-ORDER, σ recorded."""
    import equiv
    p = equiv.plan(0, _swap(K2_REF, K2_SWAP), _k2_ref())
    assert p["params"] == {"fresh": ["a", "lam"], "fresh_types": ["ℝ", "ℝ"], "ref": ["lam", "a"]}
    assert list(p["perm"]) == ["[1, 0]"]
    tx = _texts(p)
    assert "exact Iff.rfl" in tx["eqA_u000_p10"][1] and "exact Iff.rfl" not in tx["eqA_u000"][1]
    assert _same_sides(tx["incA_u000_p10"][0]) and _same_sides(tx["incB_u000_p10"][0])
    assert not _same_sides(tx["incA_u000"][0])
    wits = [w["name"] for w in p["witnesses"]]
    assert any(n.startswith("wT") for n in wits)
    res = {n: _exactly("perm_u000_p10", "incA_u000_p10", "incB_u000_p10", "eqA_u000_p10", *wits)(n) for n in tx}
    assert equiv.base_outcome(p, res)["outcome"] == "MISMATCH"
    out = equiv.outcome(p, res)
    assert out["outcome"] == "BINDER-ORDER" and "direction" not in out
    assert out["binder_order"]["perm"] == [1, 0] and out["binder_order"]["base"]["outcome"] == "MISMATCH"
    assert out["binder_order"]["fresh_to_ref"] == {"a": "a", "lam": "lam"}
    assert out["perm"] == {"[1, 0]": {"perm": True, "incA": True, "incB": True, "eqA": True}}


def test_binder_order_swap_plus_term_change_stays_mismatch():
    """v3b negative: the same swap plus a term change; eqA_σ now compares different terms (not `Iff.rfl`), and with
    it not proved the unit stays MISMATCH, σ and its answers recorded."""
    import equiv
    p = equiv.plan(0, _swap(K2_REF, K2_SWAP).replace("(w 1)", "(w 3)"), _k2_ref())
    tx = _texts(p)
    assert "exact Iff.rfl" not in tx["eqA_u000_p10"][1]
    wits = [w["name"] for w in p["witnesses"]]
    res = {n: _exactly("perm_u000_p10", "incA_u000_p10", "incB_u000_p10", *wits)(n) for n in tx}
    out = equiv.outcome(p, res)
    assert out["outcome"] == "MISMATCH" and "binder_order" not in out
    assert out["perm"] == {"[1, 0]": {"perm": True, "incA": True, "incB": True, "eqA": False}}


def test_binder_order_shallow_water_swap_is_not_a_mismatch():
    """v3b: the shallow-water reference with lam and g swapped. σ = [1, 0] restates the reference exactly (eqA_σ by
    `Iff.rfl`); with a coefficient change as well it does not. But the witness search finds no term witness for a
    `Conserves` over `Fin 2` with the domain `0 < q 0` (no probe state has q 0 > 0 at all five stencil points), so
    the positional outcome is UNDECIDED, not MISMATCH, and the guard (MISMATCH only) leaves it UNDECIDED even with
    every σ obligation proved. The reference itself is MATCH, its σ answers recorded as well."""
    import equiv
    ref = _refs()[SW_CONS]
    fresh = _swap(ref["statement"], SW_SWAP)
    p = equiv.plan(0, fresh, ref)
    assert p["params"]["fresh"] == ["g", "lam"] and p["params"]["ref"] == ["lam", "g"]
    tx = _texts(p)
    assert "exact Iff.rfl" in tx["eqA_u000_p10"][1] and not p["witnesses"] and not p["python_only"]
    acc = _exactly("incA_u000", "incB_u000", "perm_u000_p10", "incA_u000_p10", "incB_u000_p10", "eqA_u000_p10")
    res = {n: acc(n) or n.startswith(("pole_inc", "lc_inc", "lc_cover")) for n in tx}
    out = equiv.outcome(p, res)
    assert out["outcome"] == "UNDECIDED"
    assert out["perm"]["[1, 0]"] == {"perm": True, "incA": True, "incB": True, "eqA": True}
    p = equiv.plan(0, _first(fresh, "(2 : ℝ)", "(3 : ℝ)"), ref)
    assert "exact Iff.rfl" not in _texts(p)["eqA_u000_p10"][1]
    p = equiv.plan(0, ref["statement"], ref)
    acc = _exactly("incA_u000", "incB_u000", "eqA_u000", "perm_u000_p10", "incA_u000_p10", "incB_u000_p10")
    out = equiv.outcome(p, {n: acc(n) for n in _texts(p)})
    assert out["outcome"] == "MATCH"
    assert out["perm"] == {"[1, 0]": {"perm": True, "incA": True, "incB": True, "eqA": False}}


def test_binder_order_not_planned_for_k1():
    """v3b negative: a k = 1 unit has no permutation obligations (and no perm record); params are recorded."""
    out, p = _label(_units()[U13_KEY]["statement"], U13_KEY, _accept(("incB", "eqA", "wA")))
    assert "perm" not in p and "perm_note" not in p and not any("_p" in n for n, _, _ in p["items"])
    assert out["params"] == {"fresh": ["lam"], "fresh_types": ["ℝ"], "ref": ["lam"]} and "perm" not in out
    assert out["outcome"] == "MISMATCH"


def test_binder_order_entropy_swap():
    """v3b positive (k = 3): the entropy reference with uL / uR swapped. Five σ are planned; only [0, 2, 1] restates
    the reference (eqA_σ by `Iff.rfl`; the others move `0 < lam` onto uL or uR). Positionally MISMATCH terms
    differ (a term witness) -> BINDER-ORDER with perm [0, 2, 1]. A polarity MISMATCH (the swap, un-negated) has no
    incA / incB / eqA, so no σ and no BINDER-ORDER."""
    import equiv
    ref = _refs()[BLW_ENT]
    fresh = _swap(ref["statement"], ENT_SWAP)
    p = equiv.plan(0, fresh, ref)
    assert p["params"] == {"fresh": ["lam", "uR", "uL"], "fresh_types": ["ℝ", "ℝ", "ℝ"], "ref": ["lam", "uL", "uR"]}
    assert sorted(p["perm"]) == ["[0, 2, 1]", "[1, 0, 2]", "[1, 2, 0]", "[2, 0, 1]", "[2, 1, 0]"]
    tx = _texts(p)
    assert [k for k in p["perm"] if "exact Iff.rfl" in tx[p["perm"][k]["eqA"]][1]] == ["[0, 2, 1]"]
    wt = [w["name"] for w in p["witnesses"] if w["role"] == "T"]
    assert wt
    acc = _exactly("incA_u000", "incB_u000", *wt, "perm_u000_p021", "incA_u000_p021", "incB_u000_p021",
                   "eqA_u000_p021")
    out = equiv.outcome(p, {n: acc(n) for n in tx})
    assert out["outcome"] == "BINDER-ORDER" and out["binder_order"]["perm"] == [0, 2, 1]
    assert out["binder_order"]["base"] == {"outcome": "MISMATCH", "direction": "terms differ"}
    assert len(out["perm"]) == 5 and sum(all(v.values()) for v in out["perm"].values()) == 1
    out, p = _label(fresh[len("¬ ("):-1], BLW_ENT, _accept(("incA", "incB", "eqA", "pol_")))
    assert out["outcome"] == "MISMATCH" and out["direction"] == "polarity"
    assert "perm" not in p and "not planned" in out["perm_note"]


# ---------------------------------------------------------------- v3c: perm_σ, the σ normal form checked in Lean

def _perm_sides(p, key: str) -> tuple[str, str]:
    stmt = _texts(p)[p["perm"][key]["perm"]][0]
    left, right = stmt.split(") ↔ (", 1)
    return left[1:], right[:-1]


def _rnf_right(p) -> str:
    return _texts(p)[p["nf"]["rnf"]][0].split(") ↔ (", 1)[1][:-1]


def test_perm_sigma_entropy_swap():
    """v3c (B2-like): the entropy reference with uL / uR swapped. Every planned σ has perm_σ `NF_typed ↔ NF_σ`, the
    left side exactly the text fbt proves F equivalent to, the right side the σ-renamed normal form, by the fixed
    proof. For σ [0, 2, 1] NF_σ is the reference's own normal form (the right side of rnf). With all four σ
    obligations proved -> BINDER-ORDER, perm recorded; with perm_σ not proved -> MISMATCH, blocked σ recorded."""
    import equiv
    ref = _refs()[BLW_ENT]
    fresh = _swap(ref["statement"], ENT_SWAP)
    p = equiv.plan(0, fresh, ref)
    tx = _texts(p)
    assert tx[p["nf"]["fbt"]][0] == f"({fresh}) ↔ ({p['fbt_text']})"
    for key, obs in p["perm"].items():
        sigma = json.loads(key)
        assert set(obs) == {"perm", "incA", "incB", "eqA"}
        assert obs["perm"] == "perm_u000_p" + "".join(map(str, sigma))
        left, right = _perm_sides(p, key)
        assert left == p["fbt_text"] and right != left
        assert right.startswith("∃ (lam : ℝ), ∃ (uL : ℝ), ∃ (uR : ℝ), ")
        assert tx[obs["perm"]][1] == S.perm_proof(sigma, "exists")
    assert _perm_sides(p, "[0, 2, 1]")[1] == _rnf_right(p)
    assert S.perm_proof([0, 2, 1], "exists") == ("first | exact ⟨fun ⟨x0, x1, x2, hd⟩ => ⟨x0, x2, x1, hd⟩, "
                                                 "fun ⟨x0, x1, x2, hd⟩ => ⟨x0, x2, x1, hd⟩⟩ | " + S.PERM_FALLBACK)
    wt = [w["name"] for w in p["witnesses"] if w["role"] == "T"]
    three = ("incA_u000_p021", "incB_u000_p021", "eqA_u000_p021")
    out = equiv.outcome(p, {n: _exactly("incA_u000", "incB_u000", *wt, "perm_u000_p021", *three)(n) for n in tx})
    assert out["outcome"] == "BINDER-ORDER" and out["binder_order"]["perm"] == [0, 2, 1]
    assert out["perm"]["[0, 2, 1]"] == {"perm": True, "incA": True, "incB": True, "eqA": True}
    assert "binder_order_blocked" not in out
    out = equiv.outcome(p, {n: _exactly("incA_u000", "incB_u000", *wt, *three)(n) for n in tx})
    assert (out["outcome"], out["direction"]) == ("MISMATCH", "terms differ") and "binder_order" not in out
    assert out["perm"]["[0, 2, 1]"] == {"perm": False, "incA": True, "incB": True, "eqA": True}
    assert out["binder_order_blocked"]["sigmas"] == [[0, 2, 1]] and "perm_σ" in out["binder_order_blocked"]["detail"]


def test_perm_term_follows_sigma():
    """v3c: the generated proof term depends on σ, k and the quantifier only. A 3-cycle tells σ from σ⁻¹: for ∀ the
    forward direction feeds h the arguments in σ order and the converse in σ⁻¹ order; for ∃ the other way round."""
    assert S.perm_term([1, 2, 0], "forall") == ("⟨fun h x0 x1 x2 hd => h x1 x2 x0 hd, "
                                                "fun h x0 x1 x2 hd => h x2 x0 x1 hd⟩")
    assert S.perm_term([1, 2, 0], "exists") == ("⟨fun ⟨x0, x1, x2, hd⟩ => ⟨x2, x0, x1, hd⟩, "
                                                "fun ⟨x0, x1, x2, hd⟩ => ⟨x1, x2, x0, hd⟩⟩")
    assert S.perm_term([1, 0], "forall") == "⟨fun h x0 x1 hd => h x1 x0 hd, fun h x0 x1 hd => h x1 x0 hd⟩"
    with pytest.raises(ValueError):
        S.perm_term([0, 0], "forall")


def test_perm_sigma_k2_forall_and_exists():
    """v3c: the k = 2 synthetic swap (∀) and its negation (∃): perm_σ stated with the fixed proof of its quantifier,
    NF_σ the reference's own normal form; all four σ obligations proved -> BINDER-ORDER. Without perm_σ -> MISMATCH."""
    import equiv
    for neg in (False, True):
        ref_text = f"¬ ({K2_REF})" if neg else K2_REF
        ref = {**_k2_ref(), "statement": ref_text, "source_statement": ref_text}
        p = equiv.plan(0, _swap(ref_text, K2_SWAP), ref)
        assert list(p["perm"]) == ["[1, 0]"]
        tx = _texts(p)
        assert tx["perm_u000_p10"][1] == S.perm_proof([1, 0], "exists" if neg else "forall")
        left, right = _perm_sides(p, "[1, 0]")
        assert left == p["fbt_text"] and left.startswith("∃ (lam : ℝ)" if neg else "∀ (lam : ℝ)")
        assert right == _rnf_right(p) and right != left
        wits = [w["name"] for w in p["witnesses"]]
        assert wits
        four = ("perm_u000_p10", "incA_u000_p10", "incB_u000_p10", "eqA_u000_p10")
        out = equiv.outcome(p, {n: _exactly(*four, *wits)(n) for n in tx})
        assert out["outcome"] == "BINDER-ORDER" and out["binder_order"]["perm"] == [1, 0], neg
        out = equiv.outcome(p, {n: _exactly(*four[1:], *wits)(n) for n in tx})
        assert out["outcome"] == "MISMATCH" and out["binder_order_blocked"]["sigmas"] == [[1, 0]], neg


def test_perm_sigma_not_planned_for_k1():
    """v3c negative: a k = 1 unit states no perm_σ (nor any σ obligation)."""
    import equiv
    p = equiv.plan(0, _units()[U13_KEY]["statement"], _refs()[U13_KEY])
    assert "perm" not in p and not any(n.startswith("perm_") for n, _, _ in p["items"])
