"""s14 R4-(iii): the population gate of benchmark/stepmap/population_r4.py on small synthetic functions.

Python cases always run; Julia cases need the pinned Julia binary (POPULATION_JULIA, default the route (b) install)
and are skipped without it."""
import hashlib
import os
import re
import subprocess
import sys
import textwrap

import pytest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SM = os.path.join(ROOT, "benchmark", "stepmap")
sys.path.insert(0, SM)
import population_r4 as g  # noqa: E402

JULIA = os.environ.get("POPULATION_JULIA", "/tmp/w0708/julia/bin/julia")
HAVE_JULIA = os.path.exists(JULIA)


def py(src, qualname):
    src = textwrap.dedent(src)
    name = qualname.split(".")[-1]
    line = next(i for i, ln in enumerate(src.split("\n"), 1) if re.match(r"\s*def %s\(" % name, ln))
    res = g.gate_python_source(src, "x.py", line, qualname)
    assert res is not None
    return res


def jl(src, name):
    recs = g.run_julia(JULIA, [("r", "x.jl", textwrap.dedent(src).encode())])
    defs = [r for r in recs if r.get("kind") == "def" and r["name"] == name]
    assert len(defs) == 1
    return g.gate_julia_records(recs, "x.jl", defs[0]["line"], name)


def kept(r):
    return r["a"] and r["b"] and r["c"]


# ---------------------------------------------------------------- Python

def test_py_classic_step():
    r = py("""
        def step(f, y, t, h):
            k1 = f(t, y)
            k2 = f(t + h / 2, y + h / 2 * k1)
            return y + h * k2
        """, "step")
    assert kept(r), r
    assert r["step_size"] == "h"
    assert "x.py:" in r["a_evidence"] and "x.py:" in r["b_evidence"] and "x.py:" in r["c_evidence"]


def test_py_object_attribute_stepper():
    r = py("""
        class Integrator:
            def step(self):
                k = self.f(self.u, self.t)
                self.u = self.u + self.dt * k
                self.t += self.dt
        """, "Integrator.step")
    assert kept(r), r
    assert r["step_size"] == "self.dt"


def test_py_integrator_parameter_attributes():
    r = py("""
        def advance(integrator):
            f = integrator.f
            k = f(integrator.u, integrator.t)
            integrator.u[:] = integrator.u + integrator.dt * k
        """, "advance")
    assert kept(r), r


def test_py_stage_list_moose_like():
    # the state enters as u_old and reaches f only through a stage list
    r = py("""
        class SSPRK:
            def solveStep(self, u_old, f, dt, t_old):
                u = [0.0] * (self.s + 1)
                u[0] = u_old
                for i in range(self.s):
                    for k in range(i + 1):
                        u[i + 1] += self.a[i][k] * u[k]
                    u[i + 1] += self.b[i] * dt * f(u[i], t_old + self.c[i] * dt)
                return u[self.s]
        """, "SSPRK.solveStep")
    assert kept(r), r
    assert "(from u_old)" in r["a_evidence"], r  # not the list size self.s, not the step size dt
    assert r["step_size"] == "dt"


def test_py_quadrature_fails():
    r = py("""
        def integrate(f, a, b, n=100):
            h = (b - a) / n
            s = 0.5 * (f(a) + f(b))
            for i in range(1, n):
                s += f(a + i * h)
            return h * s
        """, "integrate")
    assert not (r["a"] and r["c"]), r
    assert not kept(r)


def test_py_simpson_fails():
    r = py("""
        def simpson(f, a, b):
            return (b - a) / 6 * (f(a) + 4 * f((a + b) / 2) + f(b))
        """, "simpson")
    assert not (r["a"] and r["c"]), r


def test_py_update_callback_without_rhs_fails():
    r = py("""
        def update(integrator):
            integrator.u[:] = integrator.u * 0.5
            integrator.t += integrator.dt
        """, "update")
    assert not r["b"] and not kept(r), r


def test_py_pass_through_delegate_fails():
    r = py("""
        def step(f, y, t, h):
            return rk4_kernel(f, y, t, h)
        """, "step")
    assert not r["b"] and not r["c"] and not kept(r), r


