# Round 4: s14 R4-(ii) and R4-(ii-b) re-pin candidate (2026-12-05)

Candidate list for re-pinning the round-3 artifacts after the s14 R4-(ii) extension of the Julia probe's
exact number type and the s14 R4-(ii-b) muladd on its form type (benchmark/stepmap/julia/StepProbe.jl),
each with its 13.5 gate rerun under AMENDMENT C (out/harvest_gate_r4_ii/ and out/harvest_gate_r4_iib/:
PASS). Same file groups as PIN_CANDIDATE.md (round 3, pinned, unchanged). It is
NOT a PIN: the team appends the dated re-pin line to benchmark/ARTIFACT_PREREG.md. Each sha256 is of the
file as committed at HEAD when this list was written; 'changed' marks a file whose sha256 differs from
PIN_CANDIDATE.md, 'new' one it does not list. The 'new' files under adapters/harvest/ are the AMENDMENT D
templates, instance files, manifest and reasons, added after the round-3 list and frozen by the adapter
manifest and out/harvest_run/RUN_RECORD.json; R4-(ii) and R4-(ii-b) change none of them.
Regenerate: `uv run python benchmark/stepmap/pin_candidate_r4.py` (it reads HEAD).

## probe and recogniser (Python)

| file | sha256 | vs round 3 |
|---|---|---|
| physverify/stepmap/__init__.py | 0fa6d95530f601ca3bbeac554e5641b08fb56d020ee37d53112dd15d76306638 |  |
| physverify/stepmap/forms.py | 2b15227e198088d121589ded2e301f0681dc17d55ea2bb4c1c47e77d3a21064b |  |
| physverify/stepmap/layer2.py | 361c4f0f0999c9dcf6c39e4e24b44cac45b841c1fbe814ef89e3c12b9a864b95 |  |
| physverify/stepmap/probe.py | 7570f50f706be1c6b71015ec3f12df969d76fd09207a45c37f3524d142897ce3 |  |
| physverify/stepmap/recognise.py | afa0554caeaaeeab010afa6f6edb1dd2cdeddb71ebe56a8eb7f5292f27d89a80 |  |

## probe (Julia)

| file | sha256 | vs round 3 |
|---|---|---|
| benchmark/stepmap/julia/StepProbe.jl | bcc79aaac63dcc3e66e55970076c193f236b19428ffa4cc52c8b7c23b7c5453a | changed |
| benchmark/stepmap/julia/run_probe.jl | 7afcb099c7ac2fb72711d24818fbbf105afda07848f933d9903478347b63d25e |  |
| benchmark/stepmap/julia/run_mutants.jl | b24c2fa3954212fbbaf8a24f102104ad235846ffec107cd837157295aa45b239 |  |

## judge, trace analysis, runners

