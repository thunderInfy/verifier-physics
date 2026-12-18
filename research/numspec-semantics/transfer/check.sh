#!/usr/bin/env bash
# Run from the repository root. Supply an absolute LEAN_PACKAGES for external builds.
set -euo pipefail
src=research/numspec-semantics
packages="${LEAN_PACKAGES:-$PWD/lean/.lake/packages}"
printf -v paths '%s:' "$packages"/*/.lake/build/lib/lean
export LEAN_PATH="${paths%:}"
export ELAN_TOOLCHAIN="$(cat lean/lean-toolchain)"

source_text() {
  echo 'import Mathlib.Tactic.Linarith'
  cat "$src"/{Checker,rays/Evaluate,rays/Certificate}.lean
  echo 'noncomputable section'
  cat "$src"/sectors/Common.lean
  echo 'end'
  cat "$src"/sectors/Check.lean
  cat "$src"/transfer/{Substitution,Endpoints,Examples}.lean
}

expected_report() {
  local name
  for name in sound Paper.accepted Paper.refuted Rays.sound Sectors.sound \
      Sectors.Local.{accepted,acceptedRev,bounds} \
      Transfer.{selectMax_subst,linear_subst,quadratic_subst} \
      Transfer.{endpointDelta_eq,sideQuad_subst,endpoint_gap,endpoint_transfer}
  do
    echo "'NumSpec.$name' depends on axioms: [propext, Classical.choice, Quot.sound]"
  done
}

report=$(source_text | lean -j1 -DwarningAsError=true --stdin) || {
  echo "$report" >&2
  exit 1
}
echo "$report"
diff -u <(expected_report) <(echo "$report")
