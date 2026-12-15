"""Revision 9 normalizers (normalize.py) and their use in equiv.py: the diagnostic's tests ported to the harness copy,
the form-keyed state clause, N2's refusals, and the invariant (an uncertified rewrite never gives a label: the unit
is decided on its raw text)."""

from __future__ import annotations

import json
import sys
from fractions import Fraction
from pathlib import Path

import pytest

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import equiv  # noqa: E402
import leanterm as T  # noqa: E402
import normalize as N  # noqa: E402

FW = HERE.parents[1] / "fresh-writer"            # the frozen arm S tree: its pilot run and data, read only
PILOT = FW / "runs" / "pilot" / "writer" / "s1"
REFS = json.loads((FW / "harness" / "data" / "references.json").read_text())["references"]

# the pilot writer's w10 statement (curried scalars) and the w10 reference's stencil form
W10 = ("∀ (lam : ℝ), Scheme.Conserves (fun (_ : ℝ) => True) (fun (_um2 um1 u0 up1 _up2 : ℝ) => -lam * (((u0 + up1) / 2 "
       "- (up1 - u0) / (2 * lam)) - ((um1 + u0) / 2 - (u0 - um1) / (2 * lam))))")
REF_W10 = ("∀ (lam : ℝ), 0 < lam → PhysVerify.Scheme.Conserves (fun q : Fin 1 → ℝ => True) (fun qm2 qm1 q0 qp1 qp2 : "
           "Fin 1 → ℝ => ((q0 0) - (lam * (((((1 : ℝ) * ((q0 0) + (qp1 0))) / (2 : ℝ)) - (((qp1 0) - (q0 0)) / ((2 : ℝ) "
           "* lam))) - ((((1 : ℝ) * ((qm1 0) + (q0 0))) / (2 : ℝ)) - (((q0 0) - (qm1 0)) / ((2 : ℝ) * lam)))))) - q0 0)")


def _pilot():
    s = json.loads((PILOT / "statements.json").read_text())
    m = json.loads((PILOT / "stage-manifest.json").read_text())["ids"]
    return {w: (s[w]["statement"], m[w]) for w in m}


# ---------------------------------------------------------------- ported from tests/test_fresh_writer_diag.py

def test_n1_lifts_conserves_by_position():
    out, c = N.normalize(W10, rules=("N1",))
    assert c == {"N1": 2, "N2": 0}
    t = T.parse(out)
    conserves = t[3]
    assert conserves[0] == "app" and conserves[1] == ("id", "Scheme.Conserves")
    d, g = conserves[2]
    assert d[2] == ((("q",), N.VEC1, "("),)
    assert g[2] == ((N.STENCIL, N.VEC1, "("),)
    free = T.free(g[3])
    assert {"qm1", "q0", "qp1", "lam"} == free
    assert not free & {"um1", "u0", "up1"}


def test_n1_index_map_is_positional_not_by_name():
    s = "Scheme.Conserves (fun (x : ℝ) => True) (fun (a b c d e : ℝ) => c - b)"
    out, _ = N.normalize(s, rules=("N1",))
    assert "((q0 0) - (qm1 0))" in out


def test_n1_lifts_the_given_state_out_of_the_parameters():
    out, c = N.normalize("∀ (lam u : ℝ), (u + u) / 2 - lam * (u - u) / 2 = u", rules=("N1",), state="u")
    assert c["N1"] == 1
    t = T.parse(out)
    assert t[2] == ((("lam",), N.REAL, "("),)
    inner = t[3]
    assert inner[0] == "bind" and inner[2] == ((("q",), N.VEC1, "("),)
    assert "u" not in T.free(inner[3])
    guard = inner[3][2]
    assert inner[3][1] == "→" and T.pr(guard) == "((fun (q : ((Fin 1) → ℝ)) => True) q)"


def test_n1_no_state_clause_without_a_state():
    # the harness copy has no default state name: without state_binder's choice nothing is lifted
    s = "∀ (lam u : ℝ), (u + u) / 2 - lam * (u - u) / 2 = u"
    assert N.normalize(s, rules=("N1",)) == (s, {"N1": 0, "N2": 0})


def test_negative_reference_form_unchanged():
    out, c = N.normalize(REF_W10)
    assert c == {"N1": 0, "N2": 0} and out == REF_W10


