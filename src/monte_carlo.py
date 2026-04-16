import numpy as np

from src.config import DEFAULT_CONFIDENCE_Z


def estimate_probability(event_indicators, z=DEFAULT_CONFIDENCE_Z):
    indicators = np.asarray(event_indicators).astype(float)
    n = len(indicators)

    if n == 0:
        raise ValueError("Event indicator array is empty.")

    p = indicators.mean()
    se = np.sqrt(max(p * (1.0 - p), 0.0) / n)

    lower = max(0.0, p - z * se)
    upper = min(1.0, p + z * se)

    return p, se, lower, upper


def convergence_series(event_indicators, num_points=25):
    indicators = np.asarray(event_indicators).astype(float)
    n = len(indicators)

    if n < 100:
        checkpoints = np.arange(1, n + 1)
    else:
        checkpoints = np.unique(np.linspace(100, n, num_points, dtype=int))

    cumulative = np.cumsum(indicators)
    estimates = cumulative[checkpoints - 1] / checkpoints

    return checkpoints, estimates