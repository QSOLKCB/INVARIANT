import Lean
import Lean.Util.CollectAxioms

set_option warningAsError true

namespace InvariantFormal

-- INV-001: exact arithmetic specialization and deterministic iteration.
def baseline (a s m : Int) : Int := (a * s) * m
def weighted (a s m rho : Int) : Int := ((a * rho) * s) * m

theorem baseline_identity (a s m : Int) :
    weighted a s m 1 = baseline a s m := by
  simp [weighted, baseline]

def iterate (f : α → α) : Nat → α → α
  | 0, x => x
  | n+1, x => f (iterate f n x)

theorem equal_steps_equal_histories (f g : α → α)
    (h : ∀ x, f x = g x) (n : Nat) (x : α) :
    iterate f n x = iterate g n x := by
  induction n with
  | zero => rfl
  | succ n ih =>
    change f (iterate f n x) = g (iterate g n x)
    rw [ih, h]

-- INV-002: pure transformation, absolute index alignment and observations.
def precompute (trace : Fin n → α) (f : α → β) : Fin n → β :=
  fun i => f (trace i)

def tailIndex (n w : Nat) (h : w ≤ n) (j : Fin w) : Fin n :=
  ⟨n - w + j.val, by have hj := j.isLt; omega⟩

theorem trace_reuse (trace : Fin n → α) (f : α → β) (i : Fin n) :
    precompute trace f i = f (trace i) := rfl

theorem tail_reuse (trace : Fin n → α) (f : α → β)
    (w : Nat) (h : w ≤ n) (j : Fin w) :
    precompute trace f (tailIndex n w h j) =
      f (trace (tailIndex n w h j)) := rfl

theorem observation_reuse (trace : Fin n → α) (f : α → β)
    (observe : (Fin n → β) → γ) :
    observe (precompute trace f) = observe (fun i => f (trace i)) := rfl

def signInt (x : Int) : Int := if x < 0 then -1 else 1

theorem zero_sign : signInt 0 = 1 := by decide

-- INV-003: key sufficiency is an assumption to prove for each concrete key.
theorem factorization_sufficient (key : α → κ) (decode : κ → β)
    (f : α → β) (h : ∀ x, f x = decode (key x))
    (x y : α) (hk : key x = key y) : f x = f y := by
  rw [h x, h y, hk]

theorem cache_hit_sound (key : α → κ) (f : α → β)
    (sufficient : ∀ x y, key x = key y → f x = f y)
    (stored requested : α) (value : β)
    (bound : value = f stored) (hit : key stored = key requested) :
    value = f requested := bound.trans (sufficient stored requested hit)

def validatedLookup (valid : Bool) (cached : Option β) (fresh : β) : Option β :=
  if valid then some (cached.getD fresh) else none

theorem invalid_never_hits (cached : Option β) (fresh : β) :
    validatedLookup false cached fresh = none := rfl

theorem valid_hit (cached fresh : β) :
    validatedLookup true (some cached) fresh = some cached := rfl

-- An exact, finite counterexample to using concatenated rows as identities.
theorem flattening_not_injective :
    ([ [1, 2], [3, 4] ] : List (List Nat)).flatten =
      ([ [1], [2, 3, 4] ] : List (List Nat)).flatten ∧
    ([ [1, 2], [3, 4] ] : List (List Nat)) ≠
      ([ [1], [2, 3, 4] ] : List (List Nat)) := by
  constructor
  · rfl
  · decide

-- INV-004: exact, unnormalized integer coin and reflection-compatible shifts.
abbrev Pair := Int × Int
abbrev Field (ι : Type) := ι → Pair

def coin (a b : Int) (z : Pair) : Pair :=
  (a * z.1 + b * z.2, b * z.1 - a * z.2)

def quarter (z : Pair) : Pair := (-z.2, z.1)
def negPair (z : Pair) : Pair := (-z.1, -z.2)

theorem coin_quarter (a b : Int) (z : Pair) :
    coin a b (quarter z) = negPair (quarter (coin a b z)) := by
  apply Prod.ext <;> simp [coin, quarter, negPair, Int.mul_neg] <;> omega

