"""The chain of `pipeline.py` for the harmonic oscillator, with a step size h that is chosen from a tolerance.

`python -m physverify.pipeline FILE.json --out DIR` comes here for the rule `midpoint` if the file has the key
`accuracy`: the frequency w, the start q0, p0, a final time T and a relative tolerance tol. The command then picks h, and
row 8 says that the rounded program stays within tol of the true solution at every time n h <= T.

The search for h is not trusted. Lean checks the numbers it returns (`choice_ok`) and applies a theorem that holds for
every choice that passes (`accuracy_of_choice` in StepChoice.lean). A bad choice makes row 8 UNKNOWN, not wrong.
"""
from __future__ import annotations

import json
import math
import re
import shutil
import subprocess
from collections.abc import Callable
from dataclasses import dataclass, fields
from decimal import ROUND_CEILING, Context, Decimal
from fractions import Fraction
from functools import cached_property
from pathlib import Path

import mpmath

from . import pipeline
from .kernel import Kernel, run_float
from .pipeline import LEAN, STATEMENT, TEST_FAILED, UNKNOWN, VERIFIED, Item, Refused, Row

FILES = tuple(pipeline.LINKS_LEAN.with_name(f) for f in ("MidpointAccuracy.lean", "StepChoice.lean"))
# One line for the imports added here: `pipeline._lines` counts the lines above a theorem with pipeline.MODULES.
MODULES = pipeline.MODULES + "".join(f" import {m}" for m in (
    "Mathlib.Analysis.Calculus.Deriv.MeanValue", "Mathlib.Analysis.Complex.Trigonometric",
    "Mathlib.Analysis.SpecialFunctions.Trigonometric.ArctanDeriv",
    "Mathlib.Analysis.SpecialFunctions.Trigonometric.Bounds", "Mathlib.Tactic"))
KEYS = ("w", "q0", "p0", "T", "tol")
NUMBER = re.compile(r"[+-]?[0-9]+(/[0-9]+|(\.[0-9]+)?([eE][+-]?[0-9]{1,3})?)")
H_MIN, MAX_STEPS = Fraction(1, 1024), 2 ** 45
ROUNDING = Fraction(20, 2 ** 53)            # per step, 20 u in trajectory_error_le
RUN_LIMIT, SAMPLES = 10 ** 6, 10 ** 4       # of the measured run
NEED = ["choice_ok", "h_is_double", "w_is_double", "accuracy", "accuracy_not_empty", "text_to_accuracy"]


# ---------------------------------------------------------------- input

def number(name: str, text) -> Fraction:
    if not isinstance(text, str) or len(text) > 400 or not NUMBER.fullmatch(text):
        raise Refused(f"{name} must be a finite number in quotes, a fraction or a decimal like \"1/8\" or \"0.125\"; "
                      f"got {str(text)[:60]!r}")
    try:
        return Fraction(text)
    except ZeroDivisionError as ex:
        raise Refused(f"{name} = {text!r} divides by zero") from ex


def double(name: str, x: Fraction) -> Fraction:
    """The nearest double, exactly."""
    try:
        return Fraction(float(x))
    except OverflowError as ex:
        raise Refused(f"{name} is too large for a double") from ex


@dataclass(frozen=True)
class Task:
    """What the user asks for. w, q0, p0 are doubles, held exactly; `given` has the numbers of the file."""
    w: Fraction
    q0: Fraction
    p0: Fraction
    T: Fraction
    tol: Fraction
    given: dict

    @property
    def energy(self) -> Fraction:
        return (self.p0 ** 2 + self.w ** 2 * self.q0 ** 2) / 2


