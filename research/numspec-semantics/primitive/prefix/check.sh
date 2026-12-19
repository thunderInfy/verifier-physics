#!/usr/bin/env bash
# Run from the repository root with the pinned toolchain and prebuilt packages.
set -euo pipefail
dir=research/numspec-semantics/primitive
export ELAN_TOOLCHAIN
ELAN_TOOLCHAIN=$(cat lean/lean-toolchain)
if [[ -z ${LEAN_PATH:-} ]]; then
  shopt -s nullglob
  paths=("$PWD"/lean/.lake/packages/*/.lake/build/lib/lean)
  if (( ${#paths[@]} == 0 )); then
    echo "Missing prebuilt Lean packages. Supply LEAN_PATH." >&2
    exit 1
  fi
  printf -v path_list '%s:' "${paths[@]}"
  export LEAN_PATH="${path_list%:}"
fi

# These reports occur in the concatenated sources, in order.
inherited=(
  sound Paper.accepted Paper.refuted
  Primitive.{D_T,admissible_step,admissible_iterate,cost_iff_local,step_bounds}
  Primitive.{lower_step,lower_iterate,upper_iterate,minimum_fixed}
  Primitive.{LF_consistent,LF_monoAt,dip_admissible,LF_dip,LF_lower_changed,LF_not_cost}
  Primitive.Converse.{D_valley,D_peak,valley_finite,peak_finite}
  Primitive.Converse.{valley_admissible,peak_admissible,flux_le,cost_iff_flux}
  Primitive.Converse.{peak_bound,valley_away,valley_corner,flux_of_tests}
  Primitive.Converse.{cost_iff_tests,cost_iff_finite,cost_iff_preserves,cost_iff_iterates}
  Primitive.Cumulative.{D_P,Q_eq,summable_S,mass_S,P_S}
  Primitive.Cumulative.{summable_g,iterate,cost_iff_prefix,flux_iff_prefix,flux_iff_evolution}
)
extra=(
  eval_cast H_cast check_iff Paper.values
  Rigidity.{underCFL_eval_iff,UnderCFL.left_mono,UnderCFL.right_anti,UnderCFL.center}
  Rigidity.{quadratic_increment,Consistent.zero,UnderCFL.J_step,UnderCFL.J_upper}
  Rigidity.UnderCFL.{mixed_nonpos,defects_nonneg,J_lower,cfl_le_one,defect_sum_le}
  Rigidity.UnderCFL.{mixed_bound,axis_upper,nonneg_bound}
  Rigidity.{Consistent.reflect,UnderCFL.reflect,UnderCFL.nonpos_bound,UnderCFL.rigidity}
  Primitive.Corner.{peak_increments,peak_upper,peak_cost,admissible_iff,admissible_step,admissible_iterate}
  Primitive.Corner.{decrement_upper,decrement_bounds,scaled_cost,lower_step,lower_iterate,minimum_fixed}
  Primitive.Corner.{valley_in_box,valley_center,valley_far,valley_outer,valley_away,valley_witness}
  Primitive.Corner.{corner_iff_valley,corner_iff_preserves,corner_iff_iterates}
  Primitive.Corner.{corner_iff_finite,unit_iff_corner,homogeneous_iff_preserves,homogeneous_iff_iterates}
  Primitive.Corner.diagonal_iff_all_ratios
  Primitive.Prefix.{abs_decrement,summable_g,iterate,lower_persists,valley_data}
  Primitive.Prefix.{valley_witness,corner_iff_prefix,corner_iff_invariant,homogeneous_iff_invariant}
)

source_text() {
  echo 'import Mathlib.Analysis.Normed.Group.InfiniteSum'
  echo 'import Mathlib.Topology.Algebra.InfiniteSum.Ring'
  echo 'import Mathlib.Data.Real.Archimedean'
  echo 'import Mathlib.Algebra.Group.Support'
  echo 'import Mathlib.Data.Set.Finite.Basic'
  echo 'import Mathlib.Logic.Function.Iterate'
  echo 'import Mathlib.Tactic.Linarith'
  echo 'import Mathlib.Tactic.FieldSimp'
  cat "$dir/../Checker.lean" "$dir/../rigidity/Rigidity.lean" "$dir/Primitive.lean" \
      "$dir/converse/Converse.lean" "$dir/cumulative/Cumulative.lean" \
      "$dir/corner/Corner.lean" "$dir/prefix/Prefix.lean"
  printf '\n#print axioms NumSpec.%s\n' "${extra[@]}"
}

expected() {
  for name in "${inherited[@]}" "${extra[@]}"; do
    echo "'NumSpec.$name' depends on axioms: [propext, Classical.choice, Quot.sound]"
  done
}

report=$(source_text | lean -j1 -DwarningAsError=true --stdin) || {
  echo "$report" >&2
  exit 1
}
echo "$report"
diff -u <(expected) <(echo "$report")
