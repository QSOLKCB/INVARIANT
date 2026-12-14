"""INV-015: immutable, serial at-most-once attack/target admission."""


def identity(value):
    return type(value) is int and value >= 0


def settle(seen, attack, target, eligible):
    """Return (new ledger, admitted); rejected observations change nothing.

    IDs are stable, non-recycled within this ledger's lifetime. Eligibility
    is supplied by the caller; this model does not implement collision.
    """
    if type(seen) is not frozenset or any(
            type(k) is not tuple or len(k) != 2 or
            not all(map(identity, k)) for k in seen):
        raise ValueError("invalid ledger")
    if not identity(attack) or not identity(target) or type(eligible) is not bool:
        raise ValueError("invalid observation")
    key = (attack, target)
    if not eligible or key in seen:
        return seen, False
    return seen | {key}, True