def task(accuracy) -> Task:
    """The numbers under the key `accuracy`. Refuses what the theorem does not cover; no value is changed to fit."""
    if not isinstance(accuracy, dict) or set(accuracy) != set(KEYS):
        got = sorted(accuracy) if isinstance(accuracy, dict) else type(accuracy).__name__
        raise Refused(f"`accuracy` must have exactly the keys {sorted(KEYS)}, got {got}")
    given = {k: number(k, accuracy[k]) for k in KEYS}
    t = Task(*(double(k, given[k]) for k in ("w", "q0", "p0")), given["T"], given["tol"], given)
    if not 0 < t.tol < 1:
        raise Refused("the tolerance tol must be above 0 and below 1")
    if t.T < H_MIN:
        raise Refused("the final time T is below 1/1024, the smallest step size that the theorem covers")
    if not Fraction(1, 4) <= t.w <= 4:
        raise Refused("w is outside [1/4, 4], the range of the theorem")
    if not Fraction(1, 2 ** 20) <= t.energy <= 2 ** 20:
        raise Refused("the energy (p0^2 + w^2 q0^2)/2 of the start is outside [2^-20, 2^20], the range of the theorem")
    if t.T >= MAX_STEPS + 1:
        raise Refused("T needs more than 2^45 steps even with h = 1, and the theorem stops at 2^45 steps")
    return t


def load(spec: dict | str | Path) -> dict:
    if not isinstance(spec, dict):
        spec = json.loads(Path(spec).read_text())
    if not isinstance(spec, dict) or "accuracy" not in spec:
        raise Refused("the input has no key `accuracy`")
    pipeline.load({k: v for k, v in spec.items() if k != "accuracy"})
    t = task(spec["accuracy"])
    choose(t.w, t.T, t.tol)
    return spec


# ---------------------------------------------------------------- the choice (Python, untrusted)

def bound(h: Fraction, w: Fraction, N: int) -> Fraction:
    """The bound of `trajectory_error_le` on the relative distance after N steps."""
    return N * ((h * w) ** 3 / 12 + ROUNDING)


