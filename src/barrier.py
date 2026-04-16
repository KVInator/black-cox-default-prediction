import numpy as np


def constant_barrier(B0, n_paths, n_steps):
    return np.full((n_paths, n_steps + 1), float(B0))


def deterministic_growth_barrier(B0, rate, times, n_paths=None):
    barrier = B0 * np.exp(rate * times)
    if n_paths is None:
        return barrier
    return np.repeat(barrier[None, :], n_paths, axis=0)


def pathwise_growth_barrier(B0, rate_paths, dt):
    barrier_paths = np.empty_like(rate_paths)
    barrier_paths[:, 0] = B0

    integrated_rates = np.cumsum(rate_paths[:, :-1] * dt, axis=1)
    barrier_paths[:, 1:] = B0 * np.exp(integrated_rates)

    return barrier_paths


def detect_default(asset_paths, barrier_paths):
    return np.any(asset_paths <= barrier_paths, axis=1)


def first_default_step(asset_paths, barrier_paths):
    crossed = asset_paths <= barrier_paths
    any_default = crossed.any(axis=1)

    first_idx = np.argmax(crossed, axis=1).astype(int)
    first_idx[~any_default] = -1

    return first_idx