"""DEV ONLY: package the 13.5 fixture benchmark/stepmap/equivalent/composition_heun.py as a small fake Python
repository, for the dry run of the clean-room adapter writer (benchmark/adapters_r5/dry_run.md). Not a population
repository; nothing here is part of round 5's results.

    uv run python benchmark/adapters_r5/dev/make_fake_repo.py GIT_DIR
    uv run python benchmark/adapters_r5/make_adapter_inputs.py dev --repo-dir GIT_DIR --commit HEAD \
        --function HalfStepHeun --out benchmark/adapters_r5/dev/inputs/halfheun

The fixture's two functions (heun, step) are copied verbatim from its source (ast segments; the docstring with the
tableau and the EXPECTED block are not copied), step renamed to two_half_steps. Around them: an integrator class
whose step() method calls it once, a solve() loop, and test/docs/examples files that the input builder's rule S
cuts. The commit is deterministic (fixed author, committer, dates and message), so the dev input folder is
reproducible byte for byte.
"""
import ast
import os
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
FIXTURE = ROOT / "benchmark/stepmap/equivalent/composition_heun.py"


def fixture_functions() -> str:
    text = FIXTURE.read_text()
    tree = ast.parse(text)
    segs = {n.name: ast.get_source_segment(text, n) for n in tree.body if isinstance(n, ast.FunctionDef)}
    assert set(segs) == {"heun", "step"}, segs.keys()
    return segs["heun"] + "\n\n\n" + segs["step"].replace("def step(", "def two_half_steps(", 1) + "\n"


FILES = {
    "README.md": "# halfheun\n\nA tiny time-integration package.\n",
    "halfheun/__init__.py": "from .integrators import HalfStepHeun, solve\n\n__all__ = [\"HalfStepHeun\", \"solve\"]\n",
    "halfheun/kernels.py": '"""Stage kernels."""\n\n\n',
    "halfheun/integrators.py": '''"""Integrators."""
from .kernels import two_half_steps


class HalfStepHeun:
    """Fixed-step integrator for du/dt = rhs(t, u)."""

    def __init__(self, rhs, t0, u0, dt):
        self.rhs = rhs
        self.t = t0
        self.u = u0
        self.dt = dt

    def step(self):
        self.u = two_half_steps(self.t, self.u, self.dt, self.rhs)
        self.t = self.t + self.dt
        return self.u


def solve(rhs, u0, t0, t1, dt):
    """Integrate from t0 to t1 with HalfStepHeun; returns the list of states."""
    it = HalfStepHeun(rhs, t0, u0, dt)
    out = [u0]
    while it.t + dt <= t1:
        out.append(it.step())
    return out
''',
    "tests/test_integrators.py": "from halfheun import solve\n\n\ndef test_solve():\n"
                                 "    assert len(solve(lambda t, u: -u, 1.0, 0.0, 1.0, 0.5)) == 3\n",
    "docs/conf.py": "project = 'halfheun'\n",
    "docs/index.md": "# halfheun\n\nUse `HalfStepHeun(rhs, t0, u0, dt).step()`.\n",
    "examples/decay.py": "from halfheun import solve\nprint(solve(lambda t, u: -u, 1.0, 0.0, 1.0, 0.1)[-1])\n",
    "pyproject.toml": "[project]\nname = \"halfheun\"\nversion = \"0.0.1\"\n",
}


def main(argv):
    d = Path(argv[0])
    if d.exists() and any(d.iterdir()):
        raise SystemExit(f"{d} exists and is not empty")
    files = dict(FILES)
    files["halfheun/kernels.py"] += fixture_functions()
    for p, t in files.items():
        (d / p).parent.mkdir(parents=True, exist_ok=True)
        (d / p).write_text(t)
    env = dict(os.environ, GIT_AUTHOR_NAME="dev", GIT_AUTHOR_EMAIL="dev@example.invalid", GIT_COMMITTER_NAME="dev",
               GIT_COMMITTER_EMAIL="dev@example.invalid", GIT_AUTHOR_DATE="2026-12-06T00:00:00Z",
               GIT_COMMITTER_DATE="2026-12-06T00:00:00Z", GIT_CONFIG_GLOBAL="/dev/null", GIT_CONFIG_NOSYSTEM="1")
    for cmd in (["init", "-q", "-b", "main"], ["add", "-A"], ["commit", "-q", "-m", "halfheun (dev fixture repo)"]):
        subprocess.run(["git", "-C", str(d), *cmd], check=True, env=env)
    print(subprocess.run(["git", "-C", str(d), "rev-parse", "HEAD"], capture_output=True, text=True,
                         check=True).stdout.strip())
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
