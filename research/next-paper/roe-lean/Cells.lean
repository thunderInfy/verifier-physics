import SignCase

/-! The shared cells of the certificate with `v2 > 0`. Written by check.py. Nothing here is trusted. -/

namespace OneStep

def cell1 : Cell := ⟨(1, 0, 1, 629967), (0, 1, 2, 1566946), (0, 0, 1, 259370)⟩
def cell2 : Cell := ⟨(2, 1, 4, 1764931), (0, 1, 1, 1154306), (0, 1, 2, 1260110)⟩
def cell3 : Cell := ⟨(1, 1, 2, 1490885), (2, 5, 8, 6930459), (2, 1, 4, 2186549)⟩
def cell4 : Cell := ⟨(1, 3, 4, 3399489), (2, 13, 16, 14646533), (2, 5, 8, 5750403)⟩
def cell5 : Cell := ⟨(1, 7, 8, 8184204), (0, 1, 1, 1154098), (2, 13, 16, 15319833)⟩
def cell6 : Cell := ⟨(1, 3, 4, 3366704), (1, 7, 8, 7781983), (2, 13, 16, 14515391)⟩
def cell7 : Cell := ⟨(1, 1, 2, 1280170), (1, 3, 4, 3568305), (2, 5, 8, 6088074)⟩
def cell8 : Cell := ⟨(1, 0, 1, 629860), (1, 1, 2, 1587110), (2, 1, 4, 2379523)⟩

def cells : List Cell := [cell1, cell2, cell3, cell4, cell5, cell6, cell7, cell8]

end OneStep
