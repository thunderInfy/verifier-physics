# Index allowlist toys in Julia (entry 20261212T012511Z, part 5)

Julia and StaticArrays: 1.10.14 StaticArrays 1.9.26. Each toy and input kind in its own process: include src/ToyPkg.jl, call flux_toy(u_ll, u_rr, 1, CompressibleEulerEquations1D(1.4)) at (rho, v, p) = (1.0, 0.1, 1.0) and (1.2, 0.05, 0.9), the states an SVector or (collect) a Vector; compare with the G3/G4 flux written in the driver (exact log mean). Run before any code of the entry. Regenerate: `uv run python benchmark/ec_s4/v4/julia_ix.py`.

## Indexing probes (julia_a2x.py's)

| id | expression | outcome |
|---|---|---|
| C1 | `SVector(1.0, 2.0, 3.0)[1]` | value 1.0 |
| C2 | `SVector(1.0, 2.0, 3.0)[2]` | value 2.0 |
| C3 | `SVector(1.0, 2.0, 3.0)[1.0]` | throws ArgumentError |
| C4 | `SVector(1.0, 2.0, 3.0)[true]` | throws ArgumentError |
| C5 | `SVector(1.0, 2.0, 3.0)[4]` | throws BoundsError |
| C6 | `SVector(1.0, 2.0, 3.0)[0]` | throws BoundsError |
| C7 | `SVector(1.0, 2.0, 3.0)[1//1]` | throws ArgumentError |
| C8 | `(1.0, 2.0, 3.0)[1.0]` | value 1.0 |
| C9 | `[1.0, 2.0, 3.0][1.0]` | throws ArgumentError |

## Toys

| entry | toy | expected (entry) | Julia, SVector states | Julia, Vector states | as expected |
|---|---|---|---|---|---|
| K1 | ix_base | reference | reference | reference | yes |
| K2 | ix_passed_on | reference | reference | reference | yes |
| K3 | ix_read_in_rhs | reference | reference | reference | yes |
| K4 | ix_input_read | reference | reference | reference | yes |
| K5 | ix_key_input_index | reference | reference | reference | yes |
| K6 | ix_inbounds_read | reference | reference | reference | yes |
| K7 | ix_g3_callee_param | reference | reference | reference | yes |
| T1 | ix_tuple_rebound | reference | reference | reference | yes |
| R1 | ix_rebound_float | ArgumentError | throws ArgumentError | throws ArgumentError | yes |
| R1i | ix_rebound_input | ArgumentError | throws ArgumentError | throws ArgumentError | yes |
| R2 | ix_key_rebound_float | ArgumentError | throws ArgumentError | throws ArgumentError | yes |
| R3 | ix_rebound_let | ArgumentError | throws ArgumentError | throws ArgumentError | yes |
| R4 | ix_rebound_opassign | ArgumentError | throws ArgumentError | throws ArgumentError | yes |
| R5 | ix_rebound_tuple | ArgumentError | throws ArgumentError | throws ArgumentError | yes |
| R6 | ix_rebound_local | load error | load error ErrorException (syntax: local variable name "i" conflicts with an ) | load error ErrorException (syntax: local variable name "i" conflicts with an ) | yes |
| R7 | ix_rebound_int | reference | reference | reference | yes |
| R8 | ix_rebound_after_use | reference | reference | reference | yes |
| R9 | ix_passed_on_rebound | ArgumentError | throws ArgumentError | throws ArgumentError | yes |
| R10 | ix_g3_callee_param_rebound | ArgumentError | throws ArgumentError | throws ArgumentError | yes |
| R11 | ix_bare_local | load error | load error ErrorException (syntax: local variable name "i" conflicts with an ) | load error ErrorException (syntax: local variable name "i" conflicts with an ) | yes |
| R13 | ix_rebound_typeassert | ArgumentError | throws ArgumentError | throws ArgumentError | yes |
| R14 | ix_rebound_paren | ArgumentError | throws ArgumentError | throws ArgumentError | yes |
| R15 | ix_rebound_namedtuple | ArgumentError | throws ArgumentError | throws ArgumentError | yes |
| R16 | ix_rebound_wrong | ArgumentError | throws ArgumentError | throws ArgumentError | yes |
| R17 | ix_rebound_inbounds | ArgumentError | throws ArgumentError | throws ArgumentError | yes |
| F1 | ix_for_in | ArgumentError | throws ArgumentError | throws ArgumentError | yes |
| F2 | ix_for_eq | ArgumentError | throws ArgumentError | throws ArgumentError | yes |
| F3 | ix_while_rebound | ArgumentError | throws ArgumentError | throws ArgumentError | yes |
| F4 | ix_closure | ArgumentError | throws ArgumentError | throws ArgumentError | yes |
| F5 | ix_anon_function | ArgumentError | throws ArgumentError | throws ArgumentError | yes |
| F6 | ix_comprehension | ArgumentError | throws ArgumentError | throws ArgumentError | yes |
| F7 | ix_generator | ArgumentError | throws ArgumentError | throws ArgumentError | yes |
| F8 | ix_do_block | ArgumentError | throws ArgumentError | throws ArgumentError | yes |
| F9 | ix_nested_function | ArgumentError | throws ArgumentError | throws ArgumentError | yes |
| F10 | ix_nested_short | ArgumentError | throws ArgumentError | throws ArgumentError | yes |
| F11 | ix_fastmath_rebound | ArgumentError | throws ArgumentError | throws ArgumentError | yes |
| F12 | ix_global | load error | throws UndefVarError | throws UndefVarError | NO |
| F13 | ix_try_rebound | ArgumentError | throws ArgumentError | throws ArgumentError | yes |
| U1 | ix_ntuple_field_name | reference | reference | reference | yes |
| U2 | ix_broadcast_arg | reference | reference | reference | yes |

39 of 40 as the entry says (both input kinds).

