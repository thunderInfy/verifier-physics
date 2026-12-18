namespace NumSpec.File.Submitted

-- Exercise the Boolean on edits to the complete file, bypassing Python discovery.
private def edit (old new : String) : List ℕ :=
  ((String.ofList (bytes.map Char.ofNat)).replace old new).toList.map Char.toNat

#guard !check (edit "1/2" "1/4") word cert
#guard !check (edit "/4-" "/3-") word cert
#guard !check (edit "uL^2" "uR^2") word cert
#guard !check (edit "uL" "\\u0075L") word cert
#guard !check (edit "\"pde\":" "\"name\":\"extra\", \"pde\":") word cert
#guard !check (edit "\"scheme\":" "\"restriction\":\"positive\", \"scheme\":") word cert
#guard !check (bytes.dropLast) word cert
#guard !check (bytes ++ [10]) word cert
#guard !check (bytes ++ [0, 255]) word cert

-- A valid new spelling cannot stand in for the one in the submitted bytes.
private def wrapped := ("(" ++ original ++ ")").toList.map Char.toNat
#guard !check bytes wrapped cert
#guard !check (layout wrapped) word cert
#guard check (layout wrapped) wrapped cert
#guard !check bytes Synthetic.word cert

-- Even matching slots must parse and pass both certificate checks.
private def malformed := word ++ ['+'.toNat]
#guard !check (layout malformed) malformed cert
#guard !([0, 10, 34, 92, 127, 255, 1114112].any safe)
#guard !check bytes word { cert with l := cert.r }
#guard !check Synthetic.bytes Synthetic.word cert
#guard !check bytes word Synthetic.cert

-- Check the negative result itself for the damaged synthetic radius.
example : check Synthetic.bytes Synthetic.word { Synthetic.cert with radius := 1/4 } = false := by
  decide +kernel

end NumSpec.File.Submitted
