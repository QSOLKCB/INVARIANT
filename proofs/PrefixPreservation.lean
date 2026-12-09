/- New post-v1 model; independent of the frozen Generation I audit. -/
set_option warningAsError true

namespace PrefixPreservation

variable {α β : Type}

def run : List (α → α) → α → α
  | [], x => x
  | f :: fs, x => run fs (f x)

def observeAt : Nat → List (α → α) → α → Option α
  | 0, _, x => some x
  | _ + 1, [], _ => none
  | n + 1, f :: fs, x => observeAt n fs (f x)

theorem prefix_observation (front rest : List (α → α)) (x : α) :
    observeAt front.length (front ++ rest) x = some (run front x) := by
  induction front generalizing x with
  | nil => rfl
  | cons f fs ih =>
    simpa [observeAt, run] using ih (f x)

theorem prefix_readout (front rest : List (α → α)) (x : α) (g : α → β) :
    (observeAt front.length (front ++ rest) x).map g =
      some (g (run front x)) := by
  simp [prefix_observation]

#print axioms prefix_observation
#print axioms prefix_readout

end PrefixPreservation
