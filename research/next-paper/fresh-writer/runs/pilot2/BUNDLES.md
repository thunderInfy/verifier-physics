# Pilot 2 (run s2), step D1: the referee bundles (built, not run)

Command (`harness/referee_bundles.py` sha256 `7124e63873ce371afca08da4a8fc8880b6805b01c05176d33f0e5326169456c3`,
the builder on main, unchanged), after the step C key:

```
uv run python research/next-paper/fresh-writer/harness/referee_bundles.py --bundle --run research/next-paper/fresh-writer/runs/pilot2 \
    --stage s2=/home/quetictech/office-persist/lsw/s2 --out /home/quetictech/office-persist/rbx
```

It printed `scan: 0 hits` and no REFUSED. Outputs in this folder: `bundles.json`, `bundle-map.json`,
`briefs/r453239.md`. The spawn commands it printed are in `REFEREE-SPAWN.md`.

## Checks

- **One bundle**, `r453239`: 10 units, 52,898 bytes (every staged byte plus the brief; limit 300,000), brief sha256
  `51198a78b072f9964d47173c8322f5c20d84be546f6a0f6c447111ed3a76b4b4`.
- `bundles.json` `functions_md`: present, sha256 `e5af8885cb810a2d4b21f36f74a7a730b67540988bb3a03aa5104efacd7e6a58`
  (= section 15); the bundle's `functions_md` flag is set.
- Bundled units: the 10 staged units of s2, each once (`bundle-map.json`, order 0-9: w10, w03, w01, w05, w04, w02,
  w08, w07, w06, w09). `not_bundled` is empty, as `score.json`'s labels give (no MISSING, ELAB_FAIL, HARNESS_ERROR or
  NO_REFERENCE); s2/w09 (POLE-ONLY) is bundled, per section 10 (b).
