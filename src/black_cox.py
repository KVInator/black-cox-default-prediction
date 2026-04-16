import numpy as np

from src.barrier import deterministic_growth_barrier, pathwise_growth_barrier, detect_default, first_default_step
from src.monte_carlo import estimate_probability, convergence_series
from src.processes import (
    simulate_gbm_asset_paths,
    simulate_vasicek_rate_paths,
    simulate_stochastic_vol_paths,
    simulate_gbm_with_time_varying_vol,
)


def _scenario_value(scenario, key, default=None):
    if key in scenario and not np.isnan(scenario[key]) if isinstance(scenario[key], float) else key in scenario:
        return scenario[key]
    return default


def _package_results(scenario, model_variant, times, asset_paths, barrier_paths, extra_summary=None, extra_diagnostics=None):
    early_default = detect_default(asset_paths, barrier_paths)
    terminal_default = asset_paths[:, -1] <= barrier_paths[:, -1]
    first_steps = first_default_step(asset_paths, barrier_paths)

    early_p, early_se, early_lower, early_upper = estimate_probability(early_default)
    terminal_p, terminal_se, terminal_lower, terminal_upper = estimate_probability(terminal_default)

    if early_default.any():
        default_times = times[first_steps[early_default]]
        mean_default_time = float(np.mean(default_times))
        median_default_time = float(np.median(default_times))
    else:
        mean_default_time = np.nan
        median_default_time = np.nan

    checkpoints, estimates = convergence_series(early_default)

    summary = {
        "scenario_name": scenario["scenario_name"],
        "model_variant": model_variant,
        "V0": float(scenario["V0"]),
        "B0": float(scenario["B0"]),
        "mu": float(scenario["mu"]),
        "sigma": float(scenario["sigma"]),
        "r0": float(scenario["r0"]),
        "T": float(scenario["T"]),
        "n_steps": int(scenario["n_steps"]),
        "n_paths": int(scenario["n_paths"]),
        "initial_asset_barrier_ratio": float(scenario["V0"]) / float(scenario["B0"]),
        "initial_distance_to_barrier_pct": 100.0 * (float(scenario["V0"]) - float(scenario["B0"])) / float(scenario["B0"]),
        "early_default_probability": early_p,
        "early_default_se": early_se,
        "early_default_ci_lower": early_lower,
        "early_default_ci_upper": early_upper,
        "terminal_default_probability": terminal_p,
        "terminal_default_se": terminal_se,
        "terminal_default_ci_lower": terminal_lower,
        "terminal_default_ci_upper": terminal_upper,
        "default_count": int(early_default.sum()),
        "terminal_default_count": int(terminal_default.sum()),
        "mean_default_time_years": mean_default_time,
        "median_default_time_years": median_default_time,
    }

    if extra_summary is not None:
        summary.update(extra_summary)

    diagnostics = {
        "times": times,
        "asset_paths": asset_paths,
        "barrier_paths": barrier_paths,
        "early_default": early_default,
        "terminal_default": terminal_default,
        "first_default_steps": first_steps,
        "convergence_checkpoints": checkpoints,
        "convergence_estimates": estimates,
    }

    if extra_diagnostics is not None:
        diagnostics.update(extra_diagnostics)

    return summary, diagnostics


def evaluate_scenario_baseline(scenario, seed=None):
    scenario = dict(scenario)

    V0 = float(scenario["V0"])
    B0 = float(scenario["B0"])
    mu = float(scenario["mu"])
    sigma = float(scenario["sigma"])
    r0 = float(scenario["r0"])
    T = float(scenario["T"])
    n_steps = int(scenario["n_steps"])
    n_paths = int(scenario["n_paths"])

    times, asset_paths = simulate_gbm_asset_paths(
        V0=V0,
        mu=mu,
        sigma=sigma,
        T=T,
        n_steps=n_steps,
        n_paths=n_paths,
        seed=seed,
    )

    barrier_paths = deterministic_growth_barrier(
        B0=B0,
        rate=r0,
        times=times,
        n_paths=n_paths,
    )

    return _package_results(
        scenario=scenario,
        model_variant="baseline_black_cox",
        times=times,
        asset_paths=asset_paths,
        barrier_paths=barrier_paths,
    )


