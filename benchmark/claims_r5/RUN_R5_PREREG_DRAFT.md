# DRAFT, not a preregistration entry

This is the draft text for the driver's pin entry. It is not in benchmark/prereg/ and binds nothing. The team
reviews it, decides, and commits the real entry as ONE new file `benchmark/prereg/<UTC timestamp>-pin-r5-driver.md`
(slug exactly `pin-r5-driver`: run_r5.py looks for `*-pin-r5-driver.md`), regenerates INDEX.md with
`uv run python benchmark/prereg/index.py`, and commits both. Put the real date in place of YYYY-MM-DD. Recompute
every sha256 at the commit you pin (`sha256sum`, and `uv run python benchmark/claims_r5/run_r5.py gate-files` for
the gate files) if any of these files changed after this draft was written.

Entry text (the first line is the dated line; the rest are continuation lines indented two spaces):

```
- YYYY-MM-DD PIN R5 DRIVER (written after STAGE A CLOSED and the STAGE B QUEUE entry and before any stage B probe of any population map; changes no prediction, threshold or verdict rule): the stage B driver and the code it decides with: benchmark/claims_r5/run_r5.py sha256 133c425723686b0bc68f3368600ac0e761fd5e3e9bd3de666abdf6fd5efa929c; benchmark/claims_r5/report_r5.py sha256 7cdf302de8651619d81724c0ec8945d836e9ac80425576f32f5c0444df64475b (the value of the DEVIATION R5 REPORT entry benchmark/prereg/20261208T044835Z-deviation-r5-report-compiled-stratum.md sha256 ce4e03d41b8b2c47b664557d0ac0405c074d88c7685abb4919ca57e91ac1a111, which replaces the PIN R5 ADAPTER TOOLING value); benchmark/adapters_r5/manifest_r5.json sha256 547acad912af25a20793a5e19c3cea2d04b87e86e5b99048ff6fa59832772b39; benchmark/claims_r5/verdict_r5.py sha256 def2b34cf775a8328dcb59e65046cd5cb3ad1763680fb5527a05b38cb7c054e4; benchmark/stepmap/adapters/harvest_r4/manifest.json sha256 54ee1030a543d124a0cfa12d640178a9f109af9f75be90e0c8be9935b8754842.
  (a) PINNED TOGETHER. run_r5.py is pinned together with report_r5.py and verdict_r5.py (above) and with every fixture, mutant and reference file the 15.B5 GATE reads (harvest.gate's inputs, harvest.gate_score's pinned results, and the two round-4 gate reruns harvest_r4.gate_compare compares with). harvest_gate_r4_ii/gate_score.json and harvest_gate_r4_iib/gate_score.json carry the same sha256 because the two round-4 gate reruns produced identical scores; this is expected, not a copy error:
  benchmark/stepmap/adapters/moose.py sha256 972cb66c63e3e3071bc28254897fca315706d4727e1f33f81b432e0d11ae42e6
  benchmark/stepmap/adapters/pygimli.py sha256 2267b3de38c3836b2661e12a8e0f72d817b7091a3adc6eefba157e56033c03af
  benchmark/stepmap/equivalent/composition_heun.py sha256 55879fed3491c282d6001e56c90baca643e048a98d65bcb0473b2dc2e7d8d6f9
  benchmark/stepmap/equivalent/implicit_midpoint_fixed.py sha256 475645252bcc1d3d0472afb4035726f7618abd0910eb3861f6a7a36e611e76d3
  benchmark/stepmap/equivalent/richardson_euler.py sha256 2591aeb4a02046824ae0d502d2caa3b58c43fbc131e67b6e68937c36741d163d
  benchmark/stepmap/equivalent/richardson_euler_reuse.py sha256 0e913d94f3774c6b3e1b7b136cecf62fdd50510de95e5ebe9dfd0a6aad4cf146
  benchmark/stepmap/false_accept/adaptive.py sha256 95d3649441b4d19001efaffd1dc47f95a18af8819d2653c7c213662cb5603eb4
  benchmark/stepmap/false_accept/branch.py sha256 ef5be48ab7125ad784a4038de45f3f880f2983ebad21bdd83586483a54f20ce2
  benchmark/stepmap/false_accept/branch_norm.py sha256 a881e1c661fef6e2416b5039de949643fb3b7637d23073fe02657592e2fdb29f
  benchmark/stepmap/false_accept/h_dependent.py sha256 a573bb36316f2858c4d8666f93e4f44f99bb865cb3bfe83207d9d33e7c2502ba
  benchmark/stepmap/false_accept/implicit_midpoint_tol.py sha256 4f2f087265150a11eecaf46633d7fdcdec37438d67e4a70d46133f762834d0aa
  benchmark/stepmap/false_accept/increment_as_state.py sha256 5ff96e611ce0daf7c562c4c0c628f9f3f070a46bf0b00576a86af37d0c040468
  benchmark/stepmap/false_accept/limiter.py sha256 d6008ff190f7837fc087ad4be93469f13317cb6c8a614153d0eb99e48826e325
  benchmark/stepmap/false_accept/state_leak.py sha256 015db9283bb8adf7b29cc12e441e8e46b5bf6e902e273ae2bdbd0f76bf145c27
  benchmark/stepmap/fixtures.py sha256 a76fa2ef4a0f60ce76b2e57e30f6353ede6a3d7e3fc8b83c395b05cb9aba33da
  benchmark/stepmap/harvest.py sha256 5eb06a33e63e2633d65a52b432c72a5a5c2f2fe199a7a8ba81450e5cdecf6406
  benchmark/stepmap/harvest_r4.py sha256 cb6a4d11c551962d93180d78614f3c089bada8ddc19240b7c0201016ca3aa269
  benchmark/stepmap/julia/StepProbe.jl sha256 bcc79aaac63dcc3e66e55970076c193f236b19428ffa4cc52c8b7c23b7c5453a
  benchmark/stepmap/julia/equivalent/composition_heun.jl sha256 efc4c009b11bd89baf25445f68bacf4e5f9c1c69761100a0df7a2e0ac3c67282
  benchmark/stepmap/julia/equivalent/implicit_midpoint_fixed.jl sha256 df1935cbc3abcdf45afcf1cdf1371afbdc495a2de1b4e5a2925bb556e68cf508
  benchmark/stepmap/julia/equivalent/richardson_euler.jl sha256 acb4488363b506cb728559138a4fcb50f5c121951040956f1f6f3410df356e86
  benchmark/stepmap/julia/equivalent/richardson_euler_reuse.jl sha256 cf3018e71da782e69b4e18d96f42c3dc674c5a919c6a0f1ce4561387bf3080e9
  benchmark/stepmap/julia/false_accept/adaptive.jl sha256 4ba425478e77d97ef723e7a3d2a5a2b776ca05ca9a71aa9afbb374b473ebc4bd
  benchmark/stepmap/julia/false_accept/branch.jl sha256 8f324b2c0332da8d70c606918662f4ae0de40a17e6d2a2a915169ea94ac802bd
  benchmark/stepmap/julia/false_accept/branch_norm.jl sha256 5170a462b2dca1169403a57a761a7e73c9e8335081efce2e84a7f911ddb76323
  benchmark/stepmap/julia/false_accept/h_dependent.jl sha256 e585d69f820d7b124d33d266ac753f0c1fa08f1f866e7e595901ee6c83644f4d
  benchmark/stepmap/julia/false_accept/implicit_midpoint_tol.jl sha256 151c0fa892ced215a6a7072d747350784108c3dd73a067241fdb62d9b42aadb3
  benchmark/stepmap/julia/false_accept/increment_as_state.jl sha256 1521f4a65521ea9f0d28b16a80f200cf095d984f1024bfecf9e76bb368f4bae3
  benchmark/stepmap/julia/false_accept/limiter.jl sha256 e102281aa0c2e6c93f74944005b6bb98f9f31e3c5817de6e56411d7db077b58c
  benchmark/stepmap/julia/false_accept/state_leak.jl sha256 1c0cd7626005273e4316905cd2be943f38ec65d93c0a8d882f884f1819dfb1da
  benchmark/stepmap/julia/run_mutants.jl sha256 b24c2fa3954212fbbaf8a24f102104ad235846ffec107cd837157295aa45b239
  benchmark/stepmap/julia/run_probe.jl sha256 7afcb099c7ac2fb72711d24818fbbf105afda07848f933d9903478347b63d25e
  benchmark/stepmap/mutants/mutants.json sha256 dce1f1f220e24346a483a7af009f1fa64e05e8b971cd0950c1cf250ab308b3f6
  benchmark/stepmap/mutants/mutants_jl.json sha256 35f787ab0bcc3347038214063bde7ce6279698a7e210ed2276d2d07452175011
  benchmark/stepmap/mutants/mutate.py sha256 4d482364d55d643c8c7c6dda180e11b8e7018dc08e1896346d0b96e41a6c0851
  benchmark/stepmap/mutants/mutate_jl.py sha256 0b7458390beee5e43daab88358f856cf7f287797617d61eaac8bd3b6113e29eb
  benchmark/stepmap/mutants/results_jl.json sha256 cd20d45dfab1d34b3914e168691ca32f33ca776207da95dbe7ab9754dd1fe407
  benchmark/stepmap/mutants/results_run2.json sha256 d789f795e1b5462de7cd14eda44a26f63cca399086f05c2f965a9101c92788c3
  benchmark/stepmap/mutants/run_mutants.py sha256 c58e84b0e3cb92152c5b229ee7b1ad0adfe6aeda2923b773ac15e0d08a009b83
  benchmark/stepmap/mutants/run_mutants_jl.py sha256 a1167c1b57280ebae94c8715d88815b9d84953bdc9e3a3f28cedefa87565ebb5
  benchmark/stepmap/out/harvest_gate_r4_ii/gate_score.json sha256 39ca63da0b3a7139068944ee55a50d8b54613ed9ef91e2d17ebb0e2cd21744f6
  benchmark/stepmap/out/harvest_gate_r4_iib/gate_score.json sha256 39ca63da0b3a7139068944ee55a50d8b54613ed9ef91e2d17ebb0e2cd21744f6
  benchmark/stepmap/out/run2/moose.json sha256 75200c5b33879ecafeefcf28091903149541660e27b214a506f0fdfd2d255ad0
  benchmark/stepmap/out/run2/pygimli.json sha256 ae433e99ad1e06d6e65a146c7b50472165a4b283313f2e5e6d0025e0199b0fda
  benchmark/stepmap/sb.sh sha256 0f583bd48f063143dd641ed233c34c3cdc9930eb9b6a613b18bf69149d6ca2b9
  benchmark/stepmap/soundness_report.json sha256 d33884741696e568abd006f842df7649b5a005b66b03a5ca1635b9d25e103613
  (b) ROUND-4 ADAPTER MANIFEST. benchmark/stepmap/adapters/harvest_r4/manifest.json (sha256 above) carries a sha256 for each round-4 adapter, template and instance file (an instance is the adapter file a template configuration names). The controls are probed with these adapters only. Before the first control probe the driver's control path (`controls`, require_r4_adapters) checks every configuration in that manifest, not only the control ones, and refuses to start if any of those files differs from the sha256 the manifest records.
  (c) ENFORCED IN CODE. run_r5.py refuses any population probe (`run` and `controls`) unless this entry is committed and unchanged, names run_r5.py, report_r5.py, verdict_r5.py and the round-4 adapter manifest, and the sha256 of every file it names (the four above and the gate files under (a)) equals the file on disk; it reads the values from this file (require_driver_pin), not from a copy in the code. Its dev mode and its tests need no entry and never touch benchmark/adapters_r5/adapters/.
  (d) CHANGES. Any change to a file pinned here after the first population probe needs a new dated deviation entry that names the change and its reason, committed before the changed file is used; every probe already run is then either rerun under the changed files (in a new RUN directory: the driver refuses a restart whose code or manifest differs from the first start) or reported under both versions.
  (e) DISCLOSURE. The driver was written after stage A closed and before any stage B probe. It was tested only on the committed round-4 gate scores, synthetic manifests in temporary git repositories, synthetic checker records, the PRIMARY claim files read without any probe, and the DEV halfheun dry-run adapter on the fake repository; no population adapter was imported, probed or run. Its non-forced choices are listed in benchmark/claims_r5/RUN_R5.md and marked S15-OPEN in the code; the controls are probed with the round-4 adapters of benchmark/stepmap/adapters/harvest_r4/manifest.json.
  (f) LANGUAGE FROM RESOLUTION. Under the s15 CLARIFICATION's LANGUAGE clause, a manifest entry 'NO ADAPTER: compiled' (the adapter-stage resolution cites a compiled file) gets no probe, and its claims are OUT OF DOMAIN 'compiled', labelled 'language from resolution, not docs'. They are reported on their own row, 'resolved to compiled at adapter stage', per repository and in the totals, apart from stage A's 'compiled' count (repository class), and are not counted as NOT REACHED. Reclassification fires only when the manifest_r5.json entry has status 'NO ADAPTER: compiled' and the key's committed resolution.json cites a file whose language is compiled; it is decided from those records alone (run_r5.py adapter_compiled_keys takes only them, never a probe output, RUN directory, checker result or verdict) and passed to report_r5.build as an explicit argument (DEVIATION R5 REPORT); domain.py is unchanged and nothing is replaced at run time. On the frozen manifest it fires on 10 keys (anuga_core 4, moose 6), 13 claims (anuga_core 6, moose 7). This exact set is asserted by tests/test_run_r5.py::test_rule_on_the_frozen_manifest; tests/test_run_r5.py::test_real_denominators_and_classify_untouched asserts the denominators of (g) and that domain.classify is still the original function after a build.
  (g) DENOMINATORS. The report states, per repository and in the summary, the IN DOMAIN count at queue time (before adapter-stage resolution) and after it (queue time minus the reclassified claims), both counted from the data (36 and 23 on the frozen records); every rate uses the post-resolution denominator, with the queue-time figure printed once beside it. COUNTING UNIT. Every count in report_r5's output is a count of claims; manifest keys appear only as named key lists (manifest_keys). In particular the per-repository line 'resolved to compiled at adapter stage: N' counts claims (13 in total on the frozen records, from 10 manifest keys).
```
