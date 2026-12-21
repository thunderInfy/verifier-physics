namespace NumSpec.Edge

def gap405 (x y : Nat) : Nat := (x - y) + (y - x)

-- Multiply the second operand by sign(t) before taking its absolute value.
def divisor405 (n w i r g : Nat) : Nat :=
  let p := 2^83
  let h := gap405 r 18000000 / 5
  Nat.gcd (32 * (2^106)^2 * h * p + g)
    (gap405 (g * (r*p + 5*n + w*p^2))
      (g * (18000000*p + i*p^2) + 32 * (2^106)^2 * (n*n)))

def accept405 (bound n w i r : Nat) : Bool :=
  (i == w) || (r == 18000000) || !(r % 5 == 0) ||
    (Nat.blt (divisor405 n w i r 1) bound && Nat.blt (divisor405 n w i r 2) bound)

def scan405 (m a b L : Nat) (k : Nat → Bool) : Bool :=
  Nat.rec true (fun i prev =>
    (Nat.ble 36000001 (Nat.mod (Nat.add (Nat.mul a i) b) m) || k i) && prev) (Nat.succ L)

def down405 (next : Nat → Nat → Nat → Nat → (Nat → Bool) → Bool)
    (m a b L : Nat) (k : Nat → Bool) : Bool :=
  let z := Nat.add (Nat.mul a L) b
  bif Nat.blt a 36000001 then
    (Nat.ble 36000001 b && Nat.blt z m) || scan405 m a b L k
  else
    (Nat.ble 36000001 b || k 0) &&
    (Nat.blt z m ||
      let d := Nat.mod m a
      next a (Nat.mod (Nat.sub a d) a) (Nat.mod (Nat.sub (Nat.add b a) d) a) (Nat.sub (Nat.div z m) 1)
        (fun u => k (((u+1)*m-b+a-1)/a)))

def interval405 (fuel : Nat) : Nat → Nat → Nat → Nat → (Nat → Bool) → Bool :=
  Nat.rec (motive := fun _ => Nat → Nat → Nat → Nat → (Nat → Bool) → Bool)
    (fun _ _ _ _ _ => false)
    (fun _ next m a b L k =>
      bif Nat.blt m (Nat.mul 2 a) then
        down405 next m (Nat.sub m a) (Nat.mod (Nat.add (Nat.mul a L) b) m) L (fun i => k (L-i))
      else down405 next m a b L k) fuel

def visit405 (n : Nat) (f : Nat → Nat → Nat → Bool) : Bool :=
  let m := Nat.mul n n
  let w := Nat.div m 1800000000
  let a := Nat.mod (Nat.pow 2 83) m
  let b := Nat.mod (Nat.add 18000000 (Nat.sub m (Nat.mod
    (Nat.add (Nat.mul (Nat.mul 5 n) (Nat.pow (Nat.div (Nat.succ n) 2) 83))
      (Nat.mul w (Nat.pow 2 83))) m))) m
  interval405 20 m a b (Nat.mul 2 w) (fun i => f w i (Nat.mod (Nat.add (Nat.mul a i) b) m))

def row405 (bound n : Nat) : Bool := visit405 n (accept405 bound n)

def chunk405 (bound start count : Nat) : Bool :=
  Nat.rec true (fun j prev => row405 bound (Nat.add 61449 (Nat.mul 2 (Nat.add start j))) && prev) count

end NumSpec.Edge

