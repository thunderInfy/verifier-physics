namespace NumSpec.Decode.Submitted

set_option maxRecDepth 4096

-- Replace the denominator of the proposal and change only the final LF.
example : (decode (bytes.set (bytes.length - 9) '4'.toNat)).isNone = true := by decide +kernel
example : (decode (bytes.dropLast ++ [13])).isNone = true := by decide +kernel

private def duplicate : List ℕ :=
  bytes.dropLast.dropLast ++ ", \"claims\": {}}\n".toList.map Char.toNat

example : (decode duplicate).isNone = true := by decide +kernel
example : (decode (bytes ++ [0])).isNone = true := by decide +kernel

-- Exercise the hole in otherwise exact layouts, including an escaped uL,
-- a non-ASCII byte, a non-byte and an incomplete arithmetic expression.
example : (decode (File.layout ("\\u0075L".toList.map Char.toNat))).isNone = true := by
  decide +kernel
example : (decode (withoutProposal [117, 255])).isNone = true := by decide +kernel
example : (decode (File.layout [117, 1114112])).isNone = true := by decide +kernel
example : (decode (withoutProposal ("uL+".toList.map Char.toNat))).isNone = true := by
  decide +kernel

end NumSpec.Decode.Submitted