def evaluate_scenario_stochastic_rate(scenario, seed=None):
    scenario = dict(scenario)

    V0 = float(scenario["V0"])
    B0 = float(scenario["B0"])
    mu = float(scenario["mu"])
    sigma = float(scenario["sigma"])
    r0 = float(scenario["r0"])
    T = float(scenario["T"])
    n_steps = int(scenario["n_steps"])
    n_paths = int(scenario["n_paths"])

    rate_kappa = float(scenario.get("rate_kappa", 3.0))
    rate_theta = float(scenario.get("rate_theta", r0))
    rate_eta = float(scenario.get("rate_eta", 0.015))

    times, asset_paths = simulate_gbm_asset_paths(
        V0=V0,
        mu=mu,
        sigma=sigma,
        T=T,
        n_steps=n_steps,
        n_paths=n_paths,
        seed=seed,
    )

    _, rate_paths = simulate_vasicek_rate_paths(
        r0=r0,
        kappa=rate_kappa,
        theta=rate_theta,
        eta=rate_eta,
        T=T,
        n_steps=n_steps,
        n_paths=n_paths,
        seed=None if seed is None else seed + 1,
    )

    dt = T / n_steps
    barrier_paths = pathwise_growth_barrier(
        B0=B0,
        rate_paths=rate_paths,
        dt=dt,
    )

    extra_summary = {
        "avg_simulated_rate": float(rate_paths[:, :-1].mean()),
        "rate_kappa": rate_kappa,
        "rate_theta": rate_theta,
        "rate_eta": rate_eta,
    }

    extra_diagnostics = {
        "rate_paths": rate_paths,
    }

    return _package_results(
        scenario=scenario,
        model_variant="stochastic_rate_black_cox",
        times=times,
        asset_paths=asset_paths,
        barrier_paths=barrier_paths,
        extra_summary=extra_summary,
        extra_diagnostics=extra_diagnostics,
    )


def evaluate_scenario_stochastic_vol(scenario, seed=None):
    scenario = dict(scenario)

    V0 = float(scenario["V0"])
    B0 = float(scenario["B0"])
    mu = float(scenario["mu"])
    sigma0 = float(scenario["sigma"])
    r0 = float(scenario["r0"])
    T = float(scenario["T"])
    n_steps = int(scenario["n_steps"])
    n_paths = int(scenario["n_paths"])

    sigma_long_run = float(scenario.get("sigma_long_run", sigma0))
    vol_kappa = float(scenario.get("vol_kappa", 4.0))
    vol_of_vol = float(scenario.get("vol_of_vol", 0.10))

    times, sigma_paths = simulate_stochastic_vol_paths(
        sigma0=sigma0,
        theta_sigma=sigma_long_run,
        kappa=vol_kappa,
        xi=vol_of_vol,
        T=T,
        n_steps=n_steps,
        n_paths=n_paths,
        seed=seed,
    )

    _, asset_paths = simulate_gbm_with_time_varying_vol(
        V0=V0,
        mu=mu,
        sigma_paths=sigma_paths,
        T=T,
        n_steps=n_steps,
        seed=None if seed is None else seed + 1,
    )

    barrier_paths = deterministic_growth_barrier(
        B0=B0,
        rate=r0,
        times=times,
        n_paths=n_paths,
    )

    extra_summary = {
        "avg_simulated_volatility": float(sigma_paths[:, :-1].mean()),
        "vol_kappa": vol_kappa,
        "vol_of_vol": vol_of_vol,
        "sigma_long_run": sigma_long_run,
    }

    extra_diagnostics = {
        "sigma_paths": sigma_paths,
    }

    return _package_results(
        scenario=scenario,
        model_variant="stochastic_vol_black_cox",
        times=times,
        asset_paths=asset_paths,
        barrier_paths=barrier_paths,
        extra_summary=extra_summary,
        extra_diagnostics=extra_diagnostics,
    )