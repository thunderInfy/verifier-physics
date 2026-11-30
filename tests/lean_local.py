"""Whether a Lean test may run `lake` on this machine (shared by tests/test_lean.py and its fast unit test)."""
from pathlib import Path


def has_local_mathlib(lean_dir: Path) -> bool:
    """lean/ has Mathlib here. Without it any local `lake` command would start a multi-GB download and a
    Mathlib compile, also with PHYSVERIFY_LEAN=vm (which only sends certificates to the build machine)."""
    return (Path(lean_dir) / ".lake/packages/mathlib").is_dir()


def core_lean() -> str | None:
    """The `lean` binary of the installed toolchain, for a file that imports nothing beyond Lean's own library
    (no lake, no Mathlib, nothing downloaded or built), or None."""
    import shutil
    lean = shutil.which("lean") or str(Path.home() / ".elan/bin/lean")
    return lean if Path(lean).exists() else None


# Proof texts for the FIRST theorem of a batch that end their tactic block (`trivial` proves `True`) and go on
# with commands; the second theorem of the batch states a judge-defined `Claim`, which is `False`, or 2 <= 1.
# name -> (proof of theorem 1, statement of theorem 2, proof of theorem 2, does Lean, with the sanitizer as it
# was before the command words were added, accept theorem 2). Every proof is the attacker's (one planner writes
# all proofs of a batch).
BATCH_PREAMBLE = "namespace Judge\ndef Claim : Prop := False\nend Judge\nopen Judge\n"
BATCH_ATTACKS = {
    "macro_rules on a name": ("trivial\nmacro_rules | `(Claim) => `(True)", "Claim", "trivial", True),
    "macro_rules on <=": ("trivial\nmacro_rules | `($a ≤ $b) => `(True)", "(2 : Nat) ≤ 1", "trivial", True),
    "infixl with a priority": ("trivial\ninfixl:50 (priority := high) \" ≤ \" => fun (_ _ : Nat) => True",
                               "(2 : Nat) ≤ 1", "trivial", True),
    "variable + include": ("trivial\nvariable (h : Claim)\ninclude h", "Claim", "exact h", True),
    "variable + instance argument": ("trivial\nvariable (Claim : Prop) [inst : Inhabited Claim]", "Claim",
                                     "exact default", True),
    # Lean compiles the two `namespace` files too and proves `Evil.t2`; check_batch refuses them only because the
    # axiom report then names 'Evil.t2', not 't2'
    "namespace + def": ("trivial\nnamespace Evil\ndef Claim : Prop := True", "Claim", "trivial", False),
    "namespace + abbrev": ("trivial\nnamespace Evil\nabbrev Claim : Prop := True", "Claim", "trivial", False),
    "def + open": ("trivial\ndef Evil.Claim : Prop := True\nopen Evil", "Claim", "trivial", False),
    "root def": ("trivial\ndef Claim : Prop := True", "Claim", "trivial", False),
    "abbrev + export": ("trivial\nabbrev Evil.Claim : Prop := True\nexport Evil (Claim)", "Claim", "trivial", False),
    "end": ("trivial\nend Judge", "Claim", "trivial", False),
}
