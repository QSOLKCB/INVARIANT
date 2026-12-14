"""INV-013: deterministic finite command-history reference."""


def trace(table, initial, history):
    """Binary state, command and other input; table indexed by 4*s+2*c+o."""
    def bit(x):
        return type(x) is int and x in (0, 1)

    if type(table) is not tuple or len(table) != 8 or not all(map(bit, table)):
        raise ValueError("expected eight binary transition outputs")
    if not bit(initial) or type(history) is not tuple:
        raise ValueError("invalid initial state or history")
    if any(type(pair) is not tuple or len(pair) != 2 or
           not all(map(bit, pair)) for pair in history):
        raise ValueError("invalid authoritative input record")
    states = [initial]
    for command, other in history:
        states.append(table[4 * states[-1] + 2 * command + other])
    return tuple(states)