theorem coin_neg (a b : Int) (z : Pair) :
    coin a b (negPair z) = negPair (coin a b z) := by
  apply Prod.ext <;> simp [coin, negPair, Int.mul_neg] <;> omega

def walk (a b : Int) (left right : ι → ι) (f : Field ι) : Field ι :=
  fun i => ((coin a b (f (right i))).1, (coin a b (f (left i))).2)

def mirror (reflect : ι → ι) (f : Field ι) : Field ι :=
  fun i => quarter (f (reflect i))

def negField (f : Field ι) : Field ι := fun i => negPair (f i)

theorem walk_neg (a b : Int) (left right : ι → ι) (f : Field ι) :
    walk a b left right (negField f) = negField (walk a b left right f) := by
  funext i
  apply Prod.ext
  · change (coin a b (negPair (f (right i)))).1 =
      (negPair (coin a b (f (right i)))).1
    exact congrArg Prod.fst (coin_neg a b (f (right i)))
  · change (coin a b (negPair (f (left i)))).2 =
      (negPair (coin a b (f (left i)))).2
    exact congrArg Prod.snd (coin_neg a b (f (left i)))

theorem walk_mirror (a b : Int) (left right reflect : ι → ι)
    (hR : ∀ i, reflect (right i) = left (reflect i))
    (hL : ∀ i, reflect (left i) = right (reflect i))
    (f : Field ι) :
    walk a b left right (mirror reflect f) =
      negField (mirror reflect (walk a b left right f)) := by
  funext i
  apply Prod.ext
  · change (coin a b (quarter (f (reflect (right i))))).1 =
      -(-(coin a b (f (left (reflect i)))).2)
    rw [hR]
    exact congrArg Prod.fst (coin_quarter a b (f (left (reflect i))))
  · change (coin a b (quarter (f (reflect (left i))))).2 =
      -(coin a b (f (right (reflect i)))).1
    rw [hL]
    exact congrArg Prod.snd (coin_quarter a b (f (right (reflect i))))

-- Alternate the sign n times. This avoids assuming a closed-form power law.
def alternate (neg : α → α) : Nat → α → α
  | 0, x => x
  | n+1, x => alternate neg n (neg x)

theorem commute_alternate (f neg : α → α)
    (comm : ∀ x, f (neg x) = neg (f x)) (n : Nat) (x : α) :
    f (alternate neg n x) = alternate neg n (f x) := by
  induction n generalizing x with
  | zero => rfl
  | succ n ih =>
    change f (alternate neg n (neg x)) = alternate neg n (neg (f x))
    rw [ih, comm]

theorem alternate_period_two (neg : α → α)
    (involutive : ∀ x, neg (neg x) = x) (n : Nat) (x : α) :
    alternate neg (n+2) x = alternate neg n x := by
  change alternate neg n (neg (neg x)) = alternate neg n x
  rw [involutive]

theorem reconstruction (U J neg : α → α)
    (comm : ∀ x, U (neg x) = neg (U x))
    (anti : ∀ x, U (J x) = neg (J (U x)))
    (n : Nat) (x : α) :
    iterate U n (J x) = alternate neg n (J (iterate U n x)) := by
  induction n with
  | zero => rfl
  | succ n ih =>
    change U (iterate U n (J x)) =
      alternate neg n (neg (J (U (iterate U n x))))
    calc
      _ = U (alternate neg n (J (iterate U n x))) := congrArg U ih
      _ = alternate neg n (U (J (iterate U n x))) :=
        commute_alternate U neg comm n _
      _ = _ := congrArg (alternate neg n) (anti _)

theorem field_neg_involutive (f : Field ι) : negField (negField f) = f := by
  funext i
  apply Prod.ext <;> simp [negField, negPair]

theorem walk_reconstruction (a b : Int) (left right reflect : ι → ι)
    (hR : ∀ i, reflect (right i) = left (reflect i))
    (hL : ∀ i, reflect (left i) = right (reflect i))
    (u v : Field ι) (initial : v = mirror reflect u) (n : Nat) :
    iterate (walk a b left right) n v =
      alternate negField n (mirror reflect (iterate (walk a b left right) n u)) := by
  rw [initial]
  exact reconstruction (walk a b left right) (mirror reflect) negField
    (walk_neg a b left right) (walk_mirror a b left right reflect hR hL) n u

