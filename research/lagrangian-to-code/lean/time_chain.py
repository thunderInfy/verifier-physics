"""MEASUREMENT: what the evaluator of StepBoundEval.lean costs in the kernel on the program of a chain, and where it gives up.

    uv run python research/lagrangian-to-code/lean/time_chain.py [--write]

It writes the program of coupled_chain.py (sextic, the same operation order) as a `Prog`, unrolled, for n particles and J
iterations, and lets the kernel evaluate `execB` on it by `decide +kernel`. Every case is one Lean file, one after the other.
The time of a file without a case is subtracted.

Two sets of windows for the inputs:
* small: |q_i| <= 1/4, |p_i| <= 1/2. Only to measure the time: the evaluator gets through.
* honest: what H <= 2 gives, |r_b| <= 333853/2^18 and |p_i| <= 2049/1024 (the numbers of s_E1 in StepBoundS.lean), and for
  q_i, whose distance to the nearer wall is k bonds, |q_i| <= k * 333853/2^18.
  `state r` is the same with the bond lengths as the state, s_b = r_b + h*(m_b - m_(b-1)): it never reads q.
A case says what the evaluator answers: `true` (every result has an error of at most 2^-40) or `false` (no answer, or a
larger error). The kernel proves the answer in both cases.

The last part prints, by `#eval` (a calculation, not a proof), the largest bound and the largest error the evaluator gives
for D and for the results with the honest windows. Times are one run each, on a machine shared with other jobs.

Variables: q_i = i, p_i = n+i, h = 2n, then m_i, y_i, r_b, s_b, D_b.
"""
import argparse
import importlib.util
import json
import os
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("check_coupled_for_time", HERE / "check_coupled.py")
coupled = importlib.util.module_from_spec(spec)
spec.loader.exec_module(coupled)
step = coupled.step

RECORD = HERE / "time_chain.json"
R_TOP, P_TOP = (333853, 18), (2049, 10)                                    # numerator, power of two below
CASES = [("small", "q", n, J) for n, J in ((2, 1), (3, 1), (3, 4), (3, 13), (3, 18), (8, 1), (8, 4), (8, 13), (32, 1))] \
    + [("honest", "q", 3, 1), ("honest", "q", 3, 13), ("honest", "r", 3, 1), ("honest", "r", 3, 13)]


def var(i: int) -> str:
    return f"(.var {i})"


def op(kind: str, a: str, b: str) -> str:
    return f"(.{kind} {a} {b})"


def lit(num: int, den: int) -> str:
    return f"(.lit (({num} : ℚ) / {den}))"


def slope(r: str, s: str) -> str:
    rr, ss = op("mul", r, r), op("mul", s, s)
    six = op("add", op("add", op("mul", rr, rr), op("mul", rr, ss)), op("mul", ss, ss))
    inner = op("add", op("mul", lit(1, 4), op("add", rr, ss)), op("mul", lit(1, 8), six))
    return op("mul", op("add", r, s), op("add", lit(1, 2), inner))


def program(n: int, J: int, state: str) -> tuple[list[tuple[int, str]], list[int]]:
    """The assignments, and the variables that hold the results. `state` r: the variables r_b are inputs, q is not read."""
    q, p, h, m, y = (lambda i: i), (lambda i: n + i), 2 * n, (lambda i: 2 * n + 1 + i), (lambda i: 3 * n + 1 + i)
    r, s, D = (lambda b: 4 * n + 1 + b), (lambda b: 5 * n + 2 + b), (lambda b: 6 * n + 3 + b)

    def stretch(x, b: int) -> str:
        return var(x(0)) if b == 0 else f"(.neg {var(x(n - 1))})" if b == n else op("sub", var(x(b)), var(x(b - 1)))

    def moved(b: int) -> str:
        return op("add", var(r(b)), op("mul", var(h), stretch(m, b)))

    out = [(r(b), stretch(q, b)) for b in range(n + 1)] if state == "q" else []
    out += [(m(i), var(p(i))) for i in range(n)]
    for _ in range(J):
        if state == "q":
            out += [(y(i), op("add", var(q(i)), op("mul", var(h), var(m(i))))) for i in range(n)]
        out += [(s(b), stretch(y, b) if state == "q" else moved(b)) for b in range(n + 1)]
        out += [(D(b), slope(var(r(b)), var(s(b)))) for b in range(n + 1)]
        out += [(m(i), op("sub", var(p(i)), op("mul", op("mul", lit(1, 2), var(h)), op("sub", var(D(i)), var(D(i + 1))))))
                for i in range(n)]
    if state == "q":
        out += [(q(i), op("add", var(q(i)), op("mul", var(h), var(m(i))))) for i in range(n)]
    else:
        out += [(r(b), moved(b)) for b in range(n + 1)]
    out += [(p(i), op("sub", op("mul", lit(2, 1), var(m(i))), var(p(i)))) for i in range(n)]
    return out, [q(i) if state == "q" else r(i) for i in range(n)] + [p(i) for i in range(n)]


def operations(prog: list) -> int:
    return sum(e.count(k) for _, e in prog for k in ("(.add", "(.sub", "(.mul"))


