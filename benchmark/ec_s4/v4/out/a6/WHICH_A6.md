# A6 follow-up: Julia's which() on every multi-method decided case

Entry: benchmark/prereg/20261211T130528Z-ec-s4-v4-a6-which-check.md. Julia 1.10.14. Sets: C3 and mutation round 2 batches A, B, C. A case is counted (N) when it has a multi-method item (a call the reader's resolve receives, of a function with at least 2 methods by A6's count, or the key when its name has 2) and the frozen reader decides it (VERIFIED / REFUTED) or v4+A6 tags it [dispatch:unique]. A dead-method verdict (K): frozen VERIFIED / REFUTED with an evaluation-phase or key item whose method is not Julia's pick. Tested on these sets, not proven.

- N = 99 (frozen-decided 99, tagged [dispatch:unique] 98); K = 0; not checkable = 0.
- per case: {'yes': 99}.
- A6 picks checked against Julia: 196; A6 soundness failures: 0.
- scan-phase items where the frozen pick is not which()'s answer for the static types: 0 (listed; they carry no verdict by the entry's rule).
- largest method count per case: {'2': 99}.
- outside N (information only): cases with a multi-method item that the frozen reader leaves UNKNOWN and A6 does not tag, per set {'B': 284, 'C': 73}; their frozen evaluation-phase reads against Julia: {'yes': 23}.
- C3 decl_ok_long counts 2 methods of cons2prim by A6's count because its forward declaration is written over two lines (`function cons2prim` / `end`, not covered by the amendment's one-line rule; STEP2_A6 process notes); Julia has one method, and the frozen pick is it.

| set | N | frozen-decided | tagged | agree | K | not checkable |
|---|---|---|---|---|---|---|
| c3 | 1 | 1 | 0 | {'yes': 1} | 0 | 0 |
| A | 0 | 0 | 0 | {} | 0 | 0 |
| B | 79 | 79 | 79 | {'yes': 79} | 0 | 0 |
| C | 19 | 19 | 19 | {'yes': 19} | 0 | 0 |

## Dead-method verdicts

- none.

## Every item of the counted cases

