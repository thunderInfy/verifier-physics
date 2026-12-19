namespace NumSpec.Paired

def localReplies : Replies
  | (true, true, true) => (7/4, 1)
  | (true, true, false) => (3/4, 0)
  | (false, false, true) => (3/4, 0)
  | (false, false, false) => (7/4, 1)
  | (true, false, _) => (15/4, 2)
  | (false, true, _) => (-5/4, -1)

theorem local_realizes : Realizes Paper.localFlux localReplies := by
  apply (realizes_iff Identify.local_promise).mpr
  funext ⟨i, j, first⟩
  cases i <;> cases j <;> cases first <;> decide +kernel

private def checkedRadius (r : Replies) : Option (ℚ × Bool) :=
  match discover r with
  | .accepted d => some (d.radius, Center.certify (flux r) d)
  | _ => none

theorem local_third : checkedRadius localReplies = some (1/3, true) := by
  decide +kernel

/-- Only the rational part at the second-axis sector (+,−) changes. -/
def conflicting : Replies := fun s =>
  let p := localReplies s
  if s = (true, false, false) then (p.1 + 1, p.2) else p

theorem same_table : table conflicting = table localReplies := by
  apply Fan.Table.ext <;> decide +kernel

theorem reject_conflict :
    compatible conflicting = false ∧ checkedRadius conflicting = none := by
  decide +kernel

#print axioms local_realizes
#print axioms local_third
#print axioms same_table
#print axioms reject_conflict

end NumSpec.Paired
