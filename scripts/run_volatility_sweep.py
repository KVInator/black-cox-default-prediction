from pathlib import Path
import sys
import pandas as pd
import numpy as np

ROOT_DIR = Path(__file__).resolve().parents[1]
if str(ROOT_DIR) not in sys.path:
    sys.path.append(str(ROOT_DIR))

from src.black_cox import evaluate_scenario_baseline
from src.config import FIGURES_DIR, DEFAULT_VOL_GRID, DEFAULT_FOCAL_SCENARIO
from src.plots import plot_metric_curve, plot_heatmap
from src.utils import ensure_project_dirs, load_scenarios, get_focal_scenario, save_table, save_pivot_table


def main():
    ensure_project_dirs()
    scenarios = load_scenarios()
    focal = get_focal_scenario(scenarios, DEFAULT_FOCAL_SCENARIO)

    rows = []
    for i, sigma in enumerate(DEFAULT_VOL_GRID):
        scenario = dict(focal)
        scenario["sigma"] = float(sigma)
        scenario["sigma_long_run"] = float(sigma)

        summary, _ = evaluate_scenario_baseline(scenario, seed=3000 + i)
        summary["volatility"] = float(sigma)
        rows.append(summary)

    vol_df = pd.DataFrame(rows).sort_values("volatility").reset_index(drop=True)
    vol_df["pp_change_vs_first"] = 100.0 * (vol_df["early_default_probability"] - vol_df["early_default_probability"].iloc[0])
    vol_path = save_table(vol_df, "volatility_sweep.csv")

    plot_metric_curve(
        df=vol_df,
        x_col="volatility",
        y_cols=["early_default_probability", "terminal_default_probability"],
        labels=["Early default probability", "Terminal default probability"],
        title=f"Default Probability vs Asset Volatility | {focal['scenario_name']}",
        xlabel="Asset volatility",
        ylabel="Probability",
        outpath=FIGURES_DIR / "default_probability_vs_volatility.png",
    )

    ratio_grid = np.array([1.05, 1.10, 1.15, 1.20, 1.25, 1.30, 1.35])
    heat_rows = []

    for ratio in ratio_grid:
        for j, sigma in enumerate(DEFAULT_VOL_GRID):
            scenario = dict(focal)
            scenario["V0"] = float(scenario["B0"]) * float(ratio)
            scenario["sigma"] = float(sigma)
            scenario["sigma_long_run"] = float(sigma)

            summary, _ = evaluate_scenario_baseline(scenario, seed=3500 + 10 * j + int(ratio * 100))
            heat_rows.append(
                {
                    "asset_barrier_ratio": ratio,
                    "volatility": sigma,
                    "early_default_probability": summary["early_default_probability"],
                }
            )

    heat_df = pd.DataFrame(heat_rows)
    pivot = heat_df.pivot(index="asset_barrier_ratio", columns="volatility", values="early_default_probability")
    heat_path = save_pivot_table(pivot, "volatility_leverage_heatmap.csv")

    plot_heatmap(
        pivot_df=pivot,
        title=f"Early Default Heatmap | {focal['scenario_name']}",
        xlabel="Asset volatility",
        ylabel="Initial asset / barrier ratio",
        colorbar_label="Early default probability",
        outpath=FIGURES_DIR / "pd_heatmap_leverage_volatility.png",
    )

    print("\nVolatility sweep saved to:")
    print(vol_path)
    print("\nHeatmap table saved to:")
    print(heat_path)
    print("\nSelected columns:")
    print(
        vol_df[
            [
                "volatility",
                "early_default_probability",
                "terminal_default_probability",
                "pp_change_vs_first",
            ]
        ].to_string(index=False)
    )


if __name__ == "__main__":
    main()