def test_negative_not_lifted():
    for s in ("∀ (lam : ℝ), Scheme.TVD (fun (w : Fin 5 → ℝ) => w 2 - lam * (w 2 - w 1))",
              "¬ (∀ (lam : ℝ), 0 < lam → ∀ (uL uR : ℝ), 0 ≤ uL * uR)",
              "Scheme.Conserves (fun (x : ℝ) => True) (fun (a b c : ℝ) => c - b)"):
        out, c = N.normalize(s, rules=("N1",))
        if s.startswith("Scheme.Conserves"):
            assert c["N1"] == 1 and "(fun (a b c : ℝ)" in out
        else:
            assert c == {"N1": 0, "N2": 0} and out == s


def test_capture_refused():
    with pytest.raises(N.NormalizeError):
        N.normalize("∀ (q u : ℝ), u = q", rules=("N1",), state="u")


def test_n2_reparametrizes_nu():
    s = "∀ (nu : ℝ), 0 ≤ nu → nu ≤ 1 → Scheme.NonnegComb (fun (w : Fin 5 → ℝ) => w 2 - nu * (w 2 - w 1))"
    out, c = N.normalize(s, Fraction(3, 2), rules=("N2",))
    assert c == {"N1": 0, "N2": 1}
    t = T.parse(out)
    assert t[2] == ((("lam",), N.REAL, "("),)
    assert "nu" not in T.free(t) and "lam" not in T.free(t)
    hyp2 = t[3][3][2]
    assert T.ev(T.subst(hyp2, {"lam": T.num(Fraction(2, 3))}), {}) is True


def test_n2_negative():
    s = "∀ (lam : ℝ), 0 ≤ lam → Scheme.NonnegComb (fun (w : Fin 5 → ℝ) => w 2 - lam * (w 2 - w 1))"
    assert N.normalize(s, Fraction(3, 2)) == (s, {"N1": 0, "N2": 0})
    with pytest.raises(N.NormalizeError):
        N.normalize("∀ (nu : ℝ), nu = lam", Fraction(2), rules=("N2",))
    # only the leading binder: a nu further in is left alone
    s = "∀ (lam nu : ℝ), nu = lam"
    assert N.normalize(s, Fraction(2), rules=("N2",)) == (s, {"N1": 0, "N2": 0})


# ---------------------------------------------------------------- what the rules are keyed on (revision 9)

def test_state_binder_on_the_pilot_units():
    # w04 (state among the parameters) and w05 (state alone, the reference's lam unused): the state is lifted
    p = _pilot()
    for w in ("w04", "w05"):
        text, key = p[w]
        assert N.state_binder(text, REFS[key]) == ("u", None), w
    # w07 (entropy: the reference keeps uL, uR as real parameters): no state clause, and N1 leaves it untouched
    text, key = p["w07"]
    assert REFS[key]["lean_check"] != "consistency"
    assert N.state_binder(text, REFS[key]) == (None, None)
    spec_of = equiv.Specs()
    n = equiv.normalization(6, text, key, REFS[key], spec_of)
    assert n["text"] == text and not n["N1"] and not n["N2"] and n["items"] == []


def test_state_binder_ignores_the_writers_name():
    # the same w04 statement with the state called s (or x): lifted the same way, by form
    text, key = _pilot()["w04"]
    for name in ("s", "x"):
        renamed = text.replace("∀ (lam u : ℝ)", f"∀ (lam {name} : ℝ)").replace("u", name)
        assert N.state_binder(renamed, REFS[key]) == (name, None)
        out, c = N.normalize(renamed, rules=("N1",), state=name)
        assert c["N1"] == 1 and name not in T.free(T.parse(out))
        assert out == N.normalize(text, rules=("N1",), state="u")[0]


def test_state_binder_refusals():
    text, key = _pilot()["w04"]
    ref = REFS[key]
    # two leftover binders: which one is the state is not decided by form, so nothing is lifted
    s, why = N.state_binder("∀ (lam u v : ℝ), u + v = u + v", ref)
    assert s is None and "2 fresh binders" in why
    # untyped leftover binder
    s, why = N.state_binder("∀ (lam : ℝ), ∀ u, u = u", ref)
    assert s is None and "not typed" in why
    # the reference's own text: nothing left over
    assert N.state_binder(ref["statement"], ref) == (None, None)
    # a nu parameter counts as the reference's lam (N2 maps it)
    assert N.state_binder("∀ (nu u : ℝ), u = u", ref) == ("u", None)


