import Std

namespace GraphGap

abbrev Edge := Nat × Nat

def vertices : List Nat := List.range 8
def pairs : List Edge := vertices.flatMap fun u =>
  (vertices.filter (u < ·)).map (u, ·)

def roads (shortcut : Bool) : List Edge :=
  [(0,3),(1,4),(2,5),(0,6),(1,6),(2,6),(3,7),(4,7),(5,7)] ++
  (if shortcut then [(6,7)] else [])

def adjacent (shortcut : Bool) (u v : Nat) : Bool :=
  (roads shortcut).contains (min u v, max u v)

def distance (shortcut : Bool) (u v : Nat) : Nat :=
  let e := adjacent shortcut
  if u == v then 0
  else if e u v then 1
  else if vertices.any (fun w => e u w && e w v) then 2
  else if vertices.any (fun w => vertices.any (fun z => e u w && e w z && e z v)) then 3
  else 8

def crosses (s u v : Nat) : Bool := s.testBit u != s.testBit v

-- Integer weights here are twice the LP weights.
def primal : List (Edge × Nat) :=
  [((0,1),1),((0,3),2),((1,4),2),((3,4),1),((2,5),2),
   ((0,6),1),((1,6),1),((2,6),2),((3,7),1),((4,7),1),((5,7),2)]

def dualCuts : List Nat := [1,2,4,8,9,16,18,32,36]

def tour : List Nat := [0,1,4,3,7,5,2,6]
def pathCost (d : Nat → Nat → Nat) : List Nat → Nat
  | x :: y :: xs => d x y + pathCost d (y :: xs)
  | _ => 0

def certificate (shortcut : Bool) : Prop :=
  let d := distance shortcut
  (pairs.all fun (u,v) => d u v < 8) = true ∧
  (vertices.all fun v =>
    ((primal.filter fun ((u,w),_) => u == v || w == v).map Prod.snd).sum == 4) = true ∧
  ((List.range 254).all fun k =>
    ((primal.filter fun ((u,v),_) => crosses (k+1) u v).map Prod.snd).sum ≥ 4) = true ∧
  ((primal.map fun ((u,v),w) => w * d u v).sum = 18) ∧
  (pairs.all fun (u,v) => dualCuts.countP (fun s => crosses s u v) ≤ 2 * d u v) = true ∧
  dualCuts.length = 9 ∧
  tour.Nodup ∧ tour.length = 8 ∧ tour.all (· < 8) = true ∧ pathCost d (tour ++ [0]) = 10

set_option maxRecDepth 10000 in
set_option maxHeartbeats 0 in
theorem thetaCertificate : certificate false := by
  unfold certificate
  decide

set_option maxRecDepth 10000 in
set_option maxHeartbeats 0 in
theorem shortcutCertificate : certificate true := by
  unfold certificate
  decide

#print axioms thetaCertificate
#print axioms shortcutCertificate

end GraphGap
