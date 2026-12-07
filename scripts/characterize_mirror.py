"""Bounded deterministic work counts and optional local timing observations."""
import argparse
import hashlib
import json
import platform
import statistics
import struct
import time

from invariants import inv004 as m


def run():
    states = components = zero_sign_differences = 0
    max_reflection_error = max_norm_error = 0.0
    for initial in ('balanced', 'zero'):
        for n in range(3, 64, 2):
            for f, r in zip(m.full(n, 256, initial), m.reduced(n, 256, initial)):
                if f != r:
                    raise AssertionError((initial, n, states))
                states += 1
                for x, y in zip(f, r):
                    for u, v in zip(x, y):
                        components += 1
                        zero_sign_differences += struct.pack('>d', u) != struct.pack('>d', v)
                p = m.probabilities(f)
                max_norm_error = max(max_norm_error, abs(sum(p)-1))
                if initial == 'balanced':
                    max_reflection_error = max(max_reflection_error,
                                               max(abs(x-y) for x, y in zip(p, reversed(p))))
    return dict(states=states, component_comparisons=components,
                signed_zero_differences=zero_sign_differences,
                max_reflection_error=max_reflection_error, max_norm_error=max_norm_error,
                max_walk=dict(sites=63, steps=256, full_updates=4*63*256,
                              reduced_updates=2*63*256))


def timed(fn):
    # Includes iteration, final reconstruction and probability readout at each step.
    start = time.perf_counter_ns()
    h = hashlib.sha256()
    for state in fn(63, 256):
        for p in m.probabilities(state):
            h.update(struct.pack('>d', p))
    return time.perf_counter_ns()-start, h.hexdigest()


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--repetitions', type=int, default=0)
    args = parser.parse_args()
    if not 0 <= args.repetitions <= 20:
        parser.error('repetitions must be in [0,20]')
    receipt = run()
    if args.repetitions:
        samples = {'full': [], 'reduced': []}
        for i in range(args.repetitions):
            pair = (('full', m.full), ('reduced', m.reduced))
            results = {}
            for name, fn in (pair if i % 2 == 0 else reversed(pair)):
                elapsed, digest = timed(fn)
                samples[name].append(elapsed)
                results[name] = digest
            if results['full'] != results['reduced']:
                raise AssertionError('probability bytes differ')
        receipt['timing'] = dict(python=platform.python_version(), platform=platform.platform(),
                                 workload='63 sites, 256 steps, all-step probability readout and SHA256',
                                 samples_ns=samples, medians_ns={k: statistics.median(v) for k,v in samples.items()},
                                 probability_sha256=results['full'])
    print(json.dumps(receipt, indent=2, sort_keys=True))


if __name__ == '__main__':
    main()
