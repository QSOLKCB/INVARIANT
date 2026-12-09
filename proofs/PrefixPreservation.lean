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

theorem prefix_observation (prefix suffix : List (α → α)) (x : α) :
    observeAt prefix.length (prefix ++ suffix) x = some (run prefix x) := by
  induction prefix generalizing x with
  | nil => rfl
  | cons f fs ih =>
    simpa [observeAt, run] using ih (f x)

theorem prefix_readout (prefix suffix : List (α → α)) (x : α) (g : α → β) :
    (observeAt prefix.length (prefix ++ suffix) x).map g =
      some (g (run prefix x)) := by
  simp [prefix_observation]

#print axioms prefix_observation
#print axioms prefix_readout

end PrefixPreservation
