"""Exact four-state model of endpoint-prefix preservation (INV-006)."""


def validate(stages, state, depth):
    if type(stages) is not tuple or len(stages) > 64:
        raise ValueError("expected at most 64 immutable stages")
    if type(state) is not int or not 0 <= state < 4:
        raise ValueError("invalid state")
    if type(depth) is not int or not 0 <= depth <= len(stages):
        raise ValueError("invalid depth")
    for stage in stages:
        if (type(stage) is not tuple or len(stage) != 4 or
                any(type(v) is not int or not 0 <= v < 4 for v in stage)):
            raise ValueError("stage must be a total four-state map")


def full_trace(stages, state):
    """Reference: execute every stage, preserving every endpoint."""
    validate(stages, state, len(stages) if type(stages) is tuple else 0)
    trace = [state]
    for stage in stages:
        trace.append(stage[trace[-1]])
    return tuple(trace)


def prefix_observe(stages, state, depth):
    """Execute only the selected prefix; count actual transition lookups."""
    validate(stages, state, depth)
    count = 0
    for i in range(depth):
        state = stages[i][state]
        count += 1
    return state, count