-- INV-005: a finite byte string is a function on its fixed-length index set.
def PrefixEq (k : Nat) (x y : Fin L → UInt8) : Prop :=
  ∀ i : Fin L, i.val < k → x i = y i

theorem prefix_reflexive (k : Nat) (x : Fin L → UInt8) :
    PrefixEq k x x := fun _ _ => rfl

theorem prefix_symmetric {L k : Nat} {x y : Fin L → UInt8} (h : PrefixEq k x y) : PrefixEq k y x :=
  fun i hi => (h i hi).symm

theorem prefix_transitive {L k : Nat} {x y z : Fin L → UInt8} (hxy : PrefixEq k x y) (hyz : PrefixEq k y z) :
    PrefixEq k x z := fun i hi => (hxy i hi).trans (hyz i hi)

theorem prefix_monotonic {L k l : Nat} {x y : Fin L → UInt8} (hkl : k ≤ l) (h : PrefixEq l x y) :
    PrefixEq k x y := fun i hi => h i (Nat.lt_of_lt_of_le hi hkl)

theorem irreversible_exclusion {L k l : Nat} {x y : Fin L → UInt8} (hkl : k ≤ l) (excluded : ¬ PrefixEq k x y) :
    ¬ PrefixEq l x y := fun h => excluded (prefix_monotonic hkl h)

theorem prefix_refine {L k l : Nat} {x y : Fin L → UInt8} (h : PrefixEq k x y)
    (block : ∀ i : Fin L, k ≤ i.val → i.val < l → x i = y i) :
    PrefixEq l x y := by
  intro i hi
  by_cases early : i.val < k
  · exact h i early
  · exact block i (by omega) hi

theorem full_prefix_equality (x y : Fin L → UInt8) (h : PrefixEq L x y) :
    x = y := by
  funext i
  exact h i i.isLt

theorem isolation_not_transitive :
    (0 : Nat) ≠ 1 ∧ (1 : Nat) ≠ 0 ∧ (0 : Nat) = 0 := by decide

end InvariantFormal

-- Audit the explicitly named theorem exports, including their dependencies.
open Lean Elab Command in
run_cmd do
  let targets : Array Name := #[
    `InvariantFormal.baseline_identity,
    `InvariantFormal.equal_steps_equal_histories,
    `InvariantFormal.trace_reuse,
    `InvariantFormal.tail_reuse,
    `InvariantFormal.observation_reuse,
    `InvariantFormal.zero_sign,
    `InvariantFormal.factorization_sufficient,
    `InvariantFormal.cache_hit_sound,
    `InvariantFormal.invalid_never_hits,
    `InvariantFormal.valid_hit,
    `InvariantFormal.flattening_not_injective,
    `InvariantFormal.coin_quarter,
    `InvariantFormal.coin_neg,
    `InvariantFormal.walk_neg,
    `InvariantFormal.walk_mirror,
    `InvariantFormal.commute_alternate,
    `InvariantFormal.alternate_period_two,
    `InvariantFormal.reconstruction,
    `InvariantFormal.field_neg_involutive,
    `InvariantFormal.walk_reconstruction,
    `InvariantFormal.prefix_reflexive,
    `InvariantFormal.prefix_symmetric,
    `InvariantFormal.prefix_transitive,
    `InvariantFormal.prefix_monotonic,
    `InvariantFormal.irreversible_exclusion,
    `InvariantFormal.prefix_refine,
    `InvariantFormal.full_prefix_equality,
    `InvariantFormal.isolation_not_transitive]
  let allowed : Array Name := #[`propext, `Quot.sound, `Classical.choice]
  let env ← getEnv
  for target in targets do
    match env.find? target with
    | some (.thmInfo _) => pure ()
    | _ => throwError "expected theorem {target}"
    let dependencies ← Lean.collectAxioms target
    for dependency in dependencies do
      unless allowed.contains dependency do
        throwError "disallowed axiom {dependency} in {target}"
    logInfo m!"audited {target}: {dependencies}"
  logInfo m!"INVARIANT_FORMAL_AUDIT_COMPLETE theorems={targets.size}"
