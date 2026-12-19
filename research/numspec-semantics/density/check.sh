#!/usr/bin/env bash
# Run at the repository root with prebuilt dependencies.
set -euo pipefail
src=research/numspec-semantics
packages="${LEAN_PACKAGES:-$PWD/lean/.lake/packages}"
printf -v paths '%s:' "$packages"/*/.lake/build/lib/lean
export LEAN_PATH="${paths%:}"
export ELAN_TOOLCHAIN="$(cat lean/lean-toolchain)"

source_text() {
  echo 'import Mathlib.Topology.Algebra.Ring.Real'
  echo 'import Mathlib.Tactic.Linarith'
  cat "$src"/{Checker,rays/Evaluate,rays/Certificate}.lean
  echo 'noncomputable section'
  cat "$src"/sectors/Common.lean
  echo 'end'
  cat "$src"/sectors/{Check,Glue,Sharp}.lean
  cat "$src"/center/{Check,Glue,Sharp,Challenge}.lean
  cat "$src"/transfer/{Substitution,Endpoints}.lean
  cat "$src"/join/{Positive,Zero,Examples}.lean
  cat "$src"/invisible/{Flux,Finite,Examples}.lean
  cat "$src"/adaptive/{Protocol,Uniform,Queries}.lean
  cat "$src"/density/{Perturbation,Samples,Queries}.lean
}

expected_report() {
  local name
  for name in "$@"
  do
    echo "'NumSpec.$name' depends on axioms: [propext, Classical.choice, Quot.sound]"
  done
}

expected() {
  expected_report sound Paper.accepted Paper.refuted Rays.sound Sectors.sound \
    Sectors.Local.{accepted,acceptedRev,bounds} Sectors.{glue,lower_sound,monotone_zero,sharp,step_iff} \
    Center.{sound,glue,lower_sound,step_iff,sharp}
  echo 'Positive center | forward (0, 2), reverse (1, 0)'
  echo 'Negative center | forward (0, 0), reverse (0, 1)'
  expected_report Center.Challenge.{formula,consistent,mixed,computed,separate,accepted,sharp_half,step_half} \
    Transfer.{selectMax_subst,linear_subst,quadratic_subst,endpointDelta_eq,sideQuad_subst,endpoint_gap,endpoint_transfer} \
    Join.{positive_ternary,positive_delta,positive_check,positive_certify,positive_sharp} \
    Join.{zero_ternary,stationary,zero_delta,zero_check,zero_certify,zero_sharp} \
    Join.Examples.{local_third,challenge_half,left_zero,right_zero} \
    Invisible.{perturbation,formula,homogeneous,outside,consistent,gap,drop,sharp_zero,small_cut,finite_sample} \
    Invisible.{sixteen,unit_gap,unresolved}
  echo "'NumSpec.Adaptive.RunFrom.replay' does not depend on any axioms"
  echo "'NumSpec.Adaptive.RunFrom.unique' does not depend on any axioms"
  expected_report Adaptive.{local_admissible,perturbation_bound,unit_box_bound,close_sample} \
    Adaptive.{matching_run,local_positive,no_sound_yes}
  expected_report Density.{continuous_right,eval_perturb,admissible,outside,peak_scale,strip_bound,peak}
  expected_report Density.{drop,sharp_zero,close_sample,matching_run,no_sound_yes}
}

report=$(source_text | lean -j1 -DwarningAsError=true --stdin) || {
  echo "$report" >&2
  exit 1
}
echo "$report"
diff -u <(expected) <(echo "$report")
