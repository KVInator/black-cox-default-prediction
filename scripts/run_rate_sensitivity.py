from pathlib import Path
import sys
import pandas as pd

ROOT_DIR = Path(__file__).resolve().parents[1]
if str(ROOT_DIR) not in sys.path:
    sys.path.append(str(ROOT_DIR))

from src.black_cox import evaluate_scenario_baseline, evaluate_scenario_stochastic_rate
from src.config import FIGURES_DIR, DEFAULT_RATE_SHIFTS, DEFAULT_FOCAL_SCENARIO
from src.plots import plot_metric_curve
from src.utils import ensure_project_dirs, load_scenarios, get_focal_scenario, save_table


def main():
    ensure_project_dirs()
    scenarios = load_scenarios()
    focal = get_focal_scenario(scenarios, DEFAULT_FOCAL_SCENARIO)

    rows = []

    for i, shift in enumerate(DEFAULT_RATE_SHIFTS):
        scenario_det = dict(focal)
        scenario_det["r0"] = float(focal["r0"]) + float(shift)
        scenario_det["rate_theta"] = float(focal.get("rate_theta", focal["r0"])) + float(shift)

        det_summary, _ = evaluate_scenario_baseline(scenario_det, seed=4000 + i)
        det_summary["rate_shift"] = float(shift)
        det_summary["rate_shift_bps"] = int(round(shift * 10000))
        det_summary["rate_mode"] = "deterministic"
        rows.append(det_summary)

        scenario_stoch = dict(scenario_det)
        stoch_summary, _ = evaluate_scenario_stochastic_rate(scenario_stoch, seed=5000 + i)
        stoch_summary["rate_shift"] = float(shift)
        stoch_summary["rate_shift_bps"] = int(round(shift * 10000))
        stoch_summary["rate_mode"] = "stochastic"
        rows.append(stoch_summary)

    rate_df = pd.DataFrame(rows).sort_values(["rate_mode", "rate_shift"]).reset_index(drop=True)
    rate_path = save_table(rate_df, "rate_sensitivity_results.csv")

    curve_df = (
        rate_df.pivot_table(index="rate_shift_bps", columns="rate_mode", values="early_default_probability")
        .reset_index()
        .sort_values("rate_shift_bps")
    )

    plot_metric_curve(
        df=curve_df,
        x_col="rate_shift_bps",
        y_cols=["deterministic", "stochastic"],
        labels=["Deterministic rate barrier", "Stochastic rate barrier"],
        title=f"Early Default Probability vs Rate Shock | {focal['scenario_name']}",
        xlabel="Parallel rate shock (bps)",
        ylabel="Early default probability",
        outpath=FIGURES_DIR / "default_probability_vs_rate_shift.png",
    )

    print("\nRate sensitivity results saved to:")
    print(rate_path)
    print("\nSelected columns:")
    print(
        rate_df[
            [
                "rate_mode",
                "rate_shift_bps",
                "early_default_probability",
                "terminal_default_probability",
            ]
        ].to_string(index=False)
    )


if __name__ == "__main__":
    main()