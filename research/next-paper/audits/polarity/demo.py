"""Polarity audit (REPORT.md), the defect itself: equiv.plan sets step2 = polarity for pairs that are equivalent, and
base_outcome then labels them MISMATCH polarity as soon as elab / fnf / rnf are proved. The Lean answers are
simulated (every obligation proved); no Lean is run, and the harness is only imported, not changed.

Usage, from the repository root: uv run python research/next-paper/audits/polarity/demo.py
"""
import sys
from pathlib import Path

H = Path(__file__).resolve().parents[2] / "fresh-writer" / "harness"
sys.path.insert(0, str(H))
import equiv  # noqa: E402

PAIRS = {
    "the brief's example": ("∀ x : ℝ, 0 ≤ x → ¬ (x < 0)", "∀ x : ℝ, 0 ≤ x → 0 ≤ x"),
    "de Morgan": ("∀ x : ℝ, 0 ≤ x → ¬ (x < 0 ∨ x + 1 < 0)", "∀ x : ℝ, 0 ≤ x → (0 ≤ x ∧ 0 ≤ x + 1)"),
    "same literal (control)": ("∀ x : ℝ, 0 ≤ x → ¬ (x < 0)", "∀ x : ℝ, 0 ≤ x → ¬ (x < 0)"),
}
for name, (f, r) in PAIRS.items():
    ref = {"statement": r, "lean_check": "positivity"}
    p = equiv.plan(0, f, ref, elig={"pole": False, "lamconv": False})
    names = [i[0] for i in p["items"]]
    o = equiv.base_outcome(p, {n: True for n in names})
    print(f"{name}:\n  F = {f}\n  R = {r}\n  step2 = {p['step2']}\n  obligations = {names}\n"
          f"  label with every obligation proved = {o['outcome']} {o.get('direction')}")