@pytest.mark.parametrize("spec, a, why", [
    ({"params": {"a": "3/2"}}, Fraction(3, 2), None),
    ({"params": {"a": "-1"}}, Fraction(-1), None),
    ({"params": {"a": 2}}, Fraction(2), None),
    ({"params": {"a": "0"}}, None, "params.a is 0"),
    ({"params": {}}, None, "the spec has no params.a"),
    ({}, None, "the spec has no params.a"),
    ({"params": {"a": "sqrt(2)"}}, None, "not a literal rational"),
    ({"params": {"a": 1.5}}, None, "not a literal rational"),
])
def test_spec_a(spec, a, why):
    got, w = N.spec_a(spec)
    assert got == a
    assert (w is None) if why is None else (why in w)


def test_n2_takes_a_from_the_spec_never_from_the_text():
    text, key = _pilot()["w06"]          # the writer's text contains (3 / 2 : ℝ); a comes from the spec
    n = equiv.normalization(5, text, key, REFS[key], lambda k: {"params": {"a": "3/2"}})
    assert n["N2"] and n["a"] == "3/2" and [x[0] for x in n["items"]] == ["n2_u005"]
    n = equiv.normalization(5, text, key, REFS[key], lambda k: {"params": {"a": "0"}})
    assert not n["N2"] and n["text"] == text and n["items"] == [] and n["notes"] == ["N2 refused: params.a is 0"]
    n = equiv.normalization(5, text, key, REFS[key], lambda k: {"params": {}})
    assert not n["N2"] and n["notes"] == ["N2 refused: the spec has no params.a"]
    n = equiv.normalization(5, text, key, REFS[key], lambda k: None)
    assert not n["N2"] and n["notes"] == ["N2 refused: no spec found for the unit"]


def test_the_port_reproduces_the_diagnostic_texts():
    """The harness normalizer on the 10 frozen pilot statements gives the diagnostic's normalized texts byte for
    byte (runs/pilot/diagnostic/normalized-statements.json), with the spec's a."""
    diag = json.loads((FW / "runs/pilot/diagnostic/normalized-statements.json").read_text())
    spec_of = equiv.Specs()
    for i, (w, (text, key)) in enumerate(sorted(_pilot().items())):
        n = equiv.normalization(i, text, key, REFS[key], spec_of)
        assert n["text"] == diag[w]["statement"], w


def test_certificate_items():
    text, key = _pilot()["w08"]
    n = equiv.normalization(7, text, key, REFS[key], lambda k: {"params": {"a": "1"}})
    assert n["N1"] and not n["N2"]
    (name, stmt, proof), = n["items"]
    assert name == "n1_u007" and stmt == f"({text}) ↔ ({n['text']})" and proof == N.N1_TAC
    assert "conserves_lift" in N.LEMMAS and "fin1_state_unlift" in N.LEMMAS and "courant_rescale" in N.LEMMAS
    import leanrun
    assert N.LEMMAS in leanrun.preamble(leanrun.HEARTBEATS)


# ---------------------------------------------------------------- the invariant: no label on an uncertified rewrite

def _drop_hypothesis(i, fresh, key, ref, spec_of):
    """A deliberately wrong normalizer: it removes the writer's first hypothesis `0 ≤ nu → ` and renames nothing.
    Its certificate `F ↔ N(F)` is false."""
    bad = fresh.replace("0 ≤ nu → ", "", 1)
    assert bad != fresh
    return {"text": bad, "N1": True, "N2": False, "notes": [],
            "items": [(f"n1_u{i:03d}", f"({fresh}) ↔ ({bad})", N.N1_TAC)]}


def _no_normalizer(i, fresh, key, ref, spec_of):
    return {"text": fresh, "N1": False, "N2": False, "notes": [], "items": []}


