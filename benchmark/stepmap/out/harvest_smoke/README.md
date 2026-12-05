# Pre-run adapter check (AMENDMENT D (iii))

The only check of the R2' template adapters before the scored run: each configuration constructs, and one step on a
trivial problem (y' = -y, y0 = [1.0, 2.0], t0 = 0.0, h = 0.1, plain Float64, no probe) returns a finite array of
shape (2,). No value was printed, stored or compared; no order, no verifier call
(`benchmark/stepmap/julia/smoke_adapter.jl`, run in the repositories' harvest environments outside the sandbox).

Result (`smoke.jsonl`): 5 of 5 configurations construct and return a finite array of the right shape.

Restarts of this check, disclosed: the first attempt failed in our smoke script's JSON writer before any adapter
result was written; the second showed that every instance file failed to load, because `run_probe.jl` (and the
smoke script, which loads files the same way) includes the file into a bare `Module`, which has no `include`. The
instance files were changed to call `Base.include(@__MODULE__, ...)` before the templates and manifest were
committed; the third attempt is the result above.