def windows(kind: str, state: str, n: int) -> list[tuple[int, int]]:
    """(variable, bound in units of 2^-80)."""
    size = lambda num, two: num << 80 - two                                                     # noqa: E731
    if kind == "small":
        return [(i, size(1, 2)) for i in range(n)] + [(n + i, size(1, 1)) for i in range(n)]
    places = [(i, min(i + 1, n - i) * size(*R_TOP)) for i in range(n)] if state == "q" else \
        [(4 * n + 1 + b, size(*R_TOP)) for b in range(n + 1)]
    return places + [(n + i, size(*P_TOP)) for i in range(n)]


def source(kind: str, state: str, n: int, J: int, answer: bool) -> tuple[str, int, int]:
    prog, results = program(n, J, state)
    box = "\n".join(f"  | {i} => some ⟨-{w}, {w}, 0⟩" for i, w in windows(kind, state, n))
    text = f"""import StepBoundEval
namespace {step.SPACE}
open PhysVerify PhysVerify.Expr PhysVerify.MidpointRounding
def chain : Prog := [{", ".join(f"({x}, {e})" for x, e in prog)}]
def box : ℕ → Option Bd
{box}
  | {2 * n} => some ⟨{1 << 77}, {1 << 77}, 0⟩
  | _ => none
def small (B : ℕ → Option Bd) (i : ℕ) : Bool := match B i with
  | some b => decide (b.err ≤ 2 ^ 40)
  | none => false
theorem answer : (match execB chain box with
  | some B => {results}.all (small B)
  | none => false) = {str(answer).lower()} := by decide +kernel
end {step.SPACE}
"""
    return text, operations(prog), len(prog)


def shown(state: str, n: int, J: int) -> tuple[str, str]:
    """Definitions and an #eval that prints [bound of D, error of D, bound of the results, error of them], errors in u."""
    text, name = source("honest", state, n, J, True)[0], f"{state}{n}_{J}"
    defs = text.split("PhysVerify.MidpointRounding\n")[1].split("def small")[0]
    defs = defs.replace("def chain", f"def chain_{name}").replace("def box", f"def box_{name}")
    ends = [f"top B {list(range(6 * n + 3, 7 * n + 4))}", f"top B {program(n, J, state)[1]}"]
    return name, defs + f"#eval (execB chain_{name} box_{name}).map fun B => ({', '.join(ends)})\n"


SHOWN = [("q", 3, 1), ("r", 3, 1), ("q", 8, 1), ("r", 8, 1), ("q", 3, 13), ("r", 3, 13)]
TOP = """/-- The largest bound, in thousandths, and the largest error, in units of 2^-53. -/
def top (B : ℕ → Option Bd) (l : List ℕ) : ℤ × ℤ := l.foldl (fun t i => match B i with
  | some b => (max t.1 (max b.hi (-b.lo) * 1000 / 2 ^ 80), max t.2 (b.err / 2 ^ 27))
  | none => t) (0, 0)
"""


def errors(folder: Path, env: dict) -> dict:
    parts = [shown(*c) for c in SHOWN]
    head = f"import StepBoundEval\nnamespace {step.SPACE}\nopen PhysVerify PhysVerify.Expr PhysVerify.MidpointRounding\n"
    run = step.lean(folder, "Errors", head + TOP + "".join(x for _, x in parts) + f"end {step.SPACE}\n", env)
    if run["exit"]:
        raise SystemExit(run["output"][-2000:])
    return dict(zip((name for name, _ in parts), run["output"].strip().splitlines(), strict=True))


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--write", action="store_true", help="record the times in time_chain.json")
    a = ap.parse_args()
    rows = []
    with tempfile.TemporaryDirectory() as tmp:
        folder = Path(tmp)
        libs = [tmp, str(step.LEAN / ".lake/build/lib/lean"),
                *map(str, sorted((step.LEAN / ".lake/packages").resolve().glob("*/.lake/build/lib/lean")))]
        env = os.environ | {"LEAN_PATH": os.pathsep.join(libs)}
        run = step.lean(folder, "StepBoundEval", step.HEADERS["StepBoundEval"] + step.text_of("StepBoundEval"), env)
        if run["exit"]:
            return step.refuse("StepBoundEval", run["output"])
        empty = [step.lean(folder, "Empty", "import StepBoundEval\n", env) for _ in range(3)]
        base, base_kb = min(r["wall_s"] for r in empty), min(r["peak_kb"] for r in empty)
        for kind, state, n, J in CASES:
            for answer in (kind == "small" or state == "r", kind != "small" and state != "r"):
                text, ops, statements = source(kind, state, n, J, answer)
                try:
                    run = step.lean(folder, "Case", text, env)
                except subprocess.TimeoutExpired:
                    run = {"exit": "timeout", "wall_s": None, "peak_kb": 0, "output": ""}
                if run["exit"] in (0, "timeout"):
                    break
            else:
                return step.refuse(f"{kind} {state} n={n} J={J}: neither answer is proved", run["output"][-2000:])
            rows.append({"windows": kind, "state": state, "n": n, "J": J, "operations": ops, "statements": statements,
                         "answer": answer if run["exit"] == 0 else "timeout",
                         "seconds": None if run["wall_s"] is None else round(run["wall_s"] - base, 2),
                         "extra_gb": round((run["peak_kb"] - base_kb) / 1024 ** 2, 2)})
            print(rows[-1], flush=True)
        found = errors(folder, env)
        for name, line in found.items():
            print(f"{name}: ((bound of D * 1000, error of D / u), (the same for the results)) = {line}")
    if a.write:
        RECORD.write_text(json.dumps({"base_s": base, "cpus": os.cpu_count(), "rows": rows, "errors": found}, indent=1) + "\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())