def _stub_lean(monkeypatch, answer):
    seen = []

    def run(items, heartbeats=None, log=None, stats=None, timeout=None):
        seen.extend(items)
        if stats is not None:
            stats["lean_files"] = 1
        return {name: answer(name) for name, _, _ in items}
    monkeypatch.setattr(equiv.leanrun, "run", run)
    monkeypatch.setattr(equiv, "accepted_texts", lambda: {})
    return seen


def test_fallback_to_raw_when_the_certificate_fails(monkeypatch):
    """Simulated Lean: every obligation of the normalized plan `u000n` proved (it would be MATCH), the raw plan's
    `eqA` not, and the certificate not proved. The unit must be decided on the raw plan."""
    text, key = _pilot()["w06"]
    st = {key: {"statement": text, "ref": key}}

    def answer(name):
        if name.startswith("n1_"):
            return False                               # the wrong rewrite is not certified
        if "u000n" in name:                            # the rewritten plan would say MATCH
            return name.startswith(("elab", "fnf", "fbt", "rnf", "incA", "incB", "eqA"))
        return name.startswith(("elab", "fnf", "fbt", "rnf", "incA", "incB"))
    seen = _stub_lean(monkeypatch, answer)
    out = equiv.run(st, REFS, 1, spec_of=lambda k: None, normalizer=_drop_hypothesis)
    u = out["units"][key]
    assert any(n == "n1_u000" for n, _, _ in seen)
    assert u["normalized"] == {"N1": True, "N2": False, "certified": False, "fallback": True}
    assert u["certificates"] == {"n1_u000": False}
    assert u["outcome"] != "MATCH"
    raw = equiv.run(st, REFS, 1, spec_of=lambda k: None, normalizer=_no_normalizer)["units"][key]
    assert {k: v for k, v in u.items() if k not in ("normalized", "normalized_text", "certificates")} == \
        {k: v for k, v in raw.items() if k != "normalized"}
    assert out["normalizer"]["uncertified"] == [key] and out["normalizer"]["escapes"] == []
    # the same answers with the certificate proved: the rewritten plan decides (here MATCH)
    _stub_lean(monkeypatch, lambda n: True if n.startswith("n1_") else answer(n))
    u2 = equiv.run(st, REFS, 1, spec_of=lambda k: None, normalizer=_drop_hypothesis)["units"][key]
    assert u2["normalized"]["certified"] is True and u2["outcome"] == "MATCH"


def test_escape_counter(monkeypatch):
    # a unit no normalizer rewrites and whose outcome is STRUCTURE_DIFFERS is an escape
    text, key = _pilot()["w07"]
    _stub_lean(monkeypatch, lambda n: n.startswith(("elab", "fnf", "fbt", "rnf")))
    st = {key: {"statement": "¬ (∀ (lam : ℝ), 0 < lam → ∀ (uL : ℝ), 0 ≤ uL)", "ref": key}}
    out = equiv.run(st, REFS, 1, spec_of=lambda k: None)
    u = out["units"][key]
    assert u["outcome"] == "STRUCTURE_DIFFERS" and u["normalized"]["N1"] is False
    assert out["normalizer"]["escapes"] == [key]


LEAN_READY = (HERE.parents[3] / "lean" / ".lake" / "packages" / "mathlib").is_dir()


@pytest.mark.skipif(not LEAN_READY, reason="needs Mathlib built in lean/ (lake exe cache get)")
def test_fallback_in_lean():
    """With Lean: the wrong rewrite's certificate is not proved, and the unit's label is the one the raw text gets
    with no normalizer at all (w06 of the pilot; the raw route gives MISMATCH)."""
    text, key = _pilot()["w06"]
    st = {key: {"statement": text, "ref": key}}
    bad = equiv.run(st, REFS, equiv.leanrun.HEARTBEATS, spec_of=lambda k: None, normalizer=_drop_hypothesis)
    raw = equiv.run(st, REFS, equiv.leanrun.HEARTBEATS, spec_of=lambda k: None, normalizer=_no_normalizer)
    ub, ur = bad["units"][key], raw["units"][key]
    assert ub["certificates"] == {"n1_u000": False} and ub["normalized"]["fallback"] is True
    assert (ub["outcome"], ub.get("direction")) == (ur["outcome"], ur.get("direction"))
    assert ub.get("obligations") == ur.get("obligations")