| file | sha256 | vs round 3 |
|---|---|---|
| benchmark/stepmap/judge.py | 01c6da16e763b1a160d7554cd0b7a4c4bd327f36e60237b2b6f667e3dba2d88d |  |
| benchmark/stepmap/julia_traces.py | b44da98a1d6c02a142be95e69fba1a9db7e48f707ffdd13aa9e5a9730db039cf |  |
| benchmark/stepmap/run_maps.py | 3e412a8bf7e043c89658af26eee330e33d830fc1d726d37e49f5cf06d1d9dbbb |  |
| benchmark/stepmap/run_layer2.py | b73446da384b083f7220bbb6c9d61c12ebd73211edb12a45d7ee73b30fef13a9 |  |
| benchmark/stepmap/run_soundness.py | 0a322f350760feaee0d16c69e626135ebda53308d70f05e1b6cd70ba8610eeee |  |
| benchmark/stepmap/run_round3.sh | ab9d74ff6e21a6f7106e389b0bfbc913ced232d9b3a7cd6336fcdf7ff181359f |  |
| benchmark/stepmap/sb.sh | 0f583bd48f063143dd641ed233c34c3cdc9930eb9b6a613b18bf69149d6ca2b9 |  |
| benchmark/stepmap/install_round3.sh | 5efecfb86b5f37f681836f28264738f2a0ff861cc42556dc8df34a311eca2f44 |  |
| benchmark/stepmap/adapters/harvest/cts__RosenbrockCache.jl | 6d9439200351127d26fcd9f6ea25c85148b61c36788655437212a3143127e75b | new |
| benchmark/stepmap/adapters/harvest/cts__RosenbrockCache__SSPKnoth.jl | c6f89d4c6a801578df2c54ffee0181a3f1d7c839d9cf1b174905c1a52a63ab34 | new |
| benchmark/stepmap/adapters/harvest/cts_lsrk_step_u__LSRK144NiegemannDiehlBusch.jl | c109862fa1fd797e1a1f423864a5195a11d0b106b563fe2f5a88f0e3cfffc813 | new |
| benchmark/stepmap/adapters/harvest/cts_lsrk_step_u__LSRK54CarpenterKennedy.jl | 86c27d9cd74fd9581390076663f46160829e16eafd0f9585e01911833d1c4c76 | new |
| benchmark/stepmap/adapters/harvest/cts_lsrk_step_u__LSRKEulerMethod.jl | 2b02e2a6cf17cd8680dfc136e6eede5e77ebd3a94367a9d6182f42b4a3cbbf67 | new |
| benchmark/stepmap/adapters/harvest/manifest.json | 6ea0bfc9edee7ad121b629da8e0e509f5d037c5f483d4f4ae89b46f44f1dcbde | new |
| benchmark/stepmap/adapters/harvest/reasons.json | a70e7deb760e9d992f637581ee5815987d79632b109fd203984cae52d4cbde80 | new |
| benchmark/stepmap/adapters/harvest/trixi__PairedExplicitRK2Integrator.jl | bacbf517b2b27210dfc7875ac0897d6e665182d4196b272921af91a03cbd7e74 | new |
| benchmark/stepmap/adapters/harvest/trixi__PairedExplicitRK2Integrator__PairedExplicitRK2.jl | bcec56d7bb5c69523516b58fd0d64a933b43bbdfa055e45cc04b902ff06b8c88 | new |
| benchmark/stepmap/adapters/harvest/trixi__SimpleIntegrator2N.jl | 4e773263b0f8096916687e1db953a06325c313382d3f98f8b2ee891cbbc6b4b8 | new |
| benchmark/stepmap/adapters/harvest/trixi__SimpleIntegrator2N__CarpenterKennedy2N43.jl | 93980bd3f891da75e211a302a9e33dd90098eea4cb39b1636cb15fe525a74472 | new |
| benchmark/stepmap/adapters/harvest/trixi__SimpleIntegrator2N__CarpenterKennedy2N54.jl | 1453508298d31272c7fa0cdf5b21fcb27ae25a02994b30e8fa5e20ba2ef4eb85 | new |
| benchmark/stepmap/adapters/harvest/trixi__SimpleIntegratorSSP.jl | 4302f01b1b341bc0d56b7dce21f0f0ab937bcccfd1fb54a2c67a0bf5fb474440 | new |
| benchmark/stepmap/adapters/harvest/trixi__SimpleIntegratorSSP__SimpleSSPRK33.jl | 4244d19179a42b92c3db4039a8480676dcd87c4d817804403a96ac0edffe8125 | new |
| benchmark/stepmap/adapters/moose.py | 972cb66c63e3e3071bc28254897fca315706d4727e1f33f81b432e0d11ae42e6 |  |
| benchmark/stepmap/adapters/pygimli.py | 2267b3de38c3836b2661e12a8e0f72d817b7091a3adc6eefba157e56033c03af |  |

## fixtures and EXPECTED (both languages)

