from pathlib import Path
import sys
import pandas as pd

ROOT_DIR = Path(__file__).resolve().parents[1]
if str(ROOT_DIR) not in sys.path:
    sys.path.append(str(ROOT_DIR))

from src.black_cox import evaluate_scenario_baseline, evaluate_scenario_stochastic_vol
from src.config import FIGURES_DIR, DEFAULT_FOCAL_SCENARIO
from src.plots import plot_metric_curve
from src.utils import ensure_project_dirs, load_scenarios, get_focal_scenario, save_table


LONG_RUN_VOL_GRID = [0.16, 0.18, 0.20, 0.22, 0.24]
FIXED_VOL_OF_VOL = 0.20
FIXED_VOL_KAPPA = 1.50


def main():
    ensure_project_dirs()
    scenarios = load_scenarios()
    focal = get_focal_scenario(scenarios, DEFAULT_FOCAL_SCENARIO)

    rows = []

    constant_summary, _ = evaluate_scenario_baseline(focal, seed=6000)
    constant_summary["sigma_long_run"] = float(focal["sigma"])
    constant_summary["vol_of_vol"] = 0.0
    constant_summary["vol_kappa"] = float(focal.get("vol_kappa", FIXED_VOL_KAPPA))
    constant_summary["volatility_mode"] = "constant"
    constant_summary["avg_simulated_volatility"] = float(focal["sigma"])
    rows.append(constant_summary)

    for i, sigma_lr in enumerate(LONG_RUN_VOL_GRID):
        scenario = dict(focal)
        scenario["sigma_long_run"] = float(sigma_lr)
        scenario["vol_kappa"] = FIXED_VOL_KAPPA
        scenario["vol_of_vol"] = FIXED_VOL_OF_VOL

        stoch_summary, _ = evaluate_scenario_stochastic_vol(scenario, seed=7000 + i)
        stoch_summary["sigma_long_run"] = float(sigma_lr)
        stoch_summary["vol_of_vol"] = FIXED_VOL_OF_VOL
        stoch_summary["vol_kappa"] = FIXED_VOL_KAPPA
        stoch_summary["volatility_mode"] = "stochastic"
        rows.append(stoch_summary)

    stoch_vol_df = pd.DataFrame(rows).sort_values(["sigma_long_run", "volatility_mode"]).reset_index(drop=True)
    stoch_vol_path = save_table(stoch_vol_df, "stochastic_volatility_results.csv")

    plot_metric_curve(
        df=stoch_vol_df,
        x_col="sigma_long_run",
        y_cols=["early_default_probability", "terminal_default_probability"],
        labels=["Early default probability", "Terminal default probability"],
        title=f"Default Probability vs Long-Run Volatility | {focal['scenario_name']}",
        xlabel="Long-run volatility level",
        ylabel="Probability",
        outpath=FIGURES_DIR / "stochastic_vs_constant_volatility.png",
    )

    print("\nStochastic volatility results saved to:")
    print(stoch_vol_path)
    print("\nSelected columns:")
    print(
        stoch_vol_df[
            [
                "sigma_long_run",
                "vol_of_vol",
                "vol_kappa",
                "volatility_mode",
                "early_default_probability",
                "terminal_default_probability",
                "avg_simulated_volatility",
            ]
        ].to_string(index=False)
    )


if __name__ == "__main__":
    main()