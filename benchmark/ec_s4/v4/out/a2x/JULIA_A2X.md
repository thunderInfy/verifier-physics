# A2 amendment toys in Julia (entry 20261211T212426Z, part 6)

Julia and StaticArrays: 1.10.14 StaticArrays 1.9.26. Each toy in its own process: include src/ToyPkg.jl, call flux_toy(u_ll, u_rr, 1, CompressibleEulerEquations1D(1.4)) at (rho, v, p) = (1.0, 0.1, 1.0) and (1.2, 0.05, 0.9); compare with the G3/G4 flux written in the driver (exact log mean). Run before any code of the amendment. Regenerate: `uv run python benchmark/ec_s4/v4/julia_a2x.py`.

## Indexing probes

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

| entry | toy | expected (entry) | Julia | detail | as expected |
|---|---|---|---|---|---|
| X1 | g3_two_calls | reference | reference | 0.0	(0.08227222421620616, 0.9490275596733585, 0.248431796032 | yes |
| X2 | g4_passed_on | reference | reference | 0.0	(0.08227222421620616, 0.9490275596733585, 0.248431796032 | yes |
| X3 | g4_index_arith | reference | reference | 0.0	(0.08227222421620616, 0.9490275596733585, 0.248431796032 | yes |
| X4 | g4_vector_rebound | reference | reference | 0.0	(0.08227222421620616, 0.9490275596733585, 0.248431796032 | yes |
| X5 | g3_g4_callee_param | reference | reference | 0.0	(0.08227222421620616, 0.9490275596733585, 0.248431796032 | yes |
| W1 | g3_wrong_component | differs from the reference | differs from the reference | 16.568786831615416	(1.206659288504357, 2.270182360211936, 4. | yes |
| W2 | g3_two_calls_wrong | differs from the reference | differs from the reference | 16.568786831615416	(1.206659288504357, 2.270182360211936, 4. | yes |
| W3 | g4_wrong_component | differs from the reference | differs from the reference | 16.568786831615416	(1.206659288504357, 2.270182360211936, 4. | yes |
| W4 | g4_swapped | differs from the reference | differs from the reference | 0.15279367816945535	(0.07118416185772423, 1.091053097853615, | yes |
| W5 | g4_passed_on_wrong | differs from the reference | differs from the reference | 0.9342413985415515	(0.005410106403333614, 0.9646914722659644 | yes |
| W5b | g4_passed_on_wrong_velocity | differs from the reference | differs from the reference | 13.543827313488782	(1.0421148400719444, 1.9328662409254902,  | yes |
| W6 | g3_orientation_2_in_1d | BoundsError | throws BoundsError |  | yes |
| W7 | g4_out_of_range | BoundsError | throws BoundsError |  | yes |
| B1 | g4_rebound_float | ArgumentError | throws ArgumentError |  | yes |
| B2 | g3_key_rebound_float | ArgumentError | throws ArgumentError |  | yes |
| B3 | g4_rebound_let | ArgumentError | throws ArgumentError |  | yes |
| B4 | g4_rebound_opassign | ArgumentError | throws ArgumentError |  | yes |
| B5 | g4_rebound_tuple | ArgumentError | throws ArgumentError |  | yes |
| B6 | g4_rebound_local | load error | load error ErrorException | syntax: local variable name "i" conflicts with an argument | yes |
| B7 | g4_rebound_int | reference | reference | 0.0	(0.08227222421620616, 0.9490275596733585, 0.248431796032 | yes |
| B8 | g4_rebound_after_use | reference | reference | 0.0	(0.08227222421620616, 0.9490275596733585, 0.248431796032 | yes |
| B9 | g4_passed_on_rebound | ArgumentError | throws ArgumentError |  | yes |
| B10 | g3_g4_callee_param_rebound | ArgumentError | throws ArgumentError |  | yes |
| B11 | g4_bare_local | load error | load error ErrorException | syntax: local variable name "i" conflicts with an argument | yes |
| B12 | g4_rebound_and_qualified | ArgumentError | throws ArgumentError |  | yes |
| B13 | g4_rebound_typeassert | ArgumentError | throws ArgumentError |  | yes |
| B14 | g4_rebound_paren | ArgumentError | throws ArgumentError |  | yes |
| B15 | g4_rebound_namedtuple | ArgumentError | throws ArgumentError |  | yes |
| U1 | g4_float_arg | MethodError | throws MethodError |  | yes |
| U2 | g4_untyped_index | reference | reference | 0.0	(0.08227222421620616, 0.9490275596733585, 0.248431796032 | yes |

30 of 30 as the entry says.