| file | sha256 | vs round 3 |
|---|---|---|
| benchmark/stepmap/fixtures.py | a76fa2ef4a0f60ce76b2e57e30f6353ede6a3d7e3fc8b83c395b05cb9aba33da |  |
| benchmark/stepmap/false_accept/adaptive.py | 95d3649441b4d19001efaffd1dc47f95a18af8819d2653c7c213662cb5603eb4 |  |
| benchmark/stepmap/false_accept/branch.py | ef5be48ab7125ad784a4038de45f3f880f2983ebad21bdd83586483a54f20ce2 |  |
| benchmark/stepmap/false_accept/branch_norm.py | a881e1c661fef6e2416b5039de949643fb3b7637d23073fe02657592e2fdb29f |  |
| benchmark/stepmap/false_accept/h_dependent.py | a573bb36316f2858c4d8666f93e4f44f99bb865cb3bfe83207d9d33e7c2502ba |  |
| benchmark/stepmap/false_accept/implicit_midpoint_tol.py | 4f2f087265150a11eecaf46633d7fdcdec37438d67e4a70d46133f762834d0aa |  |
| benchmark/stepmap/false_accept/increment_as_state.py | 5ff96e611ce0daf7c562c4c0c628f9f3f070a46bf0b00576a86af37d0c040468 |  |
| benchmark/stepmap/false_accept/limiter.py | d6008ff190f7837fc087ad4be93469f13317cb6c8a614153d0eb99e48826e325 |  |
| benchmark/stepmap/false_accept/state_leak.py | 015db9283bb8adf7b29cc12e441e8e46b5bf6e902e273ae2bdbd0f76bf145c27 |  |
| benchmark/stepmap/equivalent/composition_heun.py | 55879fed3491c282d6001e56c90baca643e048a98d65bcb0473b2dc2e7d8d6f9 |  |
| benchmark/stepmap/equivalent/implicit_midpoint_fixed.py | 475645252bcc1d3d0472afb4035726f7618abd0910eb3861f6a7a36e611e76d3 |  |
| benchmark/stepmap/equivalent/richardson_euler.py | 2591aeb4a02046824ae0d502d2caa3b58c43fbc131e67b6e68937c36741d163d |  |
| benchmark/stepmap/equivalent/richardson_euler_reuse.py | 0e913d94f3774c6b3e1b7b136cecf62fdd50510de95e5ebe9dfd0a6aad4cf146 |  |
| benchmark/stepmap/julia/EXPECTED.json | dbfe762658a685165d70e170e7a3d7f69ef98178a1e19b316646dada2bb340a5 |  |
| benchmark/stepmap/julia/false_accept/adaptive.jl | 4ba425478e77d97ef723e7a3d2a5a2b776ca05ca9a71aa9afbb374b473ebc4bd |  |
| benchmark/stepmap/julia/false_accept/branch.jl | 8f324b2c0332da8d70c606918662f4ae0de40a17e6d2a2a915169ea94ac802bd |  |
| benchmark/stepmap/julia/false_accept/branch_norm.jl | 5170a462b2dca1169403a57a761a7e73c9e8335081efce2e84a7f911ddb76323 |  |
| benchmark/stepmap/julia/false_accept/h_dependent.jl | e585d69f820d7b124d33d266ac753f0c1fa08f1f866e7e595901ee6c83644f4d |  |
| benchmark/stepmap/julia/false_accept/implicit_midpoint_tol.jl | 151c0fa892ced215a6a7072d747350784108c3dd73a067241fdb62d9b42aadb3 |  |
| benchmark/stepmap/julia/false_accept/increment_as_state.jl | 1521f4a65521ea9f0d28b16a80f200cf095d984f1024bfecf9e76bb368f4bae3 |  |
| benchmark/stepmap/julia/false_accept/limiter.jl | e102281aa0c2e6c93f74944005b6bb98f9f31e3c5817de6e56411d7db077b58c |  |
| benchmark/stepmap/julia/false_accept/state_leak.jl | 1c0cd7626005273e4316905cd2be943f38ec65d93c0a8d882f884f1819dfb1da |  |
| benchmark/stepmap/julia/equivalent/composition_heun.jl | efc4c009b11bd89baf25445f68bacf4e5f9c1c69761100a0df7a2e0ac3c67282 |  |
| benchmark/stepmap/julia/equivalent/implicit_midpoint_fixed.jl | df1935cbc3abcdf45afcf1cdf1371afbdc495a2de1b4e5a2925bb556e68cf508 |  |
| benchmark/stepmap/julia/equivalent/richardson_euler.jl | acb4488363b506cb728559138a4fcb50f5c121951040956f1f6f3410df356e86 |  |
| benchmark/stepmap/julia/equivalent/richardson_euler_reuse.jl | cf3018e71da782e69b4e18d96f42c3dc674c5a919c6a0f1ce4561387bf3080e9 |  |

