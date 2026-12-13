"""Exact projection of immutable, explicitly tagged byte events."""


def isolate(events):
    """Return (evidence, diagnostics), preserving order within each channel."""
    if type(events) is not tuple:
        raise ValueError('expected immutable event tuple')
    evidence, diagnostics = [], []
    for event in events:
        if type(event) is not tuple or len(event) != 2:
            raise ValueError('expected channel/payload pair')
        channel, payload = event
        if (type(channel) is not str or channel not in ('evidence', 'diagnostic')
                or type(payload) is not bytes):
            raise ValueError('invalid channel or payload')
        (evidence if channel == 'evidence' else diagnostics).append(payload)
    return b''.join(evidence), b''.join(diagnostics)


def require_exact(expected, observed):
    """Admit only exact bytes; never strip, normalize or repair an input."""
    if type(expected) is not bytes or type(observed) is not bytes:
        raise ValueError('expected immutable bytes')
    if expected != observed:
        raise ValueError('evidence differs from expected bytes')
    return observed