def test_py_rhs_without_step_size_fails():
    r = py("""
        def residual(f, y, t):
            return f(t, y) - y
        """, "residual")
    assert r["b"] and not r["c"] and not kept(r), r


def test_py_method_on_state_is_not_an_rhs_call():
    r = py("""
        def norm_step(u, h):
            return u + h * u.dot(u)
        """, "norm_step")
    assert not r["b"], r


# ---------------------------------------------------------------- Julia

julia = pytest.mark.skipif(not HAVE_JULIA, reason="pinned Julia binary not present")


@julia
def test_jl_classic_step():
    r = jl("""
        function step(f, y, t, h)
            k1 = f(y, t)
            k2 = f(y + h / 2 * k1, t + h / 2)
            return y + h * k2
        end
        """, "step")
    assert kept(r), r
    assert r["step_size"] == "h"


@julia
def test_jl_object_attribute_stepper_unpack():
    r = jl("""
        function step!(integrator)
            @unpack u, dt = integrator
            integrator.f(integrator.du, u, integrator.p, integrator.t)
            @. u = u + dt * integrator.du
            return nothing
        end
        """, "step!")
    assert kept(r), r
    assert r["step_size"] == "dt"
    assert "integrator.du" not in r["b_evidence"], r


@julia
def test_jl_object_attribute_stepper_destructure_and_index():
    r = jl("""
        function step!(integrator::SomeIntegrator)
            (; u, du, dt) = integrator
            for stage in eachindex(integrator.alg.c)
                t_stage = integrator.t + dt * integrator.alg.c[stage]
                integrator.f(du, u, integrator.p, t_stage)
                b_dt = integrator.alg.b[stage] * integrator.dt
                for i in eachindex(u)
                    u[i] += b_dt * du[i]
                end
            end
        end
        """, "step!")
    assert kept(r), r


@julia
def test_jl_aug_multiply_by_step():
    # rosenbrock-like: the RHS buffer is scaled in place by a step-size product
    r = jl("""
        function step_u!(int, cache)
            (; u, p, t, dt) = int
            (; fU, k) = cache
            f = int.sol.prob.f
            f(fU, u, p, t)
            dtg = float(dt) * cache.g
            fU .*= -float(dtg)
            k .= fU
            u .+= k
        end
        """, "step_u!")
    assert kept(r), r
    assert r["a_evidence"].startswith("int.u "), r
    assert "cache.fU" not in r["b_evidence"], r  # the in-place output buffer is not a state


@julia
def test_jl_quadrature_fails():
    r = jl("""
        function integrate(f, a, b)
            h = (b - a) / 100
            s = sum(f(a + i * h) for i in 0:99)
            return h * s
        end
        """, "integrate")
    assert not (r["a"] and r["c"]), r


@julia
def test_jl_update_callback_without_rhs_fails():
    r = jl("""
        function update!(integrator)
            integrator.u .*= 0.5
            integrator.t += integrator.dt
        end
        """, "update!")
    assert not r["b"] and not kept(r), r


@julia
def test_jl_pass_through_delegate_fails():
    r = jl("""
        function step!(integrator)
            stage_k1!(integrator, integrator.p)
            @. integrator.u += integrator.dt * integrator.k1
        end
        """, "step!")
    assert not r["b"] and not r["c"] and not kept(r), r


@julia
def test_jl_scalar_annotated_state_fails_a():
    r = jl("""
        function step(f, y::Float64, h)
            return y + h * f(y)
        end
        """, "step")
    assert r["b"] and r["c"] and not r["a"], r