## mutant generators, keys, scorers

| file | sha256 | vs round 3 |
|---|---|---|
| benchmark/stepmap/mutants/mutate.py | 4d482364d55d643c8c7c6dda180e11b8e7018dc08e1896346d0b96e41a6c0851 |  |
| benchmark/stepmap/mutants/keys.py | 21bf0fe9c1d65462aebaaf5f64370ac8e1d29c64451c7990a13900a550de0f4c |  |
| benchmark/stepmap/mutants/mutants.json | dce1f1f220e24346a483a7af009f1fa64e05e8b971cd0950c1cf250ab308b3f6 |  |
| benchmark/stepmap/mutants/run_mutants.py | c58e84b0e3cb92152c5b229ee7b1ad0adfe6aeda2923b773ac15e0d08a009b83 |  |
| benchmark/stepmap/mutants/mutate_jl.py | 0b7458390beee5e43daab88358f856cf7f287797617d61eaac8bd3b6113e29eb |  |
| benchmark/stepmap/mutants/keys_jl.py | 5e96df938cb992eb5ded3b03bd93e4210c521ab2d27af302f3fd8d14ba4346a4 |  |
| benchmark/stepmap/mutants/mutants_jl.json | 35f787ab0bcc3347038214063bde7ce6279698a7e210ed2276d2d07452175011 |  |
| benchmark/stepmap/mutants/run_mutants_jl.py | a1167c1b57280ebae94c8715d88815b9d84953bdc9e3a3f28cedefa87565ebb5 |  |

## verdict kernel the recogniser hands its tables to (pinned by earlier sections; listed for completeness)

| file | sha256 | vs round 3 |
|---|---|---|
| physverify/rk_round2.py | fb337abe72b4b1aa5f4a9b5f4636d6ae34b7791f80b451a7de3b90b462321c6b |  |

## Against round 3

- changed: `benchmark/stepmap/julia/StepProbe.jl`
- new: `benchmark/stepmap/adapters/harvest/cts__RosenbrockCache.jl`
- new: `benchmark/stepmap/adapters/harvest/cts__RosenbrockCache__SSPKnoth.jl`
- new: `benchmark/stepmap/adapters/harvest/cts_lsrk_step_u__LSRK144NiegemannDiehlBusch.jl`
- new: `benchmark/stepmap/adapters/harvest/cts_lsrk_step_u__LSRK54CarpenterKennedy.jl`
- new: `benchmark/stepmap/adapters/harvest/cts_lsrk_step_u__LSRKEulerMethod.jl`
- new: `benchmark/stepmap/adapters/harvest/manifest.json`
- new: `benchmark/stepmap/adapters/harvest/reasons.json`
- new: `benchmark/stepmap/adapters/harvest/trixi__PairedExplicitRK2Integrator.jl`
- new: `benchmark/stepmap/adapters/harvest/trixi__PairedExplicitRK2Integrator__PairedExplicitRK2.jl`
- new: `benchmark/stepmap/adapters/harvest/trixi__SimpleIntegrator2N.jl`
- new: `benchmark/stepmap/adapters/harvest/trixi__SimpleIntegrator2N__CarpenterKennedy2N43.jl`
- new: `benchmark/stepmap/adapters/harvest/trixi__SimpleIntegrator2N__CarpenterKennedy2N54.jl`
- new: `benchmark/stepmap/adapters/harvest/trixi__SimpleIntegratorSSP.jl`
- new: `benchmark/stepmap/adapters/harvest/trixi__SimpleIntegratorSSP__SimpleSSPRK33.jl`