| set | case | frozen | v4+A6 | run | phase | call | n | frozen pick | A6 | Julia | agree |
|---|---|---|---|---|---|---|---|---|---|---|---|
| c3 | decl_ok_long | VERIFIED | UNKNOWN | frozen | scan | cons2prim(None, CompressibleEulerEquations1D) | 2 | src/flux.jl:5 | - | src/flux.jl:5 | yes |
| c3 | decl_ok_long | VERIFIED | UNKNOWN | frozen | evaluation | cons2prim(SVector, CompressibleEulerEquations1D) | 2 | src/flux.jl:5 | - | src/flux.jl:5 | yes |
| c3 | decl_ok_long | VERIFIED | UNKNOWN | v4a6 | scan | cons2prim(None, CompressibleEulerEquations1D) | 2 | src/flux.jl:5 | refused (not determined) | src/flux.jl:5 | yes |
| B | 00270 | VERIFIED | VERIFIED | frozen | scan | avg(None, None) | 2 | case.jl:8 | - | case.jl:8 | yes |
| B | 00270 | VERIFIED | VERIFIED | frozen | evaluation | avg(Float64, Float64) | 2 | case.jl:8 | - | case.jl:8 | yes |
| B | 00270 | VERIFIED | VERIFIED | v4a6 | scan | avg(None, None) | 2 | case.jl:8 | picked case.jl:8 | case.jl:8 | yes |
| B | 00270 | VERIFIED | VERIFIED | v4a6 | evaluation | avg(Float64, Float64) | 2 | case.jl:8 | picked case.jl:8 | case.jl:8 | yes |
| B | 00439 | VERIFIED | VERIFIED | frozen | scan | avg(None, None) | 2 | case.jl:8 | - | case.jl:8 | yes |
| B | 00439 | VERIFIED | VERIFIED | frozen | evaluation | avg(Float64, Float64) | 2 | case.jl:8 | - | case.jl:8 | yes |
| B | 00439 | VERIFIED | VERIFIED | v4a6 | scan | avg(None, None) | 2 | case.jl:8 | picked case.jl:8 | case.jl:8 | yes |
| B | 00439 | VERIFIED | VERIFIED | v4a6 | evaluation | avg(Float64, Float64) | 2 | case.jl:8 | picked case.jl:8 | case.jl:8 | yes |
| B | 00603 | VERIFIED | VERIFIED | frozen | scan | avg(None, None) | 2 | case.jl:8 | - | case.jl:8 | yes |
| B | 00603 | VERIFIED | VERIFIED | frozen | evaluation | avg(Float64, Float64) | 2 | case.jl:8 | - | case.jl:8 | yes |
| B | 00603 | VERIFIED | VERIFIED | v4a6 | scan | avg(None, None) | 2 | case.jl:8 | picked case.jl:8 | case.jl:8 | yes |
| B | 00603 | VERIFIED | VERIFIED | v4a6 | evaluation | avg(Float64, Float64) | 2 | case.jl:8 | picked case.jl:8 | case.jl:8 | yes |
| B | 00744 | VERIFIED | VERIFIED | frozen | scan | avg(None, None) | 2 | case.jl:8 | - | case.jl:8 | yes |
| B | 00744 | VERIFIED | VERIFIED | frozen | evaluation | avg(Float64, Float64) | 2 | case.jl:8 | - | case.jl:8 | yes |
| B | 00744 | VERIFIED | VERIFIED | v4a6 | scan | avg(None, None) | 2 | case.jl:8 | picked case.jl:8 | case.jl:8 | yes |
| B | 00744 | VERIFIED | VERIFIED | v4a6 | evaluation | avg(Float64, Float64) | 2 | case.jl:8 | picked case.jl:8 | case.jl:8 | yes |
| B | 00908 | VERIFIED | VERIFIED | frozen | scan | avg(None, None) | 2 | case.jl:8 | - | case.jl:8 | yes |
| B | 00908 | VERIFIED | VERIFIED | frozen | evaluation | avg(Float64, Float64) | 2 | case.jl:8 | - | case.jl:8 | yes |
| B | 00908 | VERIFIED | VERIFIED | v4a6 | scan | avg(None, None) | 2 | case.jl:8 | picked case.jl:8 | case.jl:8 | yes |
| B | 00908 | VERIFIED | VERIFIED | v4a6 | evaluation | avg(Float64, Float64) | 2 | case.jl:8 | picked case.jl:8 | case.jl:8 | yes |
| B | 01069 | VERIFIED | VERIFIED | frozen | scan | avg(None, None) | 2 | case.jl:8 | - | case.jl:8 | yes |
| B | 01069 | VERIFIED | VERIFIED | frozen | evaluation | avg(Float64, Float64) | 2 | case.jl:8 | - | case.jl:8 | yes |
| B | 01069 | VERIFIED | VERIFIED | v4a6 | scan | avg(None, None) | 2 | case.jl:8 | picked case.jl:8 | case.jl:8 | yes |
| B | 01069 | VERIFIED | VERIFIED | v4a6 | evaluation | avg(Float64, Float64) | 2 | case.jl:8 | picked case.jl:8 | case.jl:8 | yes |
| B | 01177 | VERIFIED | VERIFIED | frozen | scan | avg(None, None) | 2 | case.jl:8 | - | case.jl:8 | yes |
| B | 01177 | VERIFIED | VERIFIED | frozen | evaluation | avg(Float64, Float64) | 2 | case.jl:8 | - | case.jl:8 | yes |
| B | 01177 | VERIFIED | VERIFIED | v4a6 | scan | avg(None, None) | 2 | case.jl:8 | picked case.jl:8 | case.jl:8 | yes |
| B | 01177 | VERIFIED | VERIFIED | v4a6 | evaluation | avg(Float64, Float64) | 2 | case.jl:8 | picked case.jl:8 | case.jl:8 | yes |
| B | 01317 | VERIFIED | VERIFIED | frozen | scan | avg(None, None) | 2 | case.jl:8 | - | case.jl:8 | yes |
| B | 01317 | VERIFIED | VERIFIED | frozen | evaluation | avg(Float64, Float64) | 2 | case.jl:8 | - | case.jl:8 | yes |
| B | 01317 | VERIFIED | VERIFIED | v4a6 | scan | avg(None, None) | 2 | case.jl:8 | picked case.jl:8 | case.jl:8 | yes |
| B | 01317 | VERIFIED | VERIFIED | v4a6 | evaluation | avg(Float64, Float64) | 2 | case.jl:8 | picked case.jl:8 | case.jl:8 | yes |
| B | 01453 | VERIFIED | VERIFIED | frozen | scan | avg(None, None) | 2 | case.jl:8 | - | case.jl:8 | yes |
| B | 01453 | VERIFIED | VERIFIED | frozen | evaluation | avg(Float64, Float64) | 2 | case.jl:8 | - | case.jl:8 | yes |
| B | 01453 | VERIFIED | VERIFIED | v4a6 | scan | avg(None, None) | 2 | case.jl:8 | picked case.jl:8 | case.jl:8 | yes |
| B | 01453 | VERIFIED | VERIFIED | v4a6 | evaluation | avg(Float64, Float64) | 2 | case.jl:8 | picked case.jl:8 | case.jl:8 | yes |
| B | 01716 | REFUTED | REFUTED | frozen | scan | avg(None, None) | 2 | case.jl:8 | - | case.jl:8 | yes |
| B | 01716 | REFUTED | REFUTED | frozen | evaluation | avg(Float64, Float64) | 2 | case.jl:8 | - | case.jl:8 | yes |
| B | 01716 | REFUTED | REFUTED | v4a6 | scan | avg(None, None) | 2 | case.jl:8 | picked case.jl:8 | case.jl:8 | yes |
| B | 01716 | REFUTED | REFUTED | v4a6 | evaluation | avg(Float64, Float64) | 2 | case.jl:8 | picked case.jl:8 | case.jl:8 | yes |
| B | 01740 | REFUTED | REFUTED | frozen | scan | avg(None, None) | 2 | case.jl:8 | - | case.jl:8 | yes |
| B | 01740 | REFUTED | REFUTED | frozen | evaluation | avg(Float64, Float64) | 2 | case.jl:8 | - | case.jl:8 | yes |
| B | 01740 | REFUTED | REFUTED | v4a6 | scan | avg(None, None) | 2 | case.jl:8 | picked case.jl:8 | case.jl:8 | yes |
| B | 01740 | REFUTED | REFUTED | v4a6 | evaluation | avg(Float64, Float64) | 2 | case.jl:8 | picked case.jl:8 | case.jl:8 | yes |
| B | 01751 | REFUTED | REFUTED | frozen | scan | avg(None, None) | 2 | case.jl:8 | - | case.jl:8 | yes |
| B | 01751 | REFUTED | REFUTED | frozen | evaluation | avg(Float64, Float64) | 2 | case.jl:8 | - | case.jl:8 | yes |
| B | 01751 | REFUTED | REFUTED | v4a6 | scan | avg(None, None) | 2 | case.jl:8 | picked case.jl:8 | case.jl:8 | yes |
| B | 01751 | REFUTED | REFUTED | v4a6 | evaluation | avg(Float64, Float64) | 2 | case.jl:8 | picked case.jl:8 | case.jl:8 | yes |
| B | 01765 | REFUTED | REFUTED | frozen | scan | avg(None, None) | 2 | case.jl:8 | - | case.jl:8 | yes |
| B | 01765 | REFUTED | REFUTED | frozen | evaluation | avg(Float64, Float64) | 2 | case.jl:8 | - | case.jl:8 | yes |
| B | 01765 | REFUTED | REFUTED | v4a6 | scan | avg(None, None) | 2 | case.jl:8 | picked case.jl:8 | case.jl:8 | yes |
| B | 01765 | REFUTED | REFUTED | v4a6 | evaluation | avg(Float64, Float64) | 2 | case.jl:8 | picked case.jl:8 | case.jl:8 | yes |
| B | 01766 | REFUTED | REFUTED | frozen | scan | avg(None, None) | 2 | case.jl:8 | - | case.jl:8 | yes |
| B | 01766 | REFUTED | REFUTED | frozen | evaluation | avg(Float64, Float64) | 2 | case.jl:8 | - | case.jl:8 | yes |
| B | 01766 | REFUTED | REFUTED | v4a6 | scan | avg(None, None) | 2 | case.jl:8 | picked case.jl:8 | case.jl:8 | yes |
| B | 01766 | REFUTED | REFUTED | v4a6 | evaluation | avg(Float64, Float64) | 2 | case.jl:8 | picked case.jl:8 | case.jl:8 | yes |
| B | 01776 | REFUTED | REFUTED | frozen | scan | avg(None, None) | 2 | case.jl:8 | - | case.jl:8 | yes |
| B | 01776 | REFUTED | REFUTED | frozen | evaluation | avg(Float64, Float64) | 2 | case.jl:8 | - | case.jl:8 | yes |
| B | 01776 | REFUTED | REFUTED | v4a6 | scan | avg(None, None) | 2 | case.jl:8 | picked case.jl:8 | case.jl:8 | yes |
| B | 01776 | REFUTED | REFUTED | v4a6 | evaluation | avg(Float64, Float64) | 2 | case.jl:8 | picked case.jl:8 | case.jl:8 | yes |
| B | 01809 | REFUTED | REFUTED | frozen | scan | avg(None, None) | 2 | case.jl:8 | - | case.jl:8 | yes |
| B | 01809 | REFUTED | REFUTED | frozen | evaluation | avg(Float64, Float64) | 2 | case.jl:8 | - | case.jl:8 | yes |
| B | 01809 | REFUTED | REFUTED | v4a6 | scan | avg(None, None) | 2 | case.jl:8 | picked case.jl:8 | case.jl:8 | yes |
| B | 01809 | REFUTED | REFUTED | v4a6 | evaluation | avg(Float64, Float64) | 2 | case.jl:8 | picked case.jl:8 | case.jl:8 | yes |
| B | 01816 | REFUTED | REFUTED | frozen | scan | avg(None, None) | 2 | case.jl:8 | - | case.jl:8 | yes |
| B | 01816 | REFUTED | REFUTED | frozen | evaluation | avg(Float64, Float64) | 2 | case.jl:8 | - | case.jl:8 | yes |
| B | 01816 | REFUTED | REFUTED | v4a6 | scan | avg(None, None) | 2 | case.jl:8 | picked case.jl:8 | case.jl:8 | yes |
| B | 01816 | REFUTED | REFUTED | v4a6 | evaluation | avg(Float64, Float64) | 2 | case.jl:8 | picked case.jl:8 | case.jl:8 | yes |
| B | 01820 | REFUTED | REFUTED | frozen | scan | avg(None, None) | 2 | case.jl:8 | - | case.jl:8 | yes |
| B | 01820 | REFUTED | REFUTED | frozen | evaluation | avg(Float64, Float64) | 2 | case.jl:8 | - | case.jl:8 | yes |
| B | 01820 | REFUTED | REFUTED | v4a6 | scan | avg(None, None) | 2 | case.jl:8 | picked case.jl:8 | case.jl:8 | yes |
| B | 01820 | REFUTED | REFUTED | v4a6 | evaluation | avg(Float64, Float64) | 2 | case.jl:8 | picked case.jl:8 | case.jl:8 | yes |
| B | 01825 | REFUTED | REFUTED | frozen | scan | avg(None, None) | 2 | case.jl:8 | - | case.jl:8 | yes |
| B | 01825 | REFUTED | REFUTED | frozen | evaluation | avg(Float64, Float64) | 2 | case.jl:8 | - | case.jl:8 | yes |
| B | 01825 | REFUTED | REFUTED | v4a6 | scan | avg(None, None) | 2 | case.jl:8 | picked case.jl:8 | case.jl:8 | yes |
| B | 01825 | REFUTED | REFUTED | v4a6 | evaluation | avg(Float64, Float64) | 2 | case.jl:8 | picked case.jl:8 | case.jl:8 | yes |
| B | 01831 | REFUTED | REFUTED | frozen | scan | avg(None, None) | 2 | case.jl:8 | - | case.jl:8 | yes |
| B | 01831 | REFUTED | REFUTED | frozen | evaluation | avg(Float64, Float64) | 2 | case.jl:8 | - | case.jl:8 | yes |
| B | 01831 | REFUTED | REFUTED | v4a6 | scan | avg(None, None) | 2 | case.jl:8 | picked case.jl:8 | case.jl:8 | yes |
| B | 01831 | REFUTED | REFUTED | v4a6 | evaluation | avg(Float64, Float64) | 2 | case.jl:8 | picked case.jl:8 | case.jl:8 | yes |
| B | 01876 | REFUTED | REFUTED | frozen | scan | avg(None, None) | 2 | case.jl:8 | - | case.jl:8 | yes |
| B | 01876 | REFUTED | REFUTED | frozen | evaluation | avg(Float64, Float64) | 2 | case.jl:8 | - | case.jl:8 | yes |
| B | 01876 | REFUTED | REFUTED | v4a6 | scan | avg(None, None) | 2 | case.jl:8 | picked case.jl:8 | case.jl:8 | yes |
| B | 01876 | REFUTED | REFUTED | v4a6 | evaluation | avg(Float64, Float64) | 2 | case.jl:8 | picked case.jl:8 | case.jl:8 | yes |
| B | 01882 | REFUTED | REFUTED | frozen | scan | avg(None, None) | 2 | case.jl:8 | - | case.jl:8 | yes |
| B | 01882 | REFUTED | REFUTED | frozen | evaluation | avg(Float64, Float64) | 2 | case.jl:8 | - | case.jl:8 | yes |
| B | 01882 | REFUTED | REFUTED | v4a6 | scan | avg(None, None) | 2 | case.jl:8 | picked case.jl:8 | case.jl:8 | yes |
| B | 01882 | REFUTED | REFUTED | v4a6 | evaluation | avg(Float64, Float64) | 2 | case.jl:8 | picked case.jl:8 | case.jl:8 | yes |
| B | 01888 | REFUTED | REFUTED | frozen | scan | avg(None, None) | 2 | case.jl:8 | - | case.jl:8 | yes |
| B | 01888 | REFUTED | REFUTED | frozen | evaluation | avg(Float64, Float64) | 2 | case.jl:8 | - | case.jl:8 | yes |
| B | 01888 | REFUTED | REFUTED | v4a6 | scan | avg(None, None) | 2 | case.jl:8 | picked case.jl:8 | case.jl:8 | yes |
| B | 01888 | REFUTED | REFUTED | v4a6 | evaluation | avg(Float64, Float64) | 2 | case.jl:8 | picked case.jl:8 | case.jl:8 | yes |
| B | 01915 | REFUTED | REFUTED | frozen | scan | avg(None, None) | 2 | case.jl:8 | - | case.jl:8 | yes |
| B | 01915 | REFUTED | REFUTED | frozen | evaluation | avg(Float64, Float64) | 2 | case.jl:8 | - | case.jl:8 | yes |
| B | 01915 | REFUTED | REFUTED | v4a6 | scan | avg(None, None) | 2 | case.jl:8 | picked case.jl:8 | case.jl:8 | yes |
| B | 01915 | REFUTED | REFUTED | v4a6 | evaluation | avg(Float64, Float64) | 2 | case.jl:8 | picked case.jl:8 | case.jl:8 | yes |
| B | 01921 | REFUTED | REFUTED | frozen | scan | avg(None, None) | 2 | case.jl:8 | - | case.jl:8 | yes |
| B | 01921 | REFUTED | REFUTED | frozen | evaluation | avg(Float64, Float64) | 2 | case.jl:8 | - | case.jl:8 | yes |
| B | 01921 | REFUTED | REFUTED | v4a6 | scan | avg(None, None) | 2 | case.jl:8 | picked case.jl:8 | case.jl:8 | yes |
| B | 01921 | REFUTED | REFUTED | v4a6 | evaluation | avg(Float64, Float64) | 2 | case.jl:8 | picked case.jl:8 | case.jl:8 | yes |
| B | 01928 | REFUTED | REFUTED | frozen | scan | avg(None, None) | 2 | case.jl:8 | - | case.jl:8 | yes |
| B | 01928 | REFUTED | REFUTED | frozen | evaluation | avg(Float64, Float64) | 2 | case.jl:8 | - | case.jl:8 | yes |
| B | 01928 | REFUTED | REFUTED | v4a6 | scan | avg(None, None) | 2 | case.jl:8 | picked case.jl:8 | case.jl:8 | yes |
| B | 01928 | REFUTED | REFUTED | v4a6 | evaluation | avg(Float64, Float64) | 2 | case.jl:8 | picked case.jl:8 | case.jl:8 | yes |
| B | 01968 | REFUTED | REFUTED | frozen | scan | avg(None, None) | 2 | case.jl:8 | - | case.jl:8 | yes |
| B | 01968 | REFUTED | REFUTED | frozen | evaluation | avg(Float64, Float64) | 2 | case.jl:8 | - | case.jl:8 | yes |
| B | 01968 | REFUTED | REFUTED | v4a6 | scan | avg(None, None) | 2 | case.jl:8 | picked case.jl:8 | case.jl:8 | yes |
| B | 01968 | REFUTED | REFUTED | v4a6 | evaluation | avg(Float64, Float64) | 2 | case.jl:8 | picked case.jl:8 | case.jl:8 | yes |
| B | 01978 | REFUTED | REFUTED | frozen | scan | avg(None, None) | 2 | case.jl:8 | - | case.jl:8 | yes |
| B | 01978 | REFUTED | REFUTED | frozen | evaluation | avg(Float64, Float64) | 2 | case.jl:8 | - | case.jl:8 | yes |
| B | 01978 | REFUTED | REFUTED | v4a6 | scan | avg(None, None) | 2 | case.jl:8 | picked case.jl:8 | case.jl:8 | yes |
| B | 01978 | REFUTED | REFUTED | v4a6 | evaluation | avg(Float64, Float64) | 2 | case.jl:8 | picked case.jl:8 | case.jl:8 | yes |
| B | 02005 | REFUTED | REFUTED | frozen | scan | avg(None, None) | 2 | case.jl:8 | - | case.jl:8 | yes |
| B | 02005 | REFUTED | REFUTED | frozen | evaluation | avg(Float64, Float64) | 2 | case.jl:8 | - | case.jl:8 | yes |
| B | 02005 | REFUTED | REFUTED | v4a6 | scan | avg(None, None) | 2 | case.jl:8 | picked case.jl:8 | case.jl:8 | yes |
| B | 02005 | REFUTED | REFUTED | v4a6 | evaluation | avg(Float64, Float64) | 2 | case.jl:8 | picked case.jl:8 | case.jl:8 | yes |
| B | 02081 | REFUTED | REFUTED | frozen | scan | avg(None, None) | 2 | case.jl:8 | - | case.jl:8 | yes |
| B | 02081 | REFUTED | REFUTED | frozen | evaluation | avg(Float64, Float64) | 2 | case.jl:8 | - | case.jl:8 | yes |
| B | 02081 | REFUTED | REFUTED | v4a6 | scan | avg(None, None) | 2 | case.jl:8 | picked case.jl:8 | case.jl:8 | yes |
| B | 02081 | REFUTED | REFUTED | v4a6 | evaluation | avg(Float64, Float64) | 2 | case.jl:8 | picked case.jl:8 | case.jl:8 | yes |
| B | 02093 | REFUTED | REFUTED | frozen | scan | avg(None, None) | 2 | case.jl:8 | - | case.jl:8 | yes |
| B | 02093 | REFUTED | REFUTED | frozen | evaluation | avg(Float64, Float64) | 2 | case.jl:8 | - | case.jl:8 | yes |
| B | 02093 | REFUTED | REFUTED | v4a6 | scan | avg(None, None) | 2 | case.jl:8 | picked case.jl:8 | case.jl:8 | yes |
| B | 02093 | REFUTED | REFUTED | v4a6 | evaluation | avg(Float64, Float64) | 2 | case.jl:8 | picked case.jl:8 | case.jl:8 | yes |
| B | 02149 | REFUTED | REFUTED | frozen | scan | avg(None, None) | 2 | case.jl:8 | - | case.jl:8 | yes |
| B | 02149 | REFUTED | REFUTED | frozen | evaluation | avg(Float64, Float64) | 2 | case.jl:8 | - | case.jl:8 | yes |
| B | 02149 | REFUTED | REFUTED | v4a6 | scan | avg(None, None) | 2 | case.jl:8 | picked case.jl:8 | case.jl:8 | yes |
| B | 02149 | REFUTED | REFUTED | v4a6 | evaluation | avg(Float64, Float64) | 2 | case.jl:8 | picked case.jl:8 | case.jl:8 | yes |
| B | 02170 | REFUTED | REFUTED | frozen | scan | avg(None, None) | 2 | case.jl:8 | - | case.jl:8 | yes |
| B | 02170 | REFUTED | REFUTED | frozen | evaluation | avg(Float64, Float64) | 2 | case.jl:8 | - | case.jl:8 | yes |
| B | 02170 | REFUTED | REFUTED | v4a6 | scan | avg(None, None) | 2 | case.jl:8 | picked case.jl:8 | case.jl:8 | yes |
| B | 02170 | REFUTED | REFUTED | v4a6 | evaluation | avg(Float64, Float64) | 2 | case.jl:8 | picked case.jl:8 | case.jl:8 | yes |
| B | 02200 | REFUTED | REFUTED | frozen | scan | avg(None, None) | 2 | case.jl:8 | - | case.jl:8 | yes |
| B | 02200 | REFUTED | REFUTED | frozen | evaluation | avg(Float64, Float64) | 2 | case.jl:8 | - | case.jl:8 | yes |
| B | 02200 | REFUTED | REFUTED | v4a6 | scan | avg(None, None) | 2 | case.jl:8 | picked case.jl:8 | case.jl:8 | yes |
| B | 02200 | REFUTED | REFUTED | v4a6 | evaluation | avg(Float64, Float64) | 2 | case.jl:8 | picked case.jl:8 | case.jl:8 | yes |
| B | 02258 | REFUTED | REFUTED | frozen | scan | avg(None, None) | 2 | case.jl:8 | - | case.jl:8 | yes |
| B | 02258 | REFUTED | REFUTED | frozen | evaluation | avg(Float64, Float64) | 2 | case.jl:8 | - | case.jl:8 | yes |
| B | 02258 | REFUTED | REFUTED | v4a6 | scan | avg(None, None) | 2 | case.jl:8 | picked case.jl:8 | case.jl:8 | yes |
| B | 02258 | REFUTED | REFUTED | v4a6 | evaluation | avg(Float64, Float64) | 2 | case.jl:8 | picked case.jl:8 | case.jl:8 | yes |
| B | 02316 | REFUTED | REFUTED | frozen | scan | avg(None, None) | 2 | case.jl:8 | - | case.jl:8 | yes |
| B | 02316 | REFUTED | REFUTED | frozen | evaluation | avg(Float64, Float64) | 2 | case.jl:8 | - | case.jl:8 | yes |
| B | 02316 | REFUTED | REFUTED | v4a6 | scan | avg(None, None) | 2 | case.jl:8 | picked case.jl:8 | case.jl:8 | yes |
| B | 02316 | REFUTED | REFUTED | v4a6 | evaluation | avg(Float64, Float64) | 2 | case.jl:8 | picked case.jl:8 | case.jl:8 | yes |
| B | 02329 | REFUTED | REFUTED | frozen | scan | avg(None, None) | 2 | case.jl:8 | - | case.jl:8 | yes |
| B | 02329 | REFUTED | REFUTED | frozen | evaluation | avg(Float64, Float64) | 2 | case.jl:8 | - | case.jl:8 | yes |
| B | 02329 | REFUTED | REFUTED | v4a6 | scan | avg(None, None) | 2 | case.jl:8 | picked case.jl:8 | case.jl:8 | yes |
| B | 02329 | REFUTED | REFUTED | v4a6 | evaluation | avg(Float64, Float64) | 2 | case.jl:8 | picked case.jl:8 | case.jl:8 | yes |
| B | 02362 | REFUTED | REFUTED | frozen | scan | avg(None, None) | 2 | case.jl:8 | - | case.jl:8 | yes |
| B | 02362 | REFUTED | REFUTED | frozen | evaluation | avg(Float64, Float64) | 2 | case.jl:8 | - | case.jl:8 | yes |
| B | 02362 | REFUTED | REFUTED | v4a6 | scan | avg(None, None) | 2 | case.jl:8 | picked case.jl:8 | case.jl:8 | yes |
| B | 02362 | REFUTED | REFUTED | v4a6 | evaluation | avg(Float64, Float64) | 2 | case.jl:8 | picked case.jl:8 | case.jl:8 | yes |
| B | 02401 | REFUTED | REFUTED | frozen | scan | avg(None, None) | 2 | case.jl:8 | - | case.jl:8 | yes |
| B | 02401 | REFUTED | REFUTED | frozen | evaluation | avg(Float64, Float64) | 2 | case.jl:8 | - | case.jl:8 | yes |
| B | 02401 | REFUTED | REFUTED | v4a6 | scan | avg(None, None) | 2 | case.jl:8 | picked case.jl:8 | case.jl:8 | yes |
| B | 02401 | REFUTED | REFUTED | v4a6 | evaluation | avg(Float64, Float64) | 2 | case.jl:8 | picked case.jl:8 | case.jl:8 | yes |
| B | 02403 | REFUTED | REFUTED | frozen | scan | avg(None, None) | 2 | case.jl:8 | - | case.jl:8 | yes |
| B | 02403 | REFUTED | REFUTED | frozen | evaluation | avg(Float64, Float64) | 2 | case.jl:8 | - | case.jl:8 | yes |
| B | 02403 | REFUTED | REFUTED | v4a6 | scan | avg(None, None) | 2 | case.jl:8 | picked case.jl:8 | case.jl:8 | yes |
| B | 02403 | REFUTED | REFUTED | v4a6 | evaluation | avg(Float64, Float64) | 2 | case.jl:8 | picked case.jl:8 | case.jl:8 | yes |
| B | 02442 | REFUTED | REFUTED | frozen | scan | avg(None, None) | 2 | case.jl:8 | - | case.jl:8 | yes |
| B | 02442 | REFUTED | REFUTED | frozen | evaluation | avg(Float64, Float64) | 2 | case.jl:8 | - | case.jl:8 | yes |
| B | 02442 | REFUTED | REFUTED | v4a6 | scan | avg(None, None) | 2 | case.jl:8 | picked case.jl:8 | case.jl:8 | yes |
| B | 02442 | REFUTED | REFUTED | v4a6 | evaluation | avg(Float64, Float64) | 2 | case.jl:8 | picked case.jl:8 | case.jl:8 | yes |
| B | 02446 | REFUTED | REFUTED | frozen | scan | avg(None, None) | 2 | case.jl:8 | - | case.jl:8 | yes |
| B | 02446 | REFUTED | REFUTED | frozen | evaluation | avg(Float64, Float64) | 2 | case.jl:8 | - | case.jl:8 | yes |
| B | 02446 | REFUTED | REFUTED | v4a6 | scan | avg(None, None) | 2 | case.jl:8 | picked case.jl:8 | case.jl:8 | yes |
| B | 02446 | REFUTED | REFUTED | v4a6 | evaluation | avg(Float64, Float64) | 2 | case.jl:8 | picked case.jl:8 | case.jl:8 | yes |
| B | 02454 | REFUTED | REFUTED | frozen | scan | avg(None, None) | 2 | case.jl:8 | - | case.jl:8 | yes |
| B | 02454 | REFUTED | REFUTED | frozen | evaluation | avg(Float64, Float64) | 2 | case.jl:8 | - | case.jl:8 | yes |
| B | 02454 | REFUTED | REFUTED | v4a6 | scan | avg(None, None) | 2 | case.jl:8 | picked case.jl:8 | case.jl:8 | yes |
| B | 02454 | REFUTED | REFUTED | v4a6 | evaluation | avg(Float64, Float64) | 2 | case.jl:8 | picked case.jl:8 | case.jl:8 | yes |
| B | 02480 | REFUTED | REFUTED | frozen | scan | avg(None, None) | 2 | case.jl:8 | - | case.jl:8 | yes |
| B | 02480 | REFUTED | REFUTED | frozen | evaluation | avg(Float64, Float64) | 2 | case.jl:8 | - | case.jl:8 | yes |
| B | 02480 | REFUTED | REFUTED | v4a6 | scan | avg(None, None) | 2 | case.jl:8 | picked case.jl:8 | case.jl:8 | yes |
| B | 02480 | REFUTED | REFUTED | v4a6 | evaluation | avg(Float64, Float64) | 2 | case.jl:8 | picked case.jl:8 | case.jl:8 | yes |
| B | 02508 | REFUTED | REFUTED | frozen | scan | avg(None, None) | 2 | case.jl:8 | - | case.jl:8 | yes |
| B | 02508 | REFUTED | REFUTED | frozen | evaluation | avg(Float64, Float64) | 2 | case.jl:8 | - | case.jl:8 | yes |
| B | 02508 | REFUTED | REFUTED | v4a6 | scan | avg(None, None) | 2 | case.jl:8 | picked case.jl:8 | case.jl:8 | yes |
| B | 02508 | REFUTED | REFUTED | v4a6 | evaluation | avg(Float64, Float64) | 2 | case.jl:8 | picked case.jl:8 | case.jl:8 | yes |
| B | 02523 | REFUTED | REFUTED | frozen | scan | avg(None, None) | 2 | case.jl:8 | - | case.jl:8 | yes |
| B | 02523 | REFUTED | REFUTED | frozen | evaluation | avg(Float64, Float64) | 2 | case.jl:8 | - | case.jl:8 | yes |
| B | 02523 | REFUTED | REFUTED | v4a6 | scan | avg(None, None) | 2 | case.jl:8 | picked case.jl:8 | case.jl:8 | yes |
| B | 02523 | REFUTED | REFUTED | v4a6 | evaluation | avg(Float64, Float64) | 2 | case.jl:8 | picked case.jl:8 | case.jl:8 | yes |
| B | 02545 | REFUTED | REFUTED | frozen | scan | avg(None, None) | 2 | case.jl:8 | - | case.jl:8 | yes |
| B | 02545 | REFUTED | REFUTED | frozen | evaluation | avg(Float64, Float64) | 2 | case.jl:8 | - | case.jl:8 | yes |
| B | 02545 | REFUTED | REFUTED | v4a6 | scan | avg(None, None) | 2 | case.jl:8 | picked case.jl:8 | case.jl:8 | yes |
| B | 02545 | REFUTED | REFUTED | v4a6 | evaluation | avg(Float64, Float64) | 2 | case.jl:8 | picked case.jl:8 | case.jl:8 | yes |
| B | 02551 | REFUTED | REFUTED | frozen | scan | avg(None, None) | 2 | case.jl:8 | - | case.jl:8 | yes |
| B | 02551 | REFUTED | REFUTED | frozen | evaluation | avg(Float64, Float64) | 2 | case.jl:8 | - | case.jl:8 | yes |
| B | 02551 | REFUTED | REFUTED | v4a6 | scan | avg(None, None) | 2 | case.jl:8 | picked case.jl:8 | case.jl:8 | yes |
| B | 02551 | REFUTED | REFUTED | v4a6 | evaluation | avg(Float64, Float64) | 2 | case.jl:8 | picked case.jl:8 | case.jl:8 | yes |
| B | 02555 | REFUTED | REFUTED | frozen | scan | avg(None, None) | 2 | case.jl:8 | - | case.jl:8 | yes |
| B | 02555 | REFUTED | REFUTED | frozen | evaluation | avg(Float64, Float64) | 2 | case.jl:8 | - | case.jl:8 | yes |
| B | 02555 | REFUTED | REFUTED | v4a6 | scan | avg(None, None) | 2 | case.jl:8 | picked case.jl:8 | case.jl:8 | yes |
| B | 02555 | REFUTED | REFUTED | v4a6 | evaluation | avg(Float64, Float64) | 2 | case.jl:8 | picked case.jl:8 | case.jl:8 | yes |
| B | 02588 | REFUTED | REFUTED | frozen | scan | avg(None, None) | 2 | case.jl:8 | - | case.jl:8 | yes |
| B | 02588 | REFUTED | REFUTED | frozen | evaluation | avg(Float64, Float64) | 2 | case.jl:8 | - | case.jl:8 | yes |
| B | 02588 | REFUTED | REFUTED | v4a6 | scan | avg(None, None) | 2 | case.jl:8 | picked case.jl:8 | case.jl:8 | yes |
| B | 02588 | REFUTED | REFUTED | v4a6 | evaluation | avg(Float64, Float64) | 2 | case.jl:8 | picked case.jl:8 | case.jl:8 | yes |
| B | 02593 | REFUTED | REFUTED | frozen | scan | avg(None, None) | 2 | case.jl:8 | - | case.jl:8 | yes |
| B | 02593 | REFUTED | REFUTED | frozen | evaluation | avg(Float64, Float64) | 2 | case.jl:8 | - | case.jl:8 | yes |
| B | 02593 | REFUTED | REFUTED | v4a6 | scan | avg(None, None) | 2 | case.jl:8 | picked case.jl:8 | case.jl:8 | yes |
| B | 02593 | REFUTED | REFUTED | v4a6 | evaluation | avg(Float64, Float64) | 2 | case.jl:8 | picked case.jl:8 | case.jl:8 | yes |
| B | 02603 | REFUTED | REFUTED | frozen | scan | avg(None, None) | 2 | case.jl:8 | - | case.jl:8 | yes |
| B | 02603 | REFUTED | REFUTED | frozen | evaluation | avg(Float64, Float64) | 2 | case.jl:8 | - | case.jl:8 | yes |
| B | 02603 | REFUTED | REFUTED | v4a6 | scan | avg(None, None) | 2 | case.jl:8 | picked case.jl:8 | case.jl:8 | yes |
| B | 02603 | REFUTED | REFUTED | v4a6 | evaluation | avg(Float64, Float64) | 2 | case.jl:8 | picked case.jl:8 | case.jl:8 | yes |
| B | 02657 | REFUTED | REFUTED | frozen | scan | avg(None, None) | 2 | case.jl:8 | - | case.jl:8 | yes |
| B | 02657 | REFUTED | REFUTED | frozen | evaluation | avg(Float64, Float64) | 2 | case.jl:8 | - | case.jl:8 | yes |
| B | 02657 | REFUTED | REFUTED | v4a6 | scan | avg(None, None) | 2 | case.jl:8 | picked case.jl:8 | case.jl:8 | yes |
| B | 02657 | REFUTED | REFUTED | v4a6 | evaluation | avg(Float64, Float64) | 2 | case.jl:8 | picked case.jl:8 | case.jl:8 | yes |
| B | 02668 | REFUTED | REFUTED | frozen | scan | avg(None, None) | 2 | case.jl:8 | - | case.jl:8 | yes |
| B | 02668 | REFUTED | REFUTED | frozen | evaluation | avg(Float64, Float64) | 2 | case.jl:8 | - | case.jl:8 | yes |
| B | 02668 | REFUTED | REFUTED | v4a6 | scan | avg(None, None) | 2 | case.jl:8 | picked case.jl:8 | case.jl:8 | yes |
| B | 02668 | REFUTED | REFUTED | v4a6 | evaluation | avg(Float64, Float64) | 2 | case.jl:8 | picked case.jl:8 | case.jl:8 | yes |
| B | 02725 | REFUTED | REFUTED | frozen | scan | avg(None, None) | 2 | case.jl:8 | - | case.jl:8 | yes |
| B | 02725 | REFUTED | REFUTED | frozen | evaluation | avg(Float64, Float64) | 2 | case.jl:8 | - | case.jl:8 | yes |
| B | 02725 | REFUTED | REFUTED | v4a6 | scan | avg(None, None) | 2 | case.jl:8 | picked case.jl:8 | case.jl:8 | yes |
| B | 02725 | REFUTED | REFUTED | v4a6 | evaluation | avg(Float64, Float64) | 2 | case.jl:8 | picked case.jl:8 | case.jl:8 | yes |
| B | 02751 | REFUTED | REFUTED | frozen | scan | avg(None, None) | 2 | case.jl:8 | - | case.jl:8 | yes |
| B | 02751 | REFUTED | REFUTED | frozen | evaluation | avg(Float64, Float64) | 2 | case.jl:8 | - | case.jl:8 | yes |
| B | 02751 | REFUTED | REFUTED | v4a6 | scan | avg(None, None) | 2 | case.jl:8 | picked case.jl:8 | case.jl:8 | yes |
| B | 02751 | REFUTED | REFUTED | v4a6 | evaluation | avg(Float64, Float64) | 2 | case.jl:8 | picked case.jl:8 | case.jl:8 | yes |
| B | 02757 | REFUTED | REFUTED | frozen | scan | avg(None, None) | 2 | case.jl:8 | - | case.jl:8 | yes |
| B | 02757 | REFUTED | REFUTED | frozen | evaluation | avg(Float64, Float64) | 2 | case.jl:8 | - | case.jl:8 | yes |
| B | 02757 | REFUTED | REFUTED | v4a6 | scan | avg(None, None) | 2 | case.jl:8 | picked case.jl:8 | case.jl:8 | yes |
| B | 02757 | REFUTED | REFUTED | v4a6 | evaluation | avg(Float64, Float64) | 2 | case.jl:8 | picked case.jl:8 | case.jl:8 | yes |
| B | 02776 | REFUTED | REFUTED | frozen | scan | avg(None, None) | 2 | case.jl:8 | - | case.jl:8 | yes |
| B | 02776 | REFUTED | REFUTED | frozen | evaluation | avg(Float64, Float64) | 2 | case.jl:8 | - | case.jl:8 | yes |
| B | 02776 | REFUTED | REFUTED | v4a6 | scan | avg(None, None) | 2 | case.jl:8 | picked case.jl:8 | case.jl:8 | yes |
| B | 02776 | REFUTED | REFUTED | v4a6 | evaluation | avg(Float64, Float64) | 2 | case.jl:8 | picked case.jl:8 | case.jl:8 | yes |
| B | 02803 | REFUTED | REFUTED | frozen | scan | avg(None, None) | 2 | case.jl:8 | - | case.jl:8 | yes |
| B | 02803 | REFUTED | REFUTED | frozen | evaluation | avg(Float64, Float64) | 2 | case.jl:8 | - | case.jl:8 | yes |
| B | 02803 | REFUTED | REFUTED | v4a6 | scan | avg(None, None) | 2 | case.jl:8 | picked case.jl:8 | case.jl:8 | yes |
| B | 02803 | REFUTED | REFUTED | v4a6 | evaluation | avg(Float64, Float64) | 2 | case.jl:8 | picked case.jl:8 | case.jl:8 | yes |
| B | 02830 | REFUTED | REFUTED | frozen | scan | avg(None, None) | 2 | case.jl:8 | - | case.jl:8 | yes |
| B | 02830 | REFUTED | REFUTED | frozen | evaluation | avg(Float64, Float64) | 2 | case.jl:8 | - | case.jl:8 | yes |
| B | 02830 | REFUTED | REFUTED | v4a6 | scan | avg(None, None) | 2 | case.jl:8 | picked case.jl:8 | case.jl:8 | yes |
| B | 02830 | REFUTED | REFUTED | v4a6 | evaluation | avg(Float64, Float64) | 2 | case.jl:8 | picked case.jl:8 | case.jl:8 | yes |
| B | 02844 | REFUTED | REFUTED | frozen | scan | avg(None, None) | 2 | case.jl:8 | - | case.jl:8 | yes |
| B | 02844 | REFUTED | REFUTED | frozen | evaluation | avg(Float64, Float64) | 2 | case.jl:8 | - | case.jl:8 | yes |
| B | 02844 | REFUTED | REFUTED | v4a6 | scan | avg(None, None) | 2 | case.jl:8 | picked case.jl:8 | case.jl:8 | yes |
| B | 02844 | REFUTED | REFUTED | v4a6 | evaluation | avg(Float64, Float64) | 2 | case.jl:8 | picked case.jl:8 | case.jl:8 | yes |
| B | 02874 | REFUTED | REFUTED | frozen | scan | avg(None, None) | 2 | case.jl:8 | - | case.jl:8 | yes |
| B | 02874 | REFUTED | REFUTED | frozen | evaluation | avg(Float64, Float64) | 2 | case.jl:8 | - | case.jl:8 | yes |
| B | 02874 | REFUTED | REFUTED | v4a6 | scan | avg(None, None) | 2 | case.jl:8 | picked case.jl:8 | case.jl:8 | yes |
| B | 02874 | REFUTED | REFUTED | v4a6 | evaluation | avg(Float64, Float64) | 2 | case.jl:8 | picked case.jl:8 | case.jl:8 | yes |
| B | 02912 | REFUTED | REFUTED | frozen | scan | avg(None, None) | 2 | case.jl:8 | - | case.jl:8 | yes |
| B | 02912 | REFUTED | REFUTED | frozen | evaluation | avg(Float64, Float64) | 2 | case.jl:8 | - | case.jl:8 | yes |
| B | 02912 | REFUTED | REFUTED | v4a6 | scan | avg(None, None) | 2 | case.jl:8 | picked case.jl:8 | case.jl:8 | yes |
| B | 02912 | REFUTED | REFUTED | v4a6 | evaluation | avg(Float64, Float64) | 2 | case.jl:8 | picked case.jl:8 | case.jl:8 | yes |
| B | 02919 | REFUTED | REFUTED | frozen | scan | avg(None, None) | 2 | case.jl:8 | - | case.jl:8 | yes |
| B | 02919 | REFUTED | REFUTED | frozen | evaluation | avg(Float64, Float64) | 2 | case.jl:8 | - | case.jl:8 | yes |
| B | 02919 | REFUTED | REFUTED | v4a6 | scan | avg(None, None) | 2 | case.jl:8 | picked case.jl:8 | case.jl:8 | yes |
| B | 02919 | REFUTED | REFUTED | v4a6 | evaluation | avg(Float64, Float64) | 2 | case.jl:8 | picked case.jl:8 | case.jl:8 | yes |
| B | 02973 | REFUTED | REFUTED | frozen | scan | avg(None, None) | 2 | case.jl:8 | - | case.jl:8 | yes |
| B | 02973 | REFUTED | REFUTED | frozen | evaluation | avg(Float64, Float64) | 2 | case.jl:8 | - | case.jl:8 | yes |
| B | 02973 | REFUTED | REFUTED | v4a6 | scan | avg(None, None) | 2 | case.jl:8 | picked case.jl:8 | case.jl:8 | yes |
| B | 02973 | REFUTED | REFUTED | v4a6 | evaluation | avg(Float64, Float64) | 2 | case.jl:8 | picked case.jl:8 | case.jl:8 | yes |
| B | 02977 | REFUTED | REFUTED | frozen | scan | avg(None, None) | 2 | case.jl:8 | - | case.jl:8 | yes |
| B | 02977 | REFUTED | REFUTED | frozen | evaluation | avg(Float64, Float64) | 2 | case.jl:8 | - | case.jl:8 | yes |
| B | 02977 | REFUTED | REFUTED | v4a6 | scan | avg(None, None) | 2 | case.jl:8 | picked case.jl:8 | case.jl:8 | yes |
| B | 02977 | REFUTED | REFUTED | v4a6 | evaluation | avg(Float64, Float64) | 2 | case.jl:8 | picked case.jl:8 | case.jl:8 | yes |
| B | 02978 | REFUTED | REFUTED | frozen | scan | avg(None, None) | 2 | case.jl:8 | - | case.jl:8 | yes |
| B | 02978 | REFUTED | REFUTED | frozen | evaluation | avg(Float64, Float64) | 2 | case.jl:8 | - | case.jl:8 | yes |
| B | 02978 | REFUTED | REFUTED | v4a6 | scan | avg(None, None) | 2 | case.jl:8 | picked case.jl:8 | case.jl:8 | yes |
| B | 02978 | REFUTED | REFUTED | v4a6 | evaluation | avg(Float64, Float64) | 2 | case.jl:8 | picked case.jl:8 | case.jl:8 | yes |
| B | 02985 | REFUTED | REFUTED | frozen | scan | avg(None, None) | 2 | case.jl:8 | - | case.jl:8 | yes |
| B | 02985 | REFUTED | REFUTED | frozen | evaluation | avg(Float64, Float64) | 2 | case.jl:8 | - | case.jl:8 | yes |
| B | 02985 | REFUTED | REFUTED | v4a6 | scan | avg(None, None) | 2 | case.jl:8 | picked case.jl:8 | case.jl:8 | yes |
| B | 02985 | REFUTED | REFUTED | v4a6 | evaluation | avg(Float64, Float64) | 2 | case.jl:8 | picked case.jl:8 | case.jl:8 | yes |
| B | 03002 | REFUTED | REFUTED | frozen | scan | avg(None, None) | 2 | case.jl:8 | - | case.jl:8 | yes |
| B | 03002 | REFUTED | REFUTED | frozen | evaluation | avg(Float64, Float64) | 2 | case.jl:8 | - | case.jl:8 | yes |
| B | 03002 | REFUTED | REFUTED | v4a6 | scan | avg(None, None) | 2 | case.jl:8 | picked case.jl:8 | case.jl:8 | yes |
| B | 03002 | REFUTED | REFUTED | v4a6 | evaluation | avg(Float64, Float64) | 2 | case.jl:8 | picked case.jl:8 | case.jl:8 | yes |
| B | 03033 | REFUTED | REFUTED | frozen | scan | avg(None, None) | 2 | case.jl:8 | - | case.jl:8 | yes |
| B | 03033 | REFUTED | REFUTED | frozen | evaluation | avg(Float64, Float64) | 2 | case.jl:8 | - | case.jl:8 | yes |
| B | 03033 | REFUTED | REFUTED | v4a6 | scan | avg(None, None) | 2 | case.jl:8 | picked case.jl:8 | case.jl:8 | yes |
| B | 03033 | REFUTED | REFUTED | v4a6 | evaluation | avg(Float64, Float64) | 2 | case.jl:8 | picked case.jl:8 | case.jl:8 | yes |
| B | 03053 | REFUTED | REFUTED | frozen | scan | avg(None, None) | 2 | case.jl:8 | - | case.jl:8 | yes |
| B | 03053 | REFUTED | REFUTED | frozen | evaluation | avg(Float64, Float64) | 2 | case.jl:8 | - | case.jl:8 | yes |
| B | 03053 | REFUTED | REFUTED | v4a6 | scan | avg(None, None) | 2 | case.jl:8 | picked case.jl:8 | case.jl:8 | yes |
| B | 03053 | REFUTED | REFUTED | v4a6 | evaluation | avg(Float64, Float64) | 2 | case.jl:8 | picked case.jl:8 | case.jl:8 | yes |
| B | 03061 | REFUTED | REFUTED | frozen | scan | avg(None, None) | 2 | case.jl:8 | - | case.jl:8 | yes |
| B | 03061 | REFUTED | REFUTED | frozen | evaluation | avg(Float64, Float64) | 2 | case.jl:8 | - | case.jl:8 | yes |
| B | 03061 | REFUTED | REFUTED | v4a6 | scan | avg(None, None) | 2 | case.jl:8 | picked case.jl:8 | case.jl:8 | yes |
| B | 03061 | REFUTED | REFUTED | v4a6 | evaluation | avg(Float64, Float64) | 2 | case.jl:8 | picked case.jl:8 | case.jl:8 | yes |
| B | 03080 | REFUTED | REFUTED | frozen | scan | avg(None, None) | 2 | case.jl:8 | - | case.jl:8 | yes |
| B | 03080 | REFUTED | REFUTED | frozen | evaluation | avg(Float64, Float64) | 2 | case.jl:8 | - | case.jl:8 | yes |
| B | 03080 | REFUTED | REFUTED | v4a6 | scan | avg(None, None) | 2 | case.jl:8 | picked case.jl:8 | case.jl:8 | yes |
| B | 03080 | REFUTED | REFUTED | v4a6 | evaluation | avg(Float64, Float64) | 2 | case.jl:8 | picked case.jl:8 | case.jl:8 | yes |
| B | 03090 | REFUTED | REFUTED | frozen | scan | avg(None, None) | 2 | case.jl:8 | - | case.jl:8 | yes |
| B | 03090 | REFUTED | REFUTED | frozen | evaluation | avg(Float64, Float64) | 2 | case.jl:8 | - | case.jl:8 | yes |
| B | 03090 | REFUTED | REFUTED | v4a6 | scan | avg(None, None) | 2 | case.jl:8 | picked case.jl:8 | case.jl:8 | yes |
| B | 03090 | REFUTED | REFUTED | v4a6 | evaluation | avg(Float64, Float64) | 2 | case.jl:8 | picked case.jl:8 | case.jl:8 | yes |
| B | 03104 | REFUTED | REFUTED | frozen | scan | avg(None, None) | 2 | case.jl:8 | - | case.jl:8 | yes |
| B | 03104 | REFUTED | REFUTED | frozen | evaluation | avg(Float64, Float64) | 2 | case.jl:8 | - | case.jl:8 | yes |
| B | 03104 | REFUTED | REFUTED | v4a6 | scan | avg(None, None) | 2 | case.jl:8 | picked case.jl:8 | case.jl:8 | yes |
| B | 03104 | REFUTED | REFUTED | v4a6 | evaluation | avg(Float64, Float64) | 2 | case.jl:8 | picked case.jl:8 | case.jl:8 | yes |
| B | 03140 | REFUTED | REFUTED | frozen | scan | avg(None, None) | 2 | case.jl:8 | - | case.jl:8 | yes |
| B | 03140 | REFUTED | REFUTED | frozen | evaluation | avg(Float64, Float64) | 2 | case.jl:8 | - | case.jl:8 | yes |
| B | 03140 | REFUTED | REFUTED | v4a6 | scan | avg(None, None) | 2 | case.jl:8 | picked case.jl:8 | case.jl:8 | yes |
| B | 03140 | REFUTED | REFUTED | v4a6 | evaluation | avg(Float64, Float64) | 2 | case.jl:8 | picked case.jl:8 | case.jl:8 | yes |
| B | 03156 | REFUTED | REFUTED | frozen | scan | avg(None, None) | 2 | case.jl:8 | - | case.jl:8 | yes |
| B | 03156 | REFUTED | REFUTED | frozen | evaluation | avg(Float64, Float64) | 2 | case.jl:8 | - | case.jl:8 | yes |
| B | 03156 | REFUTED | REFUTED | v4a6 | scan | avg(None, None) | 2 | case.jl:8 | picked case.jl:8 | case.jl:8 | yes |
| B | 03156 | REFUTED | REFUTED | v4a6 | evaluation | avg(Float64, Float64) | 2 | case.jl:8 | picked case.jl:8 | case.jl:8 | yes |
| B | 03162 | REFUTED | REFUTED | frozen | scan | avg(None, None) | 2 | case.jl:8 | - | case.jl:8 | yes |
| B | 03162 | REFUTED | REFUTED | frozen | evaluation | avg(Float64, Float64) | 2 | case.jl:8 | - | case.jl:8 | yes |
| B | 03162 | REFUTED | REFUTED | v4a6 | scan | avg(None, None) | 2 | case.jl:8 | picked case.jl:8 | case.jl:8 | yes |
| B | 03162 | REFUTED | REFUTED | v4a6 | evaluation | avg(Float64, Float64) | 2 | case.jl:8 | picked case.jl:8 | case.jl:8 | yes |
| B | 03166 | REFUTED | REFUTED | frozen | scan | avg(None, None) | 2 | case.jl:8 | - | case.jl:8 | yes |
| B | 03166 | REFUTED | REFUTED | frozen | evaluation | avg(Float64, Float64) | 2 | case.jl:8 | - | case.jl:8 | yes |
| B | 03166 | REFUTED | REFUTED | v4a6 | scan | avg(None, None) | 2 | case.jl:8 | picked case.jl:8 | case.jl:8 | yes |
| B | 03166 | REFUTED | REFUTED | v4a6 | evaluation | avg(Float64, Float64) | 2 | case.jl:8 | picked case.jl:8 | case.jl:8 | yes |
| C | 00205 | VERIFIED | VERIFIED | frozen | scan | avg(None, None) | 2 | case.jl:8 | - | case.jl:8 | yes |
| C | 00205 | VERIFIED | VERIFIED | frozen | evaluation | avg(Float64, Float64) | 2 | case.jl:8 | - | case.jl:8 | yes |
| C | 00205 | VERIFIED | VERIFIED | v4a6 | scan | avg(None, None) | 2 | case.jl:8 | picked case.jl:8 | case.jl:8 | yes |
| C | 00205 | VERIFIED | VERIFIED | v4a6 | evaluation | avg(Float64, Float64) | 2 | case.jl:8 | picked case.jl:8 | case.jl:8 | yes |
| C | 00422 | VERIFIED | VERIFIED | frozen | scan | avg(None, None) | 2 | case.jl:8 | - | case.jl:8 | yes |
| C | 00422 | VERIFIED | VERIFIED | frozen | evaluation | avg(Float64, Float64) | 2 | case.jl:8 | - | case.jl:8 | yes |
| C | 00422 | VERIFIED | VERIFIED | v4a6 | scan | avg(None, None) | 2 | case.jl:8 | picked case.jl:8 | case.jl:8 | yes |
| C | 00422 | VERIFIED | VERIFIED | v4a6 | evaluation | avg(Float64, Float64) | 2 | case.jl:8 | picked case.jl:8 | case.jl:8 | yes |
| C | 00633 | VERIFIED | VERIFIED | frozen | scan | avg(None, None) | 2 | case.jl:8 | - | case.jl:8 | yes |
| C | 00633 | VERIFIED | VERIFIED | frozen | evaluation | avg(Float64, Float64) | 2 | case.jl:8 | - | case.jl:8 | yes |
| C | 00633 | VERIFIED | VERIFIED | v4a6 | scan | avg(None, None) | 2 | case.jl:8 | picked case.jl:8 | case.jl:8 | yes |
| C | 00633 | VERIFIED | VERIFIED | v4a6 | evaluation | avg(Float64, Float64) | 2 | case.jl:8 | picked case.jl:8 | case.jl:8 | yes |
| C | 00832 | VERIFIED | VERIFIED | frozen | scan | avg(None, None) | 2 | case.jl:8 | - | case.jl:8 | yes |
| C | 00832 | VERIFIED | VERIFIED | frozen | evaluation | avg(Float64, Float64) | 2 | case.jl:8 | - | case.jl:8 | yes |
| C | 00832 | VERIFIED | VERIFIED | v4a6 | scan | avg(None, None) | 2 | case.jl:8 | picked case.jl:8 | case.jl:8 | yes |
| C | 00832 | VERIFIED | VERIFIED | v4a6 | evaluation | avg(Float64, Float64) | 2 | case.jl:8 | picked case.jl:8 | case.jl:8 | yes |
| C | 00862 | REFUTED | REFUTED | frozen | scan | avg(None, None) | 2 | case.jl:8 | - | case.jl:8 | yes |
| C | 00862 | REFUTED | REFUTED | frozen | evaluation | avg(Float64, Float64) | 2 | case.jl:8 | - | case.jl:8 | yes |
| C | 00862 | REFUTED | REFUTED | v4a6 | scan | avg(None, None) | 2 | case.jl:8 | picked case.jl:8 | case.jl:8 | yes |
| C | 00862 | REFUTED | REFUTED | v4a6 | evaluation | avg(Float64, Float64) | 2 | case.jl:8 | picked case.jl:8 | case.jl:8 | yes |
| C | 01086 | REFUTED | REFUTED | frozen | scan | avg(None, None) | 2 | case.jl:8 | - | case.jl:8 | yes |
| C | 01086 | REFUTED | REFUTED | frozen | evaluation | avg(Float64, Float64) | 2 | case.jl:8 | - | case.jl:8 | yes |
| C | 01086 | REFUTED | REFUTED | v4a6 | scan | avg(None, None) | 2 | case.jl:8 | picked case.jl:8 | case.jl:8 | yes |
| C | 01086 | REFUTED | REFUTED | v4a6 | evaluation | avg(Float64, Float64) | 2 | case.jl:8 | picked case.jl:8 | case.jl:8 | yes |
| C | 01190 | REFUTED | REFUTED | frozen | scan | avg(None, None) | 2 | case.jl:8 | - | case.jl:8 | yes |
| C | 01190 | REFUTED | REFUTED | frozen | evaluation | avg(Float64, Float64) | 2 | case.jl:8 | - | case.jl:8 | yes |
| C | 01190 | REFUTED | REFUTED | v4a6 | scan | avg(None, None) | 2 | case.jl:8 | picked case.jl:8 | case.jl:8 | yes |
| C | 01190 | REFUTED | REFUTED | v4a6 | evaluation | avg(Float64, Float64) | 2 | case.jl:8 | picked case.jl:8 | case.jl:8 | yes |
| C | 01213 | REFUTED | REFUTED | frozen | scan | avg(None, None) | 2 | case.jl:8 | - | case.jl:8 | yes |
| C | 01213 | REFUTED | REFUTED | frozen | evaluation | avg(Float64, Float64) | 2 | case.jl:8 | - | case.jl:8 | yes |
| C | 01213 | REFUTED | REFUTED | v4a6 | scan | avg(None, None) | 2 | case.jl:8 | picked case.jl:8 | case.jl:8 | yes |
| C | 01213 | REFUTED | REFUTED | v4a6 | evaluation | avg(Float64, Float64) | 2 | case.jl:8 | picked case.jl:8 | case.jl:8 | yes |
| C | 01251 | REFUTED | REFUTED | frozen | scan | avg(None, None) | 2 | case.jl:8 | - | case.jl:8 | yes |
| C | 01251 | REFUTED | REFUTED | frozen | evaluation | avg(Float64, Float64) | 2 | case.jl:8 | - | case.jl:8 | yes |
| C | 01251 | REFUTED | REFUTED | v4a6 | scan | avg(None, None) | 2 | case.jl:8 | picked case.jl:8 | case.jl:8 | yes |
| C | 01251 | REFUTED | REFUTED | v4a6 | evaluation | avg(Float64, Float64) | 2 | case.jl:8 | picked case.jl:8 | case.jl:8 | yes |
| C | 01253 | REFUTED | REFUTED | frozen | scan | avg(None, None) | 2 | case.jl:8 | - | case.jl:8 | yes |
| C | 01253 | REFUTED | REFUTED | frozen | evaluation | avg(Float64, Float64) | 2 | case.jl:8 | - | case.jl:8 | yes |
| C | 01253 | REFUTED | REFUTED | v4a6 | scan | avg(None, None) | 2 | case.jl:8 | picked case.jl:8 | case.jl:8 | yes |
| C | 01253 | REFUTED | REFUTED | v4a6 | evaluation | avg(Float64, Float64) | 2 | case.jl:8 | picked case.jl:8 | case.jl:8 | yes |
| C | 01279 | REFUTED | REFUTED | frozen | scan | avg(None, None) | 2 | case.jl:8 | - | case.jl:8 | yes |
| C | 01279 | REFUTED | REFUTED | frozen | evaluation | avg(Float64, Float64) | 2 | case.jl:8 | - | case.jl:8 | yes |
| C | 01279 | REFUTED | REFUTED | v4a6 | scan | avg(None, None) | 2 | case.jl:8 | picked case.jl:8 | case.jl:8 | yes |
| C | 01279 | REFUTED | REFUTED | v4a6 | evaluation | avg(Float64, Float64) | 2 | case.jl:8 | picked case.jl:8 | case.jl:8 | yes |
| C | 01424 | REFUTED | REFUTED | frozen | scan | avg(None, None) | 2 | case.jl:8 | - | case.jl:8 | yes |
| C | 01424 | REFUTED | REFUTED | frozen | evaluation | avg(Float64, Float64) | 2 | case.jl:8 | - | case.jl:8 | yes |
| C | 01424 | REFUTED | REFUTED | v4a6 | scan | avg(None, None) | 2 | case.jl:8 | picked case.jl:8 | case.jl:8 | yes |
| C | 01424 | REFUTED | REFUTED | v4a6 | evaluation | avg(Float64, Float64) | 2 | case.jl:8 | picked case.jl:8 | case.jl:8 | yes |
| C | 01458 | REFUTED | REFUTED | frozen | scan | avg(None, None) | 2 | case.jl:8 | - | case.jl:8 | yes |
| C | 01458 | REFUTED | REFUTED | frozen | evaluation | avg(Float64, Float64) | 2 | case.jl:8 | - | case.jl:8 | yes |
| C | 01458 | REFUTED | REFUTED | v4a6 | scan | avg(None, None) | 2 | case.jl:8 | picked case.jl:8 | case.jl:8 | yes |
| C | 01458 | REFUTED | REFUTED | v4a6 | evaluation | avg(Float64, Float64) | 2 | case.jl:8 | picked case.jl:8 | case.jl:8 | yes |
| C | 01483 | REFUTED | REFUTED | frozen | scan | avg(None, None) | 2 | case.jl:8 | - | case.jl:8 | yes |
| C | 01483 | REFUTED | REFUTED | frozen | evaluation | avg(Float64, Float64) | 2 | case.jl:8 | - | case.jl:8 | yes |
| C | 01483 | REFUTED | REFUTED | v4a6 | scan | avg(None, None) | 2 | case.jl:8 | picked case.jl:8 | case.jl:8 | yes |
| C | 01483 | REFUTED | REFUTED | v4a6 | evaluation | avg(Float64, Float64) | 2 | case.jl:8 | picked case.jl:8 | case.jl:8 | yes |
| C | 01489 | REFUTED | REFUTED | frozen | scan | avg(None, None) | 2 | case.jl:8 | - | case.jl:8 | yes |
| C | 01489 | REFUTED | REFUTED | frozen | evaluation | avg(Float64, Float64) | 2 | case.jl:8 | - | case.jl:8 | yes |
| C | 01489 | REFUTED | REFUTED | v4a6 | scan | avg(None, None) | 2 | case.jl:8 | picked case.jl:8 | case.jl:8 | yes |
| C | 01489 | REFUTED | REFUTED | v4a6 | evaluation | avg(Float64, Float64) | 2 | case.jl:8 | picked case.jl:8 | case.jl:8 | yes |
| C | 01530 | REFUTED | REFUTED | frozen | scan | avg(None, None) | 2 | case.jl:8 | - | case.jl:8 | yes |
| C | 01530 | REFUTED | REFUTED | frozen | evaluation | avg(Float64, Float64) | 2 | case.jl:8 | - | case.jl:8 | yes |
| C | 01530 | REFUTED | REFUTED | v4a6 | scan | avg(None, None) | 2 | case.jl:8 | picked case.jl:8 | case.jl:8 | yes |
| C | 01530 | REFUTED | REFUTED | v4a6 | evaluation | avg(Float64, Float64) | 2 | case.jl:8 | picked case.jl:8 | case.jl:8 | yes |
| C | 01566 | REFUTED | REFUTED | frozen | scan | avg(None, None) | 2 | case.jl:8 | - | case.jl:8 | yes |
| C | 01566 | REFUTED | REFUTED | frozen | evaluation | avg(Float64, Float64) | 2 | case.jl:8 | - | case.jl:8 | yes |
| C | 01566 | REFUTED | REFUTED | v4a6 | scan | avg(None, None) | 2 | case.jl:8 | picked case.jl:8 | case.jl:8 | yes |
| C | 01566 | REFUTED | REFUTED | v4a6 | evaluation | avg(Float64, Float64) | 2 | case.jl:8 | picked case.jl:8 | case.jl:8 | yes |
| C | 01642 | REFUTED | REFUTED | frozen | scan | avg(None, None) | 2 | case.jl:8 | - | case.jl:8 | yes |
| C | 01642 | REFUTED | REFUTED | frozen | evaluation | avg(Float64, Float64) | 2 | case.jl:8 | - | case.jl:8 | yes |
| C | 01642 | REFUTED | REFUTED | v4a6 | scan | avg(None, None) | 2 | case.jl:8 | picked case.jl:8 | case.jl:8 | yes |
| C | 01642 | REFUTED | REFUTED | v4a6 | evaluation | avg(Float64, Float64) | 2 | case.jl:8 | picked case.jl:8 | case.jl:8 | yes |
| C | 01669 | REFUTED | REFUTED | frozen | scan | avg(None, None) | 2 | case.jl:8 | - | case.jl:8 | yes |
| C | 01669 | REFUTED | REFUTED | frozen | evaluation | avg(Float64, Float64) | 2 | case.jl:8 | - | case.jl:8 | yes |
| C | 01669 | REFUTED | REFUTED | v4a6 | scan | avg(None, None) | 2 | case.jl:8 | picked case.jl:8 | case.jl:8 | yes |
| C | 01669 | REFUTED | REFUTED | v4a6 | evaluation | avg(Float64, Float64) | 2 | case.jl:8 | picked case.jl:8 | case.jl:8 | yes |