@julia
def test_jl_definition_lines_match_population_helper(tmp_path):
    # population_r4_jl.jl copies population_jl.jl's definition walk: names and lines must agree
    src = textwrap.dedent('''
        module M
        """
            doc
        """
        function step!(integrator)
            integrator.f(integrator.du, integrator.u, integrator.p, integrator.t)
        end
        f2(x) = x + 1
        (s::Stepper)(u, dt) = u
        @inline function g!(a, b)
            h(x) = x
            return a
        end
        end
        ''').encode()
    frame = b"FILE r x.jl %d\n" % len(src) + src + b"END\n"
    env = {"PATH": "/usr/bin:/bin", "HOME": "/nonexistent", "JULIA_DEPOT_PATH": "/nonexistent-depot"}
    import json
    old = subprocess.run([JULIA, "--startup-file=no", "-O0", os.path.join(SM, "population_jl.jl")], input=frame,
                         capture_output=True, env=env, check=True).stdout.decode()
    new = g.run_julia(JULIA, [("r", "x.jl", src)])
    a = sorted((r["name"], r["line"], r["nested"]) for r in map(json.loads, old.strip().split("\n"))
               if r["kind"] == "def")
    b = sorted((r["name"], r["line"], r["nested"]) for r in new if r["kind"] == "def")
    assert a == b and len(a) == 5


# ---------------------------------------------------------------- one level of delegation (R4-(iii) AMENDMENT)

def test_py_own_body_pass_reads_no_callee():
    r = py("""
        def helper(f, y, h):
            return f(y)
        def step(f, y, t, h):
            k1 = helper(f, y, h)
            k2 = f(t, y + h * k1)
            return y + h * k2
        """, "step")
    assert kept(r) and r["passed_on"] == "own body" and r["via"] == {} and r["followed"] == [], r


def test_py_stage_rhs_calls_delegated_one_level_kept():
    r = py("""
        def stages(f, y, t, h):
            k1 = f(t, y)
            k2 = f(t + h, y + h * k1)
            return [k1, k2]

        def step(f, y, t, h):
            k = stages(f, y, t, h)
            return y + 0.5 * (k[0] + k[1])
        """, "step")
    assert r["own"] == {"a": False, "b": False, "c": False}, r  # the first gate's verdict on its own body is unchanged
    assert kept(r) and r["passed_on"] == "one level", r
    assert r["via"]["b"]["callee"] == "stages" and r["via"]["b"]["definition"] == "x.py:2", r
    assert r["via"]["b"]["call"] == "x.py:8", r
    assert r["b_evidence"].startswith("one level: stages (x.py:2)"), r


def test_py_method_delegation_one_level_kept():
    r = py("""
        class Stepper:
            def _stage(self, k):
                return self.u + self.dt * k

            def _rhs_stage(self):
                k = self.f(self.u, self.t)
                self.u = self.u + self.dt * k

            def step(self):
                self._rhs_stage()
                self.t += self.dt
        """, "Stepper.step")
    assert kept(r) and r["passed_on"] == "one level", r
    assert r["via"]["b"]["callee"] == "Stepper._rhs_stage", r


def test_py_two_levels_excluded():
    r = py("""
        def inner(f, y, t, h):
            k1 = f(t, y)
            return y + h * k1

        def middle(f, y, t, h):
            return inner(f, y, t, h)

        def step(f, y, t, h):
            return middle(f, y, t, h)
        """, "step")
    assert not kept(r) and r["passed_on"] is None, r
    assert r["followed"] == ["middle at x.py:6"], r  # inner is a callee of a callee: never read


def test_py_callee_in_another_repository_not_followed():
    helper_repo = textwrap.dedent("""
        def stages(f, y, t, h):
            k1 = f(t, y)
            return y + h * k1
        """)
    src = textwrap.dedent("""
        from other import stages

        def step(f, y, t, h):
            return stages(f, y, t, h)
        """)
    other = g.index_python({"other.py": helper_repo})
    # resolved in its own repository (this source alone): not defined there, not followed
    r = g.gate_python_source(src, "x.py", 4, "step")
    assert not kept(r) and r["followed"] == [], r
    # the same call resolved against another repository's definitions would pass: the index is per repository
    r2 = g.gate_python_source(src, "x.py", 4, "step", index=other)
    assert kept(r2), r2


