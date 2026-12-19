#!/usr/bin/env bash
# Run from the repository root with prebuilt packages.
set -euo pipefail
dir=research/numspec-semantics/primitive/trajectories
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

# The inherited fragments already print some reports. Request the remaining ones here.
inherited=(sound Paper.accepted Paper.refuted
  Primitive.{D_T,admissible_step,admissible_iterate,cost_iff_local,step_bounds}
  Primitive.{lower_step,lower_iterate,upper_iterate,minimum_fixed}
  Primitive.{LF_consistent,LF_monoAt,dip_admissible,LF_dip,LF_lower_changed,LF_not_cost})
extra=(eval_cast H_cast check_iff Paper.values)
private_results=(Primitive.{box_interval,decrement,LF_difference})
peak=(Primitive.Peak.{consistent,vanishes,G_increment,G_symm,G_change,parts,monoAt}
  Primitive.Peak.{deficit,exceeds_cost,not_cost,peak_slopes,peak_admissible,peak_lower,peak_step,lower_lost,half_radius})

finite=(Primitive.Finite.{h0_zero,h0_controlled,z_bounds,h0_nonneg,bump_controlled}
  Primitive.Finite.{consistent,vanishes,G_increment,G_symm,G_change,monoAt}
  Primitive.Finite.{F0_consistent,F0_monoAt,F0_vanishes,F0_cost,F0_lower_iterate}
  Primitive.Finite.{cutoff,bump_zero,agrees,uniform_bound,shock,loses_peak}
  Primitive.Finite.{LosesPeak.not_cost,finite_samples,finite_peaks})

trajectories=(Primitive.Trajectories.{profile_controlled,profile_left,profile_zero,uniform_bound,eventually_samples}
  Primitive.Trajectories.{smallTail_of_summable,SmallTail.step,finite_range_step,eventually_step,eventually_iterate}
  Primitive.Trajectories.{peak_loss,finite_trajectories})

source_text() {
  echo 'import Mathlib.Topology.Algebra.InfiniteSum.Real'
  echo 'import Mathlib.Logic.Function.Iterate'
  echo 'import Mathlib.Tactic.Linarith'
  echo 'import Mathlib.Tactic.FieldSimp'
  cat "$dir/../../Checker.lean" "$dir/../Primitive.lean" "$dir/../peak/Peak.lean" \
    "$dir/../finite/Finite.lean" "$dir/Trajectories.lean"
  printf '#print axioms NumSpec.%s\n' "${extra[@]}" "${peak[@]}" "${finite[@]}" "${trajectories[@]}" "${private_results[@]}"
}

expected() {
  local axioms='[propext, Classical.choice, Quot.sound]'
  printf "'NumSpec.%s' depends on axioms: $axioms\n" "${inherited[@]}" "${extra[@]}" "${peak[@]}" "${finite[@]}" "${trajectories[@]}"
  printf "'_private._stdin.0.NumSpec.%s' depends on axioms: $axioms\n" "${private_results[@]}"
}

report=$(source_text | lean -j1 -DwarningAsError=true --stdin) || {
  echo "$report" >&2
  exit 1
}
echo "$report"
diff -u <(expected) <(echo "$report")
