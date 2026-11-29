"""Whether a Lean test may run `lake` on this machine (shared by tests/test_lean.py and its fast unit test)."""
from pathlib import Path


def has_local_mathlib(lean_dir: Path) -> bool:
    """lean/ has Mathlib here. Without it any local `lake` command would start a multi-GB download and a
    Mathlib compile, also with PHYSVERIFY_LEAN=vm (which only sends certificates to the build machine)."""
    return (Path(lean_dir) / ".lake/packages/mathlib").is_dir()