- `bundles.json` inputs: `referee_prompt_sha256` `bbe6e5e05bb5b7b85eb9da1af3e362f872cce20223b90c1950860ae6b6ca3a77`
  (= `referee-prompt.md`), `score_py_sha256` `5c674e29...` (= the key's), `build_10ii_sha256` `f044d542...`
  (= section 10), `map_sha256` `d9bf2856...` (= `bundle-map.json`), stage-manifest `0ac19c94...`, statements.json
  `1f205db4...`, seed `P2 arm S referee bundles, 2026-12-15`.
- Two staged spec files have the same bytes (`s362484.json`, `s537049.json`, sha256 `703035fc...`): they are units #1
  and #2 of the same spec file (`schemes/limiters/broken-advection-superbee-monotone.json`), conservation and
  refutation; one statement file each.

### The brief against `referee-prompt.md`

`diff referee-prompt.md runs/pilot2/briefs/r453239.md`: only the count (`{N}`, and 10.ii's "29" in the heading and
the closing line, which `--prompt` keeps for the per-bundle fill) and the unit table change.

```
13c13
< claims about it. For each of the {N} units below, a writer was given the spec and the named claim kind and wrote a
---
> claims about it. For each of the 10 units below, a writer was given the spec and the named claim kind and wrote a
77c77
< ## The 29 units
---
> ## The 10 units
81,109c81,90
< | u01 | common/specs/u01.json | tvd_under_cfl |
< | u02 | common/specs/u02.json | positive_under_cfl |
< | u03 | common/specs/u03.json | monotone_under_cfl |
< | u04 | common/specs/u04.json | consistent |
< | u05 | common/specs/u05.json | monotone_under_cfl |
< | u06 | common/specs/u06.json | positive_under_cfl |
< | u07 | common/specs/u07.json | positive_under_cfl |
< | u08 | common/specs/u08.json | consistent |
< | u09 | common/specs/u09.json | positive_under_cfl |
< | u10 | common/specs/u10.json | monotone_under_cfl |
< | u11 | common/specs/u11.json | consistent |
< | u12 | common/specs/u12.json | tvd_under_cfl |
< | u13 | common/specs/u13.json | positive_under_cfl |
< | u14 | common/specs/u14.json | consistent |
< | u15 | common/specs/u15.json | conservative |
< | u16 | common/specs/u16.json | conservative |
< | u17 | common/specs/u17.json | local_max_principle_under_cfl |
< | u18 | common/specs/u18.json | tvd_under_cfl |
< | u19 | common/specs/u19.json | tvd_under_cfl |
< | u20 | common/specs/u20.json | positive_under_cfl |
< | u21 | common/specs/u21.json | monotone_under_cfl |
< | u22 | common/specs/u22.json | conservative |
< | u23 | common/specs/u23.json | conservative |
< | u24 | common/specs/u24.json | conservative |
< | u25 | common/specs/u25.json | consistent |
< | u26 | common/specs/u26.json | local_max_principle_under_cfl |
< | u27 | common/specs/u27.json | positive_under_cfl |
< | u28 | common/specs/u28.json | positive_under_cfl |
< | u29 | common/specs/u29.json | local_max_principle_under_cfl |
---
> | s014669 | common/specs/s014669.json | consistent |
> | s023383 | common/specs/s023383.json | monotone_under_cfl |
> | s276627 | common/specs/s276627.json | consistent |
> | s362484 | common/specs/s362484.json | conservative |
> | s509874 | common/specs/s509874.json | tvd_under_cfl |
> | s537049 | common/specs/s537049.json | monotone_under_cfl |
> | s563750 | common/specs/s563750.json | positive_under_cfl |
> | s619023 | common/specs/s619023.json | conservative |
> | s695722 | common/specs/s695722.json | positive_under_cfl |
> | s904961 | common/specs/s904961.json | tvd_under_cfl |
157c138
< `match`. A unit may have `match` with an empty `issues` list. Give all 29 units, in the order of the table above.
---
> `match`. A unit may have `match` with an empty `issues` list. Give all 10 units, in the order of the table above.
```

## Reproducibility

The same command was run a second time with `--out /tmp/rbx-repeat` (same `--run` and `--stage`; it also printed
`scan: 0 hits`). Every staged file (paths relative to the `--out` folder) and the three run-folder outputs (rewritten
in place, hashed before and after) came out byte-identical: the two lists below are equal for both builds
(`cmp` on the two lists: identical, staged and run-folder).

Staged files, both builds (24 files):

```
faee26f9267a297fa0742c3b32f26d128524c87ff576bd44cb92829fd294047a  r453239/bundles/x/statements/s014669.lean
1187446d25549f6cf2a855af6b53aaef22d1476c99ac065098d6ba9f6ebeb3ac  r453239/bundles/x/statements/s023383.lean
2cf07c7e2702b01e610fe73df74d81028b6e222f5b35913923428cf864a525a6  r453239/bundles/x/statements/s276627.lean
349060ffe670dfab593054b81b368329b8565ee8a4054f36b9bc5571d216deef  r453239/bundles/x/statements/s362484.lean
f3aeef9c8f15784729c9d4ccbaf6126c50c0117483e95f0746dd5185dac5c44d  r453239/bundles/x/statements/s509874.lean
f40934136c6d81b40eaed9071528c4e8096258a921dcd9e2a41771cc4d1ee35b  r453239/bundles/x/statements/s537049.lean
cadcd3bd01502a4aaae23718e76fb76aa387472c6fc14a14e8bf4171da099302  r453239/bundles/x/statements/s563750.lean
4c39985363138331ab7885a56d63b62e89e40342ca888c6edd004f2570775d12  r453239/bundles/x/statements/s619023.lean
66703ec11f9b7949986dddaa56b5d81f516a266f36e9459bd19b7af20e3da461  r453239/bundles/x/statements/s695722.lean
4946f4b71b73120b7b3cf582d93cdbe59d59fc98c6bf190a5d452cfe13f5aa6d  r453239/bundles/x/statements/s904961.lean
b3c8bfe698b36aa6551087101f3df1d0b1f46c9ceb0b51b2f2e22e9b09f9feab  r453239/common/claimkinds-excerpt.md
e5af8885cb810a2d4b21f36f74a7a730b67540988bb3a03aa5104efacd7e6a58  r453239/common/functions.md
22b6e467411c139419175148f5d3f1b8a1bd404def2004bb4a693e953a13c120  r453239/common/lib/PhysVerify/Scheme.lean
6512cc81260cc59197be3dba4dfbf2ef91d59d7ff2f059560e884721e4cb3fe0  r453239/common/spec-format-excerpt.md
0f07a744fcb444587cee539b0fc3ccf2d7d532361748a1f626e755dc25f59cb7  r453239/common/specs/s014669.json
1bf672c9532fb0ef005878f029567c9874dfea8657b8ae89f4d4bb51bc0deac1  r453239/common/specs/s023383.json
558279503635f856716fae20d4a9825c262c96bea10762d792ebd7dcaaec4188  r453239/common/specs/s276627.json
703035fc07e0285add4e02201b8a524f3dfa3fc4fcd4d76ad37da93eb3f0c43a  r453239/common/specs/s362484.json
cca1fb5f0e606bfdcf8bdf24a9c3a1cd81189a3af4924f6458e93e6fc3058bbb  r453239/common/specs/s509874.json
703035fc07e0285add4e02201b8a524f3dfa3fc4fcd4d76ad37da93eb3f0c43a  r453239/common/specs/s537049.json
5113f748e57a76dbe3c34ff4becf281206a2e5477790c4b3ebae6fda00956cfe  r453239/common/specs/s563750.json
f762a411ec8b3acd0e3323e121370071ac4e01edeaad7e38236dcb4fbf99ee87  r453239/common/specs/s619023.json
309d393d635ca3e60e5b68d348890655ed99d0085c2f59e86320f6e4f4efdf69  r453239/common/specs/s695722.json
830a3aa583a6f699aaa6959585b63cbc755382f8e1f06f3a54920dceeb93f81f  r453239/common/specs/s904961.json
```

Run-folder outputs, after the first build and after the second:

```
2d38872b9f467d00da47e615c5c53b84f3433e8c8d8bbcf0837d876636c49d18  bundles.json
d9bf285699c12e9f71100377cc41af8308babb042f25c771eb2d257b1b3bb6f8  bundle-map.json
51198a78b072f9964d47173c8322f5c20d84be546f6a0f6c447111ed3a76b4b4  briefs/r453239.md
```

The repeat's staged copy in `/tmp/rbx-repeat` is scratch; the referees get `/home/quetictech/office-persist/rbx`.