def test_py_arity_mismatch_not_followed():
    r = py("""
        def stages(f, y, t, h, extra):
            k1 = f(t, y)
            return y + h * k1

        def step(f, y, t, h):
            return stages(f, y, t, h)
        """, "step")
    assert not kept(r) and r["followed"] == [], r


def test_py_call_passing_no_entering_value_not_followed():
    r = py("""
        def stages(f, y, t, h):
            k1 = f(t, y)
            return y + h * k1

        def step(f, y, t, h):
            stages(None, 0.0, 0.0, 0.1)
            return y
        """, "step")
    assert not kept(r) and r["followed"] == [], r


def test_py_quadrature_that_delegates_still_excluded():
    r = py("""
        def _trapezoid(f, a, b, n):
            h = (b - a) / n
            s = 0.5 * (f(a) + f(b))
            for i in range(1, n):
                s += f(a + i * h)
            return h * s

        def integrate(f, a, b, n=100):
            return _trapezoid(f, a, b, n)
        """, "integrate")
    assert r["followed"] == ["_trapezoid at x.py:2"], r
    assert not (r["a"] and r["c"]) and not kept(r), r


@julia
def test_jl_perk_like_delegation_one_level_kept():
    # the stepper's own body never calls the RHS; stage helpers do (the shape that failed the first gate)
    r = jl("""
        @inline function stage_k1!(integrator::AbstractInt, p)
            integrator.f(integrator.k1, integrator.u, p, integrator.t)
            return nothing
        end

        @inline function stage_ki!(integrator::AbstractInt, p, alg, stage)
            for i in eachindex(integrator.u)
                integrator.u_tmp[i] = integrator.u[i] + integrator.dt * alg.a[stage] * integrator.du[i]
            end
            integrator.f(integrator.du, integrator.u_tmp, p, integrator.t + alg.c[stage] * integrator.dt)
            return nothing
        end

        function step!(integrator::SomeInt)
            @unpack prob = integrator.sol
            @unpack alg = integrator
            stage_k1!(integrator, prob.p)
            for stage in 2:(alg.num_stages)
                stage_ki!(integrator, prob.p, alg, stage)
            end
            for i in eachindex(integrator.u)
                integrator.u[i] += integrator.dt * (alg.b1 * integrator.k1[i] + alg.bS * integrator.du[i])
            end
            integrator.t += integrator.dt
        end
        """, "step!")
    assert not r["own"]["b"], r
    assert kept(r) and r["passed_on"] == "one level", r
    assert r["via"]["b"]["callee"] == "stage_k1!" or r["via"]["b"]["callee"] == "stage_ki!", r
    assert r["via"]["c"]["callee"] == "stage_ki!", r


@julia
def test_jl_two_levels_excluded():
    r = jl("""
        function inner!(integrator, p)
            integrator.f(integrator.du, integrator.u, p, integrator.t)
            @. integrator.u += integrator.dt * integrator.du
        end
        middle!(integrator, p) = inner!(integrator, p)
        function step!(integrator)
            middle!(integrator, integrator.p)
        end
        """, "step!")
    assert not kept(r), r
    assert [x.split(" at ")[0] for x in r["followed"]] == ["middle!"], r


@julia
def test_jl_arity_and_unresolvable_callee():
    r = jl("""
        function inner!(integrator, p, extra)
            integrator.f(integrator.du, integrator.u, p, integrator.t)
            @. integrator.u += integrator.dt * integrator.du
        end
        function step!(integrator)
            inner!(integrator, integrator.p)
            OtherPkg.kernel!(integrator)
        end
        """, "step!")
    assert not kept(r) and r["followed"] == [], r


# ---------------------------------------------------------------- pins untouched

def test_population_py_unchanged():
    pin = open(os.path.join(SM, "PIN_POPULATION.md")).read()
    for name in ("population.py", "population_jl.jl", "population.json", "population_archives.json"):
        m = re.search(r"`benchmark/stepmap/%s` sha256 `([0-9a-f]{64})`" % re.escape(name), pin)
        assert m, name
        assert hashlib.sha256(open(os.path.join(SM, name), "rb").read()).hexdigest() == m.group(1), name
