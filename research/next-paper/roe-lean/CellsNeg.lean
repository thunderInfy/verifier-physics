import SignCase

/-! The shared cells of the certificate with `v2 < 0`, written in `(|v2|, T)`. Written by check.py. Nothing here is
trusted. -/

namespace OneStep

def negCell1 : Cell := ⟨(1, 1, 2, 917370), (0, 1, 2, 937721), (0, 0, 1, 990329)⟩
def negCell2 : Cell := ⟨(1, 1, 2, 1136564), (0, 3, 4, 1265043), (0, 1, 2, 1156799)⟩
def negCell3 : Cell := ⟨(1, 1, 2, 1361155), (0, 1, 1, 166377), (0, 3, 4, 1714065)⟩
def negCell4 : Cell := ⟨(1, 0, 1, 629932), (1, 1, 2, 658313), (0, 0, 1, 259278)⟩

def negCells : List Cell := [negCell1, negCell2, negCell3, negCell4]

end OneStep
