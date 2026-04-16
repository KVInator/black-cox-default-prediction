import numpy as np


def simulate_gbm_asset_paths(V0, mu, sigma, T, n_steps, n_paths, seed=None):
    dt = T / n_steps
    times = np.linspace(0.0, T, n_steps + 1)

    rng = np.random.default_rng(seed)
    shocks = rng.standard_normal((n_paths, n_steps))

    increments = (mu - 0.5 * sigma**2) * dt + sigma * np.sqrt(dt) * shocks
    log_paths = np.cumsum(increments, axis=1)

    asset_paths = np.empty((n_paths, n_steps + 1))
    asset_paths[:, 0] = V0
    asset_paths[:, 1:] = V0 * np.exp(log_paths)

    return times, asset_paths


def simulate_vasicek_rate_paths(r0, kappa, theta, eta, T, n_steps, n_paths, seed=None):
    dt = T / n_steps
    times = np.linspace(0.0, T, n_steps + 1)

    rng = np.random.default_rng(seed)
    shocks = rng.standard_normal((n_paths, n_steps))

    rate_paths = np.empty((n_paths, n_steps + 1))
    rate_paths[:, 0] = r0

    for t in range(n_steps):
        rt = rate_paths[:, t]
        dr = kappa * (theta - rt) * dt + eta * np.sqrt(dt) * shocks[:, t]
        rate_paths[:, t + 1] = rt + dr

    return times, rate_paths


def simulate_stochastic_vol_paths(sigma0, theta_sigma, kappa, xi, T, n_steps, n_paths, seed=None):
    dt = T / n_steps
    times = np.linspace(0.0, T, n_steps + 1)

    rng = np.random.default_rng(seed)
    shocks = rng.standard_normal((n_paths, n_steps))

    log_sigma_paths = np.empty((n_paths, n_steps + 1))
    log_sigma_paths[:, 0] = np.log(sigma0)

    target_log_sigma = np.log(theta_sigma)

    for t in range(n_steps):
        current = log_sigma_paths[:, t]
        dlog_sigma = kappa * (target_log_sigma - current) * dt + xi * np.sqrt(dt) * shocks[:, t]
        log_sigma_paths[:, t + 1] = current + dlog_sigma

    sigma_paths = np.exp(log_sigma_paths)
    sigma_paths = np.clip(sigma_paths, 1e-4, 2.0)

    return times, sigma_paths


def simulate_gbm_with_time_varying_vol(V0, mu, sigma_paths, T, n_steps, seed=None):
    dt = T / n_steps
    n_paths = sigma_paths.shape[0]
    times = np.linspace(0.0, T, n_steps + 1)

    rng = np.random.default_rng(seed)
    shocks = rng.standard_normal((n_paths, n_steps))

    sigma_step = sigma_paths[:, :-1]
    increments = (mu - 0.5 * sigma_step**2) * dt + sigma_step * np.sqrt(dt) * shocks
    log_paths = np.cumsum(increments, axis=1)

    asset_paths = np.empty((n_paths, n_steps + 1))
    asset_paths[:, 0] = V0
    asset_paths[:, 1:] = V0 * np.exp(log_paths)

    return times, asset_paths