def choose(w: Fraction, T: Fraction, tol: Fraction) -> tuple[Fraction, int]:
    """The largest h = m/2^k with m < 64 that satisfies the condition, and N = floor(T/h). All candidates are tried: the
    bound is not monotone in h, because N is a floor."""
    allowed = {}
    for h in {Fraction(m, 2 ** k) for k in range(16) for m in range(1, 64)}:
        if H_MIN <= h <= 1 and h <= T and T // h <= MAX_STEPS:
            allowed[h] = bound(h, w, T // h)
    if not allowed:
        raise Refused("every step size up to 1 that is covered needs more than 2^45 steps")
    good = [h for h, b in allowed.items() if b <= tol]
    if not good:
        raise Refused(f"this tolerance needs a step size below 1/1024, which the theorem does not cover; the smallest "
                      f"tolerance for this w and T is about {up(min(allowed.values()), 3)}")
    return max(good), T // max(good)


@dataclass(frozen=True)
class Derived(pipeline.Derived):
    task: Task
    h: Fraction
    N: int

    @cached_property
    def bound(self) -> Fraction:
        return bound(self.h, self.task.w, self.N)

    @property
    def start(self) -> dict[str, float]:
        """The doubles the program starts with, by the names of the kernel."""
        t = self.task
        return {self.q: float(t.q0), "p": float(t.p0), "h": float(self.h), self.w: float(t.w)}


def derive(spec: dict) -> Derived:
    base = pipeline.derive({k: v for k, v in spec.items() if k != "accuracy"})
    t = task(spec["accuracy"])
    return Derived(**{f.name: getattr(base, f.name) for f in fields(base)} | {"spec": spec}, task=t,
                   **dict(zip(("h", "N"), choose(t.w, t.T, t.tol), strict=True)))


# ---------------------------------------------------------------- numbers as text

def up(x: Fraction, digits: int) -> str:
    """x >= 0 with this many digits, rounded up."""
    c = Context(prec=digits, rounding=ROUND_CEILING)
    return f"{c.divide(Decimal(x.numerator), Decimal(x.denominator)):g}"


def percent(x: Fraction) -> str:
    """Of a bound: rounded up. The measured values are rounded to nearest where they are printed."""
    return up(100 * x, 5) + " %"


def exact(x: Fraction) -> str:
    """The number, exactly. A double with a long fraction is written m * 2^e."""
    if len(str(x)) <= 40:
        return str(x)
    if x.denominator & (x.denominator - 1):
        return str(x)
    twos = (x.numerator & -x.numerator).bit_length() - 1
    return f"{x.numerator >> twos} * 2^{twos - x.denominator.bit_length() + 1}"


def not_exact(d: Derived) -> str:
    """Which of w, q0, p0 are not the numbers given, and what they are instead; empty if they all are."""
    t = d.task
    return "; ".join(f"{k} = {str(d.spec['accuracy'][k])[:40]} is not a double, the statement is about the nearest double "
                     f"{exact(getattr(t, k))}" for k in ("w", "q0", "p0") if getattr(t, k) != t.given[k])


# ---------------------------------------------------------------- the Lean statements

def real(x: Fraction) -> str:
    return f"({x.numerator} / {x.denominator} : ℝ)" if x.denominator > 1 else f"({x.numerator} : ℝ)"


def is_double(x: Fraction) -> tuple[str, str]:
    """`x ∈ F64` for a dyadic x, and its proof."""
    m, e = x.numerator, 1 - x.denominator.bit_length()
    return f"{real(x)} ∈ F64", f"exact ⟨{m}, {e}, by norm_num, by norm_num, by norm_num [zpow_neg]⟩"


def choice_statement(d: Derived) -> str:
    """The hypothesis `hc` of accuracy_of_choice."""
    t = d.task
    h, w, q, p, T, tol = map(real, (d.h, t.w, t.q0, t.p0, t.T, t.tol))
    N, H0 = f"(({d.N} : ℕ) : ℝ)", f"({p} ^ 2 + {w} ^ 2 * {q} ^ 2) / 2"
    return (f"(1 / 1024 ≤ {h} ∧ {h} ≤ 1) ∧ (1 / 4 ≤ {w} ∧ {w} ≤ 4) ∧\n"
            f"    (1 / 2 ^ 20 ≤ {H0} ∧ {H0} ≤ 2 ^ 20) ∧\n"
            f"    ({N} * {h} ≤ {T} ∧ {T} < ({N} + 1) * {h}) ∧ ({d.N} : ℕ) ≤ 2 ^ 45 ∧\n"
            f"    {N} * (({h} * {w}) ^ 3 / 12 + 20 / 2 ^ 53) ≤ {tol}")


def _start_text(d: Derived) -> str:
    t = d.task
    return " → ".join(f"z 0 {i} = {real(x)}" for i, x in enumerate((t.q0, t.p0, d.h, t.w)))


def accuracy_statement(d: Derived, program: str) -> str:
    """Every rounded run of `program` from this start is within tol of every true solution at every time n h <= T."""
    t = d.task
    h, w, q, p, T, tol = map(real, (d.h, t.w, t.q0, t.p0, t.T, t.tol))
    return (f"∀ (z : ℕ → ℕ → ℝ) (tr : ℕ → List Check) (n : ℕ), {_start_text(d)} →\n"
            f"      n * {h} ≤ {T} → (∀ k < n, RExec {program} (z k) (z (k + 1)) (tr k)) →\n"
            f"      ∀ x v : ℝ → ℝ, IsOscillation {w} x v → x 0 = {q} → v 0 = {p} →\n"
            f"        oscNorm {w} (z n 0 - x (n * {h})) (z n 1 - v (n * {h})) ≤ {tol} * oscNorm {w} {q} {p}")


def not_empty_statement(d: Derived) -> str:
    t = d.task
    h, w, q, p, T = map(real, (d.h, t.w, t.q0, t.p0, t.T))
    return (f"(∀ n : ℕ, n * {h} ≤ {T} → ∃ (z : ℕ → ℕ → ℝ) (tr : ℕ → List Check),\n"
            f"      {_start_text(d).replace(' → ', ' ∧ ')} ∧\n"
            f"      ∀ k < n, RExec midpointProg (z k) (z (k + 1)) (tr k)) ∧\n"
            f"    ∃ x v : ℝ → ℝ, IsOscillation {w} x v ∧ x 0 = {q} ∧ v 0 = {p}")


def lean_items(d: Derived) -> list[Item]:
    items, K = pipeline.lean_items(d), d.kernel()
    if not pipeline.is_pinned(K):
        return items                        # the theorems are about midpointProg only
    t = d.task
    read = "readStep {} {} {} source".format(*pipeline.reader_arguments(K))
    numbers = " ".join(map(real, (d.h, t.w, t.q0, t.p0, t.T)))
    new = [("choice_ok", choice_statement(d), "norm_num"),
           ("h_is_double", *is_double(d.h)),
           ("w_is_double", *is_double(t.w)),
           ("accuracy", accuracy_statement(d, "midpointProg"), "exact accuracy_of_choice h_is_double w_is_double choice_ok"),
           ("accuracy_not_empty", not_empty_statement(d), f"exact exists_run_and_solution {numbers} (by norm_num)"),
           ("text_to_accuracy", f"(∃ P, {read} = some P) ∧ ∀ P, {read} = some P →\n    {accuracy_statement(d, 'P')}",
            f"exact LagrangianToCode.CReader.compose (C := fun P => {accuracy_statement(d, 'P')}) reads_back accuracy")]
    return items + [Item(8, name, VERIFIED, statement, proof) for name, statement, proof in new]


def preamble() -> str:
    return ("\n".join([pipeline.preamble(), *(f.read_text() for f in FILES)])
            + "\nopen PhysVerify.LagrangianToCode.MidpointAccuracy (IsOscillation oscNorm)\n"
              "open PhysVerify.LagrangianToCode.StepChoice (accuracy_of_choice exists_run_and_solution)\n")


# ---------------------------------------------------------------- the files and the measured run

RUN_C = """/* %(N)s steps of step.c with the step size that was chosen for the tolerance. Not covered by the proof.
   An argument gives another number of steps. Prints the state after them, exactly and in decimal. */
#include <stdio.h>
#include <stdlib.h>
#include "step.c"

int main(int argc, char **argv) {
    const double par[%(m)s] = {%(par)s};    /* %(par_names)s */
    double z[%(n)s] = {%(z)s};    /* %(z_names)s */
    long long steps = argc > 1 ? atoll(argv[1]) : %(N)sLL;
    for (long long k = 0; k < steps; k++) step(z, par);
    printf("%%a %%a\\n%%.17g %%.17g\\n", z[0], z[1], z[0], z[1]);
    return 0;
}
"""


def run_c(d: Derived) -> str:
    K, s = d.kernel(), d.start
    par, z = K.params(), K.state
    return RUN_C % {"N": d.N, "m": len(par), "n": len(z), "par": ", ".join(s[x].hex() for x in par),
                    "z": ", ".join(s[x].hex() for x in z), "par_names": ", ".join(par), "z_names": ", ".join(z)}


def write(d: Derived, items: list[Item], out: Path) -> list[Path]:
    written = pipeline.write(d, items, out, preamble(), MODULES)
    (out / "run.c").write_text(run_c(d))
    return [*written, out / "run.c"]


@dataclass(frozen=True)
class Run:
    """The measured run: `steps` steps, compared at every `every`-th step and at the last one."""
    steps: int
    every: int
    error: float        # the largest relative distance from the true solution
    fault: str          # why run.c and Python differ, else empty


def distance(d: Derived, n: int, state: dict[str, float]) -> mpmath.mpf:
    """The relative distance of this state from the true solution at the time n h."""
    t = d.task
    with mpmath.workdps(50):
        w, q0, p0, h = (mpmath.mpf(x.numerator) / x.denominator for x in (t.w, t.q0, t.p0, d.h))
        c, s = mpmath.cos(w * n * h), mpmath.sin(w * n * h)
        dq, dp = state[d.q] - (q0 * c + p0 / w * s), state["p"] - (p0 * c - w * q0 * s)
        return mpmath.hypot(w * dq, dp) / mpmath.hypot(w * q0, p0)


def measure(d: Derived, K: Kernel, exe: Path, source: Path) -> Run:
    """Run the file run.c (`source`) beside the step.c that was tested, and the test program `exe` for the states between."""
    steps = min(d.N, RUN_LIMIT)
    every = -(-steps // SAMPLES)
    shutil.copyfile(source, exe.with_name("run.c"))
    binary = exe.with_name("run")
    try:
        subprocess.run(["cc", *pipeline.CFLAGS, "-o", str(binary), str(exe.with_name("run.c")), "-lm"],
                       capture_output=True, text=True, check=True)
        said = subprocess.run([str(binary), *([str(steps)] if steps < d.N else [])], capture_output=True, text=True,
                              check=True).stdout.split("\n")[0]
    except subprocess.CalledProcessError as ex:
        return Run(steps, every, math.inf, "run.c does not compile or run: " + " ".join(ex.stderr.split())[:200])
    env = d.start
    for _ in range(steps):
        env = run_float(K.program, env)
    want = " ".join(env[s].hex() for s in K.state)
    if " ".join(float.fromhex(x).hex() for x in said.split()) != want:
        return Run(steps, every, math.inf, f"run.c, step {steps}: C {said}, Python {want}")
    states = pipeline.c_states(K, exe, d.start, steps, every)
    worst = max([distance(d, i * every, s) for i, s in enumerate(states, 1)] + [distance(d, steps, env)])
    return Run(steps, every, float(worst), "")


def exact_lag(d: Derived) -> float:
    """2 |sin(N delta/2)|, delta = h w - 2 arctan(h w/2): the distance after N steps without rounding."""
    with mpmath.workdps(50):
        x = mpmath.mpf((d.h * d.task.w).numerator) / (d.h * d.task.w).denominator
        return float(2 * abs(mpmath.sin(d.N * (x - 2 * mpmath.atan(x / 2)) / 2)))


def measured(d: Derived, run: Run | None, verdict: str) -> str:
    """The choice, one measured run beside the bound, and what the choice costs."""
    t, w = d.task, d.w
    lines = [f"the choice: h = {exact(d.h)}, N = {d.N} steps, N h = {exact(d.N * d.h)} <= T = {exact(t.T)}",
             f"      the start, exactly: {d.q} = {exact(t.q0)}, p = {exact(t.p0)}, with {w} = {exact(t.w)}",
             "      h is the largest m/2^k with m < 64 that passes the test N ((h w)^3/12 + 20/2^53) <= tol. The test is",
             "      sufficient, not necessary: a larger h may be good enough too.",
             f"relative distance from the true solution, in the norm sqrt(({w} {d.q})^2 + p^2):",
             f"      tolerance:                         {percent(t.tol)}",
             (f"      proved bound, every run, n <= N:   {percent(d.bound)}   (N ((h w)^3/12 + 20/2^53), rounded up)"
              if verdict == VERIFIED else "      NO BOUND IS PROVED: row 8 is not VERIFIED")]
    if run is None or run.fault:
        lines.append("      NOT MEASURED (no C compiler, or link 7b failed)")
    else:
        where = "all steps" if run.every == 1 else f"one step in {run.every} and the last one"
        cut = f"; only the first {run.steps} of the {d.N} steps" if run.steps < d.N else ""
        lines.append(f"      measured, one run of the C file:   {100 * run.error:.5g} %   (the largest over {where}{cut})")
    return "\n".join([*lines, f"      the cost of the simple bound:      the exact lag of the program without rounding, "
                              f"2 |sin(N delta/2)|, is {100 * exact_lag(d):.5g} %",
                      "                                         (delta = h w - 2 arctan(h w/2), the lag per step)"])


# ---------------------------------------------------------------- the rows

def _what(d: Derived) -> str:
    t, w, q = d.task, d.w, d.q
    return (f"accuracy: from {q} = {exact(t.q0)}, p = {exact(t.p0)}, with {w} = {exact(t.w)}, h = {exact(d.h)}, in doubles:\n"
            f"      ||({q}_n, p_n) - ({q}(n h), p(n h))|| <= tol ||({q}_0, p_0)||, tol = {exact(t.tol)}, for every n with n h <= T = "
            f"{exact(t.T)}\n      (n <= N = {d.N}), every rounded run and every true solution {q}(t), p(t) from the same start;\n"
            f"      ||({q}, p)|| = sqrt(({w} {q})^2 + p^2). It speaks of the times n h only, not of the times between them.\n"
            f"      The same holds for whatever program our reader finds in step.c: theorem text_to_accuracy")


TRUST = (f"{LEAN}; {STATEMENT}; the definitions IsOscillation\n"
         "                 and oscNorm in MidpointAccuracy.lean, RExec, IsNearest, Check; for step.c what row 7a trusts. The\n"
         "                 search for h is not trusted")


def rows(d: Derived, items: list[Item], results: dict, c_result: tuple[str, str], definitions: str,
         mismatch: str = "") -> list[Row]:
    out = pipeline.rows(d, items, results, c_result, definitions, mismatch)
    seven = next(r for r in out if r.link == "7a")
    if mismatch:
        verdict, backed, note = UNKNOWN, "nothing", mismatch
    else:
        verdict, backed, note = pipeline.judge(items, [i for i in items if i.link == 8], NEED, results, definitions)
        if verdict == VERIFIED and seven.verdict != VERIFIED:
            verdict, backed, note = UNKNOWN, "nothing", f"text_to_accuracy rests on 7a, which is {seven.verdict}"
    return [*out, Row(8, _what(d), verdict, backed, TRUST, "; ".join(filter(None, (note, not_exact(d)))))]


def summary(rs: list[Row]) -> str:
    text = pipeline.summary(rs)
    if pipeline.exit_code(rs) == 0:
        text += ("\nRow 8 is proved for this one start, this h and this T. run.c, the caller with these numbers, is not covered "
                 "by the proof.")
    return text


def verdict_7b(d: Derived, c_result: tuple[str, str], run: Run | None) -> tuple[str, str]:
    """What the run of run.c does to the result of the test."""
    if run is None:
        return c_result
    if run.fault:
        return TEST_FAILED, run.fault
    if run.error > d.bound:
        return TEST_FAILED, f"measured distance {run.error:.5e} from the true solution is above the bound {float(d.bound):.5e}"
    return c_result[0], f"{c_result[1]}; run.c, {run.steps} steps: the result has the same bits as in Python"


def run_chain(d: Derived, check: Callable | None = None, items: list[Item] | None = None,
              out: Path | None = None) -> tuple[list[Row], str]:
    """The rows, and the text of the measured run. `out`: a folder that `write` has filled."""
    items = lean_items(d) if items is None else items
    K = d.kernel()

    def go(folder: Path) -> tuple[list[Row], str]:
        def runs(exe: Path) -> list:
            return [measure(d, K, exe, folder / "run.c")] if pipeline.is_pinned(K) else []
        r = pipeline.run_files(K, items, folder, preamble(), check, pipeline.C_STARTS, runs, MODULES)
        run = r.drift[0] if r.drift else None
        rs = rows(d, items, r.results, verdict_7b(d, r.c_result, run), r.definitions, r.mismatch)
        return rs, measured(d, run, rs[-1].verdict)
    return pipeline.in_folder(go, lambda folder: write(d, items, folder), out)
