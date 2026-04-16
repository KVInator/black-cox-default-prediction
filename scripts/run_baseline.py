from pathlib import Path
import sys
import pandas as pd

ROOT_DIR = Path(__file__).resolve().parents[1]
if str(ROOT_DIR) not in sys.path:
    sys.path.append(str(ROOT_DIR))

from src.black_cox import evaluate_scenario_baseline
from src.config import FIGURES_DIR, SAMPLE_PATH_COUNT, DEFAULT_FOCAL_SCENARIO
from src.plots import plot_sample_paths, plot_convergence
from src.utils import ensure_project_dirs, load_scenarios, get_focal_scenario, save_table


def main():
    ensure_project_dirs()
    scenarios = load_scenarios()

    rows = []
    for i, (_, scenario) in enumerate(scenarios.iterrows()):
        summary, _ = evaluate_scenario_baseline(scenario.to_dict(), seed=1000 + 100 * i)
        rows.append(summary)

    baseline_df = pd.DataFrame(rows).sort_values("early_default_probability").reset_index(drop=True)
    baseline_path = save_table(baseline_df, "baseline_results.csv")

    focal_scenario = get_focal_scenario(scenarios, DEFAULT_FOCAL_SCENARIO)
    focal_summary, focal_diag = evaluate_scenario_baseline(focal_scenario, seed=2024)

    plot_sample_paths(
        times=focal_diag["times"],
        asset_paths=focal_diag["asset_paths"],
        barrier_paths=focal_diag["barrier_paths"],
        title=f"Sample Asset Paths vs Barrier | {focal_scenario['scenario_name']}",
        outpath=FIGURES_DIR / "sample_asset_paths.png",
        n_show=SAMPLE_PATH_COUNT,
    )

    plot_convergence(
        checkpoints=focal_diag["convergence_checkpoints"],
        estimates=focal_diag["convergence_estimates"],
        final_estimate=focal_summary["early_default_probability"],
        title=f"Monte Carlo Convergence | {focal_scenario['scenario_name']}",
        outpath=FIGURES_DIR / "mc_convergence_baseline.png",
    )

    print("\nBaseline results saved to:")
    print(baseline_path)
    print("\nSelected columns:")
    print(
        baseline_df[
            [
                "scenario_name",
                "early_default_probability",
                "terminal_default_probability",
                "mean_default_time_years",
            ]
        ].to_string(index=False)
    )


if __name__ == "__main__":
    main()