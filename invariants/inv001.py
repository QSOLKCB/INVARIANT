"""Independent scalar reference, not a QEC decoder."""
import math


def _validate(sign, magnitude, scale, rho):
    if type(sign) is not int or sign not in (-1, 1):
        raise ValueError('sign must be -1 or 1')
    for value in (magnitude, scale, rho):
        if type(value) is not float or not math.isfinite(value):
            raise ValueError('expected finite float')
    if magnitude < 0.0 or not 0.0 < rho <= 1.0:
        raise ValueError('outside reference domain')


def baseline(sign, magnitude, scale=1.0):
    _validate(sign, magnitude, scale, 1.0)
    return scale * sign * magnitude


def reweighted(sign, magnitude, rho, scale=1.0):
    _validate(sign, magnitude, scale, rho)
    return scale * rho * sign * magnitude


def candidate(sign, magnitude, rho, scale=1.0):
    _validate(sign, magnitude, scale, rho)
    if rho == 1.0:
        return baseline(sign, magnitude, scale)
    return reweighted(sign, magnitude, rho, scale)
