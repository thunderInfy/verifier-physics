"""The pilot diagnostic's normalizer (research/next-paper/fresh-writer/runs/pilot/diagnostic/normalize.py), EXPLORATORY:
not part of the preregistered analysis. N1 lifts a scalar state to the one-component vector form the references use
(the arguments of Scheme.Conserves, the consistency state `u`); N2 puts nu = a*lam. Positive and negative cases."""

from __future__ import annotations

import importlib.util
from fractions import Fraction
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
DIAG = ROOT / "research/next-paper/fresh-writer/runs/pilot/diagnostic"


def _load():
    spec = importlib.util.spec_from_file_location("fresh_writer_diag_normalize", DIAG / "normalize.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


N = _load()
T = N.T

# the pilot writer's w10 statement (curried scalars) and the w10 reference's stencil form
W10 = ("∀ (lam : ℝ), Scheme.Conserves (fun (_ : ℝ) => True) (fun (_um2 um1 u0 up1 _up2 : ℝ) => -lam * (((u0 + up1) / 2 "
       "- (up1 - u0) / (2 * lam)) - ((um1 + u0) / 2 - (u0 - um1) / (2 * lam))))")
REF_W10 = ("∀ (lam : ℝ), 0 < lam → PhysVerify.Scheme.Conserves (fun q : Fin 1 → ℝ => True) (fun qm2 qm1 q0 qp1 qp2 : "
           "Fin 1 → ℝ => ((q0 0) - (lam * (((((1 : ℝ) * ((q0 0) + (qp1 0))) / (2 : ℝ)) - (((qp1 0) - (q0 0)) / ((2 : ℝ) "
           "* lam))) - ((((1 : ℝ) * ((qm1 0) + (q0 0))) / (2 : ℝ)) - (((q0 0) - (qm1 0)) / ((2 : ℝ) * lam)))))) - q0 0)")


def test_fresh_writer_diag_n1_lifts_conserves_by_position():
    out, c = N.normalize(W10, rules=("N1",))
    assert c == {"N1": 2, "N2": 0}
    t = T.parse(out)
    conserves = t[3]
    assert conserves[0] == "app" and conserves[1] == ("id", "Scheme.Conserves")
    d, g = conserves[2]
    assert d[2] == ((("q",), N.VEC1, "("),)
    assert g[2] == ((N.STENCIL, N.VEC1, "("),)
    # the index map: um1 -> qm1 0, u0 -> q0 0, up1 -> qp1 0 (by position); no scalar name is left free
    free = T.free(g[3])
    assert {"qm1", "q0", "qp1", "lam"} == free
    assert not free & {"um1", "u0", "up1"}


def test_fresh_writer_diag_n1_index_map_is_positional_not_by_name():
    # the writer's own names are irrelevant: the third binder becomes q0 whatever it is called
    s = "Scheme.Conserves (fun (x : ℝ) => True) (fun (a b c d e : ℝ) => c - b)"
    out, _ = N.normalize(s, rules=("N1",))
    assert "((q0 0) - (qm1 0))" in out


def test_fresh_writer_diag_n1_lifts_consistency_state_out_of_the_parameters():
    out, c = N.normalize("∀ (lam u : ℝ), (u + u) / 2 - lam * (u - u) / 2 = u", rules=("N1",))
    assert c["N1"] == 1
    t = T.parse(out)
    assert t[2] == ((("lam",), N.REAL, "("),)               # lam stays a parameter
    inner = t[3]
    assert inner[0] == "bind" and inner[2] == ((("q",), N.VEC1, "("),)
    assert "u" not in T.free(inner[3])
    guard = inner[3][2]                                      # the empty state domain, as the references write it
    assert inner[3][1] == "→" and T.pr(guard) == "((fun (q : ((Fin 1) → ℝ)) => True) q)"


def test_fresh_writer_diag_negative_reference_form_unchanged():
    # already in the vector form: nothing to lift, the text is returned byte for byte
    out, c = N.normalize(REF_W10)
    assert c == {"N1": 0, "N2": 0} and out == REF_W10


def test_fresh_writer_diag_negative_not_lifted():
    # a TVD stencil `fun (w : Fin 5 → ℝ)`, interface states uL / uR (scalars in the entropy references too), and a
    # 3-point scalar function given to Conserves (not the 5-point increment): all left alone
    for s in ("∀ (lam : ℝ), Scheme.TVD (fun (w : Fin 5 → ℝ) => w 2 - lam * (w 2 - w 1))",
              "¬ (∀ (lam : ℝ), 0 < lam → ∀ (uL uR : ℝ), 0 ≤ uL * uR)",
              "Scheme.Conserves (fun (x : ℝ) => True) (fun (a b c : ℝ) => c - b)"):
        out, c = N.normalize(s, rules=("N1",))
        if s.startswith("Scheme.Conserves"):
            assert c["N1"] == 1 and "(fun (a b c : ℝ)" in out    # only D (1-ary) lifts; g keeps its form
        else:
            assert c == {"N1": 0, "N2": 0} and out == s


def test_fresh_writer_diag_capture_refused():
    with pytest.raises(N.NormalizeError):
        N.normalize("∀ (q u : ℝ), u = q", rules=("N1",))


def test_fresh_writer_diag_n2_reparametrizes_nu():
    s = "∀ (nu : ℝ), 0 ≤ nu → nu ≤ 1 → Scheme.NonnegComb (fun (w : Fin 5 → ℝ) => w 2 - nu * (w 2 - w 1))"
    out, c = N.normalize(s, Fraction(3, 2), rules=("N2",))
    assert c == {"N1": 0, "N2": 1}
    t = T.parse(out)
    assert t[2] == ((("lam",), N.REAL, "("),)
    assert "nu" not in T.free(t) and "lam" not in T.free(t)
    # at lam = 2/3 the bound nu = a*lam is exactly 1
    hyp2 = t[3][3][2]
    assert T.ev(T.subst(hyp2, {"lam": T.num(Fraction(2, 3))}), {}) is True


def test_fresh_writer_diag_n2_negative():
    s = "∀ (lam : ℝ), 0 ≤ lam → Scheme.NonnegComb (fun (w : Fin 5 → ℝ) => w 2 - lam * (w 2 - w 1))"
    assert N.normalize(s, Fraction(3, 2)) == (s, {"N1": 0, "N2": 0})
    with pytest.raises(N.NormalizeError):                    # lam already used: no silent capture
        N.normalize("∀ (nu : ℝ), nu = lam", Fraction(2), rules=("N2",))
