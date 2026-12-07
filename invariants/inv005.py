"""Exact prefix partition refinement on immutable byte objects, not files."""
MAX_ITEMS = 128
MAX_LENGTH = 1 << 20
MAX_BLOCK = 1 << 16


def _validate(items, block):
    if type(items) is not tuple or len(items) > MAX_ITEMS:
        raise ValueError('expected bounded tuple of immutable bytes')
    if type(block) is not int or not 1 <= block <= MAX_BLOCK:
        raise ValueError('invalid block size')
    if any(type(x) is not bytes or len(x) > MAX_LENGTH for x in items):
        raise ValueError('invalid immutable byte object')


def _sizes(items):
    groups = {}
    for i, item in enumerate(items):
        groups.setdefault(len(item), []).append(i)
    return groups.values()


def _ordered(groups):
    return tuple(sorted(map(tuple, groups), key=lambda group: group[0]))


def representative(items, block=4096):
    """Exact star-style classifier; count logical bytes accessed, not disk I/O."""
    _validate(items, block)
    groups = []
    reads = 0
    for cohort in _sizes(items):
        classes = []
        for i in cohort:
            for group in classes:
                j = group[0]
                for start in range(0, len(items[i]), block):
                    x = items[i][start:start+block]
                    y = items[j][start:start+block]
                    reads += len(x) + len(y)
                    if x != y:
                        break
                else:
                    group.append(i)
                    break
            else:
                classes.append([i])
        groups.extend(classes)
    return _ordered(groups), reads


def refine(items, block=4096):
    """Read each active item block once; exact bytes split a prefix class."""
    _validate(items, block)
    groups = []
    reads = 0
    for cohort in _sizes(items):
        active = [cohort]
        length = len(items[cohort[0]])
        for start in range(0, length, block):
            following = []
            for group in active:
                if len(group) == 1:
                    groups.append(group)
                    continue
                parts = {}
                for i in group:
                    value = items[i][start:start+block]
                    reads += len(value)
                    parts.setdefault(value, []).append(i)
                following.extend(parts.values())
                # Block keys are not retained between cohorts or rounds.
                del parts, value
            active = following
            if not active:
                break
        groups.extend(active)
    return _ordered(groups), reads
