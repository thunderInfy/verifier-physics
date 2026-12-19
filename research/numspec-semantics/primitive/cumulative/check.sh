#!/usr/bin/env bash
# From the repository root, using the pinned toolchain and prebuilt packages.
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

source_text() {
  echo 'import Mathlib.Analysis.Normed.Group.InfiniteSum'
  echo 'import Mathlib.Topology.Algebra.InfiniteSum.Ring'
  echo 'import Mathlib.Algebra.Group.Support'
  echo 'import Mathlib.Data.Set.Finite.Basic'
  echo 'import Mathlib.Logic.Function.Iterate'
  echo 'import Mathlib.Tactic.Linarith'
  echo 'import Mathlib.Tactic.FieldSimp'
  cat "$dir/../Checker.lean" "$dir/Primitive.lean" "$dir/converse/Converse.lean" \
    "$dir/cumulative/Cumulative.lean"
  echo '#print axioms NumSpec.eval_cast'
  echo '#print axioms NumSpec.H_cast'
  echo '#print axioms NumSpec.check_iff'
  echo '#print axioms NumSpec.Paper.values'
}

expected() {
  for name in sound Paper.accepted Paper.refuted \
      Primitive.{D_T,admissible_step,admissible_iterate,cost_iff_local,step_bounds} \
      Primitive.{lower_step,lower_iterate,upper_iterate,minimum_fixed} \
      Primitive.{LF_consistent,LF_monoAt,dip_admissible,LF_dip,LF_lower_changed,LF_not_cost} \
      Primitive.Converse.{D_valley,D_peak,valley_finite,peak_finite} \
      Primitive.Converse.{valley_admissible,peak_admissible,flux_le,cost_iff_flux} \
      Primitive.Converse.{peak_bound,valley_away,valley_corner,flux_of_tests} \
      Primitive.Converse.{cost_iff_tests,cost_iff_finite,cost_iff_preserves,cost_iff_iterates} \
      Primitive.Cumulative.{D_P,Q_eq,summable_S,mass_S,P_S} \
      Primitive.Cumulative.{summable_g,iterate,cost_iff_prefix,flux_iff_prefix,flux_iff_evolution} \
      eval_cast H_cast check_iff Paper.values
  do
    echo "'NumSpec.$name' depends on axioms: [propext, Classical.choice, Quot.sound]"
  done
}

report=$(source_text | lean -j1 -DwarningAsError=true --stdin) || {
  echo "$report" >&2
  exit 1
}
echo "$report"
diff -u <(expected) <(echo "$report")
