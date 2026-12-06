# Time stepping

SSPRK33 is a third-order strong-stability-preserving Runge-Kutta method.

An indented definition block (removed):

    def step(u, dt):
        return u + dt * rhs(u)   # INDENTED_SENTINEL

A Python fence with a call only (kept):

```python
u1 = fake.step(u0, 0.1)
```

A doctest session that defines a function (removed):

>>> def g(u):
...     return 2 * u   # DOCTEST_SENTINEL
>>> g(1)
2

A call-only Julia loop (kept: a loop is not a definition):

```julia
for i in 1:10
    step!(integrator)   # LOOP_SENTINEL
end
```

A loop that defines a function inside (removed):

```python
for k in range(3):
    def h(u):
        return u   # LOOP_DEF_SENTINEL
```
